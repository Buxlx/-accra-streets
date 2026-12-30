#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AccraInteractable.h"
#include "AccraStreetNpcCharacter.generated.h"

class UAccraNpcAwarenessComponent;
class UAccraNpcRoutineComponent;
class UAccraFootstepSurfaceComponent;
class AAccraStreetsGameState;
class UAccraLocomotionAnimationComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FAccraNpcTalkRequested, AActor*, PlayerActor);

UCLASS()
class ACCRASTREETS_API AAccraStreetNpcCharacter : public ACharacter, public IAccraInteractable
{
    GENERATED_BODY()

public:
    AAccraStreetNpcCharacter();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    virtual void Interact_Implementation(AActor* InteractingActor) override;
    virtual FText GetInteractionPrompt_Implementation() const override;
    virtual bool CanInteract_Implementation(AActor* InteractingActor) const override;
    void SetCourierDropoff(bool bIsDropoff) { bCourierDropoff = bIsDropoff; }

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|NPC|Dialogue")
    FAccraNpcTalkRequested OnTalkRequested;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC")
    TObjectPtr<UAccraNpcRoutineComponent> Routine;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC")
    TObjectPtr<UAccraNpcAwarenessComponent> Awareness;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Audio|Footsteps")
    TObjectPtr<UAccraFootstepSurfaceComponent> FootstepSurface;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Animation")
    TObjectPtr<UAccraLocomotionAnimationComponent> LocomotionAnimation;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|NPC|Courier")
    bool bCourierDropoff = false;

private:
    UFUNCTION()
    void HandleWorldMinuteChanged(int32 MinuteOfDay, int32 DayIndex);

    UFUNCTION()
    void HandleRoutineChanged(FName ActivityId, FName DestinationZoneId, FName AnimationStateId);

    void MoveToScheduledZone(FName DestinationZoneId);
    void TryMoveToScheduledZone();

    FTimerHandle NavigationRetryTimer;
    FName PendingDestinationZoneId = NAME_None;
    int32 NavigationRetryCount = 0;
};
