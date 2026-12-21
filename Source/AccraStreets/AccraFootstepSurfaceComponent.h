#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "AccraFootstepSurfaceComponent.generated.h"

class UPhysicalMaterial;
class UPrimitiveComponent;
class USkeletalMeshComponent;

USTRUCT(BlueprintType)
struct FAccraFootstepSurfaceHit
{
    GENERATED_BODY()

    UPROPERTY(BlueprintReadOnly, Category="Footstep")
    TEnumAsByte<EPhysicalSurface> SurfaceType = SurfaceType_Default;

    UPROPERTY(BlueprintReadOnly, Category="Footstep")
    TObjectPtr<UPhysicalMaterial> PhysicalMaterial = nullptr;

    UPROPERTY(BlueprintReadOnly, Category="Footstep")
    TObjectPtr<UPrimitiveComponent> HitComponent = nullptr;

    UPROPERTY(BlueprintReadOnly, Category="Footstep")
    FVector ImpactPoint = FVector::ZeroVector;

    UPROPERTY(BlueprintReadOnly, Category="Footstep")
    FVector ImpactNormal = FVector::UpVector;

    UPROPERTY(BlueprintReadOnly, Category="Footstep")
    bool bHasValidHit = false;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(
    FAccraFootstepEvent, FName, FootName, const FAccraFootstepSurfaceHit&, FootstepHit);

UCLASS(ClassGroup=(AccraStreets), meta=(BlueprintSpawnableComponent))
class ACCRASTREETS_API UAccraFootstepSurfaceComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UAccraFootstepSurfaceComponent();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Footsteps")
    FAccraFootstepSurfaceHit TraceFootstep(FName FootName, float TraceDistance = 120.0f);

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Footsteps")
    FName LeftFootSocket = TEXT("foot_l");

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Footsteps")
    FName RightFootSocket = TEXT("foot_r");

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Footsteps")
    float TraceStartHeight = 18.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Accra Streets|Footsteps")
    TEnumAsByte<ECollisionChannel> TraceChannel = ECC_Visibility;

    UPROPERTY(BlueprintAssignable, Category="Accra Streets|Footsteps")
    FAccraFootstepEvent OnFootstepSurfaceHit;

private:
    FVector GetFootTraceOrigin(FName FootName) const;
};
