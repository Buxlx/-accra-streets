#include "AccraStreetsCharacter.h"
#include "AccraLocomotionAnimationComponent.h"
#include "AccraAvatarVariationComponent.h"
#include "AccraFootstepSurfaceComponent.h"
#include "AccraInteractionComponent.h"
#include "AccraRideableVehicle.h"
#include "AccraFolkloreCreature.h"
#include "AccraSpiritEssence.h"
#include "AccraStreetsPreviewWorld.h"
#include "EngineUtils.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"

#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"
#include "GameFramework/Controller.h"
#include "InputCoreTypes.h"
#include "Net/UnrealNetwork.h"

AAccraStreetsCharacter::AAccraStreetsCharacter()
{
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;
    SetReplicateMovement(true);
    GetCapsuleComponent()->InitCapsuleSize(42.0f, 96.0f);

    bUseControllerRotationPitch = false;
    bUseControllerRotationYaw = false;
    bUseControllerRotationRoll = false;

    GetCharacterMovement()->bOrientRotationToMovement = true;
    GetCharacterMovement()->RotationRate = FRotator(0.0f, 540.0f, 0.0f);
    GetCharacterMovement()->JumpZVelocity = 620.0f;
    GetCharacterMovement()->AirControl = 0.35f;
    GetCharacterMovement()->bCanCrouch = true;
    GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
    GetCharacterMovement()->MaxWalkSpeedCrouched = CrouchSpeed;

    AvatarVariation = CreateDefaultSubobject<UAccraAvatarVariationComponent>(TEXT("AvatarVariation"));
    FootstepSurface = CreateDefaultSubobject<UAccraFootstepSurfaceComponent>(TEXT("FootstepSurface"));
    Interaction = CreateDefaultSubobject<UAccraInteractionComponent>(TEXT("Interaction"));
    LocomotionAnimation = CreateDefaultSubobject<UAccraLocomotionAnimationComponent>(TEXT("LocomotionAnimation"));

    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    CameraBoom->TargetArmLength = ThirdPersonArmLength;
    CameraBoom->bUsePawnControlRotation = true;
    CameraBoom->SocketOffset = FVector(0.0f, 65.0f, 65.0f);

    FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
    FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
    FollowCamera->bUsePawnControlRotation = false;

    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> BodyMaterial(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
    PreviewBodyMaterial = BodyMaterial.Succeeded() ? BodyMaterial.Object : nullptr;
    auto MakePart = [this](const TCHAR* Name, UStaticMesh* Shape, const FVector& Offset, const FVector& Scale, const FLinearColor& Tint)
    {
        UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(FName(Name));
        Part->SetupAttachment(RootComponent);
        Part->SetStaticMesh(Shape);
        Part->SetRelativeLocation(Offset);
        Part->SetRelativeScale3D(Scale);
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        if (PreviewBodyMaterial) Part->SetMaterial(0, PreviewBodyMaterial);
        return Part;
    };
    PreviewTorso = MakePart(TEXT("PreviewTorso"), Cube.Succeeded() ? Cube.Object : nullptr, FVector(0.0f, 0.0f, 2.0f), FVector(0.52f, 0.34f, 0.70f), FLinearColor(0.12f, 0.25f, 0.34f));
    PreviewHead = MakePart(TEXT("PreviewHead"), Sphere.Succeeded() ? Sphere.Object : nullptr, FVector(0.0f, 0.0f, 78.0f), FVector(0.34f, 0.34f, 0.36f), FLinearColor(0.36f, 0.22f, 0.15f));
    PreviewLeftArm = MakePart(TEXT("PreviewLeftArm"), Cylinder.Succeeded() ? Cylinder.Object : nullptr, FVector(0.0f, -39.0f, 0.0f), FVector(0.16f, 0.16f, 0.66f), FLinearColor(0.36f, 0.22f, 0.15f));
    PreviewRightArm = MakePart(TEXT("PreviewRightArm"), Cylinder.Succeeded() ? Cylinder.Object : nullptr, FVector(0.0f, 39.0f, 0.0f), FVector(0.16f, 0.16f, 0.66f), FLinearColor(0.36f, 0.22f, 0.15f));
    PreviewLeftArm->SetRelativeRotation(FRotator(0.0f, 0.0f, 90.0f));
    PreviewRightArm->SetRelativeRotation(FRotator(0.0f, 0.0f, 90.0f));
    PreviewLeftLeg = MakePart(TEXT("PreviewLeftLeg"), Cylinder.Succeeded() ? Cylinder.Object : nullptr, FVector(0.0f, -18.0f, -62.0f), FVector(0.19f, 0.19f, 0.62f), FLinearColor(0.08f, 0.09f, 0.11f));
    PreviewRightLeg = MakePart(TEXT("PreviewRightLeg"), Cylinder.Succeeded() ? Cylinder.Object : nullptr, FVector(0.0f, 18.0f, -62.0f), FVector(0.19f, 0.19f, 0.62f), FLinearColor(0.08f, 0.09f, 0.11f));
}

void AAccraStreetsCharacter::BeginPlay()
{
    Super::BeginPlay();
    CurrentStamina = MaxStamina;
    CurrentHealth = MaxHealth;
    SetNativeAvatarPreset(0);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-711, 9.0f, FColor::Yellow, TEXT("WASD move · Mouse look · Shift sprint · Space jump · E talk/deliver · N night · F strike · G bind · Q dodge · 1–4 avatars"));
    auto TintPart = [this](UStaticMeshComponent* Part, const FLinearColor& Tint)
    {
        if (!Part || !PreviewBodyMaterial) return;
        UMaterialInstanceDynamic* Dynamic = UMaterialInstanceDynamic::Create(PreviewBodyMaterial, this);
        Dynamic->SetVectorParameterValue(TEXT("Color"), Tint);
        Dynamic->SetVectorParameterValue(TEXT("BaseColor"), Tint);
        Part->SetMaterial(0, Dynamic);
    };
    TintPart(PreviewTorso, FLinearColor(0.12f, 0.25f, 0.34f));
    TintPart(PreviewHead, FLinearColor(0.36f, 0.22f, 0.15f));
    TintPart(PreviewLeftArm, FLinearColor(0.36f, 0.22f, 0.15f));
    TintPart(PreviewRightArm, FLinearColor(0.36f, 0.22f, 0.15f));
    TintPart(PreviewLeftLeg, FLinearColor(0.08f, 0.09f, 0.11f));
    TintPart(PreviewRightLeg, FLinearColor(0.08f, 0.09f, 0.11f));
    UpdateMovementSpeed();
}

void AAccraStreetsCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!HasAuthority()) return;
    DodgeCooldown = FMath::Max(0.0f, DodgeCooldown - DeltaSeconds);
    DodgeInvulnerability = FMath::Max(0.0f, DodgeInvulnerability - DeltaSeconds);
    if ((!LocomotionAnimation || !LocomotionAnimation->HasUsableAnimations()) && GetMesh() && GetMesh()->GetNumBones() > 0)
    {
        const float SpeedAlpha = FMath::Clamp(GetVelocity().Size2D() / FMath::Max(1.0f, SprintSpeed), 0.0f, 1.0f);
        const float Gait = FMath::Sin(GetWorld()->GetTimeSeconds() * 9.0f) * SpeedAlpha * 34.0f;
        GetMesh()->SetBoneRotationByName(TEXT("upperarm_L"), FRotator(0.0f, 0.0f, Gait), EBoneSpaces::ComponentSpace);
        GetMesh()->SetBoneRotationByName(TEXT("upperarm_R"), FRotator(0.0f, 0.0f, -Gait), EBoneSpaces::ComponentSpace);
        GetMesh()->SetBoneRotationByName(TEXT("thigh_L"), FRotator(0.0f, 0.0f, -Gait), EBoneSpaces::ComponentSpace);
        GetMesh()->SetBoneRotationByName(TEXT("thigh_R"), FRotator(0.0f, 0.0f, Gait), EBoneSpaces::ComponentSpace);
        GetMesh()->SetBoneRotationByName(TEXT("calf_L"), FRotator(0.0f, 0.0f, FMath::Max(0.0f, Gait) * 0.72f), EBoneSpaces::ComponentSpace);
        GetMesh()->SetBoneRotationByName(TEXT("calf_R"), FRotator(0.0f, 0.0f, FMath::Max(0.0f, -Gait) * 0.72f), EBoneSpaces::ComponentSpace);
    }
    if (bIsInVehicle && !CurrentVehicle.IsValid())
    {
        bIsInVehicle = false;
        CurrentVehicleExitPoint.Reset();
        ApplyVehicleOccupancyState();
    }

    if (!bIsInVehicle && bWantsToSprint && !GetCharacterMovement()->IsCrouching() && CurrentStamina > 0.0f)
    {
        CurrentStamina = FMath::Max(0.0f, CurrentStamina - SprintDrainPerSecond * DeltaSeconds);
        if (CurrentStamina <= 0.0f)
        {
            bWantsToSprint = false;
            UpdateMovementSpeed();
        }
    }
    else if (!bWantsToSprint)
    {
        CurrentStamina = FMath::Min(MaxStamina, CurrentStamina + StaminaRecoveryPerSecond * DeltaSeconds);
    }
}

void AAccraStreetsCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    check(PlayerInputComponent);

    PlayerInputComponent->BindAxis(TEXT("MoveForward"), this, &AAccraStreetsCharacter::MoveForward);
    PlayerInputComponent->BindAxis(TEXT("MoveRight"), this, &AAccraStreetsCharacter::MoveRight);
    PlayerInputComponent->BindAxis(TEXT("Turn"), this, &APawn::AddControllerYawInput);
    PlayerInputComponent->BindAxis(TEXT("LookUp"), this, &APawn::AddControllerPitchInput);
    PlayerInputComponent->BindTouch(IE_Pressed, this, &AAccraStreetsCharacter::HandleTouchPressed);
    PlayerInputComponent->BindTouch(IE_Released, this, &AAccraStreetsCharacter::HandleTouchReleased);

    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Pressed, this, &AAccraStreetsCharacter::HandleJumpPressed);
    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Released, this, &AAccraStreetsCharacter::HandleJumpReleased);
    PlayerInputComponent->BindAction(TEXT("ExitVehicle"), IE_Pressed, this, &AAccraStreetsCharacter::ExitVehicle);
    PlayerInputComponent->BindAction(TEXT("Sprint"), IE_Pressed, this, &AAccraStreetsCharacter::StartSprint);
    PlayerInputComponent->BindAction(TEXT("Sprint"), IE_Released, this, &AAccraStreetsCharacter::StopSprint);
    PlayerInputComponent->BindAction(TEXT("Crouch"), IE_Pressed, this, &AAccraStreetsCharacter::ToggleCrouch);
    PlayerInputComponent->BindAction(TEXT("ToggleCamera"), IE_Pressed, this, &AAccraStreetsCharacter::ToggleCameraMode);
    PlayerInputComponent->BindAction(TEXT("Interact"), IE_Pressed, this, &AAccraStreetsCharacter::TryInteract);
    PlayerInputComponent->BindKey(EKeys::F, IE_Pressed, this, &AAccraStreetsCharacter::AttackNearestSpirit);
    PlayerInputComponent->BindKey(EKeys::G, IE_Pressed, this, &AAccraStreetsCharacter::BindNearestSpirit);
    PlayerInputComponent->BindKey(EKeys::Q, IE_Pressed, this, &AAccraStreetsCharacter::DodgeSpiritAttack);
    PlayerInputComponent->BindKey(EKeys::N, IE_Pressed, this, &AAccraStreetsCharacter::ToggleDistrictLighting);
    PlayerInputComponent->BindKey(EKeys::R, IE_Pressed, this, &AAccraStreetsCharacter::ToggleDistrictRain);
    PlayerInputComponent->BindKey(EKeys::One, IE_Pressed, this, &AAccraStreetsCharacter::SelectStreetwearAvatar);
    PlayerInputComponent->BindKey(EKeys::Two, IE_Pressed, this, &AAccraStreetsCharacter::SelectCampusAvatar);
    PlayerInputComponent->BindKey(EKeys::Three, IE_Pressed, this, &AAccraStreetsCharacter::SelectWorkshopAvatar);
    PlayerInputComponent->BindKey(EKeys::Four, IE_Pressed, this, &AAccraStreetsCharacter::SelectFootballAvatar);
}


