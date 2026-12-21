#include "AccraSaveGameLibrary.h"

#include "AccraPlayerSaveGame.h"
#include "Kismet/GameplayStatics.h"

UAccraPlayerSaveGame* UAccraSaveGameLibrary::LoadOrCreatePlayerSave(const FString& SlotName, int32 UserIndex)
{
    const FString SafeSlotName = SlotName.IsEmpty() ? TEXT("AccraStreets_Player_0") : SlotName;

    if (UGameplayStatics::DoesSaveGameExist(SafeSlotName, UserIndex))
    {
        USaveGame* Loaded = UGameplayStatics::LoadGameFromSlot(SafeSlotName, UserIndex);
        if (UAccraPlayerSaveGame* PlayerSave = Cast<UAccraPlayerSaveGame>(Loaded))
        {
            // Future schema versions should add explicit migration steps here.
            if (PlayerSave->SchemaVersion <= 0)
            {
                PlayerSave->SchemaVersion = 1;
            }
            return PlayerSave;
        }
    }

    UAccraPlayerSaveGame* NewSave = Cast<UAccraPlayerSaveGame>(
        UGameplayStatics::CreateSaveGameObject(UAccraPlayerSaveGame::StaticClass()));
    if (NewSave)
    {
        NewSave->SchemaVersion = 1;
        NewSave->DisplayName = TEXT("New Player");
        UGameplayStatics::SaveGameToSlot(NewSave, SafeSlotName, UserIndex);
    }
    return NewSave;
}

bool UAccraSaveGameLibrary::SavePlayerData(UAccraPlayerSaveGame* SaveData, const FString& SlotName, int32 UserIndex)
{
    if (!IsValid(SaveData))
    {
        return false;
    }

    const FString SafeSlotName = SlotName.IsEmpty() ? TEXT("AccraStreets_Player_0") : SlotName;
    SaveData->SchemaVersion = FMath::Max(1, SaveData->SchemaVersion);
    return UGameplayStatics::SaveGameToSlot(SaveData, SafeSlotName, UserIndex);
}
