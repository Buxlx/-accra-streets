#include "AccraStreetsGameState.h"
#include "AccraWorldEventDirectorComponent.h"

AAccraStreetsGameState::AAccraStreetsGameState()
{
    bReplicates = true;
    WorldEventDirector = CreateDefaultSubobject<UAccraWorldEventDirectorComponent>(TEXT("WorldEventDirector"));
}
