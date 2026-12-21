#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "AccraSaveGameLibrary.generated.h"

class UAccraPlayerSaveGame;

UCLASS()
class ACCRASTREETS_API UAccraSaveGameLibrary : public UBlueprintFunctionLibrary
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category="Accra Streets|Save")
    static UAccraPlayerSaveGame* LoadOrCreatePlayerSave(const FString& SlotName, int32 UserIndex = 0);

    UFUNCTION(BlueprintCallable, Category="Accra Streets|Save")
    static bool SavePlayerData(UAccraPlayerSaveGame* SaveData, const FString& SlotName, int32 UserIndex = 0);
};
