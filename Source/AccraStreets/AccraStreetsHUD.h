#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "AccraStreetsHUD.generated.h"

UCLASS()
class ACCRASTREETS_API AAccraStreetsHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
private:
    void DrawBar(float X, float Y, float Width, float Height, float Fraction, const FLinearColor& Fill, const FString& Label);
    void DrawLabel(float X, float Y, const FString& Text, const FLinearColor& Color, float Scale = 1.0f);
};
