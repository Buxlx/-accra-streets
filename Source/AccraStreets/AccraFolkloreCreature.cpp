#include "AccraFolkloreCreature.h"
#include "AccraStreetsCharacter.h"
#include "AccraSpiritEssence.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

AAccraFolkloreCreature::AAccraFolkloreCreature()
{
    PrimaryActorTick.bCanEverTick = true;
    SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
    SetRootComponent(SceneRoot);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    CoreMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("SpiritCore"));
    CoreMesh->SetupAttachment(SceneRoot);
    if (Sphere.Succeeded()) CoreMesh->SetStaticMesh(Sphere.Object);
    CoreMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    AuraMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("SpiritAura"));
    AuraMesh->SetupAttachment(SceneRoot);
    if (Sphere.Succeeded()) AuraMesh->SetStaticMesh(Sphere.Object);
    AuraMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    AuraMesh->SetRelativeScale3D(FVector(0.85f, 0.85f, 0.14f));
    auto MakeLimb = [this](const TCHAR* Name, const FVector& Location, const FVector& Scale, bool bUseCylinder)
    {
        UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(FName(Name));
        Part->SetupAttachment(SceneRoot);
        Part->SetStaticMesh(bUseCylinder ? LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")) : LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")));
        Part->SetRelativeLocation(Location);
        Part->SetRelativeScale3D(Scale);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        return Part;
    };
    HeadMesh = MakeLimb(TEXT("SpiritHead"), FVector(0.0f, 0.0f, 64.0f), FVector(0.22f), false);
    LeftArmMesh = MakeLimb(TEXT("LeftBranchArm"), FVector(0.0f, -34.0f, 16.0f), FVector(0.09f, 0.09f, 0.40f), true);
    RightArmMesh = MakeLimb(TEXT("RightBranchArm"), FVector(0.0f, 34.0f, 16.0f), FVector(0.09f, 0.09f, 0.40f), true);
    LeftLegMesh = MakeLimb(TEXT("LeftSpiritLeg"), FVector(0.0f, -16.0f, -42.0f), FVector(0.10f, 0.10f, 0.34f), true);
    RightLegMesh = MakeLimb(TEXT("RightSpiritLeg"), FVector(0.0f, 16.0f, -42.0f), FVector(0.10f, 0.10f, 0.34f), true);
    SasabonsamMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("SasabonsamBodyMesh"));
    SasabonsamMesh->SetupAttachment(SceneRoot);
    SasabonsamMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SasabonsamMesh->SetVisibility(false);
    SpiritLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("SpiritGlow"));
    SpiritLight->SetupAttachment(SceneRoot);
    SpiritLight->SetIntensity(2200.0f);
    SpiritLight->SetAttenuationRadius(520.0f);
    SpiritLight->SetCastShadows(false);
    if (Material.Succeeded())
    {
        UMaterialInstanceDynamic* Mat = UMaterialInstanceDynamic::Create(Material.Object, this);
        Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.24f, 0.78f, 0.38f));
        Mat->SetVectorParameterValue(TEXT("BaseColor"), FLinearColor(0.24f, 0.78f, 0.38f));
        CoreMesh->SetMaterial(0, Mat);
        HeadMesh->SetMaterial(0, Mat); LeftArmMesh->SetMaterial(0, Mat); RightArmMesh->SetMaterial(0, Mat);
        LeftLegMesh->SetMaterial(0, Mat); RightLegMesh->SetMaterial(0, Mat);
    }
}
void AAccraFolkloreCreature::BeginPlay()
{
    Super::BeginPlay();
    HomeLocation = GetActorLocation();
    SetActorHiddenInGame(true);
    WanderPhase = FMath::FRandRange(0.0f, 6.28318f);
}
void AAccraFolkloreCreature::Configure(EAccraSpiritKind Kind)
{
    SpiritKind = Kind;
    FLinearColor Tint(0.24f, 0.78f, 0.38f);
    switch (Kind)
    {
    case EAccraSpiritKind::Adze:
        Health = MaxHealth = 90.0f; MoveSpeed = 260.0f; AttackDamage = 10.0f; AttackRange = 220.0f; Tint = FLinearColor(1.0f, 0.19f, 0.025f); CoreMesh->SetRelativeScale3D(FVector(0.32f)); HeadMesh->SetVisibility(false); LeftArmMesh->SetVisibility(false); RightArmMesh->SetVisibility(false); LeftLegMesh->SetVisibility(false); RightLegMesh->SetVisibility(false); break;
    case EAccraSpiritKind::Sasabonsam:
        if (USkeletalMesh* CreatureAsset = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Accra/Creatures/SK_Sasabonsam.SK_Sasabonsam")))
        {
            SasabonsamMesh->SetSkeletalMesh(CreatureAsset);
            SasabonsamMesh->SetRelativeLocation(FVector::ZeroVector);
            SasabonsamMesh->SetRelativeRotation(FRotator::ZeroRotator);
            SasabonsamMesh->SetRelativeScale3D(FVector(1.0f));
            SasabonsamMesh->SetVisibility(true, true);
            AuraMesh->SetVisibility(false, true);
            SpiritLight->SetVisibility(false, true);
            CoreMesh->SetVisibility(false, true); HeadMesh->SetVisibility(false, true);
            LeftArmMesh->SetVisibility(false, true); RightArmMesh->SetVisibility(false, true);
            LeftLegMesh->SetVisibility(false, true); RightLegMesh->SetVisibility(false, true);
        }
        Health = MaxHealth = 260.0f; MoveSpeed = 225.0f; AttackDamage = 18.0f; AttackRange = 275.0f; Tint = FLinearColor(0.36f, 0.12f, 0.58f); CoreMesh->SetRelativeScale3D(FVector(0.95f, 0.78f, 1.25f)); HeadMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 125.0f)); HeadMesh->SetRelativeScale3D(FVector(0.50f)); LeftArmMesh->SetRelativeLocation(FVector(0.0f, -95.0f, 55.0f)); RightArmMesh->SetRelativeLocation(FVector(0.0f, 95.0f, 55.0f)); LeftArmMesh->SetRelativeScale3D(FVector(0.17f, 0.17f, 1.15f)); RightArmMesh->SetRelativeScale3D(FVector(0.17f, 0.17f, 1.15f)); LeftLegMesh->SetRelativeLocation(FVector(0.0f, -45.0f, -95.0f)); RightLegMesh->SetRelativeLocation(FVector(0.0f, 45.0f, -95.0f)); LeftLegMesh->SetRelativeScale3D(FVector(0.19f, 0.19f, 0.95f)); RightLegMesh->SetRelativeScale3D(FVector(0.19f, 0.19f, 0.95f)); break;
    default:
        Health = MaxHealth = 55.0f; MoveSpeed = 180.0f; AttackDamage = 7.0f; AttackRange = 165.0f; CoreMesh->SetRelativeScale3D(FVector(0.42f)); break;
    }
    if (UMaterialInstanceDynamic* Mat = Cast<UMaterialInstanceDynamic>(CoreMesh->GetMaterial(0)))
    { Mat->SetVectorParameterValue(TEXT("Color"), Tint); Mat->SetVectorParameterValue(TEXT("BaseColor"), Tint); }
    SpiritLight->SetLightColor(Tint);
}
FString AAccraFolkloreCreature::GetSpiritName() const
{
    switch (SpiritKind) { case EAccraSpiritKind::Adze: return TEXT("Adze"); case EAccraSpiritKind::Sasabonsam: return TEXT("Sasabonsam"); default: return TEXT("Mmoatia"); }
}
void AAccraFolkloreCreature::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (bDefeated) return;
    if (!bNightActive && !bBound) return;
    const float Time = GetWorld()->GetTimeSeconds();
    CoreMesh->SetRelativeLocation(FVector(0.0f, 0.0f, 20.0f + FMath::Sin(Time * 3.1f) * 12.0f));
    AuraMesh->AddLocalRotation(FRotator(0.0f, 34.0f * DeltaSeconds, 0.0f));
    AAccraStreetsCharacter* Player = Cast<AAccraStreetsCharacter>(UGameplayStatics::GetPlayerCharacter(this, 0));
    if (!Player) return;
    if (bBound)
    {
        const FVector FollowPoint = Player->GetActorLocation() - Player->GetActorForwardVector() * 190.0f;
        if (FVector::Dist2D(GetActorLocation(), FollowPoint) > 260.0f)
            SetActorLocation(FMath::VInterpTo(GetActorLocation(), FollowPoint, DeltaSeconds, 2.8f));
        CompanionAttackCooldown = FMath::Max(0.0f, CompanionAttackCooldown - DeltaSeconds);
        if (CompanionAttackCooldown <= 0.0f)
        {
            for (TActorIterator<AAccraFolkloreCreature> It(GetWorld()); It; ++It)
            {
                AAccraFolkloreCreature* Hostile = *It;
                if (Hostile == this || Hostile->IsDefeated() || Hostile->IsBound()) continue;
                if (FVector::Dist2D(GetActorLocation(), Hostile->GetActorLocation()) <= 430.0f)
                {
                    Hostile->ReceiveSpiritStrike(SpiritKind == EAccraSpiritKind::Sasabonsam ? 18.0f : SpiritKind == EAccraSpiritKind::Adze ? 13.0f : 9.0f, Player);
                    CompanionAttackCooldown = 1.65f;
                    break;
                }
            }
        }
        return;
    }
    AttackCooldown = FMath::Max(0.0f, AttackCooldown - DeltaSeconds);
    const float Distance = FVector::Dist2D(Player->GetActorLocation(), GetActorLocation());
    const float AggroRadius = SpiritKind == EAccraSpiritKind::Sasabonsam ? 2200.0f : 1700.0f;
    if (Distance < AggroRadius)
    {
        const FVector ToPlayer = (Player->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
        if (Distance > AttackRange)
        {
            AddActorWorldOffset(ToPlayer * MoveSpeed * DeltaSeconds, false);
            SetActorRotation(FMath::RInterpTo(GetActorRotation(), ToPlayer.Rotation(), DeltaSeconds, 5.0f));
        }
        else if (AttackCooldown <= 0.0f)
        {
            Player->ReceiveFolkloreDamage(AttackDamage);
            AttackCooldown = 1.45f;
        }
    }
    else
    {
        WanderPhase += DeltaSeconds * 0.55f;
        const FVector Desired = HomeLocation + FVector(FMath::Cos(WanderPhase) * 35.0f, FMath::Sin(WanderPhase) * 35.0f, 0.0f);
        SetActorLocation(FMath::VInterpTo(GetActorLocation(), Desired, DeltaSeconds, 1.1f));
    }
}
bool AAccraFolkloreCreature::ReceiveSpiritStrike(float Damage, AAccraStreetsCharacter* Attacker)
{
    if (bDefeated || bBound) return false;
    Health = FMath::Max(0.0f, Health - Damage);
    if (Health <= 0.0f)
    {
        bDefeated = true;
        if (GetWorld()) GetWorld()->SpawnActor<AAccraSpiritEssence>(GetActorLocation() + FVector(0.0f, 0.0f, 45.0f), FRotator::ZeroRotator);
        SetActorHiddenInGame(true);
        SetActorTickEnabled(false);
        if (Attacker) Attacker->AwardFolkloreDefeat(SpiritKind == EAccraSpiritKind::Sasabonsam ? 150 : SpiritKind == EAccraSpiritKind::Adze ? 75 : 35);
        return true;
    }
    return false;
}
bool AAccraFolkloreCreature::TryBind(AAccraStreetsCharacter* Binder)
{
    if (bDefeated || bBound || Health > MaxHealth * 0.30f) return false;
    bBound = true;
    SetActorHiddenInGame(false);
    SetActorTickEnabled(true);
    if (Binder) Binder->AwardBoundSpirit(this);
    return true;
}

void AAccraFolkloreCreature::SetNightActive(bool bActive)
{
    bNightActive = bActive;
    if (!bBound && !bDefeated) SetActorHiddenInGame(!bActive);
}
