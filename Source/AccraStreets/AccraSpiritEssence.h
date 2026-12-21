#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AccraSpiritEssence.generated.h"
class USphereComponent;
class UPrimitiveComponent;
class UStaticMeshComponent;
class UPointLightComponent;
UCLASS()
class ACCRASTREETS_API AAccraSpiritEssence : public AActor
{
    GENERATED_BODY()
public:
    AAccraSpiritEssence();
protected:
    virtual void BeginPlay() override;
private:
    UPROPERTY(VisibleAnywhere) TObjectPtr<USphereComponent> PickupSphere;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> OrbMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Glow;
    UFUNCTION() void OnPickupOverlap(UPrimitiveComponent* Overlapped, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& Sweep);
};
