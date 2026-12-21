#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AccraStreetsPreviewWorld.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UMaterialInterface;
class UTextRenderComponent;
class USceneComponent;
class ADirectionalLight;
class ASkyLight;
class APointLight;

UCLASS()
class ACCRASTREETS_API AAccraStreetsPreviewWorld : public AActor
{
    GENERATED_BODY()

public:
    AAccraStreetsPreviewWorld();
    void ToggleDayNight();

protected:
    virtual void BeginPlay() override;

private:
    UPROPERTY()
    TObjectPtr<USceneComponent> SceneRoot;
    UPROPERTY()
    TObjectPtr<UStaticMesh> CubeMesh;
    UPROPERTY()
    TObjectPtr<UStaticMesh> CylinderMesh;
    UPROPERTY()
    TObjectPtr<UStaticMesh> SphereMesh;
    UPROPERTY()
    TObjectPtr<UStaticMesh> ConeMesh;
    UPROPERTY()
    TObjectPtr<UMaterialInterface> BaseMaterial;
    UPROPERTY()
    TObjectPtr<ADirectionalLight> SunLight;
    UPROPERTY()
    TObjectPtr<ASkyLight> AmbientLight;
    UPROPERTY()
    TArray<TObjectPtr<APointLight>> StreetGlows;

    bool bNight = false;

    UStaticMeshComponent* AddBlock(const FVector& Location, const FVector& Scale, const FLinearColor& Color, bool bCollision = true);
    void AddWindow(const FVector& Location, const FVector& Scale, const FLinearColor& Color);
    void AddBuilding(float X, float Y, float Width, float Depth, float Height, const FLinearColor& Facade, const FString& Sign);
    void AddPalm(float X, float Y, float Height);
    void AddStreetLight(float X, float Y);
    void AddVehicle(float X, float Y, const FLinearColor& Paint);
    void AddSign(float X, float Y, float Z, const FString& Text, const FColor& Color);
    void BuildStreet();
    void BuildLighting();
};
