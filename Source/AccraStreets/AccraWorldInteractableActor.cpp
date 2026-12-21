#include "AccraWorldInteractableActor.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"

AAccraWorldInteractableActor::AAccraWorldInteractableActor()
{
    PrimaryActorTick.bCanEverTick = false;
    bReplicates = true;
    SetReplicateMovement(true);

    InteractionMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("InteractionMesh"));
    SetRootComponent(InteractionMesh);
    InteractionMesh->SetCollisionProfileName(TEXT("BlockAll"));
}

void AAccraWorldInteractableActor::Interact_Implementation(AActor* InteractingActor)
{
    if (!HasAuthority() || !CanInteract_Implementation(InteractingActor)) return;
    OnInteracted.Broadcast(InteractingActor, this);
}

FText AAccraWorldInteractableActor::GetInteractionPrompt_Implementation() const
{
    return InteractionPrompt;
}

bool AAccraWorldInteractableActor::CanInteract_Implementation(AActor* InteractingActor) const
{
    if (!IsValid(InteractingActor)) return false;
    if (FVector::DistSquared(GetActorLocation(), InteractingActor->GetActorLocation())
        > FMath::Square(FMath::Clamp(MaximumInteractionDistance, 50.0f, 1000.0f)))
    {
        return false;
    }
    return !bRequireLineOfSight || HasInteractionLineOfSight(InteractingActor);
}

bool AAccraWorldInteractableActor::HasInteractionLineOfSight(AActor* InteractingActor) const
{
    UWorld* World = GetWorld();
    if (!World || !IsValid(InteractingActor)) return false;

    FCollisionQueryParams Params(SCENE_QUERY_STAT(AccraInteractableLOS), true, this);
    Params.AddIgnoredActor(InteractingActor);

    const FVector Start = InteractingActor->GetActorLocation() + FVector(0.0f, 0.0f, 65.0f);
    const FVector End = GetActorLocation() + FVector(0.0f, 0.0f, 60.0f);
    FHitResult Hit;
    const bool bHit = World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params);
    return !bHit || Hit.GetActor() == this;
}
