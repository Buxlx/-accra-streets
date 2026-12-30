#include "AccraStreetNpcCharacter.h"
#include "AccraLocomotionAnimationComponent.h"

#include "AccraNpcAwarenessComponent.h"
#include "AccraNpcRoutineComponent.h"
#include "AccraFootstepSurfaceComponent.h"
#include "AccraStreetsGameState.h"
#include "AccraWorldClockComponent.h"
#include "AccraStreetsCharacter.h"
#include "Engine/Engine.h"
#include "GameFramework/Actor.h"
#include "AIController.h"
#include "Navigation/PathFollowingComponent.h"
#include "NavigationSystem.h"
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

    // A compact, deterministic daily schedule gives every street NPC real destinations.
    // Per-NPC schedule jitter is applied by the routine component.
    auto AddRoutineWindow = [this](FName Activity, FName Zone, FName Animation, int32 Start, int32 End, int32 Priority)
    {
        FAccraNpcRoutineWindow Window;
        Window.ActivityId = Activity;
        Window.DestinationZoneId = Zone;
        Window.AnimationStateId = Animation;
        Window.StartMinuteOfDay = Start;
        Window.EndMinuteOfDay = End;
        Window.Priority = Priority;
        Routine->DailyRoutine.Add(Window);
    };
    AddRoutineWindow(TEXT("Rest"), TEXT("Home"), TEXT("Idle"), 0, 360, 1);
    AddRoutineWindow(TEXT("Commute"), TEXT("Market"), TEXT("Walk"), 360, 480, 1);
    AddRoutineWindow(TEXT("Work"), TEXT("Workshop"), TEXT("Work"), 480, 750, 1);
    AddRoutineWindow(TEXT("Lunch"), TEXT("CoastalCafe"), TEXT("Idle"), 750, 810, 2);
    AddRoutineWindow(TEXT("Work"), TEXT("Workshop"), TEXT("Work"), 810, 1080, 1);
    AddRoutineWindow(TEXT("ReturnHome"), TEXT("Home"), TEXT("Walk"), 1080, 1440, 1);

    Awareness = CreateDefaultSubobject<UAccraNpcAwarenessComponent>(TEXT("StreetAwareness"));
    FootstepSurface = CreateDefaultSubobject<UAccraFootstepSurfaceComponent>(TEXT("FootstepSurface"));
    LocomotionAnimation = CreateDefaultSubobject<UAccraLocomotionAnimationComponent>(TEXT("LocomotionAnimation"));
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

    Routine->SetScheduleSeed(static_cast<int32>(GetUniqueID()));
    Routine->OnRoutineChanged.AddUniqueDynamic(this, &AAccraStreetNpcCharacter::HandleRoutineChanged);

    // Evaluate immediately so late-spawned NPCs enter the correct activity.
    Routine->SetWorldMinuteOfDay(GameState->WorldClock->GetMinuteOfDay());
    // Component BeginPlay runs before this actor binds its delegate, so explicitly
    // issue the already-selected first destination instead of waiting a full game minute.
    MoveToScheduledZone(Routine->GetDestinationZoneId());
    GameState->WorldClock->OnWorldMinuteChanged.AddUniqueDynamic(
        this, &AAccraStreetNpcCharacter::HandleWorldMinuteChanged);
}

void AAccraStreetNpcCharacter::HandleWorldMinuteChanged(int32 MinuteOfDay, int32 DayIndex)
{
    (void)DayIndex;
    if (HasAuthority() && Routine)
    {
        Routine->SetWorldMinuteOfDay(MinuteOfDay);
    }
}

void AAccraStreetNpcCharacter::HandleRoutineChanged(FName ActivityId, FName DestinationZoneId, FName AnimationStateId)
{
    (void)ActivityId;
    (void)AnimationStateId;
    if (HasAuthority())
    {
        MoveToScheduledZone(DestinationZoneId);
    }
}

void AAccraStreetNpcCharacter::MoveToScheduledZone(FName DestinationZoneId)
{
    if (!HasAuthority() || DestinationZoneId.IsNone()) return;

    if (PendingDestinationZoneId != DestinationZoneId)
    {
        GetWorldTimerManager().ClearTimer(NavigationRetryTimer);
        NavigationRetryCount = 0;
        PendingDestinationZoneId = DestinationZoneId;
    }
    TryMoveToScheduledZone();
}