void AAccraStreetsCharacter::HandleTouchPressed(ETouchIndex::Type FingerIndex, FVector Location)
{
    if (!GEngine || !GEngine->GameViewport) return;
    FVector2D ViewportSize(0.0f, 0.0f);
    GEngine->GameViewport->GetViewportSize(ViewportSize);
    if (ViewportSize.X <= 0.0f || ViewportSize.Y <= 0.0f) return;

    const float NormalizedY = Location.Y / ViewportSize.Y;
    const float MobileUI = FMath::Clamp(ViewportSize.Y / 720.0f, 1.0f, 1.65f);
    const float ActionPadWidth = FMath::Clamp(ViewportSize.Y * 0.23f, 180.0f, 280.0f);
    const float ActionPadLeft = ViewportSize.X - ActionPadWidth - 24.0f * MobileUI;
    const float ActionRow = (NormalizedY - 0.008f) / 0.058f;
    const int32 ActionIndex = FMath::FloorToInt(ActionRow);
    const float RowOffset = ActionRow - ActionIndex;
    // Match the visible HUD rectangles exactly; leave both virtual sticks free.
    if (Location.X < ActionPadLeft || ActionIndex < 0 || ActionIndex >= 9 || RowOffset > (FMath::Clamp(ViewportSize.Y * 0.05f, 40.0f, 62.0f) / ViewportSize.Y)) return;

    MobileActionTouchStarts.Add(static_cast<uint8>(FingerIndex), FVector2D(Location.X, Location.Y));
    if (ActionIndex == 4) HandleJumpPressed();
    else if (ActionIndex == 5) StartSprint();
}

void AAccraStreetsCharacter::HandleTouchReleased(ETouchIndex::Type FingerIndex, FVector Location)
{
    const uint8 TouchKey = static_cast<uint8>(FingerIndex);
    const FVector2D* Start = MobileActionTouchStarts.Find(TouchKey);
    if (!Start) return;
    const FVector2D StartPosition = *Start;
    const FVector2D End(Location.X, Location.Y);
    const float Travel = FVector2D::Distance(StartPosition, End);
    MobileActionTouchStarts.Remove(TouchKey);
    if (!GEngine || !GEngine->GameViewport) return;

    FVector2D ViewportSize(0.0f, 0.0f);
    GEngine->GameViewport->GetViewportSize(ViewportSize);
    if (ViewportSize.Y <= 0.0f) return;
    const float NormalizedY = StartPosition.Y / ViewportSize.Y;
    const float ActionRow = (NormalizedY - 0.008f) / 0.058f;
    const int32 ActionIndex = FMath::FloorToInt(ActionRow);
    const float RowOffset = ActionRow - ActionIndex;
    if (ActionIndex < 0 || ActionIndex >= 9 || RowOffset > (FMath::Clamp(ViewportSize.Y * 0.05f, 40.0f, 62.0f) / ViewportSize.Y)) return;
    if (ActionIndex == 4) { HandleJumpReleased(); return; }
    if (ActionIndex == 5) { StopSprint(); return; }
    if (Travel > 48.0f) return;

    switch (ActionIndex)
    {
        case 0: TryInteract(); break;
        case 1: AttackNearestSpirit(); break;
        case 2: BindNearestSpirit(); break;
        case 3: DodgeSpiritAttack(); break;
        case 6: ToggleDistrictLighting(); break;
        case 7: ToggleDistrictRain(); break;
        case 8: ToggleCameraMode(); break;
        default: break;
    }
}

void AAccraStreetsCharacter::MoveForward(float Value)
{
    if (bIsInVehicle || !Controller || FMath::IsNearlyZero(Value)) return;
    const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X), Value);
}

void AAccraStreetsCharacter::MoveRight(float Value)
{
    if (bIsInVehicle || !Controller || FMath::IsNearlyZero(Value)) return;
    const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y), Value);
}


void AAccraStreetsCharacter::AttackNearestSpirit()
{
    if (bIsInVehicle || CurrentStamina < 12.0f) return;
    AAccraFolkloreCreature* Target = nullptr;
    float BestDistance = 470.0f;
    for (TActorIterator<AAccraFolkloreCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsDefeated() || It->IsBound()) continue;
        const float Distance = FVector::Dist(GetActorLocation(), It->GetActorLocation());
        if (Distance < BestDistance) { BestDistance = Distance; Target = *It; }
    }
    if (!Target) { if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 1.2f, FColor::Silver, TEXT("No spirit in striking range")); return; }
    CurrentStamina -= 12.0f;
    const bool bDefeated = Target->ReceiveSpiritStrike(Target->GetSpiritName() == TEXT("Sasabonsam") ? 34.0f : Target->GetSpiritName() == TEXT("Adze") ? 38.0f : 20.0f, this);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 1.4f, bDefeated ? FColor::Green : FColor::Orange, bDefeated ? TEXT("SPIRIT CONQUERED · Essence released") : TEXT("Spirit struck"));
}

