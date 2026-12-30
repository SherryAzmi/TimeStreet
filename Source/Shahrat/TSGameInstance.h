#pragma once
#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "TSGameInstance.generated.h"

UCLASS()
class SHAHRAT_API UTSGameInstance : public UGameInstance
{
	GENERATED_BODY()
public:
	UPROPERTY(BlueprintReadOnly, Category = "TimeStreet") int32 AttemptsUsed = 0;
	UPROPERTY(BlueprintReadOnly, Category = "TimeStreet") int32 HintsUnlocked = 0;
	UPROPERTY(BlueprintReadOnly, Category = "TimeStreet") int32 BestEnding = 0;
	/** The player told Dad "I love you" in this game. */
	UPROPERTY(BlueprintReadWrite, Category = "TimeStreet") bool bToldLove = false;
	UPROPERTY(BlueprintReadWrite, Category = "TimeStreet") float MouseSensitivity = 1.f;
	UPROPERTY(BlueprintReadWrite, Category = "TimeStreet") bool bSubtitles = true;
	UPROPERTY(BlueprintReadWrite, Category = "TimeStreet") float MasterVolume = 1.f;
	UPROPERTY(BlueprintReadWrite, Category = "TimeStreet") float MusicVolume = 0.8f;
	UPROPERTY(BlueprintReadWrite, Category = "TimeStreet") float EffectsVolume = 1.f;
	/** Pushes the three volumes to the sound classes of the given world. */
	UFUNCTION(BlueprintCallable, Category = "TimeStreet") void ApplyAudio(UObject* AudioContext);

	virtual void Init() override;
	UFUNCTION(BlueprintCallable, Category = "TimeStreet") void ResetProgress();
	UFUNCTION(BlueprintCallable, Category = "TimeStreet") void SaveProgress();
	UFUNCTION(BlueprintCallable, Category = "TimeStreet") void LoadProgress();
};
