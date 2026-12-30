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
    void LoadSequences();

    UPROPERTY(Transient) TObjectPtr<UAnimSequence> IdleSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> WalkSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> RunSequence;
    UPROPERTY(Transient) TObjectPtr<UAnimSequence> SprintSequence;

    TWeakObjectPtr<USkeletalMeshComponent> ActiveMesh;
    TWeakObjectPtr<UAnimSequence> ActiveSequence;
};
