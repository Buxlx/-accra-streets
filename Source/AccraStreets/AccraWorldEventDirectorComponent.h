#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraWorldEventDirectorComponent.generated.h"

USTRUCT(BlueprintType)
struct FAccraWorldEventDefinition
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Event")
    FName EventId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Eligibility")
    FName RequiredZone = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Eligibility")
    FName RequiredTimeOfDay = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Eligibility")
    FName RequiredWeather = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Selection", meta=(ClampMin="0.0"))
    float SelectionWeight = 1.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Selection", meta=(ClampMin="0.0"))
    float CooldownSeconds = 180.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Eligibility", meta=(ClampMin="0.0", ClampMax="1.0"))
    float MinimumTrafficDensity = 0.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Selection")
    bool bOncePerSession = false;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Player Choices")
    TArray<FName> PlayerChoiceIds;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FAccraWorldEventSignal, FName, EventId);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraWorldEventDirectorComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraWorldEventDirectorComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|World Events")
    bool TryStartEligibleEvent(FName Zone, FName TimeOfDay, FName Weather, float TrafficDensity = 0.0f);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|World Events")
    void FinishActiveEvent();

    UFUNCTION(BlueprintPure, Category="Accra Streets|World Events")
    FName GetActiveEventId() const { return ActiveEventId; }

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|World Events")
    TArray<FAccraWorldEventDefinition> EventPool;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|World Events")
    FAccraWorldEventSignal OnEventStarted;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|World Events")
    FAccraWorldEventSignal OnEventEnded;

protected:
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Accra Streets|World Events", meta=(ClampMin="0.0"))
    float GlobalEventCooldownSeconds = 75.0f;

    UPROPERTY(ReplicatedUsing=OnRep_ActiveEventId, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|World Events")
    FName ActiveEventId = NAME_None;

    UFUNCTION()
    void OnRep_ActiveEventId(FName PreviousEventId);

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
    TMap<FName, double> LastStartTimeByEvent;
    TSet<FName> StartedOnceThisSession;
    double LastAnyEventStartTime = -1000000.0;
};
