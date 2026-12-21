#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraWorldClockComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FAccraWorldMinuteChanged, int32, MinuteOfDay, int32, DayIndex);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FAccraWorldWeatherChanged, FName, WeatherId);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraWorldClockComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraWorldClockComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|World Clock")
    void SetWorldTime(int32 NewMinuteOfDay, int32 NewDayIndex);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|World Clock")
    void SetWeather(FName NewWeatherId);

    UFUNCTION(BlueprintPure, Category="Accra Streets|World Clock")
    int32 GetMinuteOfDay() const { return MinuteOfDay; }

    UFUNCTION(BlueprintPure, Category="Accra Streets|World Clock")
    int32 GetDayIndex() const { return DayIndex; }

    UFUNCTION(BlueprintPure, Category="Accra Streets|World Clock")
    FName GetWeatherId() const { return WeatherId; }

    UFUNCTION(BlueprintPure, Category="Accra Streets|World Clock")
    FName GetTimeOfDayId() const;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Accra Streets|World Clock", meta=(ClampMin="0.05"))
    float RealSecondsPerGameMinute = 1.0f;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|World Clock")
    FAccraWorldMinuteChanged OnWorldMinuteChanged;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|World Clock")
    FAccraWorldWeatherChanged OnWorldWeatherChanged;

protected:
    UPROPERTY(ReplicatedUsing=OnRep_WorldTime, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|World Clock")
    int32 MinuteOfDay = 8 * 60;

    UPROPERTY(ReplicatedUsing=OnRep_WorldTime, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|World Clock")
    int32 DayIndex = 1;

    UPROPERTY(ReplicatedUsing=OnRep_Weather, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|World Clock")
    FName WeatherId = TEXT("Clear");

    UFUNCTION()
    void OnRep_WorldTime();

    UFUNCTION()
    void OnRep_Weather();

    virtual void TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
    float TimeAccumulator = 0.0f;
};
