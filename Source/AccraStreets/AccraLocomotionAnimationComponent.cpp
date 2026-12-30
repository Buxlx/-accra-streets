#include "AccraLocomotionAnimationComponent.h"

#include "Animation/AnimSequence.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"

namespace
{
    const TCHAR* LocomotionConfigSection = TEXT("AccraStreets.Locomotion");
}

UAccraLocomotionAnimationComponent::UAccraLocomotionAnimationComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickInterval = 0.12f;
}

void UAccraLocomotionAnimationComponent::BeginPlay()
{
    Super::BeginPlay();
    LoadSequences();
}

void UAccraLocomotionAnimationComponent::LoadSequences()
{
    FString AssetPath;
    FString ConfigFilename = GGameIni;
    const FString ProjectDefaultGameIni = FPaths::ProjectConfigDir() / TEXT("DefaultGame.ini");
    if (GConfig && IFileManager::Get().FileExists(*ProjectDefaultGameIni))
    {
        GConfig->LoadFile(ProjectDefaultGameIni);
        ConfigFilename = ProjectDefaultGameIni;
    }

    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("IdleSequence"), AssetPath, ConfigFilename))
        IdleSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);
    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("WalkSequence"), AssetPath, ConfigFilename))
        WalkSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);
    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("RunSequence"), AssetPath, ConfigFilename))
        RunSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);
    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("SprintSequence"), AssetPath, ConfigFilename))
        SprintSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);

    // Missing optional speed tiers never disable the imported idle/walk pair.
    if (!RunSequence) RunSequence = WalkSequence;
    if (!SprintSequence) SprintSequence = RunSequence;
}

void UAccraLocomotionAnimationComponent::TickComponent(
    float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

    ACharacter* Character = Cast<ACharacter>(GetOwner());
    USkeletalMeshComponent* Mesh = Character ? Character->GetMesh() : nullptr;
    if (!Mesh || !Mesh->GetSkeletalMeshAsset() || !HasUsableAnimations()) return;

    if (ActiveMesh.Get() != Mesh)
    {
        ActiveMesh = Mesh;
        ActiveSequence.Reset();
    }

    const float Speed = Character->GetVelocity().Size2D();
    UAnimSequence* DesiredSequence = Speed < 8.0f
        ? IdleSequence.Get()
        : (Speed >= 720.0f ? SprintSequence.Get()
            : (Speed >= 560.0f ? RunSequence.Get() : WalkSequence.Get()));

    if (!DesiredSequence || ActiveSequence.Get() == DesiredSequence) return;

    // Locomotion exports are in-place; CharacterMovement owns translation.
    Mesh->PlayAnimation(DesiredSequence, true);
    ActiveSequence = DesiredSequence;
}
