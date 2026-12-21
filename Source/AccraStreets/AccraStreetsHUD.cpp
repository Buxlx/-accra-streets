#include "AccraStreetsHUD.h"
#include "AccraStreetsCharacter.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "CanvasItem.h"
#include "HAL/PlatformMisc.h"

void AAccraStreetsHUD::DrawLabel(float X, float Y, const FString& Text, const FLinearColor& Color, float Scale)
{
    if (!Canvas || !GEngine) return;
    FCanvasTextItem Item(FVector2D(X, Y), FText::FromString(Text), GEngine->GetMediumFont(), Color);
    Item.Scale = FVector2D(Scale, Scale);
    Item.bOutlined = true;
    Item.OutlineColor = FLinearColor(0.0f, 0.0f, 0.0f, 0.85f);
    Canvas->DrawItem(Item);
}

void AAccraStreetsHUD::DrawBar(float X, float Y, float Width, float Height, float Fraction, const FLinearColor& Fill, const FString& Label)
{
    if (!Canvas) return;
    Canvas->DrawRect(FLinearColor(0.025f, 0.045f, 0.05f, 0.88f), X, Y, Width, Height);
    Canvas->DrawRect(Fill, X + 2.0f, Y + 2.0f, (Width - 4.0f) * FMath::Clamp(Fraction, 0.0f, 1.0f), Height - 4.0f);
    DrawLabel(X, Y - 19.0f, Label, FLinearColor::White, 0.72f);
}

void AAccraStreetsHUD::DrawHUD()
{
    Super::DrawHUD();
    const AAccraStreetsCharacter* Player = Cast<AAccraStreetsCharacter>(GetOwningPawn());
    if (!Player || !Canvas) return;

    const float W = Canvas->ClipX;
    const float H = Canvas->ClipY;
    const bool bMobile = FPlatformMisc::GetPlatformName().Equals(TEXT("Android"), ESearchCase::IgnoreCase);
    // Canvas uses physical render pixels on many Android devices. Scale the
    // entire HUD with viewport height so labels and hit targets stay finger-sized.
    const float UI = bMobile ? FMath::Clamp(H / 720.0f, 1.0f, 1.65f) : 1.0f;

    DrawLabel(24.0f * UI, 22.0f * UI, TEXT("ACCRA STREETS  /  COASTAL DISTRICT"), FLinearColor(1.0f, 0.78f, 0.48f), 0.92f * UI);
    DrawLabel(24.0f * UI, 48.0f * UI, FString::Printf(TEXT("₵%d   XP %d   ESSENCE %d   ALLIES %d"), Player->GetNativeCash(), Player->GetNativeXP(), Player->GetSpiritEssenceCount(), Player->GetBoundSpiritCount()), FLinearColor(0.88f, 0.91f, 0.88f), 0.76f * UI);

    const float Left = 26.0f * UI;
    const float Bottom = H - 88.0f * UI;
    DrawBar(Left, Bottom, 224.0f * UI, 13.0f * UI, Player->GetHealthFraction(), FLinearColor(0.78f, 0.20f, 0.17f), FString::Printf(TEXT("HEALTH  %.0f"), Player->GetHealthValue()));
    DrawBar(Left, Bottom + 30.0f * UI, 224.0f * UI, 10.0f * UI, Player->GetStaminaFractionNative(), FLinearColor(0.88f, 0.66f, 0.27f), TEXT("STAMINA"));

    const FString Objective = Player->HasCourierParcel() ? TEXT("COURIER JOB  /  DELIVER THE PARCEL AT THE TROTRO STOP") : TEXT("NEIGHBOURHOOD  /  FIND A MARKET COURIER");
    DrawLabel(26.0f * UI, H - 25.0f * UI, Objective, FLinearColor(1.0f, 0.82f, 0.56f), 0.78f * UI);

    const FString Prompt = Player->GetNativeInteractionPrompt().ToString();
    if (!Prompt.IsEmpty()) DrawLabel(W * 0.5f - 55.0f * UI, H * 0.72f, TEXT("E  /  ") + Prompt, FLinearColor(1.0f, 0.88f, 0.64f), 0.92f * UI);

    Canvas->DrawRect(FLinearColor(1.0f, 1.0f, 1.0f, 0.72f), W * 0.5f - 3.0f * UI, H * 0.5f, 6.0f * UI, 1.0f * UI);
    Canvas->DrawRect(FLinearColor(1.0f, 1.0f, 1.0f, 0.72f), W * 0.5f, H * 0.5f - 3.0f * UI, 1.0f * UI, 6.0f * UI);

    if (bMobile)
    {
        const float PadWidth = FMath::Clamp(H * 0.23f, 180.0f, 280.0f);
        const float PadHeight = FMath::Clamp(H * 0.05f, 40.0f, 62.0f);
        const float PadX = W - PadWidth - 24.0f * UI;
        const TCHAR* Labels[] = { TEXT("E  INTERACT"), TEXT("F  STRIKE"), TEXT("G  BIND"), TEXT("Q  DODGE"), TEXT("SPACE  JUMP"), TEXT("SHIFT  SPRINT"), TEXT("N  NIGHT"), TEXT("R  RAIN"), TEXT("V  CAMERA") };
        const FLinearColor PadFill(0.035f, 0.075f, 0.075f, 0.82f);
        for (int32 Index = 0; Index < 9; ++Index)
        {
            const float PadY = H * (0.008f + Index * 0.058f);
            Canvas->DrawRect(PadFill, PadX, PadY, PadWidth, PadHeight);
            Canvas->DrawRect(FLinearColor(0.92f, 0.68f, 0.38f, 0.95f), PadX, PadY, 4.0f * UI, PadHeight);
            DrawLabel(PadX + 16.0f * UI, PadY + PadHeight * 0.27f, Labels[Index], FLinearColor::White, 0.78f * UI);
        }
    }
    else
    {
        DrawLabel(W - 250.0f, H - 34.0f, TEXT("N  NIGHT  ·  R  RAIN  ·  F  STRIKE  ·  G  BIND"), FLinearColor(0.75f, 0.82f, 0.79f), 0.62f);
    }
}
