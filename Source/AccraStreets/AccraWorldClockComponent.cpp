#include "AccraWorldClockComponent.h"

#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"

UAccraWorldClockComponent::UAccraWorldClockComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickInterval = 0.1f;
    SetIsReplicatedByDefault(true);
}

void UAccraWorldClockComponent::TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaSeconds, TickType, ThisTickFunction);
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;

    TimeAccumulator += DeltaSeconds;
    const float SecondsPerMinute = FMath::Max(0.05f, RealSecondsPerGameMinute);
    while (TimeAccumulator >= SecondsPerMinute)
    {
        TimeAccumulator -= SecondsPerMinute;
        ++MinuteOfDay;
        if (MinuteOfDay >= 1440)
        {
            MinuteOfDay = 0;
            ++DayIndex;
        }
        OnWorldMinuteChanged.Broadcast(MinuteOfDay, DayIndex);
    }
}

void UAccraWorldClockComponent::SetWorldTime(int32 NewMinuteOfDay, int32 NewDayIndex)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    MinuteOfDay = ((NewMinuteOfDay % 1440) + 1440) % 1440;
    DayIndex = FMath::Max(1, NewDayIndex);
    TimeAccumulator = 0.0f;
    OnWorldMinuteChanged.Broadcast(MinuteOfDay, DayIndex);
}

void UAccraWorldClockComponent::SetWeather(FName NewWeatherId)
{
    if (!GetOwner() || !GetOwner()->HasAuthority() || NewWeatherId.IsNone() || WeatherId == NewWeatherId) return;
    WeatherId = NewWeatherId;
    OnWorldWeatherChanged.Broadcast(WeatherId);
}

FName UAccraWorldClockComponent::GetTimeOfDayId() const
{
    if (MinuteOfDay >= 5 * 60 && MinuteOfDay < 11 * 60) return TEXT("Morning");
    if (MinuteOfDay >= 11 * 60 && MinuteOfDay < 16 * 60) return TEXT("Afternoon");
    if (MinuteOfDay >= 16 * 60 && MinuteOfDay < 19 * 60) return TEXT("Evening");
    return TEXT("Night");
}

void UAccraWorldClockComponent::OnRep_WorldTime()
{
    OnWorldMinuteChanged.Broadcast(MinuteOfDay, DayIndex);
}

void UAccraWorldClockComponent::OnRep_Weather()
{
    OnWorldWeatherChanged.Broadcast(WeatherId);
}

void UAccraWorldClockComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraWorldClockComponent, MinuteOfDay);
    DOREPLIFETIME(UAccraWorldClockComponent, DayIndex);
    DOREPLIFETIME(UAccraWorldClockComponent, WeatherId);
}
