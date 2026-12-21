#include "AccraStreetNpcCharacter.h"

#include "AccraNpcAwarenessComponent.h"
#include "AccraNpcRoutineComponent.h"
#include "AccraFootstepSurfaceComponent.h"
#include "AccraStreetsCharacter.h"
#include "Engine/Engine.h"
#include "GameFramework/Actor.h"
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

void AAccraStreetNpcCharacter::Interact_Implementation(AActor* InteractingActor)
{
    if (!HasAuthority() || !CanInteract_Implementation(InteractingActor)) return;
    if (AAccraStreetsCharacter* Player = Cast<AAccraStreetsCharacter>(InteractingActor))
    {
        if (bCourierDropoff) Player->DeliverCourierParcel();
        else Player->AcceptCourierParcel();
    }
    OnTalkRequested.Broadcast(InteractingActor);
}

FText AAccraStreetNpcCharacter::GetInteractionPrompt_Implementation() const
{
    return FText::FromString(TEXT("Talk"));
}

bool AAccraStreetNpcCharacter::CanInteract_Implementation(AActor* InteractingActor) const
{
    if (!IsValid(InteractingActor)) return false;
    return FVector::DistSquared(GetActorLocation(), InteractingActor->GetActorLocation()) <= FMath::Square(350.0f);
}
