#include "AccraStreetsGameState.h"
#include "AccraWorldEventDirectorComponent.h"
#include "AccraWorldClockComponent.h"
#include "AccraWeatherDirectorComponent.h"

AAccraStreetsGameState::AAccraStreetsGameState()
{
    bReplicates = true;
    WorldEventDirector = CreateDefaultSubobject<UAccraWorldEventDirectorComponent>(TEXT("WorldEventDirector"));
    WorldClock = CreateDefaultSubobject<UAccraWorldClockComponent>(TEXT("WorldClock"));
    WeatherDirector = CreateDefaultSubobject<UAccraWeatherDirectorComponent>(TEXT("WeatherDirector"));
}
