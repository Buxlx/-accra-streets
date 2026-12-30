#include "AccraNpcRoutineComponent.h"

#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"

namespace
{
    int32 WrapMinute(int32 Value)
    {
        const int32 Wrapped = Value % 1440;
        return Wrapped < 0 ? Wrapped + 1440 : Wrapped;
    }

    bool IsInsideWindow(int32 Minute, int32 Start, int32 End)
    {
        const int32 Duration = End >= Start ? End - Start : (End + 1440) - Start;
        const int32 EffectiveDuration = Duration == 0 ? 1440 : Duration;
        const int32 RelativeMinute = WrapMinute(Minute - Start);
        return RelativeMinute < EffectiveDuration;
    }
}

UAccraNpcRoutineComponent::UAccraNpcRoutineComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);
    MaxScheduleTimeJitterMinutes = 12;
}

void UAccraNpcRoutineComponent::BeginPlay()
{
    Super::BeginPlay();
    FRandomStream Random(ScheduleSeed);
    EffectiveMinuteOffset = Random.RandRange(-MaxScheduleTimeJitterMinutes, MaxScheduleTimeJitterMinutes);
    ReevaluateRoutine();
}

void UAccraNpcRoutineComponent::SetWorldMinuteOfDay(int32 MinuteOfDay)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    CurrentMinuteOfDay = WrapMinute(MinuteOfDay);
    ReevaluateRoutine();
}

void UAccraNpcRoutineComponent::SetScheduleSeed(int32 NewSeed)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    ScheduleSeed = NewSeed;
    FRandomStream Random(ScheduleSeed);
    EffectiveMinuteOffset = Random.RandRange(-MaxScheduleTimeJitterMinutes, MaxScheduleTimeJitterMinutes);
    ReevaluateRoutine();
}

void UAccraNpcRoutineComponent::SetNpcCurrentZone(FName ZoneId)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    CurrentZoneId = ZoneId;
    ReevaluateRoutine();
}

void UAccraNpcRoutineComponent::ReevaluateRoutine()
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;

    const FAccraNpcRoutineWindow* BestWindow = nullptr;
    int32 BestPriority = MIN_int32;

    for (const FAccraNpcRoutineWindow& Window : DailyRoutine)
    {
        const int32 Start = WrapMinute(Window.StartMinuteOfDay + EffectiveMinuteOffset);
        const int32 End = WrapMinute(Window.EndMinuteOfDay + EffectiveMinuteOffset);
        if (!IsInsideWindow(CurrentMinuteOfDay, Start, End)) continue;

        if (!BestWindow || Window.Priority > BestPriority)
        {
            BestWindow = &Window;
            BestPriority = Window.Priority;
        }
    }

    const FName NewActivity = BestWindow ? BestWindow->ActivityId : DefaultActivityId;
    const FName NewZone = BestWindow
        ? (BestWindow->DestinationZoneId.IsNone() ? CurrentZoneId : BestWindow->DestinationZoneId)
        : CurrentZoneId;
    const FName NewAnimation = BestWindow ? BestWindow->AnimationStateId : DefaultAnimationStateId;

    if (NewActivity == ActiveActivityId
        && NewZone == DestinationZoneId
        && NewAnimation == AnimationStateId)
    {
        return;
    }

    ActiveActivityId = NewActivity;
    DestinationZoneId = NewZone;
    AnimationStateId = NewAnimation;
    OnRep_RoutineState();
}

void UAccraNpcRoutineComponent::OnRep_RoutineState()
{
    OnRoutineChanged.Broadcast(ActiveActivityId, DestinationZoneId, AnimationStateId);
}

void UAccraNpcRoutineComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraNpcRoutineComponent, ActiveActivityId);
    DOREPLIFETIME(UAccraNpcRoutineComponent, DestinationZoneId);
    DOREPLIFETIME(UAccraNpcRoutineComponent, AnimationStateId);
}
