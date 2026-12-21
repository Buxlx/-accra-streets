#include "AccraTrafficVehicle.h"

#include "AccraTrafficFollowerComponent.h"
#include "Components/StaticMeshComponent.h"

AAccraTrafficVehicle::AAccraTrafficVehicle()
{
    PrimaryActorTick.bCanEverTick = false;
    bReplicates = true;
    SetReplicateMovement(true);

    VehicleMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("VehicleMesh"));
    SetRootComponent(VehicleMesh);
    VehicleMesh->SetCollisionProfileName(TEXT("BlockAll"));
    VehicleMesh->SetGenerateOverlapEvents(false);

    TrafficFollower = CreateDefaultSubobject<UAccraTrafficFollowerComponent>(TEXT("TrafficFollower"));
}
