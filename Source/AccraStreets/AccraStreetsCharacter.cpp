#include "AccraStreetsCharacter.h"
#include "AccraAvatarVariationComponent.h"
#include "AccraFootstepSurfaceComponent.h"
#include "AccraInteractionComponent.h"

#include "Camera/CameraComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Components/CapsuleComponent.h"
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

    CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
    CameraBoom->SetupAttachment(RootComponent);
    CameraBoom->TargetArmLength = ThirdPersonArmLength;
    CameraBoom->bUsePawnControlRotation = true;
    CameraBoom->SocketOffset = FVector(0.0f, 65.0f, 65.0f);

    FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
    FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
    FollowCamera->bUsePawnControlRotation = false;
}

void AAccraStreetsCharacter::BeginPlay()
{
    Super::BeginPlay();
    CurrentStamina = MaxStamina;
    UpdateMovementSpeed();
}

void AAccraStreetsCharacter::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (!HasAuthority()) return;

    if (bWantsToSprint && !GetCharacterMovement()->IsCrouching() && CurrentStamina > 0.0f)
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

    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Pressed, this, &ACharacter::Jump);
    PlayerInputComponent->BindAction(TEXT("Jump"), IE_Released, this, &ACharacter::StopJumping);
    PlayerInputComponent->BindAction(TEXT("Sprint"), IE_Pressed, this, &AAccraStreetsCharacter::StartSprint);
    PlayerInputComponent->BindAction(TEXT("Sprint"), IE_Released, this, &AAccraStreetsCharacter::StopSprint);
    PlayerInputComponent->BindAction(TEXT("Crouch"), IE_Pressed, this, &AAccraStreetsCharacter::ToggleCrouch);
    PlayerInputComponent->BindAction(TEXT("ToggleCamera"), IE_Pressed, this, &AAccraStreetsCharacter::ToggleCameraMode);
    PlayerInputComponent->BindAction(TEXT("Interact"), IE_Pressed, this, &AAccraStreetsCharacter::TryInteract);
}

void AAccraStreetsCharacter::MoveForward(float Value)
{
    if (!Controller || FMath::IsNearlyZero(Value)) return;
    const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::X), Value);
}

void AAccraStreetsCharacter::MoveRight(float Value)
{
    if (!Controller || FMath::IsNearlyZero(Value)) return;
    const FRotator YawRotation(0.0f, Controller->GetControlRotation().Yaw, 0.0f);
    AddMovementInput(FRotationMatrix(YawRotation).GetUnitAxis(EAxis::Y), Value);
}

void AAccraStreetsCharacter::StartSprint()
{
    if (CurrentStamina < MinimumSprintStamina || GetCharacterMovement()->IsCrouching()) return;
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
    DOREPLIFETIME_CONDITION(AAccraStreetsCharacter, CurrentStamina, COND_OwnerOnly);
}

void AAccraStreetsCharacter::ToggleCrouch()
{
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
