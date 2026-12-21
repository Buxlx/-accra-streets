#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "AccraStreetsGameMode.generated.h"

UCLASS()
class ACCRASTREETS_API AAccraStreetsGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AAccraStreetsGameMode();

protected:
    virtual void BeginPlay() override;
};
