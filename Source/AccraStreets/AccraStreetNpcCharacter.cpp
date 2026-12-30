#include "AccraStreetNpcCharacter.h"

#include "AccraNpcAwarenessComponent.h"
#include "AccraNpcRoutineComponent.h"
#include "AccraFootstepSurfaceComponent.h"
#include "AccraStreetsGameState.h"
#include "AccraWorldClockComponent.h"
#include "AccraStreetsCharacter.h"
#include "Engine/Engine.h"
#include "GameFramework/Actor.h"
#include "AIController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"

AAccraStreetNpcCharacter::AAccraStreetNpcCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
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

void AAccraStreetNpcCharacter::BeginPlay()
{
    Super::BeginPlay();

    if (!HasAuthority() || !Routine || !GetWorld()) return;

    const AAccraStreetsGameState* GameState = GetWorld()->GetGameState<AAccraStreetsGameState>();
    if (!GameState || !GameState->WorldClock) return;

    // Evaluate immediately so late-spawned NPCs enter the correct activity.
    Routine->SetWorldMinuteOfDay(GameState->WorldClock->GetMinuteOfDay());
    GameState->WorldClock->OnWorldMinuteChanged.AddUniqueDynamic(
        this, &AAccraStreetNpcCharacter::HandleWorldMinuteChanged);
}

void AAccraStreetNpcCharacter::HandleWorldMinuteChanged(int32 MinuteOfDay, int32 DayIndex)
{
    if (HasAuthority() && Routine)
    {
        Routine->SetWorldMinuteOfDay(MinuteOfDay);
    }
}

void AAccraStreetNpcCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!GetMesh() || GetMesh()->GetNumBones() == 0) return;
    const float SpeedAlpha = FMath::Clamp(GetVelocity().Size2D() / 260.0f, 0.0f, 1.0f);
    const float Gait = FMath::Sin(GetWorld()->GetTimeSeconds() * 7.5f + GetUniqueID() * 0.01f) * SpeedAlpha * 30.0f;
    GetMesh()->SetBoneRotationByName(TEXT("upperarm_L"), FRotator(0.0f, 0.0f, Gait), EBoneSpaces::ComponentSpace);
    GetMesh()->SetBoneRotationByName(TEXT("upperarm_R"), FRotator(0.0f, 0.0f, -Gait), EBoneSpaces::ComponentSpace);
    GetMesh()->SetBoneRotationByName(TEXT("thigh_L"), FRotator(0.0f, 0.0f, -Gait), EBoneSpaces::ComponentSpace);
    GetMesh()->SetBoneRotationByName(TEXT("thigh_R"), FRotator(0.0f, 0.0f, Gait), EBoneSpaces::ComponentSpace);
}
