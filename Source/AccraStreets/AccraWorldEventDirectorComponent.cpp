#include "AccraWorldEventDirectorComponent.h"

#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"
#include <initializer_list>

UAccraWorldEventDirectorComponent::UAccraWorldEventDirectorComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);

    auto AddDefaultEvent = [this](FName Id, FName Zone, FName Time, FName Weather,
                                  float Weight, float Cooldown, bool bOnce,
                                  std::initializer_list<const TCHAR*> Choices)
    {
        FAccraWorldEventDefinition Event;
        Event.EventId = Id;
        Event.RequiredZone = Zone;
        Event.RequiredTimeOfDay = Time;
        Event.RequiredWeather = Weather;
        Event.SelectionWeight = Weight;
        Event.CooldownSeconds = Cooldown;
        Event.bOncePerSession = bOnce;
        for (const TCHAR* Choice : Choices) Event.PlayerChoiceIds.Add(FName(Choice));
        EventPool.Add(Event);
    };

    AddDefaultEvent(TEXT("rain_first_drops"), NAME_None, NAME_None, TEXT("Rain"),
                    1.5f, 2100.0f, false,
                    {TEXT("help_vendor"), TEXT("take_shelter"), TEXT("keep_moving")});
    AddDefaultEvent(TEXT("power_cut_corner"), TEXT("Commercial"), TEXT("Night"), NAME_None,
                    0.45f, 5400.0f, false,
                    {TEXT("offer_help"), TEXT("shop_by_lantern"), TEXT("leave")});
    AddDefaultEvent(TEXT("football_alley_derby"), TEXT("Residential"), TEXT("Afternoon"), NAME_None,
                    1.0f, 3300.0f, false,
                    {TEXT("return_ball"), TEXT("join_match"), TEXT("spectate")});
    AddDefaultEvent(TEXT("runaway_market_goat"), TEXT("Market"), TEXT("Day"), NAME_None,
                    0.12f, 14400.0f, true,
                    {TEXT("guide_goat"), TEXT("protect_stall"), TEXT("watch")});
    AddDefaultEvent(TEXT("lost_phone_chain"), NAME_None, NAME_None, NAME_None,
                    0.7f, 7200.0f, false,
                    {TEXT("return_phone"), TEXT("ask_reward"), TEXT("ignore")});
    AddDefaultEvent(TEXT("trotro_route_change"), TEXT("ArterialRoad"), NAME_None, NAME_None,
                    0.85f, 3600.0f, false,
                    {TEXT("board"), TEXT("ask_route"), TEXT("walk")});
    EventPool.Last().MinimumTrafficDensity = 0.65f;
    AddDefaultEvent(TEXT("street_sound_battle"), TEXT("Commercial"), TEXT("Night"), NAME_None,
                    0.28f, 10800.0f, false,
                    {TEXT("watch"), TEXT("meet_dj"), TEXT("leave")});
    AddDefaultEvent(TEXT("coastal_fog_sunbreak"), TEXT("Coastal"), TEXT("Morning"), NAME_None,
                    0.42f, 9000.0f, false,
                    {TEXT("take_photo"), TEXT("visit_lookout"), TEXT("continue")});
}

bool UAccraWorldEventDirectorComponent::TryStartEligibleEvent(FName Zone, FName TimeOfDay, FName Weather, float TrafficDensity)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !GetWorld() || !ActiveEventId.IsNone())
    {
        return false;
    }

    const double Now = GetWorld()->GetTimeSeconds();
    if (Now - LastAnyEventStartTime < GlobalEventCooldownSeconds) return false;
    TArray<const FAccraWorldEventDefinition*> Eligible;
    float TotalWeight = 0.0f;

    for (const FAccraWorldEventDefinition& Event : EventPool)
    {
        if (Event.EventId.IsNone() || Event.SelectionWeight <= 0.0f) continue;
        if (!Event.RequiredZone.IsNone() && Event.RequiredZone != Zone) continue;
        if (!Event.RequiredTimeOfDay.IsNone() && Event.RequiredTimeOfDay != TimeOfDay) continue;
        if (!Event.RequiredWeather.IsNone() && Event.RequiredWeather != Weather) continue;
        if (FMath::Clamp(TrafficDensity, 0.0f, 1.0f) < Event.MinimumTrafficDensity) continue;
        if (Event.bOncePerSession && StartedOnceThisSession.Contains(Event.EventId)) continue;

        const double* LastStart = LastStartTimeByEvent.Find(Event.EventId);
        if (LastStart && Now - *LastStart < Event.CooldownSeconds) continue;

        Eligible.Add(&Event);
        TotalWeight += Event.SelectionWeight;
    }

    if (Eligible.IsEmpty() || TotalWeight <= 0.0f) return false;

    float Roll = FMath::FRandRange(0.0f, TotalWeight);
    const FAccraWorldEventDefinition* Chosen = Eligible.Last();
    for (const FAccraWorldEventDefinition* Candidate : Eligible)
    {
        Roll -= Candidate->SelectionWeight;
        if (Roll <= 0.0f)
        {
            Chosen = Candidate;
            break;
        }
    }

    ActiveEventId = Chosen->EventId;
    LastAnyEventStartTime = Now;
    LastStartTimeByEvent.Add(Chosen->EventId, Now);
    if (Chosen->bOncePerSession) StartedOnceThisSession.Add(Chosen->EventId);
    OnRep_ActiveEventId(NAME_None);
    return true;
}

void UAccraWorldEventDirectorComponent::FinishActiveEvent()
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || ActiveEventId.IsNone()) return;
    const FName EndedEventId = ActiveEventId;
    ActiveEventId = NAME_None;
    OnEventEnded.Broadcast(EndedEventId);
}

void UAccraWorldEventDirectorComponent::OnRep_ActiveEventId(FName PreviousEventId)
{
    if (ActiveEventId.IsNone())
    {
        if (!PreviousEventId.IsNone()) OnEventEnded.Broadcast(PreviousEventId);
    }
    else
    {
        OnEventStarted.Broadcast(ActiveEventId);
    }
}

void UAccraWorldEventDirectorComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraWorldEventDirectorComponent, ActiveEventId);
}