void AAccraStreetsCharacter::BindNearestSpirit()
{
    AAccraFolkloreCreature* Target = nullptr;
    float BestDistance = 430.0f;
    for (TActorIterator<AAccraFolkloreCreature> It(GetWorld()); It; ++It)
    {
        if (It->IsDefeated() || It->IsBound()) continue;
        const float Distance = FVector::Dist(GetActorLocation(), It->GetActorLocation());
        if (Distance < BestDistance) { BestDistance = Distance; Target = *It; }
    }
    if (Target && Target->TryBind(this))
    {
        if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.5f, FColor::Cyan, TEXT("SPIRIT BOUND · Your companion follows you"));
    }
    else if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 1.5f, FColor::Silver, TEXT("Weaken a spirit below 30% health before binding"));
}

void AAccraStreetsCharacter::DodgeSpiritAttack()
{
    if (bIsInVehicle || DodgeCooldown > 0.0f || CurrentStamina < 18.0f) return;
    CurrentStamina -= 18.0f;
    DodgeCooldown = 0.85f;
    DodgeInvulnerability = 0.42f;
    LaunchCharacter(GetActorForwardVector() * 620.0f + FVector(0.0f, 0.0f, 90.0f), true, true);
}

void AAccraStreetsCharacter::ReceiveFolkloreDamage(float Damage)
{
    if (DodgeInvulnerability > 0.0f || CurrentHealth <= 0.0f) return;
    CurrentHealth = FMath::Max(0.0f, CurrentHealth - Damage);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 1.3f, FColor::Red, FString::Printf(TEXT("HEALTH %.0f / %.0f"), CurrentHealth, MaxHealth));
    if (CurrentHealth <= 0.0f)
    {
        CurrentHealth = MaxHealth * 0.55f;
        CurrentStamina = MaxStamina;
        SetActorLocation(FVector(0.0f, -520.0f, 190.0f));
        if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 3.0f, FColor::Yellow, TEXT("You recovered at the neighbourhood"));
    }
}

void AAccraStreetsCharacter::AwardFolkloreDefeat(int32 XP)
{
    FolkloreXP += XP;
    ++DefeatedSpirits;
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.4f, FColor::Green, FString::Printf(TEXT("+%d XP · %d spirits conquered"), XP, DefeatedSpirits));
}


void AAccraStreetsCharacter::SelectStreetwearAvatar() { SetNativeAvatarPreset(0); }
void AAccraStreetsCharacter::SelectCampusAvatar() { SetNativeAvatarPreset(1); }
void AAccraStreetsCharacter::SelectWorkshopAvatar() { SetNativeAvatarPreset(2); }
void AAccraStreetsCharacter::SelectFootballAvatar() { SetNativeAvatarPreset(3); }

void AAccraStreetsCharacter::SetNativeAvatarPreset(int32 PresetIndex)
{
    static const TCHAR* AvatarPaths[] = {
        TEXT("/Game/Accra/Characters/Accra_Player_Streetwear_High.Accra_Player_Streetwear_High"),
        TEXT("/Game/Accra/Characters/Accra_Player_Campus_High.Accra_Player_Campus_High"),
        TEXT("/Game/Accra/Characters/Accra_Player_Workshop_High.Accra_Player_Workshop_High"),
        TEXT("/Game/Accra/Characters/Accra_Player_Football_High.Accra_Player_Football_High")
    };
    if (!PreviewAvatarMeshes.IsValidIndex(PresetIndex)) PreviewAvatarMeshes.SetNum(4);
    if (!PreviewAvatarMeshes[PresetIndex]) PreviewAvatarMeshes[PresetIndex] = LoadObject<USkeletalMesh>(nullptr, AvatarPaths[PresetIndex]);
    if (!PreviewAvatarMeshes[PresetIndex])
    {
        if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 1.8f, FColor::Silver, TEXT("Avatar preset not imported yet. Run the native preview setup script."));
        return;
    }
    PreviewAvatarIndex = PresetIndex;
    GetMesh()->SetSkeletalMesh(PreviewAvatarMeshes[PresetIndex]);
    GetMesh()->SetRelativeLocation(FVector(0.0f, 0.0f, -92.0f));
    PreviewTorso->SetHiddenInGame(true); PreviewHead->SetHiddenInGame(true);
    PreviewLeftArm->SetHiddenInGame(true); PreviewRightArm->SetHiddenInGame(true);
    PreviewLeftLeg->SetHiddenInGame(true); PreviewRightLeg->SetHiddenInGame(true);
    static const TCHAR* Names[] = { TEXT("Streetwear"), TEXT("Campus"), TEXT("Workshop"), TEXT("Football") };
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.0f, FColor::Green, FString::Printf(TEXT("AVATAR · %s"), Names[PresetIndex]));
}
void AAccraStreetsCharacter::ToggleDistrictRain()
{
    for (TActorIterator<AAccraStreetsPreviewWorld> It(GetWorld()); It; ++It) { It->ToggleRain(); break; }
}

