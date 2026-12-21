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

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|Weather")
    TArray<FAccraWeatherProfile> WeatherProfiles;

protected:
    virtual void BeginPlay() override;

private:
    void AdvanceWeather();
    void ScheduleNextTransition(float DurationSeconds);
    FName ChooseNextWeather() const;
    float ChooseDuration(const FAccraWeatherProfile& Profile) const;

    UPROPERTY(Transient)
    TObjectPtr<UAccraWorldClockComponent> WorldClock;

    FRandomStream RandomStream;
    FTimerHandle WeatherTimerHandle;
    bool bWeatherChangesPaused = false;
};
