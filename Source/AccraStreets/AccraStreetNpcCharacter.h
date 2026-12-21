#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AccraStreetNpcCharacter.generated.h"

class UAccraNpcAwarenessComponent;
class UAccraNpcRoutineComponent;
class UAccraFootstepSurfaceComponent;

UCLASS()
class ACCRASTREETS_API AAccraStreetNpcCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AAccraStreetNpcCharacter();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC")
    TObjectPtr<UAccraNpcRoutineComponent> Routine;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Accra Streets|NPC")
    TObjectPtr<UAccraNpcAwarenessComponent> Awareness;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Audio|Footsteps")
    TObjectPtr<UAccraFootstepSurfaceComponent> FootstepSurface;
};
