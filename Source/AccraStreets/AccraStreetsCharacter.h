#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AccraStreetsCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;

UCLASS()
class ACCRASTREETS_API AAccraStreetsCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AAccraStreetsCharacter();

protected:
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

    void MoveForward(float Value);
    void MoveRight(float Value);
    void StartSprint();
    void StopSprint();
    void ToggleCameraMode();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<USpringArmComponent> CameraBoom;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<UCameraComponent> FollowCamera;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement")
    float WalkSpeed = 500.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Movement")
    float SprintSpeed = 800.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Camera")
    float ThirdPersonArmLength = 320.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Camera")
    FVector FirstPersonOffset = FVector(12.0f, 0.0f, 68.0f);

    bool bIsFirstPerson = false;
};
