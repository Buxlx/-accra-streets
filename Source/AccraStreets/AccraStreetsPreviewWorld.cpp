#include "AccraStreetsPreviewWorld.h"
#include "AccraFolkloreCreature.h"
#include "AccraSpiritEssence.h"
#include "AccraStreetNpcCharacter.h"
#include "Engine/SkeletalMesh.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
#include "Engine/Engine.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/Character.h"
#include "EngineUtils.h"

AAccraStreetsPreviewWorld::AAccraStreetsPreviewWorld()
{
    PrimaryActorTick.bCanEverTick = true;
    SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(SceneRoot);

    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cone(TEXT("/Engine/BasicShapes/Cone.Cone"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

    if (Cube.Succeeded()) CubeMesh = Cube.Object;
    if (Cylinder.Succeeded()) CylinderMesh = Cylinder.Object;
    if (Sphere.Succeeded()) SphereMesh = Sphere.Object;
    if (Cone.Succeeded()) ConeMesh = Cone.Object;
    if (Material.Succeeded()) BaseMaterial = Material.Object;
}

void AAccraStreetsPreviewWorld::BeginPlay()
{
    Super::BeginPlay();
    BuildStreet();
    BuildLighting();
    BuildRain();
}

UStaticMeshComponent* AAccraStreetsPreviewWorld::AddBlock(const FVector& Location, const FVector& Scale, const FLinearColor& Color, bool bCollision)
{
    if (!CubeMesh) return nullptr;
    UStaticMeshComponent* Mesh = NewObject<UStaticMeshComponent>(this);
    Mesh->SetStaticMesh(CubeMesh);
    Mesh->SetupAttachment(SceneRoot);
    Mesh->SetRelativeLocation(Location);
    Mesh->SetRelativeScale3D(Scale * 0.02f);
    Mesh->SetCollisionEnabled(bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
    Mesh->SetGenerateOverlapEvents(false);
    if (BaseMaterial)
    {
        UMaterialInstanceDynamic* Dynamic = UMaterialInstanceDynamic::Create(BaseMaterial, this);
        Dynamic->SetVectorParameterValue(TEXT("Color"), Color);
        Dynamic->SetVectorParameterValue(TEXT("BaseColor"), Color);
        Mesh->SetMaterial(0, Dynamic);
    }
    Mesh->RegisterComponent();
    return Mesh;
}

void AAccraStreetsPreviewWorld::AddWindow(const FVector& Location, const FVector& Scale, const FLinearColor& Color)
{
    AddBlock(Location, Scale, Color, false);
}

void AAccraStreetsPreviewWorld::AddSign(float X, float Y, float Z, const FString& Text, const FColor& Color)
{
    UTextRenderComponent* Label = NewObject<UTextRenderComponent>(this);
    Label->SetupAttachment(SceneRoot);
    Label->SetRelativeLocation(FVector(X, Y, Z));
    Label->SetRelativeRotation(FRotator(0.0f, 90.0f, 0.0f));
    Label->SetText(FText::FromString(Text));
    Label->SetTextRenderColor(Color);
    Label->SetWorldSize(76.0f);
    Label->SetHorizontalAlignment(EHTA_Center);
    Label->SetVerticalAlignment(EVRTA_TextCenter);
    Label->RegisterComponent();
}

void AAccraStreetsPreviewWorld::AddBuilding(float X, float Y, float Width, float Depth, float Height, const FLinearColor& Facade, const FString& Sign)
{
    AddBlock(FVector(X, Y, Height * 0.5f), FVector(Width * 0.5f, Depth * 0.5f, Height * 0.5f), Facade);
    AddBlock(FVector(X, Y, Height + 22.0f), FVector(Width * 0.54f, Depth * 0.54f, 22.0f), FLinearColor(0.12f, 0.13f, 0.13f));
    const float WindowZ[] = { 180.0f, 430.0f, 680.0f };
    for (float Z : WindowZ)
    {
        if (Z > Height - 80.0f) continue;
        for (int32 Side = -1; Side <= 1; ++Side)
        {
            AddWindow(FVector(X + Side * Width * 0.27f, Y - Depth * 0.501f, Z),
                FVector(Width * 0.095f, 7.0f, 72.0f), FLinearColor(0.10f, 0.22f, 0.27f));
        }
    }
    AddBlock(FVector(X, Y - Depth * 0.515f, 135.0f), FVector(Width * 0.42f, 13.0f, 9.0f), FLinearColor(0.10f, 0.12f, 0.11f), false);
    AddSign(X, Y - Depth * 0.53f, 190.0f, Sign, FColor(255, 220, 154));
}

void AAccraStreetsPreviewWorld::AddPalm(float X, float Y, float Height)
{
    if (!CylinderMesh || !ConeMesh) return;
    UStaticMeshComponent* Trunk = NewObject<UStaticMeshComponent>(this);
    Trunk->SetStaticMesh(CylinderMesh);
    Trunk->SetupAttachment(SceneRoot);
    Trunk->SetRelativeLocation(FVector(X, Y, Height * 0.5f));
    Trunk->SetRelativeScale3D(FVector(0.20f, 0.20f, Height * 0.5f));
    Trunk->SetRelativeRotation(FRotator(0.0f, 0.0f, 5.0f));
    Trunk->RegisterComponent();
    for (int32 Leaf = 0; Leaf < 7; ++Leaf)
    {
        const float Angle = Leaf * (360.0f / 7.0f);
        UStaticMeshComponent* Frond = NewObject<UStaticMeshComponent>(this);
        Frond->SetStaticMesh(ConeMesh);
        Frond->SetupAttachment(SceneRoot);
        Frond->SetRelativeLocation(FVector(X + FMath::Cos(FMath::DegreesToRadians(Angle)) * 95.0f, Y + FMath::Sin(FMath::DegreesToRadians(Angle)) * 95.0f, Height));
        Frond->SetRelativeScale3D(FVector(0.42f, 0.16f, 1.1f));
        Frond->SetRelativeRotation(FRotator(0.0f, 0.0f, Angle + 90.0f));
        Frond->RegisterComponent();
    }
}

void AAccraStreetsPreviewWorld::AddStreetLight(float X, float Y)
{
    if (!CylinderMesh || !SphereMesh) return;
    UStaticMeshComponent* Pole = NewObject<UStaticMeshComponent>(this);
    Pole->SetStaticMesh(CylinderMesh);
    Pole->SetupAttachment(SceneRoot);
    Pole->SetRelativeLocation(FVector(X, Y, 260.0f));
    Pole->SetRelativeScale3D(FVector(0.075f, 0.075f, 2.6f));
    Pole->RegisterComponent();

    UStaticMeshComponent* Lamp = NewObject<UStaticMeshComponent>(this);
    Lamp->SetStaticMesh(SphereMesh);
    Lamp->SetupAttachment(SceneRoot);
    Lamp->SetRelativeLocation(FVector(X + 42.0f, Y, 510.0f));
    Lamp->SetRelativeScale3D(FVector(0.22f, 0.22f, 0.10f));
    if (BaseMaterial)
    {
        UMaterialInstanceDynamic* LampMaterial = UMaterialInstanceDynamic::Create(BaseMaterial, this);
        LampMaterial->SetVectorParameterValue(TEXT("Color"), FLinearColor(1.0f, 0.68f, 0.38f));
        LampMaterial->SetVectorParameterValue(TEXT("BaseColor"), FLinearColor(1.0f, 0.68f, 0.38f));
        Lamp->SetMaterial(0, LampMaterial);
    }
    Lamp->RegisterComponent();

    // Mobile keeps the warm lamp geometry but skips movable point lights;
    // this avoids a costly per-pixel lighting path on mid-range Android GPUs.
    const bool bMobilePlatform = FPlatformMisc::GetPlatformName().Equals(TEXT("Android"), ESearchCase::IgnoreCase);
    if (!bMobilePlatform)
    {
        APointLight* Glow = GetWorld()->SpawnActor<APointLight>(FVector(X + 42.0f, Y, 490.0f), FRotator::ZeroRotator);
        if (Glow)
        {
            StreetGlows.Add(Glow);
            Glow->GetLightComponent()->SetIntensity(2800.0f);
            Glow->GetLightComponent()->SetLightColor(FLinearColor(1.0f, 0.68f, 0.38f));
            Glow->GetLightComponent()->SetAttenuationRadius(1050.0f);
            Glow->GetLightComponent()->SetCastShadows(false);
            Glow->GetLightComponent()->SetMobility(EComponentMobility::Movable);
        }
    }
}

void AAccraStreetsPreviewWorld::AddVehicle(float X, float Y, const FLinearColor& Paint)
{
    AddBlock(FVector(X, Y, 86.0f), FVector(185.0f, 78.0f, 42.0f), Paint, false);
    AddBlock(FVector(X - 20.0f, Y, 142.0f), FVector(92.0f, 70.0f, 32.0f), FLinearColor(0.10f, 0.18f, 0.20f), false);
    for (int32 Side : { -1, 1 })
    {
        for (int32 Axle : { -1, 1 })
        {
            if (!CylinderMesh) continue;
            UStaticMeshComponent* Wheel = NewObject<UStaticMeshComponent>(this);
            Wheel->SetStaticMesh(CylinderMesh);
            Wheel->SetupAttachment(SceneRoot);
            Wheel->SetRelativeLocation(FVector(X + Axle * 120.0f, Y + Side * 75.0f, 48.0f));
            Wheel->SetRelativeScale3D(FVector(0.42f, 0.12f, 0.42f));
            Wheel->SetRelativeRotation(FRotator(0.0f, 0.0f, 90.0f));
            Wheel->RegisterComponent();
        }
    }
}

void AAccraStreetsPreviewWorld::BuildStreet()
{
    // Expanded ground footprint accommodates the imported residential architecture district.
    AddBlock(FVector(0.0f, 0.0f, -65.0f), FVector(11000.0f, 7000.0f, 55.0f), FLinearColor(0.20f, 0.19f, 0.17f));
    AddBlock(FVector(0.0f, 0.0f, -5.0f), FVector(7200.0f, 950.0f, 7.0f), FLinearColor(0.055f, 0.06f, 0.058f));
    AddBlock(FVector(0.0f, -1120.0f, 8.0f), FVector(7200.0f, 150.0f, 18.0f), FLinearColor(0.43f, 0.40f, 0.34f));
    AddBlock(FVector(0.0f, 1120.0f, 8.0f), FVector(7200.0f, 150.0f, 18.0f), FLinearColor(0.43f, 0.40f, 0.34f));

    for (int32 X = -6200; X <= 6200; X += 800)
    {
        AddBlock(FVector(X, 0.0f, 5.0f), FVector(190.0f, 10.0f, 2.0f), FLinearColor(0.84f, 0.72f, 0.42f), false);
    }

    const FLinearColor Facades[] = {
        FLinearColor(0.58f, 0.39f, 0.25f), FLinearColor(0.70f, 0.58f, 0.42f),
        FLinearColor(0.43f, 0.46f, 0.43f), FLinearColor(0.62f, 0.49f, 0.34f),
        FLinearColor(0.51f, 0.34f, 0.27f), FLinearColor(0.66f, 0.61f, 0.49f)
    };
    const FString WestSigns[] = { TEXT("MAKOLA STORES"), TEXT("CHOP BAR"), TEXT("PHONE & REPAIRS"), TEXT("PROVISIONS"), TEXT("TAILORING") };
    const FString EastSigns[] = { TEXT("FRESH FISH"), TEXT("COASTAL CAFE"), TEXT("MARKET GOODS"), TEXT("MECHANIC"), TEXT("COLD DRINKS") };
    for (int32 I = 0; I < 5; ++I)
    {
        const float X = -5000.0f + I * 2300.0f;
        AddBuilding(X, -1900.0f, 1700.0f, 1150.0f, 1050.0f + (I % 2) * 350.0f, Facades[I], WestSigns[I]);
        AddBuilding(X, 1900.0f, 1700.0f, 1150.0f, 950.0f + ((I + 1) % 2) * 420.0f, Facades[(I + 2) % 6], EastSigns[I]);
        AddPalm(X + 820.0f, -1050.0f, 650.0f);
        AddPalm(X + 820.0f, 1050.0f, 650.0f);
        AddStreetLight(X - 800.0f, -1000.0f);
        AddStreetLight(X - 800.0f, 1000.0f);
    }

    AddVehicle(-2600.0f, -380.0f, FLinearColor(0.08f, 0.26f, 0.55f));
    AddVehicle(900.0f, 430.0f, FLinearColor(0.73f, 0.22f, 0.08f));
    AddVehicle(3900.0f, -420.0f, FLinearColor(0.86f, 0.69f, 0.12f));
    AddSign(0.0f, -900.0f, 320.0f, TEXT("ACCRA  •  COASTAL DISTRICT"), FColor(255, 226, 174));

    auto SpawnSpirit = [this](const FVector& Location, EAccraSpiritKind Kind)
    {
        AAccraFolkloreCreature* Spirit = GetWorld()->SpawnActor<AAccraFolkloreCreature>(Location, FRotator::ZeroRotator);
        if (Spirit) Spirit->Configure(Kind);
    };
    SpawnSpirit(FVector(1050.0f, 480.0f, 110.0f), EAccraSpiritKind::Mmoatia);
    SpawnSpirit(FVector(-3300.0f, 850.0f, 110.0f), EAccraSpiritKind::Adze);
    SpawnSpirit(FVector(4900.0f, -450.0f, 150.0f), EAccraSpiritKind::Sasabonsam);

    USkeletalMesh* NpcMesh = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Accra/Characters/Accra_Player_Campus_High.Accra_Player_Campus_High"));
    auto SpawnLocal = [this, NpcMesh](const FVector& Location, bool bDropoff)
    {
        AAccraStreetNpcCharacter* Local = GetWorld()->SpawnActor<AAccraStreetNpcCharacter>(Location, FRotator(0.0f, 180.0f, 0.0f));
        if (!Local) return;
        Local->SetCourierDropoff(bDropoff);
        if (NpcMesh)
        {
            Local->GetMesh()->SetSkeletalMesh(NpcMesh);
            Local->GetMesh()->SetRelativeLocation(FVector(0.0f, 0.0f, -92.0f));
        }
    };
    SpawnLocal(FVector(820.0f, -520.0f, 96.0f), false);
    SpawnLocal(FVector(0.0f, 0.0f, 96.0f), true);

}

void AAccraStreetsPreviewWorld::BuildLighting()
{
    UWorld* World = GetWorld();
    if (!World) return;

    SunLight = World->SpawnActor<ADirectionalLight>(FVector(0.0f, 0.0f, 3000.0f), FRotator(-42.0f, -32.0f, 0.0f));
    if (SunLight)
    {
        SunLight->GetLightComponent()->SetIntensity(8.0f);
        SunLight->GetLightComponent()->SetLightColor(FLinearColor(1.0f, 0.82f, 0.66f));
    }

    AmbientLight = World->SpawnActor<ASkyLight>();
    if (AmbientLight)
    {
        AmbientLight->GetLightComponent()->SetMobility(EComponentMobility::Movable);
        AmbientLight->GetLightComponent()->SetIntensity(1.1f);
        AmbientLight->GetLightComponent()->SetLightColor(FLinearColor(0.64f, 0.72f, 0.78f));
        AmbientLight->GetLightComponent()->RecaptureSky();
    }

    WeatherFog = World->SpawnActor<AExponentialHeightFog>();
    if (WeatherFog)
    {
        WeatherFog->GetComponent()->SetFogDensity(0.006f);
        WeatherFog->GetComponent()->SetFogHeightFalloff(0.22f);
        WeatherFog->GetComponent()->SetFogInscatteringColor(FLinearColor(0.55f, 0.48f, 0.40f));
    }
}

void AAccraStreetsPreviewWorld::ToggleDayNight()
{
    bNight = !bNight;
    if (SunLight) SunLight->GetLightComponent()->SetIntensity(bNight ? 0.22f : bRaining ? 5.2f : 8.0f);
    if (AmbientLight) AmbientLight->GetLightComponent()->SetIntensity(bNight ? 0.24f : 1.1f);
    for (APointLight* Glow : StreetGlows) if (Glow) Glow->GetLightComponent()->SetIntensity(bNight ? 2800.0f : 0.0f);
    for (TActorIterator<AAccraFolkloreCreature> It(GetWorld()); It; ++It) It->SetNightActive(bNight);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.0f, bNight ? FColor::Cyan : FColor::Yellow, bNight ? TEXT("NIGHT FALLS · Spirits awaken") : TEXT("DAYLIGHT RETURNS"));
}

void AAccraStreetsPreviewWorld::BuildRain()
{
    if (!CubeMesh) return;
    RainInstances = NewObject<UInstancedStaticMeshComponent>(this, TEXT("TropicalRainInstances"));
    RainInstances->SetupAttachment(SceneRoot);
    RainInstances->SetStaticMesh(CubeMesh);
    RainInstances->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    RainInstances->SetCastShadow(false);
    RainInstances->SetReceivesDecals(false);
    RainInstances->RegisterComponent();
    UMaterialInstanceDynamic* RainMat = BaseMaterial ? UMaterialInstanceDynamic::Create(BaseMaterial, this) : nullptr;
    if (RainMat)
    {
        RainMat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.30f, 0.48f, 0.58f));
        RainMat->SetVectorParameterValue(TEXT("BaseColor"), FLinearColor(0.30f, 0.48f, 0.58f));
        RainInstances->SetMaterial(0, RainMat);
    }
    RainDropLocations.Reserve(220);
    for (int32 Index = 0; Index < 220; ++Index)
    {
        const FVector Location(FMath::FRandRange(-1800.0f, 1800.0f), FMath::FRandRange(-1800.0f, 1800.0f), FMath::FRandRange(100.0f, 1500.0f));
        RainDropLocations.Add(Location);
        RainInstances->AddInstance(FTransform(FRotator(8.0f, 0.0f, 0.0f), Location, FVector(0.018f, 0.018f, 0.42f)), true);
    }
    RainInstances->SetVisibility(false);
}

