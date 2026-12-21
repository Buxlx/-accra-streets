#include "AccraAnimationVariationComponent.h"

#include "Animation/AnimSequenceBase.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"

UAccraAnimationVariationComponent::UAccraAnimationVariationComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);
}

void UAccraAnimationVariationComponent::BeginPlay()
{
    Super::BeginPlay();

    AActor* Owner = GetOwner();
    if (Owner && Owner->HasAuthority() && VariationSeed == 1)
    {
        // Initialise once on the server. The seed then replicates so each client
        // chooses identical clip variants for the same state/variation index.
        VariationSeed = static_cast<int32>(Owner->GetUniqueID() ^ 0x2A71);
        OnVariationSeedChanged.Broadcast(VariationSeed);
    }
}

void UAccraAnimationVariationComponent::SetVariationSeed(int32 NewSeed)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority()) return;

    VariationSeed = NewSeed == 0 ? 1 : NewSeed;
    OnVariationSeedChanged.Broadcast(VariationSeed);
    Owner->ForceNetUpdate();
}

UAnimSequenceBase* UAccraAnimationVariationComponent::SelectAnimationClip(FName StateId, int32 VariationIndex) const
{
    if (StateId.IsNone()) return nullptr;

    const FAccraAnimationClipSet* Set = ClipSets.FindByPredicate(
        [&StateId](const FAccraAnimationClipSet& Entry) { return Entry.StateId == StateId; });
    if (!Set || Set->Variants.IsEmpty()) return nullptr;

    float TotalWeight = 0.0f;
    for (const FAccraAnimationClipOption& Option : Set->Variants)
    {
        if (Option.Animation && Option.SelectionWeight > 0.0f)
        {
            TotalWeight += Option.SelectionWeight;
        }
    }
    if (TotalWeight <= 0.0f) return nullptr;

    const uint32 StateHash = GetTypeHash(StateId);
    const uint32 IndexHash = static_cast<uint32>(VariationIndex) * 0x9E3779B9u;
    const int32 LocalSeed = static_cast<int32>(static_cast<uint32>(VariationSeed) ^ StateHash ^ IndexHash);
    FRandomStream Random(LocalSeed);

    float Roll = Random.FRandRange(0.0f, TotalWeight);
    for (const FAccraAnimationClipOption& Option : Set->Variants)
    {
        if (!Option.Animation || Option.SelectionWeight <= 0.0f) continue;
        Roll -= Option.SelectionWeight;
        if (Roll <= 0.0f) return Option.Animation;
    }

    return Set->Variants.Last().Animation;
}

void UAccraAnimationVariationComponent::OnRep_VariationSeed()
{
    OnVariationSeedChanged.Broadcast(VariationSeed);
}

void UAccraAnimationVariationComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraAnimationVariationComponent, VariationSeed);
}
