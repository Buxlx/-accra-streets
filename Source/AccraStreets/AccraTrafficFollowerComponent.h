#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraTrafficFollowerComponent.generated.h"

class USplineComponent;

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraTrafficFollowerComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraTrafficFollowerComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Traffic")
    void SetTrafficDensity(float Density01);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Traffic")
    void SetStoppedByWorld(bool bShouldStop);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Traffic")
    void ResetRouteProgress();

    UFUNCTION(BlueprintPure, Category="Accra Streets|Traffic")
    float GetCurrentSpeedKmh() const { return CurrentSpeedCmPerSecond * 0.036f; }

    UPROPERTY(EditInstanceOnly, BlueprintReadWrite, Category="Accra Streets|Traffic")
    TObjectPtr<USplineComponent> RouteSpline = nullptr;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic", meta=(ClampMin="0.0"))
    float CruiseSpeedKmh = 38.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic", meta=(ClampMin="0.0"))
    float SpeedVariationKmh = 8.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic", meta=(ClampMin="0.0"))
    float AccelerationCmPerSecondSquared = 180.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic", meta=(ClampMin="0.0"))
    float BrakingCmPerSecondSquared = 420.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic", meta=(ClampMin="0.0"))
    float ObstacleProbeDistance = 850.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic", meta=(ClampMin="1.0"))
    float ObstacleProbeRadius = 75.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic")
    bool bLoopRoute = true;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Traffic")
    bool bReverseRoute = false;

protected:
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
    float ProbeObstacleSpeedScale() const;
    void AdvanceAlongRoute(float DeltaSeconds);

    float CurrentDistanceAlongSpline = 0.0f;
    UPROPERTY(Replicated, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Traffic")
    float CurrentSpeedCmPerSecond = 0.0f;
    float DensityScale = 1.0f;
    float SeededCruiseScale = 1.0f;
    bool bStoppedByWorld = false;
    bool bInitialisedRoute = false;
};
