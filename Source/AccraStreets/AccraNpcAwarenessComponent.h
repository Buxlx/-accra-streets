#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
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

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(
    FAccraNpcReactionChanged, FName, ReactionId, AActor*, StimulusInstigator);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraNpcAwarenessComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraNpcAwarenessComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|NPC Awareness")
    bool ReportStimulus(FName StimulusId, AActor* InstigatorActor);

    UFUNCTION(BlueprintPure, Category="Accra Streets|NPC Awareness")
    FName GetActiveReactionId() const { return ActiveReactionId; }

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC Awareness")
    TArray<FAccraNpcStimulusRule> StimulusRules;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|NPC Awareness")
    FAccraNpcReactionChanged OnReactionStarted;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|NPC Awareness")
    FAccraNpcReactionChanged OnReactionEnded;

protected:
    UPROPERTY(ReplicatedUsing=OnRep_ActiveReaction, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|NPC Awareness")
    FName ActiveReactionId = NAME_None;

    UPROPERTY(Replicated, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|NPC Awareness")
    TObjectPtr<AActor> ActiveStimulusInstigator = nullptr;

    UFUNCTION()
    void OnRep_ActiveReaction(FName PreviousReactionId);

    UFUNCTION(Server, Reliable)
    void ServerReportStimulus(FName StimulusId, AActor* InstigatorActor);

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
