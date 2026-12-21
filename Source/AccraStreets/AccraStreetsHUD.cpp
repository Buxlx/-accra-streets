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
    DrawLabel(24.0f, 22.0f, TEXT("ACCRA STREETS  /  COASTAL DISTRICT"), FLinearColor(1.0f, 0.78f, 0.48f), 0.92f);
    DrawLabel(24.0f, 48.0f, FString::Printf(TEXT("₵%d   XP %d   ESSENCE %d   ALLIES %d"), Player->GetNativeCash(), Player->GetNativeXP(), Player->GetSpiritEssenceCount(), Player->GetBoundSpiritCount()), FLinearColor(0.88f, 0.91f, 0.88f), 0.76f);

    const float Left = 26.0f;
    const float Bottom = H - 88.0f;
    DrawBar(Left, Bottom, 224.0f, 13.0f, Player->GetHealthFraction(), FLinearColor(0.78f, 0.20f, 0.17f), FString::Printf(TEXT("HEALTH  %.0f"), Player->GetHealthValue()));
    DrawBar(Left, Bottom + 30.0f, 224.0f, 10.0f, Player->GetStaminaFractionNative(), FLinearColor(0.88f, 0.66f, 0.27f), TEXT("STAMINA"));

    const FString Objective = Player->HasCourierParcel() ? TEXT("COURIER JOB  /  DELIVER THE PARCEL AT THE TROTRO STOP") : TEXT("NEIGHBOURHOOD  /  FIND A MARKET COURIER");
    DrawLabel(26.0f, H - 25.0f, Objective, FLinearColor(1.0f, 0.82f, 0.56f), 0.78f);

    const FString Prompt = Player->GetNativeInteractionPrompt().ToString();
    if (!Prompt.IsEmpty()) DrawLabel(W * 0.5f - 55.0f, H * 0.72f, TEXT("E  /  ") + Prompt, FLinearColor(1.0f, 0.88f, 0.64f), 0.92f);

    Canvas->DrawRect(FLinearColor(1.0f, 1.0f, 1.0f, 0.72f), W * 0.5f - 3.0f, H * 0.5f, 6.0f, 1.0f);
    Canvas->DrawRect(FLinearColor(1.0f, 1.0f, 1.0f, 0.72f), W * 0.5f, H * 0.5f - 3.0f, 1.0f, 6.0f);
    if (FPlatformMisc::GetPlatformName().Equals(TEXT("Android"), ESearchCase::IgnoreCase))
    {
        const float PadX = W - 132.0f;
        const float PadWidth = 112.0f;
        const float PadHeight = FMath::Max(38.0f, H * 0.075f);
        const TCHAR* Labels[] = { TEXT("E  INTERACT"), TEXT("F  STRIKE"), TEXT("G  BIND"), TEXT("Q  DODGE"), TEXT("SPACE  JUMP"), TEXT("SHIFT  SPRINT") };
        const FLinearColor PadFill(0.035f, 0.075f, 0.075f, 0.78f);
        for (int32 Index = 0; Index < 6; ++Index)
        {
            const float PadY = H * (0.012f + Index * 0.088f);
            Canvas->DrawRect(PadFill, PadX, PadY, PadWidth, PadHeight);
            Canvas->DrawRect(FLinearColor(0.92f, 0.68f, 0.38f, 0.95f), PadX, PadY, 3.0f, PadHeight);
            DrawLabel(PadX + 12.0f, PadY + PadHeight * 0.32f, Labels[Index], FLinearColor::White, 0.72f);
        }
        DrawLabel(24.0f, H * 0.58f, TEXT("LEFT STICK  MOVE     RIGHT STICK  LOOK"), FLinearColor(0.86f, 0.9f, 0.86f), 0.62f);
    }
    else
    {
        DrawLabel(W - 250.0f, H - 34.0f, TEXT("N  NIGHT  ·  R  RAIN  ·  F  STRIKE  ·  G  BIND"), FLinearColor(0.75f, 0.82f, 0.79f), 0.62f);
    }
}
