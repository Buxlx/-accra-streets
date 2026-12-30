#include "AccraLocomotionAnimationComponent.h"

#include "Animation/AnimSequence.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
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
    PrimaryComponentTick.TickInterval = 0.08f;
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
    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("JumpTakeoffSequence"), AssetPath, ConfigFilename))
        JumpTakeoffSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);
    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("JumpAirSequence"), AssetPath, ConfigFilename))
        JumpAirSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);
    if (GConfig && GConfig->GetString(LocomotionConfigSection, TEXT("JumpLandSequence"), AssetPath, ConfigFilename))
        JumpLandSequence = LoadObject<UAnimSequence>(nullptr, *AssetPath);

    // Missing optional speed/jump tiers never disable the idle/walk pair.
    if (!RunSequence) RunSequence = WalkSequence;
    if (!SprintSequence) SprintSequence = RunSequence;
}

void UAccraLocomotionAnimationComponent::PlaySequence(
    USkeletalMeshComponent* Mesh,
    UAnimSequence* Sequence,
    bool bLooping,
    ELocomotionState NewState)
{
    if (!Mesh || !Sequence) return;
    Mesh->PlayAnimation(Sequence, bLooping);
    ActiveSequence = Sequence;
    CurrentState = NewState;
}

bool UAccraLocomotionAnimationComponent::IsActiveSequenceFinished(USkeletalMeshComponent* Mesh) const
{
    if (!Mesh || !ActiveSequence.IsValid()) return true;
    const UAnimSingleNodeInstance* SingleNode = Mesh->GetSingleNodeInstance();
    if (!SingleNode) return true;
    return !SingleNode->IsPlaying()
        || SingleNode->GetCurrentTime() >= ActiveSequence->GetPlayLength() - 0.025f;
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
        CurrentState = ELocomotionState::None;
    }

    UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
    const bool bIsFalling = Movement && Movement->IsFalling();
    const float VerticalSpeed = Character->GetVelocity().Z;

    // Jump take-off, air and landing are one-shots. CharacterMovement owns
    // world translation; these clips only pose the skeleton.
    if (bIsFalling)
    {
        if (CurrentState != ELocomotionState::JumpTakeoff
            && CurrentState != ELocomotionState::JumpAir)
        {
            if (JumpTakeoffSequence)
                PlaySequence(Mesh, JumpTakeoffSequence, false, ELocomotionState::JumpTakeoff);
            else if (JumpAirSequence)
                PlaySequence(Mesh, JumpAirSequence, false, ELocomotionState::JumpAir);
        }

        if (CurrentState == ELocomotionState::JumpTakeoff
            && (VerticalSpeed <= 0.0f || IsActiveSequenceFinished(Mesh)))
        {
            if (JumpAirSequence)
                PlaySequence(Mesh, JumpAirSequence, false, ELocomotionState::JumpAir);
            else
                CurrentState = ELocomotionState::JumpAir;
        }

        if (CurrentState == ELocomotionState::JumpTakeoff
            || CurrentState == ELocomotionState::JumpAir)
        {
            return;
        }
    }
    else
    {
        if (CurrentState == ELocomotionState::JumpTakeoff
            || CurrentState == ELocomotionState::JumpAir)
        {
            if (JumpLandSequence)
                PlaySequence(Mesh, JumpLandSequence, false, ELocomotionState::JumpLand);
            else
                CurrentState = ELocomotionState::None;
        }

        if (CurrentState == ELocomotionState::JumpLand)
        {
            if (!IsActiveSequenceFinished(Mesh)) return;
            CurrentState = ELocomotionState::None;
            ActiveSequence.Reset();
        }
    }

    const float Speed = Character->GetVelocity().Size2D();
    UAnimSequence* DesiredSequence = Speed < 8.0f
        ? IdleSequence.Get()
        : (Speed >= 720.0f ? SprintSequence.Get()
            : (Speed >= 560.0f ? RunSequence.Get() : WalkSequence.Get()));

    const ELocomotionState DesiredState = Speed < 8.0f
        ? ELocomotionState::Idle
        : (Speed >= 720.0f ? ELocomotionState::Sprint
            : (Speed >= 560.0f ? ELocomotionState::Run : ELocomotionState::Walk));

    if (!DesiredSequence || ActiveSequence.Get() == DesiredSequence) return;

    // Locomotion exports are in-place; CharacterMovement owns translation.
    PlaySequence(Mesh, DesiredSequence, true, DesiredState);
}
