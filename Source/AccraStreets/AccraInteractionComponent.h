#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraInteractionComponent.generated.h"

class AActor;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(
    FAccraInteractionTargetChanged, AActor*, NewTarget, FText, Prompt);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraInteractionComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraInteractionComponent();

    virtual void TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Interaction")
    bool RefreshInteractionTarget();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Interaction")
    void TryInteract();

    UFUNCTION(BlueprintPure, Category="Accra Streets|Interaction")
    AActor* GetCurrentTarget() const { return CurrentTarget.Get(); }

    UFUNCTION(BlueprintPure, Category="Accra Streets|Interaction")
    FText GetCurrentPrompt() const { return CurrentPrompt; }

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Interaction", meta=(ClampMin="50.0", ClampMax="1000.0"))
    float InteractionDistance = 300.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Interaction")
    TEnumAsByte<ECollisionChannel> InteractionTraceChannel = ECC_Visibility;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|Interaction")
    FAccraInteractionTargetChanged OnInteractionTargetChanged;

protected:
    UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Interaction")
    TWeakObjectPtr<AActor> CurrentTarget;

    UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Interaction")
    FText CurrentPrompt;

    UFUNCTION(Server, Reliable)
    void ServerTryInteract();

private:
    bool TraceInteractable(FHitResult& OutHit) const;
    void SetCurrentTarget(AActor* NewTarget, const FText& NewPrompt);
    bool CanUseTarget(AActor* Target) const;
};
