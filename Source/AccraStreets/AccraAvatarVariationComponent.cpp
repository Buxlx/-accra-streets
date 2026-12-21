#include "AccraAvatarVariationComponent.h"

#include "Animation/AnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "Net/UnrealNetwork.h"

UAccraAvatarVariationComponent::UAccraAvatarVariationComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);
}

void UAccraAvatarVariationComponent::BeginPlay()
{
    Super::BeginPlay();
    if (!ActiveVariantId.IsNone()) ApplyAppearanceLocally();
}

bool UAccraAvatarVariationComponent::ApplyVariant(FName VariantId, int32 Seed)
{
    AActor* Owner = GetOwner();
    if (!Owner || VariantId.IsNone()) return false;
    if (!Owner->HasAuthority())
    {
        ServerApplyVariant(VariantId, Seed);
        return true;
    }

    const FAccraAvatarStyleDefinition* RequestedStyle = StyleDefinitions.FindByPredicate(
        [&VariantId](const FAccraAvatarStyleDefinition& Style) { return Style.VariantId == VariantId; });
    if (!RequestedStyle || !RequestedStyle->SkeletalMesh) return false;

    ActiveVariantId = VariantId;
    AppearanceSeed = Seed;
    ApplyAppearanceLocally();
    return true;
}

void UAccraAvatarVariationComponent::ServerApplyVariant_Implementation(FName VariantId, int32 Seed)
{
    ApplyVariant(VariantId, Seed);
}

void UAccraAvatarVariationComponent::OnRep_Appearance()
{
    ApplyAppearanceLocally();
}

void UAccraAvatarVariationComponent::ApplyAppearanceLocally()
{
    ACharacter* Character = Cast<ACharacter>(GetOwner());
    if (!Character || ActiveVariantId.IsNone()) return;

    const FAccraAvatarStyleDefinition* Style = StyleDefinitions.FindByPredicate(
        [this](const FAccraAvatarStyleDefinition& Entry) { return Entry.VariantId == ActiveVariantId; });
    if (!Style || !Style->SkeletalMesh) return;

    USkeletalMeshComponent* CharacterMesh = Character->GetMesh();
    if (!CharacterMesh) return;

    CharacterMesh->SetSkeletalMesh(Style->SkeletalMesh);
    if (Style->AnimationClass) CharacterMesh->SetAnimInstanceClass(Style->AnimationClass);

    FRandomStream Random(AppearanceSeed);
    if (!Style->MaterialPalettes.IsEmpty())
    {
        const int32 PaletteIndex = Random.RandRange(0, Style->MaterialPalettes.Num() - 1);
        const FAccraAvatarMaterialPalette& Palette = Style->MaterialPalettes[PaletteIndex];
        const int32 SlotCount = FMath::Min(CharacterMesh->GetNumMaterials(), Palette.SlotMaterials.Num());
        for (int32 Index = 0; Index < SlotCount; ++Index)
        {
            if (Palette.SlotMaterials[Index])
            {
                CharacterMesh->SetMaterial(Index, Palette.SlotMaterials[Index]);
            }
        }
    }

    for (const FAccraAvatarMorphSetting& Morph : Style->MorphSettings)
    {
        if (!Morph.MorphTargetName.IsNone())
        {
            CharacterMesh->SetMorphTarget(Morph.MorphTargetName, FMath::Clamp(Morph.Weight, -1.0f, 1.0f));
        }
    }

    for (UStaticMeshComponent* Accessory : SpawnedAccessories)
    {
        if (IsValid(Accessory)) Accessory->DestroyComponent();
    }
    SpawnedAccessories.Reset();

    for (const FAccraAvatarAccessorySlot& Slot : Style->AccessorySlots)
    {
        if (Slot.Options.IsEmpty() || Random.FRand() > Slot.SpawnChance) continue;

        float TotalWeight = 0.0f;
        for (const FAccraAvatarAccessoryOption& Option : Slot.Options)
        {
            if (Option.Mesh && Option.Weight > 0.0f) TotalWeight += Option.Weight;
        }
        if (TotalWeight <= 0.0f) continue;

        float Roll = Random.FRandRange(0.0f, TotalWeight);
        const FAccraAvatarAccessoryOption* Chosen = nullptr;
        for (const FAccraAvatarAccessoryOption& Option : Slot.Options)
        {
            if (!Option.Mesh || Option.Weight <= 0.0f) continue;
            Roll -= Option.Weight;
            if (Roll <= 0.0f)
            {
                Chosen = &Option;
                break;
            }
        }
        if (!Chosen || !Chosen->Mesh) continue;

        UStaticMeshComponent* AccessoryComponent = NewObject<UStaticMeshComponent>(Character);
        if (!AccessoryComponent) continue;
        AccessoryComponent->SetStaticMesh(Chosen->Mesh);
        AccessoryComponent->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        AccessoryComponent->SetGenerateOverlapEvents(false);
        AccessoryComponent->SetupAttachment(CharacterMesh, Slot.AttachSocket);
        AccessoryComponent->RegisterComponent();
        SpawnedAccessories.Add(AccessoryComponent);
    }
}

void UAccraAvatarVariationComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraAvatarVariationComponent, ActiveVariantId);
    DOREPLIFETIME(UAccraAvatarVariationComponent, AppearanceSeed);
}
