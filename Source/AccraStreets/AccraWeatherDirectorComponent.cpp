#include "AccraWeatherDirectorComponent.h"

#include "AccraWorldClockComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"

UAccraWeatherDirectorComponent::UAccraWeatherDirectorComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
    SetIsReplicatedByDefault(true);

    auto AddProfile = [this](FName Id, float Weight, float MinDuration, float MaxDuration)
    {
        FAccraWeatherProfile Profile;
        Profile.WeatherId = Id;
        Profile.SelectionWeight = Weight;
        Profile.MinimumDurationSeconds = MinDuration;
        Profile.MaximumDurationSeconds = MaxDuration;
        WeatherProfiles.Add(Profile);
    };

    AddProfile(TEXT("Clear"), 5.0f, 360.0f, 900.0f);
    AddProfile(TEXT("CoastalMist"), 1.3f, 240.0f, 540.0f);
    AddProfile(TEXT("DustHaze"), 1.0f, 300.0f, 720.0f);
    AddProfile(TEXT("Rain"), 1.8f, 180.0f, 480.0f);
    AddProfile(TEXT("Thunderstorm"), 0.25f, 90.0f, 210.0f);
}

void UAccraWeatherDirectorComponent::BeginPlay()
{
    Super::BeginPlay();

    AActor* Owner = GetOwner();
    if (!Owner) return;

    // Resolve the replicated clock on clients as well so Blueprint sky/material
    // controllers can query the same deterministic climate profile everywhere.
    WorldClock = Owner->FindComponentByClass<UAccraWorldClockComponent>();
    if (!Owner->HasAuthority()) return;
    RandomStream.Initialize(Owner->GetUniqueID() ^ 0x5A17);
    if (!WorldClock || WeatherProfiles.IsEmpty()) return;

    ScheduleNextTransition(ChooseDuration(WeatherProfiles[0]));
}

void UAccraWeatherDirectorComponent::ForceWeather(FName WeatherId, float DurationSeconds)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !WorldClock || !GetWorld() || WeatherId.IsNone()) return;

    const bool bConfigured = WeatherProfiles.ContainsByPredicate(
        [&WeatherId](const FAccraWeatherProfile& Profile) { return Profile.WeatherId == WeatherId; });
    if (!bConfigured) return;

    WorldClock->SetWeather(WeatherId);
    GetWorld()->GetTimerManager().ClearTimer(WeatherTimerHandle);
    if (!bWeatherChangesPaused)
    {
        ScheduleNextTransition(FMath::Max(30.0f, DurationSeconds));
    }
}

void UAccraWeatherDirectorComponent::PauseWeatherChanges(bool bPause)
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !GetWorld()) return;

    bWeatherChangesPaused = bPause;
    if (bWeatherChangesPaused)
    {
        GetWorld()->GetTimerManager().ClearTimer(WeatherTimerHandle);
    }
    else if (WorldClock && !WeatherProfiles.IsEmpty())
    {
        ScheduleNextTransition(180.0f);
    }
}

void UAccraWeatherDirectorComponent::AdvanceWeather()
{
    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !WorldClock || bWeatherChangesPaused) return;

    const FName NextWeather = ChooseNextWeather();
    if (!NextWeather.IsNone())
    {
        WorldClock->SetWeather(NextWeather);
    }

    const FAccraWeatherProfile* Profile = WeatherProfiles.FindByPredicate(
        [&NextWeather](const FAccraWeatherProfile& Entry) { return Entry.WeatherId == NextWeather; });
    if (Profile)
    {
        ScheduleNextTransition(ChooseDuration(*Profile));
    }
}

void UAccraWeatherDirectorComponent::ScheduleNextTransition(float DurationSeconds)
{
    if (!GetWorld() || bWeatherChangesPaused) return;
    GetWorld()->GetTimerManager().ClearTimer(WeatherTimerHandle);
    GetWorld()->GetTimerManager().SetTimer(
        WeatherTimerHandle, this, &UAccraWeatherDirectorComponent::AdvanceWeather,
        FMath::Max(30.0f, DurationSeconds), false);
}

FName UAccraWeatherDirectorComponent::ChooseNextWeather()
{
    if (!WorldClock || WeatherProfiles.IsEmpty()) return NAME_None;

    const FName Current = WorldClock->GetWeatherId();
    float TotalWeight = 0.0f;
    for (const FAccraWeatherProfile& Profile : WeatherProfiles)
    {
        if (Profile.WeatherId != Current)
        {
            TotalWeight += GetSeasonAdjustedWeight(Profile);
        }
    }
    if (TotalWeight <= 0.0f) return Current;

    float Roll = RandomStream.FRandRange(0.0f, TotalWeight);
    for (const FAccraWeatherProfile& Profile : WeatherProfiles)
    {
        if (Profile.WeatherId == Current) continue;
        Roll -= GetSeasonAdjustedWeight(Profile);
        if (Roll <= 0.0f) return Profile.WeatherId;
    }
    return WeatherProfiles.Last().WeatherId;
}

