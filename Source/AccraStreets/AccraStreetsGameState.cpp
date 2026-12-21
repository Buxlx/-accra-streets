#include "AccraStreetsGameState.h"
#include "AccraWorldEventDirectorComponent.h"
#include "AccraWorldClockComponent.h"

AAccraStreetsGameState::AAccraStreetsGameState()
{
    bReplicates = true;
    WorldEventDirector = CreateDefaultSubobject<UAccraWorldEventDirectorComponent>(TEXT("WorldEventDirector"));
    WorldClock = CreateDefaultSubobject<UAccraWorldClockComponent>(TEXT("WorldClock"));
}
