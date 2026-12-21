#include "AccraInteractionComponent.h"

#include "AccraInteractable.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Controller.h"
#include "Net/UnrealNetwork.h"

UAccraInteractionComponent::UAccraInteractionComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickInterval = 0.12f;
    SetIsReplicatedByDefault(true);
}

void UAccraInteractionComponent::TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaSeconds, TickType, ThisTickFunction);

    APawn* PawnOwner = Cast<APawn>(GetOwner());
    if (PawnOwner && !PawnOwner->IsLocallyControlled()) return;
    RefreshInteractionTarget();
}

bool UAccraInteractionComponent::TraceInteractable(FHitResult& OutHit) const
{
    const AActor* Owner = GetOwner();
    UWorld* World = GetWorld();
    if (!Owner || !World) return false;

    FVector ViewLocation;
    FRotator ViewRotation;
    Owner->GetActorEyesViewPoint(ViewLocation, ViewRotation);

    const FVector End = ViewLocation + ViewRotation.Vector() * FMath::Clamp(InteractionDistance, 50.0f, 1000.0f);
    FCollisionQueryParams Params(SCENE_QUERY_STAT(AccraInteractionTrace), true, Owner);
    Params.AddIgnoredActor(Owner);

    if (!World->LineTraceSingleByChannel(OutHit, ViewLocation, End, InteractionTraceChannel, Params))
    {
        return false;
    }

    return IsValid(OutHit.GetActor())
        && OutHit.GetActor()->GetClass()->ImplementsInterface(UAccraInteractable::StaticClass());
}

bool UAccraInteractionComponent::CanUseTarget(AActor* Target) const
{
    const AActor* Owner = GetOwner();
    if (!Owner || !IsValid(Target) || !Target->GetClass()->ImplementsInterface(UAccraInteractable::StaticClass()))
    {
        return false;
    }

    return IAccraInteractable::Execute_CanInteract(Target, const_cast<AActor*>(Owner));
}

bool UAccraInteractionComponent::RefreshInteractionTarget()
{
    FHitResult Hit;
    AActor* NewTarget = TraceInteractable(Hit) ? Hit.GetActor() : nullptr;

    if (!CanUseTarget(NewTarget))
    {
        SetCurrentTarget(nullptr, FText::GetEmpty());
        return false;
    }

    const FText Prompt = IAccraInteractable::Execute_GetInteractionPrompt(NewTarget);
    SetCurrentTarget(NewTarget, Prompt);
    return true;
}

void UAccraInteractionComponent::SetCurrentTarget(AActor* NewTarget, const FText& NewPrompt)
{
    if (CurrentTarget.Get() == NewTarget && CurrentPrompt.ToString() == NewPrompt.ToString()) return;

    CurrentTarget = NewTarget;
    CurrentPrompt = NewPrompt;
    OnInteractionTargetChanged.Broadcast(NewTarget, NewPrompt);
}

void UAccraInteractionComponent::TryInteract()
{
    AActor* Owner = GetOwner();
    if (!Owner) return;

    if (!Owner->HasAuthority())
    {
        ServerTryInteract();
        return;
    }

    FHitResult Hit;
    if (!TraceInteractable(Hit)) return;

    AActor* Target = Hit.GetActor();
    if (!CanUseTarget(Target)) return;

    IAccraInteractable::Execute_Interact(Target, Owner);
}

void UAccraInteractionComponent::ServerTryInteract_Implementation()
{
    TryInteract();
}