void AAccraStreetsPreviewWorld::ToggleRain()
{
    bRaining = !bRaining;
    if (RainInstances) RainInstances->SetVisibility(bRaining);
    if (WeatherFog) WeatherFog->GetComponent()->SetFogDensity(bRaining ? 0.012f : 0.006f);
    if (SunLight) SunLight->GetLightComponent()->SetIntensity(bNight ? 0.22f : bRaining ? 5.2f : 8.0f);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.0f, FColor::Cyan, bRaining ? TEXT("TROPICAL SHOWER · Rain moves with you") : TEXT("RAIN CLEARED"));
}

void AAccraStreetsPreviewWorld::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!bRaining || !RainInstances) return;
    const ACharacter* Player = UGameplayStatics::GetPlayerCharacter(this, 0);
    const FVector Center = Player ? Player->GetActorLocation() : FVector::ZeroVector;
    for (int32 Index = 0; Index < RainDropLocations.Num(); ++Index)
    {
        FVector& Drop = RainDropLocations[Index];
        Drop.Z -= 2600.0f * DeltaSeconds;
        if (Drop.Z < Center.Z - 80.0f)
        {
            Drop.X = FMath::FRandRange(-1800.0f, 1800.0f);
            Drop.Y = FMath::FRandRange(-1800.0f, 1800.0f);
            Drop.Z = Center.Z + FMath::FRandRange(900.0f, 1600.0f);
        }
        RainInstances->UpdateInstanceTransform(Index, FTransform(FRotator(8.0f, 0.0f, 0.0f), Center + Drop, FVector(0.018f, 0.018f, 0.42f)), true, false, true);
    }
    RainInstances->MarkRenderStateDirty();
}