void AAccraStreetNpcCharacter::TryMoveToScheduledZone()
{
    if (!HasAuthority() || !GetWorld() || PendingDestinationZoneId.IsNone()) return;

    static const TMap<FName, FVector> ZoneWaypoints = {
        { TEXT("Home"), FVector(-4500.0f, -1080.0f, 120.0f) },
        { TEXT("Market"), FVector(-2500.0f, -1080.0f, 120.0f) },
        { TEXT("Workshop"), FVector(3500.0f, 1080.0f, 120.0f) },
        { TEXT("CoastalCafe"), FVector(500.0f, 1080.0f, 120.0f) }
    };

    const FVector* Destination = ZoneWaypoints.Find(PendingDestinationZoneId);
    if (!Destination) return;

    AAIController* Controller = Cast<AAIController>(GetController());
    UNavigationSystemV1* Navigation = FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
    if (!Controller || !Navigation)
    {
        // Spawn/possession and dynamic NavMesh construction can finish after BeginPlay.
        // Retry on a timer rather than burning a Tick on every NPC.
        if (++NavigationRetryCount <= 30)
        {
            GetWorldTimerManager().SetTimer(
                NavigationRetryTimer, this, &AAccraStreetNpcCharacter::TryMoveToScheduledZone, 1.0f, false);
        }
        else
        {
            UE_LOG(LogTemp, Warning, TEXT("NPC %s could not acquire AI navigation for zone %s after 30 seconds."),
                *GetName(), *PendingDestinationZoneId.ToString());
        }
        return;
    }

    FNavLocation ProjectedDestination;
    if (!Navigation->ProjectPointToNavigation(*Destination, ProjectedDestination, FVector(500.0f, 500.0f, 300.0f)))
    {
        if (++NavigationRetryCount <= 30)
        {
            GetWorldTimerManager().SetTimer(
                NavigationRetryTimer, this, &AAccraStreetNpcCharacter::TryMoveToScheduledZone, 1.0f, false);
        }
        else
        {
            UE_LOG(LogTemp, Warning, TEXT("NPC %s destination zone %s is outside generated NavMesh."),
                *GetName(), *PendingDestinationZoneId.ToString());
        }
        return;
    }

    const EPathFollowingRequestResult::Type Request = Controller->MoveToLocation(
        ProjectedDestination.Location, 140.0f, true, true, false, false, nullptr, false);

    if (Request == EPathFollowingRequestResult::Failed)
    {
        if (++NavigationRetryCount <= 30)
        {
            GetWorldTimerManager().SetTimer(
                NavigationRetryTimer, this, &AAccraStreetNpcCharacter::TryMoveToScheduledZone, 1.0f, false);
        }
        else
        {
            UE_LOG(LogTemp, Warning, TEXT("NPC %s path request failed for zone %s."),
                *GetName(), *PendingDestinationZoneId.ToString());
        }
        return;
    }

    NavigationRetryCount = 0;
    GetWorldTimerManager().ClearTimer(NavigationRetryTimer);
}

void AAccraStreetNpcCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if ((LocomotionAnimation && LocomotionAnimation->HasUsableAnimations()) || !GetMesh() || GetMesh()->GetNumBones() == 0) return;
    const float SpeedAlpha = FMath::Clamp(GetVelocity().Size2D() / 260.0f, 0.0f, 1.0f);
    const float Gait = FMath::Sin(GetWorld()->GetTimeSeconds() * 7.5f + GetUniqueID() * 0.01f) * SpeedAlpha * 30.0f;
    GetMesh()->SetBoneRotationByName(TEXT("upperarm_L"), FRotator(0.0f, 0.0f, Gait), EBoneSpaces::ComponentSpace);
    GetMesh()->SetBoneRotationByName(TEXT("upperarm_R"), FRotator(0.0f, 0.0f, -Gait), EBoneSpaces::ComponentSpace);
    GetMesh()->SetBoneRotationByName(TEXT("thigh_L"), FRotator(0.0f, 0.0f, -Gait), EBoneSpaces::ComponentSpace);
    GetMesh()->SetBoneRotationByName(TEXT("thigh_R"), FRotator(0.0f, 0.0f, Gait), EBoneSpaces::ComponentSpace);
}
