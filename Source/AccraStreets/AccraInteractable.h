#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "AccraInteractable.generated.h"

UINTERFACE(BlueprintType)
class ACCRASTREETS_API UAccraInteractable : public UInterface
{
    GENERATED_BODY()
};

class ACCRASTREETS_API IAccraInteractable
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category="Accra Streets|Interaction")
    void Interact(AActor* InteractingActor);

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category="Accra Streets|Interaction")
    FText GetInteractionPrompt() const;

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category="Accra Streets|Interaction")
    bool CanInteract(AActor* InteractingActor) const;
};
