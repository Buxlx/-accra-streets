#include "AccraTrafficFollowerComponent.h"

#include "Components/SplineComponent.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Net/UnrealNetwork.h"
#include "CollisionShape.h"

UAccraTrafficFollowerComponent::UAccraTrafficFollowerComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PrePhysics;
    SetIsReplicatedByDefault(true);
}

void UAccraTrafficFollowerComponent::BeginPlay()
{
    Super::BeginPlay();

    if (AActor* Owner = GetOwner())
    {
        if (Owner->HasAuthority())
        {
            FRandomStream Random(Owner->GetUniqueID());
            const float SafeVariation = FMath::Max(0.0f, SpeedVariationKmh);
            SeededCruiseScale = 1.0f + Random.FRandRange(-SafeVariation, SafeVariation) / FMath::Max(1.0f, CruiseSpeedKmh);
        }
    }
    ResetRouteProgress();
}

void UAccraTrafficFollowerComponent::SetTrafficDensity(float Density01)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    DensityScale = FMath::Lerp(1.0f, 0.48f, FMath::Clamp(Density01, 0.0f, 1.0f));
}

void UAccraTrafficFollowerComponent::SetStoppedByWorld(bool bShouldStop)
{
    if (!GetOwner() || !GetOwner()->HasAuthority()) return;
    bStoppedByWorld = bShouldStop;
}

void UAccraTrafficFollowerComponent::ResetRouteProgress()
{
    AActor* Owner = GetOwner();
    if (!Owner || !RouteSpline) return;

    const float InputKey = RouteSpline->FindInputKeyClosestToWorldLocation(Owner->GetActorLocation());
    CurrentDistanceAlongSpline = RouteSpline->GetDistanceAlongSplineAtSplineInputKey(InputKey);
    CurrentSpeedCmPerSecond = 0.0f;
    bInitialisedRoute = true;
}

float UAccraTrafficFollowerComponent::ProbeObstacleSpeedScale() const
{
    AActor* Owner = GetOwner();
    UWorld* World = GetWorld();
    if (!Owner || !World || !RouteSpline || ObstacleProbeDistance <= 0.0f) return 1.0f;

    const float ProbeDistance = FMath::Max(150.0f, ObstacleProbeDistance);
    const float ProbeAlongSpline = bReverseRoute
        ? CurrentDistanceAlongSpline - ProbeDistance
        : CurrentDistanceAlongSpline + ProbeDistance;

    const FVector Start = Owner->GetActorLocation() + FVector(0.0f, 0.0f, 55.0f);
    const FVector RouteProbe = RouteSpline->GetLocationAtDistanceAlongSpline(
        ProbeAlongSpline, ESplineCoordinateSpace::World);
    const FVector End = RouteProbe + FVector(0.0f, 0.0f, 55.0f);

    FCollisionQueryParams Params(SCENE_QUERY_STAT(AccraTrafficObstacleProbe), true, Owner);
    FHitResult Hit;
    FCollisionObjectQueryParams ObjectTypes;
    ObjectTypes.AddObjectTypesToQuery(ECC_Pawn);
    ObjectTypes.AddObjectTypesToQuery(ECC_WorldDynamic);
    const bool bBlocked = World->SweepSingleByObjectType(
        Hit, Start, End, FQuat::Identity, ObjectTypes,
        FCollisionShape::MakeSphere(ObstacleProbeRadius), Params);

    if (!bBlocked) return 1.0f;

    const float Distance = FVector::Distance(Start, Hit.ImpactPoint);
    return FMath::Clamp(Distance / ProbeDistance, 0.0f, 1.0f);
}

void UAccraTrafficFollowerComponent::TickComponent(
    float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaSeconds, TickType, ThisTickFunction);

    AActor* Owner = GetOwner();
    if (!Owner || !Owner->HasAuthority() || !RouteSpline || !bInitialisedRoute) return;

    const float DesiredKmh = bStoppedByWorld
        ? 0.0f
        : CruiseSpeedKmh * SeededCruiseScale * DensityScale * ProbeObstacleSpeedScale();
    const float DesiredSpeed = DesiredKmh / 0.036f;
    const float Rate = DesiredSpeed < CurrentSpeedCmPerSecond
        ? BrakingCmPerSecondSquared
        : AccelerationCmPerSecondSquared;

    CurrentSpeedCmPerSecond = FMath::FInterpConstantTo(
        CurrentSpeedCmPerSecond, DesiredSpeed, DeltaSeconds, FMath::Max(1.0f, Rate));

    AdvanceAlongRoute(DeltaSeconds);
}

void UAccraTrafficFollowerComponent::AdvanceAlongRoute(float DeltaSeconds)
{
    AActor* Owner = GetOwner();
    if (!Owner || !RouteSpline) return;

    const float SplineLength = RouteSpline->GetSplineLength();
    if (SplineLength <= KINDA_SMALL_NUMBER) return;

    const float Direction = bReverseRoute ? -1.0f : 1.0f;
    CurrentDistanceAlongSpline += Direction * CurrentSpeedCmPerSecond * DeltaSeconds;

    if (bLoopRoute)
    {
        CurrentDistanceAlongSpline = FMath::Fmod(CurrentDistanceAlongSpline, SplineLength);
        if (CurrentDistanceAlongSpline < 0.0f) CurrentDistanceAlongSpline += SplineLength;
    }
    else
    {
        CurrentDistanceAlongSpline = FMath::Clamp(CurrentDistanceAlongSpline, 0.0f, SplineLength);
        if (CurrentDistanceAlongSpline <= 0.0f || CurrentDistanceAlongSpline >= SplineLength)
        {
            CurrentSpeedCmPerSecond = 0.0f;
        }
    }

    const FVector TargetLocation = RouteSpline->GetLocationAtDistanceAlongSpline(
        CurrentDistanceAlongSpline, ESplineCoordinateSpace::World);
    FRotator TargetRotation = RouteSpline->GetRotationAtDistanceAlongSpline(
        CurrentDistanceAlongSpline, ESplineCoordinateSpace::World);
    if (bReverseRoute) TargetRotation.Yaw = FRotator::NormalizeAxis(TargetRotation.Yaw + 180.0f);

    FHitResult SweepHit;
    const bool bMoved = Owner->SetActorLocationAndRotation(
        TargetLocation, TargetRotation, true, &SweepHit, ETeleportType::None);
    if (!bMoved && SweepHit.bBlockingHit)
    {
        CurrentSpeedCmPerSecond = 0.0f;
    }
}

void UAccraTrafficFollowerComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(UAccraTrafficFollowerComponent, CurrentSpeedCmPerSecond);
}