void AAccraStreetsCharacter::ToggleDistrictLighting()
{
    for (TActorIterator<AAccraStreetsPreviewWorld> It(GetWorld()); It; ++It) { It->ToggleDayNight(); break; }
}

FText AAccraStreetsCharacter::GetNativeInteractionPrompt() const
{
    return Interaction ? Interaction->GetCurrentPrompt() : FText::GetEmpty();
}

void AAccraStreetsCharacter::AcceptCourierParcel()
{
    if (bHasCourierParcel) { if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.0f, FColor::Yellow, TEXT("You already carry the parcel. Find the trotro stop.")); return; }
    bHasCourierParcel = true;
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 3.0f, FColor::Green, TEXT("COURIER JOB ACCEPTED · Deliver the parcel to the trotro stop for ₵20 + 60 XP."));
}

void AAccraStreetsCharacter::DeliverCourierParcel()
{
    if (!bHasCourierParcel) { if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.0f, FColor::Silver, TEXT("No parcel to deliver. Find the market courier first.")); return; }
    bHasCourierParcel = false;
    NativeCash += 20;
    FolkloreXP += 60;
    CurrentStamina = FMath::Min(MaxStamina, CurrentStamina + 25.0f);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 3.0f, FColor::Green, TEXT("PARCEL DELIVERED · +₵20 · +60 XP · +25 stamina"));
}

void AAccraStreetsCharacter::CollectSpiritEssence()
{
    ++SpiritEssence;
    CurrentHealth = FMath::Min(MaxHealth, CurrentHealth + 12.0f);
    CurrentStamina = FMath::Min(MaxStamina, CurrentStamina + 35.0f);
    if (GEngine) GEngine->AddOnScreenDebugMessage(-1, 2.0f, FColor::Cyan, TEXT("SPIRIT ESSENCE +1 · Health and stamina restored"));
}

void AAccraStreetsCharacter::AwardBoundSpirit(AAccraFolkloreCreature* Spirit)
{
    if (Spirit && !BoundSpirits.Contains(Spirit)) BoundSpirits.Add(Spirit);
}

void AAccraStreetsCharacter::StartSprint()
{
    if (bIsInVehicle || CurrentStamina < MinimumSprintStamina || GetCharacterMovement()->IsCrouching()) return;
    bWantsToSprint = true;
    UpdateMovementSpeed();
    if (!HasAuthority()) ServerSetSprinting(true);
}

void AAccraStreetsCharacter::StopSprint()
{
    bWantsToSprint = false;
    UpdateMovementSpeed();
    if (!HasAuthority()) ServerSetSprinting(false);
}

void AAccraStreetsCharacter::ServerSetSprinting_Implementation(bool bNewSprinting)
{
    bWantsToSprint = bNewSprinting
        && CurrentStamina >= MinimumSprintStamina
        && !GetCharacterMovement()->IsCrouching();
    UpdateMovementSpeed();
}

void AAccraStreetsCharacter::OnRep_SprintState()
{
    UpdateMovementSpeed();
}

void AAccraStreetsCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AAccraStreetsCharacter, bWantsToSprint);
    DOREPLIFETIME(AAccraStreetsCharacter, bIsInVehicle);
    DOREPLIFETIME_CONDITION(AAccraStreetsCharacter, CurrentStamina, COND_OwnerOnly);
}

void AAccraStreetsCharacter::ToggleCrouch()
{
    if (bIsInVehicle) return;
    if (GetCharacterMovement()->IsCrouching())
    {
        UnCrouch();
    }
    else
    {
        StopSprint();
        Crouch();
    }
    UpdateMovementSpeed();
}

void AAccraStreetsCharacter::UpdateMovementSpeed()
{
    if (GetCharacterMovement()->IsCrouching())
    {
        GetCharacterMovement()->MaxWalkSpeed = CrouchSpeed;
    }
    else
    {
        GetCharacterMovement()->MaxWalkSpeed = IsSprinting() ? SprintSpeed : WalkSpeed;
    }
}

