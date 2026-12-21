#include "AccraFootstepSurfaceComponent.h"

#include "Components/PrimitiveComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

UAccraFootstepSurfaceComponent::UAccraFootstepSurfaceComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

FVector UAccraFootstepSurfaceComponent::GetFootTraceOrigin(FName FootName) const
{
    const AActor* Owner = GetOwner();
    if (!Owner) return FVector::ZeroVector;

    if (USkeletalMeshComponent* Mesh = Owner->FindComponentByClass<USkeletalMeshComponent>())
    {
        FName SocketName = FootName;
        if (FootName == TEXT("Left")) SocketName = LeftFootSocket;
        else if (FootName == TEXT("Right")) SocketName = RightFootSocket;

        if (!SocketName.IsNone() && Mesh->DoesSocketExist(SocketName))
        {
            return Mesh->GetSocketLocation(SocketName);
        }
    }
    return Owner->GetActorLocation();
}

FAccraFootstepSurfaceHit UAccraFootstepSurfaceComponent::TraceFootstep(FName FootName, float TraceDistance)
{
    FAccraFootstepSurfaceHit Result;
    AActor* Owner = GetOwner();
    UWorld* World = GetWorld();
    if (!Owner || !World) return Result;

    const FVector Start = GetFootTraceOrigin(FootName) + FVector(0.0f, 0.0f, TraceStartHeight);
    const FVector End = Start - FVector(0.0f, 0.0f, FMath::Max(1.0f, TraceDistance));
    FCollisionQueryParams Params(SCENE_QUERY_STAT(AccraFootstepTrace), true, Owner);
    Params.bReturnPhysicalMaterial = true;

    FHitResult Hit;
    if (World->LineTraceSingleByChannel(Hit, Start, End, TraceChannel, Params))
    {
        Result.bHasValidHit = true;
        Result.ImpactPoint = Hit.ImpactPoint;
        Result.ImpactNormal = Hit.ImpactNormal;
        Result.HitComponent = Hit.GetComponent();
        Result.PhysicalMaterial = Hit.PhysMaterial.Get();
        if (Result.PhysicalMaterial)
        {
            Result.SurfaceType = Result.PhysicalMaterial->SurfaceType;
        }
        OnFootstepSurfaceHit.Broadcast(FootName, Result);
    }
    return Result;
}
