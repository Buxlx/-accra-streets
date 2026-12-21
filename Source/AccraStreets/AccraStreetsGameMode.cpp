#include "AccraStreetsGameMode.h"
#include "AccraStreetsCharacter.h"

AAccraStreetsGameMode::AAccraStreetsGameMode()
{
    DefaultPawnClass = AAccraStreetsCharacter::StaticClass();
}
