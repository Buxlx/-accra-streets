#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AccraInteractable.h"
#include "AccraWorldInteractableActor.generated.h"

class UStaticMeshComponent;
class AAccraWorldInteractableActor;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(
    FAccraWorldActorInteracted, AActor*, InteractingActor, AAccraWorldInteractableActor*, TargetActor);

UCLASS()
class ACCRASTREETS_API AAccraWorldInteractableActor : public AActor, public IAccraInteractable
{
    GENERATED_BODY()

public:
    AAccraWorldInteractableActor();

    virtual void Interact_Implementation(AActor* InteractingActor) override;
    virtual FText GetInteractionPrompt_Implementation() const override;
    virtual bool CanInteract_Implementation(AActor* InteractingActor) const override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|Interaction")
    TObjectPtr<UStaticMeshComponent> InteractionMesh;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Interaction")
    FText InteractionPrompt = FText::FromString(TEXT("Interact"));

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Interaction", meta=(ClampMin="50.0", ClampMax="1000.0"))
    float MaximumInteractionDistance = 300.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Interaction")
    bool bRequireLineOfSight = true;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|Interaction")
    FAccraWorldActorInteracted OnInteracted;

protected:
    bool HasInteractionLineOfSight(AActor* InteractingActor) const;
};
