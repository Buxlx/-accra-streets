#include "AccraRideableVehicle.h"

#include "AccraStreetsCharacter.h"
#include "Components/SceneComponent.h"
#include "Net/UnrealNetwork.h"

AAccraRideableVehicle::AAccraRideableVehicle()
{
    DriverSeatPoint = CreateDefaultSubobject<USceneComponent>(TEXT("DriverSeatPoint"));
    DriverSeatPoint->SetupAttachment(RootComponent);
    DriverSeatPoint->SetRelativeLocation(FVector(100.0f, -48.0f, 130.0f));
    DriverSeatPoint->SetRelativeRotation(FRotator::ZeroRotator);

    DriverExitPoint = CreateDefaultSubobject<USceneComponent>(TEXT("DriverExitPoint"));
    DriverExitPoint->SetupAttachment(RootComponent);
    DriverExitPoint->SetRelativeLocation(FVector(-10.0f, -145.0f, 98.0f));
    DriverExitPoint->SetRelativeRotation(FRotator(0.0f, -90.0f, 0.0f));
}

void AAccraRideableVehicle::Interact_Implementation(AActor* InteractingActor)
{
    if (!HasAuthority() || CurrentOccupant || !IsValid(InteractingActor)) return;

    AAccraStreetsCharacter* Character = Cast<AAccraStreetsCharacter>(InteractingActor);
    if (!Character) return;

    if (Character->EnterVehicle(this, DriverSeatPoint, DriverExitPoint))
    {
        CurrentOccupant = Character;
        ForceNetUpdate();
    }
}

FText AAccraRideableVehicle::GetInteractionPrompt_Implementation() const
{
    return CurrentOccupant
        ? FText::FromString(TEXT("Occupied"))
        : FText::FromString(TEXT("Enter trotro"));
}

bool AAccraRideableVehicle::CanInteract_Implementation(AActor* InteractingActor) const
{
    if (CurrentOccupant || !Cast<AAccraStreetsCharacter>(InteractingActor)) return false;
    return Super::CanInteract_Implementation(InteractingActor);
}

void AAccraRideableVehicle::ReleaseOccupant(AActor* Occupant)
{
    if (!HasAuthority() || CurrentOccupant != Occupant) return;
    CurrentOccupant = nullptr;
    ForceNetUpdate();
}

void AAccraRideableVehicle::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AAccraRideableVehicle, CurrentOccupant);
}
