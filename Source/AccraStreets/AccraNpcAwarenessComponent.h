#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "TimerManager.h"
#include "AccraNpcAwarenessComponent.generated.h"

class AActor;

USTRUCT(BlueprintType)
struct FAccraNpcStimulusRule
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Stimulus")
    FName StimulusId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Response")
    FName ReactionId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Response")
    int32 Priority = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Response", meta=(ClampMin="0.0"))
    float ReactionDurationSeconds = 2.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Eligibility", meta=(ClampMin="0.0"))
    float MaximumDistance = 1200.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Eligibility")
    bool bRequiresLineOfSight = false;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Cooldown", meta=(ClampMin="0.0"))
    float CooldownSeconds = 5.0f;
};

USTRUCT(BlueprintType)
struct FAccraNpcReactionState
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category="Reaction")
    FName ReactionId = NAME_None;

    UPROPERTY(BlueprintReadOnly, Category="Reaction")
    FVector FocusLocation = FVector::ZeroVector;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(
    FAccraNpcReactionChanged, FName, ReactionId, FVector, FocusLocation);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraNpcAwarenessComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraNpcAwarenessComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|NPC Awareness")
    bool ReportStimulus(FName StimulusId, AActor* InstigatorActor);

    UFUNCTION(BlueprintPure, Category="Accra Streets|NPC Awareness")
    FName GetActiveReactionId() const { return ActiveReactionState.ReactionId; }

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC Awareness")
    TArray<FAccraNpcStimulusRule> StimulusRules;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|NPC Awareness")
    FAccraNpcReactionChanged OnReactionStarted;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|NPC Awareness")
    FAccraNpcReactionChanged OnReactionEnded;

protected:
    UPROPERTY(ReplicatedUsing=OnRep_ActiveReactionState, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|NPC Awareness")
    FAccraNpcReactionState ActiveReactionState;

    UFUNCTION()
    void OnRep_ActiveReactionState(FAccraNpcReactionState PreviousState);

    UFUNCTION()
    void HandleReactionExpired();

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void BeginPlay() override;

private:
    bool TryApplyStimulus(FName StimulusId, AActor* InstigatorActor);
    bool HasClearLineOfSight(AActor* InstigatorActor) const;
    void SetReaction(FName NewReactionId, AActor* InstigatorActor);

    TMap<FName, double> LastStimulusTimeById;
    FTimerHandle ReactionTimerHandle;
};
