#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AccraTrafficVehicle.generated.h"

class UAccraTrafficFollowerComponent;
class UStaticMeshComponent;

UCLASS()
class ACCRASTREETS_API AAccraTrafficVehicle : public AActor
{
    GENERATED_BODY()

public:
    AAccraTrafficVehicle();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|Traffic")
    TObjectPtr<UStaticMeshComponent> VehicleMesh;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|Traffic")
    TObjectPtr<UAccraTrafficFollowerComponent> TrafficFollower;
};
