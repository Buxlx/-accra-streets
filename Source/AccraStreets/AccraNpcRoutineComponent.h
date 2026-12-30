#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraNpcRoutineComponent.generated.h"

USTRUCT(BlueprintType)
struct FAccraNpcRoutineWindow
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Routine")
    FName ActivityId = TEXT("Idle");

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Routine")
    FName DestinationZoneId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Routine")
    FName AnimationStateId = TEXT("Idle");

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Routine", meta=(ClampMin="0", ClampMax="1439"))
    int32 StartMinuteOfDay = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Routine", meta=(ClampMin="0", ClampMax="1440"))
    int32 EndMinuteOfDay = 1440;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Routine")
    int32 Priority = 0;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(
    FAccraNpcRoutineChanged, FName, ActivityId, FName, DestinationZoneId, FName, AnimationStateId);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraNpcRoutineComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraNpcRoutineComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|NPC Routine")
    void SetWorldMinuteOfDay(int32 MinuteOfDay);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|NPC Routine")
    void SetNpcCurrentZone(FName ZoneId);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|NPC Routine")
    void SetScheduleSeed(int32 NewSeed);

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    TArray<FAccraNpcRoutineWindow> DailyRoutine;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    int32 ScheduleSeed = 1;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC Routine", meta=(ClampMin="0", ClampMax="30"))
    int32 MaxScheduleTimeJitterMinutes = 3;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    FName DefaultActivityId = TEXT("Idle");

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    FName DefaultAnimationStateId = TEXT("Idle");

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|NPC Routine")
    FAccraNpcRoutineChanged OnRoutineChanged;

    UFUNCTION(BlueprintPure, Category="Accra Streets|NPC Routine")
    FName GetActiveActivityId() const { return ActiveActivityId; }

    UFUNCTION(BlueprintPure, Category="Accra Streets|NPC Routine")
    FName GetDestinationZoneId() const { return DestinationZoneId; }

protected:
    UPROPERTY(ReplicatedUsing=OnRep_RoutineState, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    FName ActiveActivityId = TEXT("Idle");

    UPROPERTY(ReplicatedUsing=OnRep_RoutineState, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    FName DestinationZoneId = NAME_None;

    UPROPERTY(ReplicatedUsing=OnRep_RoutineState, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|NPC Routine")
    FName AnimationStateId = TEXT("Idle");

    UFUNCTION()
    void OnRep_RoutineState();

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void BeginPlay() override;

private:
    void ReevaluateRoutine();

    int32 CurrentMinuteOfDay = 0;
    FName CurrentZoneId = NAME_None;
    int32 EffectiveMinuteOffset = 0;
};
