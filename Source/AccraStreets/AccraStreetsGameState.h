#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "AccraStreetsGameState.generated.h"

class UAccraWorldEventDirectorComponent;

UCLASS()
class ACCRASTREETS_API AAccraStreetsGameState : public AGameStateBase
{
    GENERATED_BODY()

public:
    AAccraStreetsGameState();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|World")
    TObjectPtr<UAccraWorldEventDirectorComponent> WorldEventDirector;
};
