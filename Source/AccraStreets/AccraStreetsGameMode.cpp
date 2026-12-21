#include "AccraStreetsGameMode.h"
#include "AccraStreetsCharacter.h"
#include "AccraStreetsGameState.h"
#include "AccraStreetsHUD.h"
#include "AccraStreetsPreviewWorld.h"
#include "EngineUtils.h"

AAccraStreetsGameMode::AAccraStreetsGameMode()
{
    DefaultPawnClass = AAccraStreetsCharacter::StaticClass();
    GameStateClass = AAccraStreetsGameState::StaticClass();
    HUDClass = AAccraStreetsHUD::StaticClass();
}

void AAccraStreetsGameMode::BeginPlay()
{
    Super::BeginPlay();
    for (TActorIterator<AAccraStreetsPreviewWorld> It(GetWorld()); It; ++It)
    {
        return;
    }
    GetWorld()->SpawnActor<AAccraStreetsPreviewWorld>(FVector::ZeroVector, FRotator::ZeroRotator);
}