FAccraClimateState UAccraWeatherDirectorComponent::GetClimateState() const
{
    FAccraClimateState State;
    State.ClimateMonth = GetClimateMonth();
    State.WeatherId = WorldClock ? WorldClock->GetWeatherId() : TEXT("Clear");

    const int32 Month = State.ClimateMonth;
    const bool bHarmattan = Month == 12 || Month <= 2;
    const bool bMajorRains = Month >= 3 && Month <= 7;
    const bool bMinorRains = Month >= 9 && Month <= 11;

    if (bHarmattan)
    {
        State.SeasonId = TEXT("Harmattan");
        State.RelativeHumidity = 0.48f;
        State.WindIntensity = 0.82f;
        State.CloudCoverage = 0.13f;
        State.FogDensity = 0.0082f;
    }
    else if (bMajorRains)
    {
        State.SeasonId = TEXT("MajorRains");
        State.RelativeHumidity = 0.84f;
        State.WindIntensity = 0.96f;
        State.CloudCoverage = 0.34f;
        State.FogDensity = 0.0058f;
    }
    else if (bMinorRains)
    {
        State.SeasonId = TEXT("MinorRains");
        State.RelativeHumidity = 0.76f;
        State.WindIntensity = 0.78f;
        State.CloudCoverage = 0.27f;
        State.FogDensity = 0.0062f;
    }
    else
    {
        State.SeasonId = TEXT("CoastalDryLull");
        State.RelativeHumidity = 0.67f;
        State.WindIntensity = 0.68f;
        State.CloudCoverage = 0.2f;
        State.FogDensity = 0.0058f;
    }

    if (State.WeatherId == TEXT("CoastalMist"))
    {
        State.RelativeHumidity = FMath::Max(State.RelativeHumidity, 0.9f);
        State.CloudCoverage = FMath::Max(State.CloudCoverage, 0.58f);
        State.FogDensity = 0.014f;
        State.PrecipitationIntensity = 0.04f;
    }
    else if (State.WeatherId == TEXT("DustHaze"))
    {
        State.RelativeHumidity = FMath::Min(State.RelativeHumidity, 0.52f);
        State.WindIntensity = FMath::Max(State.WindIntensity, 0.92f);
        State.CloudCoverage = FMath::Min(State.CloudCoverage, 0.24f);
        State.FogDensity = 0.012f;
    }
    else if (State.WeatherId == TEXT("Rain"))
    {
        State.RelativeHumidity = FMath::Max(State.RelativeHumidity, 0.94f);
        State.WindIntensity += 0.12f;
        State.CloudCoverage = FMath::Max(State.CloudCoverage, 0.76f);
        State.FogDensity = 0.012f;
        State.PrecipitationIntensity = 0.68f;
    }
    else if (State.WeatherId == TEXT("Thunderstorm"))
    {
        State.RelativeHumidity = 1.0f;
        State.WindIntensity = FMath::Max(State.WindIntensity, 1.32f);
        State.CloudCoverage = 0.98f;
        State.FogDensity = 0.018f;
        State.PrecipitationIntensity = 1.0f;
    }

    State.RelativeHumidity = FMath::Clamp(State.RelativeHumidity, 0.0f, 1.0f);
    State.WindIntensity = FMath::Max(0.0f, State.WindIntensity);
    State.CloudCoverage = FMath::Clamp(State.CloudCoverage, 0.0f, 1.0f);
    State.PrecipitationIntensity = FMath::Clamp(State.PrecipitationIntensity, 0.0f, 1.0f);
    State.FogDensity = FMath::Max(0.0f, State.FogDensity);
    return State;
}

int32 UAccraWeatherDirectorComponent::GetClimateMonth() const
{
    if (!WorldClock) return FMath::Clamp(StartingClimateMonth, 1, 12);
    const int32 DaysSinceStart = FMath::Max(0, WorldClock->GetDayIndex() - 1);
    const int32 DaysPerMonth = FMath::Max(1, GameDaysPerClimateMonth);
    const int32 MonthOffset = DaysSinceStart / DaysPerMonth;
    return ((FMath::Clamp(StartingClimateMonth, 1, 12) - 1 + MonthOffset) % 12) + 1;
}

float UAccraWeatherDirectorComponent::GetSeasonAdjustedWeight(const FAccraWeatherProfile& Profile) const
{
    const int32 Month = GetClimateMonth();
    const bool bHarmattan = Month == 12 || Month <= 2;
    const bool bMajorRains = Month >= 3 && Month <= 7;
    const bool bMinorRains = Month >= 9 && Month <= 11;
    float SeasonFactor = 1.0f;

    if (Profile.WeatherId == TEXT("DustHaze"))
    {
        SeasonFactor = bHarmattan ? 2.8f : (bMajorRains || bMinorRains ? 0.12f : 0.35f);
    }
    else if (Profile.WeatherId == TEXT("Rain"))
    {
        SeasonFactor = bMajorRains ? 2.5f : (bMinorRains ? 1.7f : (bHarmattan ? 0.18f : 0.48f));
    }
    else if (Profile.WeatherId == TEXT("Thunderstorm"))
    {
        SeasonFactor = bMajorRains ? 1.15f : (bMinorRains ? 0.52f : (bHarmattan ? 0.025f : 0.10f));
    }
    else if (Profile.WeatherId == TEXT("CoastalMist"))
    {
        SeasonFactor = bHarmattan ? 1.15f : (Month == 8 ? 1.55f : 0.72f);
    }
    else if (Profile.WeatherId == TEXT("Clear"))
    {
        SeasonFactor = bHarmattan ? 0.85f : (bMajorRains ? 0.95f : (bMinorRains ? 1.05f : 1.55f));
    }

    return FMath::Max(0.0f, Profile.SelectionWeight * SeasonFactor);
}

float UAccraWeatherDirectorComponent::ChooseDuration(const FAccraWeatherProfile& Profile)
{
    const float MinDuration = FMath::Max(30.0f, FMath::Min(Profile.MinimumDurationSeconds, Profile.MaximumDurationSeconds));
    const float MaxDuration = FMath::Max(MinDuration, Profile.MaximumDurationSeconds);
    return RandomStream.FRandRange(MinDuration, MaxDuration);
}
