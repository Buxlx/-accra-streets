#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraAvatarVariationComponent.generated.h"

class UAnimInstance;
class UMaterialInterface;
class USkeletalMesh;
class UStaticMesh;
class UStaticMeshComponent;

USTRUCT(BlueprintType)
struct FAccraAvatarAccessoryOption
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accessory")
    TObjectPtr<UStaticMesh> Mesh = nullptr;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accessory")
    float Weight = 1.0f;
};

USTRUCT(BlueprintType)
struct FAccraAvatarAccessorySlot
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accessory")
    FName SlotId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accessory")
    FName AttachSocket = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accessory", meta=(ClampMin="0.0", ClampMax="1.0"))
    float SpawnChance = 0.5f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accessory")
    TArray<FAccraAvatarAccessoryOption> Options;
};

USTRUCT(BlueprintType)
struct FAccraAvatarMaterialPalette
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Materials")
    FName PaletteId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Materials")
    TArray<TObjectPtr<UMaterialInterface>> SlotMaterials;
};

USTRUCT(BlueprintType)
struct FAccraAvatarMorphSetting
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Morph")
    FName MorphTargetName = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Morph", meta=(ClampMin="-1.0", ClampMax="1.0"))
    float Weight = 0.0f;
};

USTRUCT(BlueprintType)
struct FAccraAvatarStyleDefinition
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Avatar")
    FName VariantId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Avatar")
    TObjectPtr<USkeletalMesh> SkeletalMesh = nullptr;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Avatar")
    TSubclassOf<UAnimInstance> AnimationClass;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Avatar|Materials")
    TArray<FAccraAvatarMaterialPalette> MaterialPalettes;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Avatar|Morphs")
    TArray<FAccraAvatarMorphSetting> MorphSettings;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Avatar")
    TArray<FAccraAvatarAccessorySlot> AccessorySlots;
};

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraAvatarVariationComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraAvatarVariationComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Avatar")
    bool ApplyVariant(FName VariantId, int32 Seed);

    UFUNCTION(BlueprintPure, Category="Accra Streets|Avatar")
    FName GetActiveVariantId() const { return ActiveVariantId; }

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Accra Streets|Avatar")
    TArray<FAccraAvatarStyleDefinition> StyleDefinitions;

protected:
    UPROPERTY(ReplicatedUsing=OnRep_Appearance, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Avatar")
    FName ActiveVariantId = NAME_None;

    UPROPERTY(ReplicatedUsing=OnRep_Appearance, VisibleInstanceOnly, BlueprintReadOnly, Category="Accra Streets|Avatar")
    int32 AppearanceSeed = 1;

    UFUNCTION()
    void OnRep_Appearance();

    UFUNCTION(Server, Reliable)
    void ServerApplyVariant(FName VariantId, int32 Seed);

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    virtual void BeginPlay() override;

private:
    void ApplyAppearanceLocally();

    UPROPERTY(Transient)
    TArray<TObjectPtr<UStaticMeshComponent>> SpawnedAccessories;
};
