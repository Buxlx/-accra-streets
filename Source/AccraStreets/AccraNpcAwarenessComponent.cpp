#include "AccraNpcAwarenessComponent.h"

#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "DrawDebugHelpers.h"
#include "Net/UnrealNetwork.h"
#include "TimerManager.h"

UAccraNpcAwarenessComponent::UAccraNpcAwarenessComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);

    auto AddRule = [this](FName Stimulus, FName Reaction, int32 Priority,
                          float Duration, float Distance, float Cooldown, bool bLineOfSight)
    {
        FAccraNpcStimulusRule Rule;
        Rule.StimulusId = Stimulus;
        Rule.ReactionId = Reaction;
        Rule.Priority = Priority;
        Rule.ReactionDurationSeconds = Duration;
        Rule.MaximumDistance = Distance;
        Rule.CooldownSeconds = Cooldown;
        Rule.bRequiresLineOfSight = bLineOfSight;
        StimulusRules.Add(Rule);
    };

    AddRule(TEXT("player_nearby"), TEXT("notice_player"), 1, 2.2f, 900.0f, 8.0f, false);
    AddRule(TEXT("vehicle_horn"), TEXT("look_toward_road"), 3, 1.4f, 1800.0f, 3.0f, false);
    AddRule(TEXT("loud_sound"), TEXT("startle_then_recover"), 4, 2.0f, 1400.0f, 5.0f, false);
    AddRule(TEXT("rain_started"), TEXT("seek_shelter"), 2, 3.0f, 0.0f, 45.0f, false);
    AddRule(TEXT("help_called"), TEXT("turn_to_help"), 5, 2.6f, 1200.0f, 8.0f, true);
    AddRule(TEXT("friend_greeted"), TEXT("return_greeting"), 4, 1.8f, 500.0f, 4.0f, true);
    AddRule(TEXT("item_dropped"), TEXT("look_at_dropped_item"), 2, 2.0f, 700.0f, 12.0f, false);
}

void UAccraNpcAwarenessComponent::BeginPlay()
{
    Super::BeginPlay();
}

bool UAccraNpcAwarenessComponent::ReportStimulus(FName StimulusId, AActor* InstigatorActor)
{
    AActor* Owner = GetOwner();
    if (!Owner || StimulusId.IsNone()) return false;

    if (!Owner->HasAuthority())
    {
        ServerReportStimulus(StimulusId, InstigatorActor);
        return true;
    }

    return TryApplyStimulus(StimulusId, InstigatorActor);
}

void UAccraNpcAwarenessComponent::ServerReportStimulus_Implementation(FName StimulusId, AActor* InstigatorActor)
{
    TryApplyStimulus(StimulusId, InstigatorActor);
}

bool UAccraNpcAwarenessComponent::TryApplyStimulus(FName StimulusId, AActor* InstigatorActor)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !GetWorld()) return false;

    const FAccraNpcStimulusRule* Rule = StimulusRules.FindByPredicate(
        [&StimulusId](const FAccraNpcStimulusRule& Entry) { return Entry.StimulusId == StimulusId; });
    if (!Rule || Rule->ReactionId.IsNone()) return false;

    const double Now = GetWorld()->GetTimeSeconds();
    const double* LastTime = LastStimulusTimeById.Find(StimulusId);
    if (LastTime && Now - *LastTime < Rule->CooldownSeconds) return false;

    if (InstigatorActor && Rule->MaximumDistance > 0.0f)
    {
        const float DistanceSquared = FVector::DistSquared(Owner->GetActorLocation(), InstigatorActor->GetActorLocation());
        if (DistanceSquared > FMath::Square(Rule->MaximumDistance)) return false;
    }

    if (Rule->bRequiresLineOfSight && InstigatorActor && !HasClearLineOfSight(InstigatorActor))
    {
        return false;
    }

    if (!ActiveReactionId.IsNone())
    {
        const FAccraNpcStimulusRule* ActiveRule = StimulusRules.FindByPredicate(
            [this](const FAccraNpcStimulusRule& Entry) { return Entry.ReactionId == ActiveReactionId; });
        if (ActiveRule && ActiveRule->Priority > Rule->Priority) return false;
    }

    LastStimulusTimeById.Add(StimulusId, Now);
    SetReaction(Rule->ReactionId, InstigatorActor);

    GetWorld()->GetTimerManager().ClearTimer(ReactionTimerHandle);
    if (Rule->ReactionDurationSeconds > 0.0f)
    {
        GetWorld()->GetTimerManager().SetTimer(
            ReactionTimerHandle, this, &UAccraNpcAwarenessComponent::HandleReactionExpired,
            Rule->ReactionDurationSeconds, false);
    }
    return true;
}

bool UAccraNpcAwarenessComponent::HasClearLineOfSight(AActor* InstigatorActor) const
{
    const AActor* Owner = GetOwner();
    if (!Owner || !InstigatorActor || !GetWorld()) return false;

    FHitResult Hit;
    FCollisionQueryParams Params(SCENE_QUERY_STAT(AccraNpcStimulusLOS), true, Owner);
    Params.AddIgnoredActor(InstigatorActor);

    const FVector Start = Owner->GetActorLocation() + FVector(0.0f, 0.0f, 70.0f);
    const FVector End = InstigatorActor->GetActorLocation() + FVector(0.0f, 0.0f, 60.0f);
    const bool bHit = GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params);
    return !bHit || Hit.GetActor() == InstigatorActor;
}

void UAccraNpcAwarenessComponent::SetReaction(FName NewReactionId, AActor* InstigatorActor)
{
    ActiveReactionId = NewReactionId;
    ActiveStimulusInstigator = InstigatorActor;
    OnReactionStarted.Broadcast(ActiveReactionId, ActiveStimulusInstigator);
}

void UAccraNpcAwarenessComponent::HandleReactionExpired()
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;

    const FName PreviousReaction = ActiveReactionId;
    ActiveReactionId = NAME_None;
    ActiveStimulusInstigator = nullptr;
    OnReactionEnded.Broadcast(PreviousReaction, nullptr);
}

void UAccraNpcAwarenessComponent::OnRep_ActiveReaction(FName PreviousReactionId)
{
    if (ActiveReactionId.IsNone())
    {
        if (!PreviousReactionId.IsNone()) OnReactionEnded.Broadcast(PreviousReactionId, nullptr);
    }
    else
    {
        OnReactionStarted.Broadcast(ActiveReactionId, ActiveStimulusInstigator);
    }
}

void UAccraNpcAwarenessComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraNpcAwarenessComponent, ActiveReactionId);
    DOREPLIFETIME(UAccraNpcAwarenessComponent, ActiveStimulusInstigator);
}
