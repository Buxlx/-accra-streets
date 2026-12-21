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
class AExponentialHeightFog;
class UInstancedStaticMeshComponent;

UCLASS()
class ACCRASTREETS_API AAccraStreetsPreviewWorld : public AActor
{
    GENERATED_BODY()

public:
    AAccraStreetsPreviewWorld();
    void ToggleDayNight();
    void ToggleRain();
    virtual void Tick(float DeltaSeconds) override;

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
    TObjectPtr<AExponentialHeightFog> WeatherFog;
    UPROPERTY()
    TObjectPtr<UInstancedStaticMeshComponent> RainInstances;
    UPROPERTY()
    TArray<TObjectPtr<APointLight>> StreetGlows;

    bool bNight = false;
    bool bRaining = false;
    TArray<FVector> RainDropLocations;

    UStaticMeshComponent* AddBlock(const FVector& Location, const FVector& Scale, const FLinearColor& Color, bool bCollision = true);
    void AddWindow(const FVector& Location, const FVector& Scale, const FLinearColor& Color);
    void AddBuilding(float X, float Y, float Width, float Depth, float Height, const FLinearColor& Facade, const FString& Sign);
    void AddPalm(float X, float Y, float Height);
    void AddStreetLight(float X, float Y);
    void AddVehicle(float X, float Y, const FLinearColor& Paint);
    void AddSign(float X, float Y, float Z, const FString& Text, const FColor& Color);
    void BuildStreet();
    void BuildLighting();
    void BuildRain();
};
