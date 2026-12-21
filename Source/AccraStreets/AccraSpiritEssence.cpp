#include "AccraSpiritEssence.h"
#include "AccraStreetsCharacter.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
AAccraSpiritEssence::AAccraSpiritEssence()
{
    PrimaryActorTick.bCanEverTick = true;
    PickupSphere = CreateDefaultSubobject<USphereComponent>(TEXT("PickupSphere"));
    SetRootComponent(PickupSphere);
    PickupSphere->InitSphereRadius(78.0f);
    PickupSphere->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
    PickupSphere->SetCollisionResponseToAllChannels(ECR_Ignore);
    PickupSphere->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
    PickupSphere->SetGenerateOverlapEvents(true);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    OrbMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("EssenceOrb"));
    OrbMesh->SetupAttachment(PickupSphere);
    if (Sphere.Succeeded()) OrbMesh->SetStaticMesh(Sphere.Object);
    OrbMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    OrbMesh->SetRelativeScale3D(FVector(0.34f));
    if (Material.Succeeded())
    {
        UMaterialInstanceDynamic* Mat = UMaterialInstanceDynamic::Create(Material.Object, this);
        Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.12f, 0.9f, 0.75f));
        Mat->SetVectorParameterValue(TEXT("BaseColor"), FLinearColor(0.12f, 0.9f, 0.75f));
        OrbMesh->SetMaterial(0, Mat);
    }
    Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
    Glow->SetupAttachment(PickupSphere);
    Glow->SetLightColor(FLinearColor(0.1f, 0.9f, 0.72f));
    Glow->SetIntensity(1800.0f);
    Glow->SetAttenuationRadius(360.0f);
    Glow->SetCastShadows(false);
}
void AAccraSpiritEssence::BeginPlay()
{
    Super::BeginPlay();
    PickupSphere->OnComponentBeginOverlap.AddDynamic(this, &AAccraSpiritEssence::OnPickupOverlap);
}
void AAccraSpiritEssence::OnPickupOverlap(UPrimitiveComponent*, AActor* OtherActor, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
    if (AAccraStreetsCharacter* Player = Cast<AAccraStreetsCharacter>(OtherActor))
    {
        Player->CollectSpiritEssence();
        Destroy();
    }
}
