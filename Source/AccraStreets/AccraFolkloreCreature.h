#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AccraFolkloreCreature.generated.h"

class UStaticMeshComponent;
class USceneComponent;
class UPointLightComponent;
class USkeletalMeshComponent;
class AAccraStreetsCharacter;

UENUM(BlueprintType)
enum class EAccraSpiritKind : uint8 { Mmoatia, Adze, Sasabonsam };

UCLASS()
class ACCRASTREETS_API AAccraFolkloreCreature : public AActor
{
    GENERATED_BODY()
public:
    AAccraFolkloreCreature();
    virtual void Tick(float DeltaSeconds) override;
    void Configure(EAccraSpiritKind Kind);
    bool ReceiveSpiritStrike(float Damage, AAccraStreetsCharacter* Attacker);
    bool TryBind(AAccraStreetsCharacter* Binder);
    bool IsDefeated() const { return bDefeated; }
    bool IsBound() const { return bBound; }
    void SetNightActive(bool bActive);
    FString GetSpiritName() const;
protected:
    virtual void BeginPlay() override;
private:
    UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> SceneRoot;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> CoreMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> AuraMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> HeadMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LeftArmMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> RightArmMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> LeftLegMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> RightLegMesh;
    UPROPERTY(VisibleAnywhere, Category="Creature Visuals") TObjectPtr<USkeletalMeshComponent> SasabonsamMesh;
    UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> SpiritLight;
    EAccraSpiritKind SpiritKind = EAccraSpiritKind::Mmoatia;
    float Health = 55.0f;
    float MaxHealth = 55.0f;
    float MoveSpeed = 180.0f;
    float AttackDamage = 7.0f;
    float AttackRange = 165.0f;
    float AttackCooldown = 0.0f;
    float CompanionAttackCooldown = 0.0f;
    float WanderPhase = 0.0f;
    FVector HomeLocation = FVector::ZeroVector;
    bool bDefeated = false;
    bool bBound = false;
    bool bNightActive = false;
};