void AAccraStreetsCharacter::ToggleCameraMode()
{
    bIsFirstPerson = !bIsFirstPerson;
    CameraBoom->TargetArmLength = bIsFirstPerson ? 0.0f : ThirdPersonArmLength;
    CameraBoom->SocketOffset = bIsFirstPerson
        ? FirstPersonOffset
        : FVector(0.0f, 65.0f, 65.0f);
}

void AAccraStreetsCharacter::TryInteract()
{
    if (Interaction)
    {
        Interaction->TryInteract();
    }
}

void AAccraStreetsCharacter::HandleJumpPressed()
{
    if (!bIsInVehicle) Jump();
}

void AAccraStreetsCharacter::HandleJumpReleased()
{
    if (!bIsInVehicle) StopJumping();
}

bool AAccraStreetsCharacter::EnterVehicle(AActor* Vehicle, USceneComponent* SeatPoint, USceneComponent* ExitPoint)
{
    if (!HasAuthority() || bIsInVehicle || !IsValid(Vehicle) || !IsValid(SeatPoint) || !IsValid(ExitPoint))
    {
        return false;
    }

    StopSprint();
    UnCrouch();
    GetCharacterMovement()->StopMovementImmediately();
    GetCharacterMovement()->DisableMovement();

    CurrentVehicle = Vehicle;
    CurrentVehicleExitPoint = ExitPoint;
    bIsInVehicle = true;

    const bool bAttached = AttachToComponent(
        SeatPoint, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
    if (!bAttached)
    {
        bIsInVehicle = false;
        CurrentVehicle.Reset();
        CurrentVehicleExitPoint.Reset();
        ApplyVehicleOccupancyState();
        return false;
    }

    SetActorRelativeLocation(FVector::ZeroVector);
    SetActorRelativeRotation(FRotator::ZeroRotator);
    ApplyVehicleOccupancyState();
    ForceNetUpdate();
    return true;
}

void AAccraStreetsCharacter::ExitVehicle()
{
    if (!bIsInVehicle) return;
    if (!HasAuthority())
    {
        ServerExitVehicle();
        return;
    }

    AActor* Vehicle = CurrentVehicle.Get();
    USceneComponent* ExitPoint = CurrentVehicleExitPoint.Get();
    FTransform ExitTransform = ExitPoint
        ? ExitPoint->GetComponentTransform()
        : (Vehicle ? Vehicle->GetActorTransform() : GetActorTransform());

    if (Vehicle)
    {
        if (AAccraRideableVehicle* Rideable = Cast<AAccraRideableVehicle>(Vehicle))
        {
            Rideable->ReleaseOccupant(this);
        }
    }

    DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
    const FVector DesiredLocation = ExitTransform.GetLocation() + FVector(0.0f, 0.0f, 12.0f);
    const FRotator DesiredRotation(0.0f, ExitTransform.Rotator().Yaw, 0.0f);

    SetActorEnableCollision(true);
    FHitResult Hit;
    const bool bPlaced = SetActorLocationAndRotation(
        DesiredLocation, DesiredRotation, true, &Hit, ETeleportType::TeleportPhysics);

    if (!bPlaced && Vehicle)
    {
        const FVector Fallback = Vehicle->GetActorLocation()
            + Vehicle->GetActorRightVector() * 220.0f
            + FVector(0.0f, 0.0f, 110.0f);
        SetActorLocation(Fallback, false, nullptr, ETeleportType::TeleportPhysics);
    }

    CurrentVehicle.Reset();
    CurrentVehicleExitPoint.Reset();
    bIsInVehicle = false;
    ApplyVehicleOccupancyState();
    ForceNetUpdate();
}

void AAccraStreetsCharacter::ServerExitVehicle_Implementation()
{
    ExitVehicle();
}

void AAccraStreetsCharacter::OnRep_IsInVehicle()
{
    ApplyVehicleOccupancyState();
}

void AAccraStreetsCharacter::ApplyVehicleOccupancyState()
{
    if (bIsInVehicle)
    {
        GetCharacterMovement()->StopMovementImmediately();
        GetCharacterMovement()->DisableMovement();
        SetActorEnableCollision(false);
    }
    else
    {
        SetActorEnableCollision(true);
        GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        UpdateMovementSpeed();
    }
}
