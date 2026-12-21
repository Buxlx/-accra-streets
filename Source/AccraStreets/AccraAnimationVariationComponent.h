#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraAnimationVariationComponent.generated.h"

class UAnimSequenceBase;

USTRUCT(BlueprintType)
struct FAccraAnimationClipOption
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Animation")
    TObjectPtr<UAnimSequenceBase> Animation = nullptr;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Animation", meta=(ClampMin="0.0"))
    float SelectionWeight = 1.0f;
};

USTRUCT(BlueprintType)
struct FAccraAnimationClipSet
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Animation")
    FName StateId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Animation")
    TArray<FAccraAnimationClipOption> Variants;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FAccraAnimationSeedChanged, int32, NewSeed);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraAnimationVariationComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraAnimationVariationComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Animation")
    void SetVariationSeed(int32 NewSeed);

    UFUNCTION(BlueprintPure, Category="Accra Streets|Animation")
    UAnimSequenceBase* SelectAnimationClip(FName StateId, int32 VariationIndex = 0) const;

    UFUNCTION(BlueprintPure, Category="Accra Streets|Animation")
    int32 GetVariationSeed() const { return VariationSeed; }

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|Animation")
    TArray<FAccraAnimationClipSet> ClipSets;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|Animation")
    FAccraAnimationSeedChanged OnVariationSeedChanged;

protected:
    UPROPERTY(ReplicatedUsing=OnRep_VariationSeed, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Animation")
    int32 VariationSeed = 1;

    UFUNCTION()
    void OnRep_VariationSeed();

    virtual void BeginPlay() override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
