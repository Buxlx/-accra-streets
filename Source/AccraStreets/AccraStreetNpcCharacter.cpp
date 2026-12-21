#include "AccraStreetNpcCharacter.h"

#include "AccraNpcAwarenessComponent.h"
#include "AccraNpcRoutineComponent.h"
#include "AccraFootstepSurfaceComponent.h"
#include "AIController.h"
#include "GameFramework/CharacterMovementComponent.h"

AAccraStreetNpcCharacter::AAccraStreetNpcCharacter()
{
    PrimaryActorTick.bCanEverTick = false;
    bReplicates = true;
    SetReplicateMovement(true);

    AIControllerClass = AAIController::StaticClass();
    AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;

    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0.0f, 420.0f, 0.0f);
    GetCharacterMovement()->MaxWalkSpeed = 260.0f;
    GetCharacterMovement()->MaxAcceleration = 900.0f;
    GetCharacterMovement()->BrakingDecelerationWalking = 700.0f;

    Routine = CreateDefaultSubobject<UAccraNpcRoutineComponent>(TEXT("DailyRoutine"));
    Awareness = CreateDefaultSubobject<UAccraNpcAwarenessComponent>(TEXT("StreetAwareness"));
    FootstepSurface = CreateDefaultSubobject<UAccraFootstepSurfaceComponent>(TEXT("FootstepSurface"));
}
