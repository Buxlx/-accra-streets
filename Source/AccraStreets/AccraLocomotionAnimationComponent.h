#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraLocomotionAnimationComponent.generated.h"

class UAnimSequence;
class USkeletalMeshComponent;

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraLocomotionAnimationComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraLocomotionAnimationComponent();
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

    UFUNCTION(BlueprintPure, Category="Accra Streets|Animation")
    bool HasUsableAnimations() const { return IdleSequence != nullptr && WalkSequence != nullptr; }

private:
    enum class ELocomotionState : uint8
    {
        None,
        Idle,
        Walk,
        Run,
        Sprint,
        JumpTakeoff,
        JumpAir,
        JumpLand
    };

    void LoadSequences();
    void PlaySequence(USkeletalMeshComponent* Mesh, UAnimSequence* Sequence, bool bLooping, ELocomotionState NewState);
    bool IsActiveSequenceFinished(USkeletalMeshComponent* Mesh) const;

    UPROPERTY(Transient) TObjectPtr<UAnimSequence> IdleSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> WalkSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> RunSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> SprintSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> JumpTakeoffSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> JumpAirSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> JumpLandSequence;

    TWeakObjectPtr<USkeletalMeshComponent> ActiveMesh;
    TWeakObjectPtr<UAnimSequence> ActiveSequence;
    ELocomotionState CurrentState = ELocomotionState::None;
};
