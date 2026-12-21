#include "AccraStreetsGameMode.h"
#include "AccraStreetsCharacter.h"
#include "AccraStreetsGameState.h"

AAccraStreetsGameMode::AAccraStreetsGameMode()
{
    DefaultPawnClass = AAccraStreetsCharacter::StaticClass();
    GameStateClass = AAccraStreetsGameState::StaticClass();
}
