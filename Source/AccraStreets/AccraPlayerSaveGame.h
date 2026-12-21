#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "AccraPlayerSaveGame.generated.h"

USTRUCT(BlueprintType)
struct FAccraSavedInventoryEntry
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame)
    FName ItemId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame)
    int32 Quantity = 1;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame)
    float Durability = 1.0f;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame)
    FString MetadataJson;
};

UCLASS()
class ACCRASTREETS_API UAccraPlayerSaveGame : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Save")
    int32 SchemaVersion = 1;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Player")
    FString PlayerId;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Player")
    FString DisplayName;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Player")
    int32 Level = 1;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Player")
    int64 Experience = 0;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Player")
    int32 Reputation = 0;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Avatar")
    FString ActiveAvatarPresetId;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Avatar")
    FString AvatarCustomisationJson;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Inventory")
    TArray<FAccraSavedInventoryEntry> Inventory;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Progress")
    TArray<FString> CompletedMissionIds;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Progress")
    TArray<FString> DiscoveredEventIds;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Progress")
    TArray<FString> DiscoveredLandmarkIds;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Relationships")
    TMap<FString, int32> NpcTrustById;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Vehicles")
    TArray<FString> OwnedVehicleIds;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Settings")
    bool bPreferFirstPerson = false;
};
