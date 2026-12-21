#pragma once

#include "CoreMinimal.h"
#include "AccraWorldInteractableActor.h"
#include "AccraRideableVehicle.generated.h"

class AAccraStreetsCharacter;
class USceneComponent;

UCLASS()
class ACCRASTREETS_API AAccraRideableVehicle : public AAccraWorldInteractableActor
{
    GENERATED_BODY()

public:
    AAccraRideableVehicle();

    virtual void Interact_Implementation(AActor* InteractingActor) override;
    virtual FText GetInteractionPrompt_Implementation() const override;
    virtual bool CanInteract_Implementation(AActor* InteractingActor) const override;

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Vehicle")
    void ReleaseOccupant(AActor* Occupant);

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|Vehicle")
    TObjectPtr<USceneComponent> DriverSeatPoint;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|Vehicle")
    TObjectPtr<USceneComponent> DriverExitPoint;

    UPROPERTY(Replicated, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Vehicle")
    TObjectPtr<AActor> CurrentOccupant;

protected:
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
