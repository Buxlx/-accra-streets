#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "TimerManager.h"
#include "AccraWeatherDirectorComponent.generated.h"

class UAccraWorldClockComponent;

USTRUCT(BlueprintType)
struct FAccraWeatherProfile
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Weather")
    FName WeatherId = TEXT("Clear");

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Weather", meta=(ClampMin="0.0"))
    float SelectionWeight = 1.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Weather", meta=(ClampMin="30.0"))
    float MinimumDurationSeconds = 240.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Weather", meta=(ClampMin="30.0"))
    float MaximumDurationSeconds = 720.0f;
};

USTRUCT(BlueprintType)
struct ACCRASTREETS_API FAccraClimateState
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category="Climate")
    FName SeasonId = TEXT("CoastalDryLull");

    UPROPERTY(BlueprintReadOnly, Category="Climate")
    int32 ClimateMonth = 12;

    UPROPERTY(BlueprintReadOnly, Category="Climate", meta=(ClampMin="0.0", ClampMax="1.0"))
    float RelativeHumidity = 0.67f;

    UPROPERTY(BlueprintReadOnly, Category="Climate", meta=(ClampMin="0.0"))
    float WindIntensity = 0.68f;

    UPROPERTY(BlueprintReadOnly, Category="Climate", meta=(ClampMin="0.0", ClampMax="1.0"))
    float CloudCoverage = 0.2f;

    UPROPERTY(BlueprintReadOnly, Category="Climate", meta=(ClampMin="0.0"))
    float FogDensity = 0.0058f;

    UPROPERTY(BlueprintReadOnly, Category="Climate", meta=(ClampMin="0.0", ClampMax="1.0"))
    float PrecipitationIntensity = 0.0f;

    UPROPERTY(BlueprintReadOnly, Category="Climate")
    FName WeatherId = TEXT("Clear");
};

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraWeatherDirectorComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraWeatherDirectorComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Weather")
    void ForceWeather(FName WeatherId, float DurationSeconds = 300.0f);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Weather")
    void PauseWeatherChanges(bool bPause);

    // Query from a Blueprint weather/sky controller after the replicated world-clock weather changes.
    UFUNCTION(BlueprintPure, Category="Accra Streets|Weather")
    FAccraClimateState GetClimateState() const;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|Weather")
    TArray<FAccraWeatherProfile> WeatherProfiles;

    // The playable district starts in December by default. One in-game month
    // advances after this many world-clock days; tune this with the world clock.
    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|Weather", meta=(ClampMin="1", ClampMax="12"))
    int32 StartingClimateMonth = 12;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|Weather", meta=(ClampMin="1", ClampMax="90"))
    int32 GameDaysPerClimateMonth = 30;

protected:
    virtual void BeginPlay() override;

private:
    void AdvanceWeather();
    void ScheduleNextTransition(float DurationSeconds);
    FName ChooseNextWeather();
    float ChooseDuration(const FAccraWeatherProfile& Profile);
    int32 GetClimateMonth() const;
    float GetSeasonAdjustedWeight(const FAccraWeatherProfile& Profile) const;

    UPROPERTY(Transient)
    TObjectPtr<UAccraWorldClockComponent> WorldClock;

    FRandomStream RandomStream;
    FTimerHandle WeatherTimerHandle;
    bool bWeatherChangesPaused = false;
};
