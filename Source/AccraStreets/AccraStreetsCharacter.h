#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "InputCoreTypes.h"
#include "AccraStreetsCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UAccraAvatarVariationComponent;
class UAccraFootstepSurfaceComponent;
class UAccraInteractionComponent;
class USceneComponent;
class UStaticMeshComponent;
class UMaterialInterface;
class USkeletalMesh;
class AAccraFolkloreCreature;
class UAccraLocomotionAnimationComponent;

UCLASS()
class ACCRASTREETS_API AAccraStreetsCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AAccraStreetsCharacter();

    UFUNCTION(BlueprintPure, Category="Movement|Stamina")
    float GetStaminaFraction() const { return MaxStamina > 0.0f ? CurrentStamina / MaxStamina : 0.0f; }

    UFUNCTION(BlueprintPure, Category="Movement|Stamina")
    bool IsSprinting() const { return bWantsToSprint && CurrentStamina > 0.0f; }

    UFUNCTION(BlueprintPure, Category="Accra Streets|Vehicle")
    bool IsInVehicle() const { return bIsInVehicle; }
    float GetHealthFraction() const { return MaxHealth > 0.0f ? CurrentHealth / MaxHealth : 0.0f; }
    float GetStaminaFractionNative() const { return MaxStamina > 0.0f ? CurrentStamina / MaxStamina : 0.0f; }
    float GetHealthValue() const { return CurrentHealth; }
    int32 GetNativeCash() const { return NativeCash; }
    int32 GetNativeXP() const { return FolkloreXP; }
    int32 GetSpiritEssenceCount() const { return SpiritEssence; }
    int32 GetBoundSpiritCount() const { return BoundSpirits.Num(); }
    bool HasCourierParcel() const { return bHasCourierParcel; }
    int32 GetDefeatedSpiritCount() const { return DefeatedSpirits; }
    FText GetNativeInteractionPrompt() const;
    void ReceiveFolkloreDamage(float Damage);
    void AwardFolkloreDefeat(int32 XP);
    void AwardBoundSpirit(AAccraFolkloreCreature* Spirit);
    void CollectSpiritEssence();
    void AcceptCourierParcel();
    void DeliverCourierParcel();

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Vehicle")
    bool EnterVehicle(AActor* Vehicle, USceneComponent* SeatPoint, USceneComponent* ExitPoint);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Vehicle")
    void ExitVehicle();

protected:
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

    void MoveForward(float Value);
    void MoveRight(float Value);
    void StartSprint();
    void StopSprint();
    void ToggleCrouch();
    void ToggleCameraMode();
    void TryInteract();
    void AttackNearestSpirit();
    void BindNearestSpirit();
    void DodgeSpiritAttack();
    void ToggleDistrictLighting();
    void ToggleDistrictRain();
    void SetNativeAvatarPreset(int32 PresetIndex);
    void SelectStreetwearAvatar();
    void SelectCampusAvatar();
    void SelectWorkshopAvatar();
    void SelectFootballAvatar();
    void HandleJumpPressed();
    void HandleJumpReleased();
    void HandleTouchPressed(ETouchIndex::Type FingerIndex, FVector Location);
    void HandleTouchReleased(ETouchIndex::Type FingerIndex, FVector Location);
    void ApplyVehicleOccupancyState();
    void UpdateMovementSpeed();

    UFUNCTION(Server, Reliable)
    void ServerSetSprinting(bool bNewSprinting);

    UFUNCTION()
    void OnRep_SprintState();

    UFUNCTION(Server, Reliable)
    void ServerExitVehicle();

    UFUNCTION()
    void OnRep_IsInVehicle();

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Avatar")
    TObjectPtr<UAccraAvatarVariationComponent> AvatarVariation;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Audio|Footsteps")
    TObjectPtr<UAccraFootstepSurfaceComponent> FootstepSurface;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Interaction")
    TObjectPtr<UAccraInteractionComponent> Interaction;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Animation")
    TObjectPtr<UAccraLocomotionAnimationComponent> LocomotionAnimation;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<USpringArmComponent> CameraBoom;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<UCameraComponent> FollowCamera;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Preview|Visual")
    TObjectPtr<UStaticMeshComponent> PreviewTorso;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Preview|Visual")
    TObjectPtr<UStaticMeshComponent> PreviewHead;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Preview|Visual")
    TObjectPtr<UStaticMeshComponent> PreviewLeftArm;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Preview|Visual")
    TObjectPtr<UStaticMeshComponent> PreviewRightArm;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Preview|Visual")
    TObjectPtr<UStaticMeshComponent> PreviewLeftLeg;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Preview|Visual")
    TObjectPtr<UStaticMeshComponent> PreviewRightLeg;

    UPROPERTY()
    TObjectPtr<UMaterialInterface> PreviewBodyMaterial;

    UPROPERTY()
    TArray<TObjectPtr<USkeletalMesh>> PreviewAvatarMeshes;
    int32 PreviewAvatarIndex = 0;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement")
    float WalkSpeed = 500.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement")
    float SprintSpeed = 800.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement")
    float CrouchSpeed = 220.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement|Stamina")
    float MaxStamina = 100.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement|Stamina")
    float SprintDrainPerSecond = 22.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement|Stamina")
    float StaminaRecoveryPerSecond = 16.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement|Stamina")
    float MinimumSprintStamina = 8.0f;

    UPROPERTY(Replicated, VisibleInstanceOnly, BlueprintReadOnly, Category="Movement|Stamina")
    float CurrentStamina = 100.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Camera")
    float ThirdPersonArmLength = 320.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Camera")
    FVector FirstPersonOffset = FVector(12.0f, 0.0f, 68.0f);

    UPROPERTY(ReplicatedUsing=OnRep_SprintState, VisibleInstanceOnly, BlueprintReadOnly, Category="Movement")
    bool bWantsToSprint = false;

    UPROPERTY(ReplicatedUsing=OnRep_IsInVehicle, VisibleInstanceOnly, BlueprintReadOnly, Category="Vehicle")
    bool bIsInVehicle = false;

    TWeakObjectPtr<AActor> CurrentVehicle;
    TWeakObjectPtr<USceneComponent> CurrentVehicleExitPoint;
    bool bIsFirstPerson = false;

    UPROPERTY(EditDefaultsOnly, Category="Combat") float MaxHealth = 100.0f;
    UPROPERTY(VisibleInstanceOnly, Category="Combat") float CurrentHealth = 100.0f;
    UPROPERTY(VisibleInstanceOnly, Category="Combat") int32 FolkloreXP = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Combat") int32 DefeatedSpirits = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Combat") int32 SpiritEssence = 0;
    UPROPERTY(VisibleInstanceOnly, Category="Progression") int32 NativeCash = 30;
    UPROPERTY(VisibleInstanceOnly, Category="Progression") bool bHasCourierParcel = false;
    UPROPERTY() TArray<TObjectPtr<AAccraFolkloreCreature>> BoundSpirits;
    float DodgeCooldown = 0.0f;
    float DodgeInvulnerability = 0.0f;
    TMap<uint8, FVector2D> MobileActionTouchStarts;
};
