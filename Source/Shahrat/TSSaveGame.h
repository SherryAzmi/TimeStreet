#pragma once
#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "TSSaveGame.generated.h"

UCLASS()
class SHAHRAT_API UTSSaveGame : public USaveGame
{
	GENERATED_BODY()
public:
	UPROPERTY() int32 AttemptsUsed = 0;
	UPROPERTY() int32 HintsUnlocked = 0;
	UPROPERTY() int32 BestEnding = 0; // 0 none, 1 father hit, 2 saved at a cost, 3 clean
	UPROPERTY() float MouseSensitivity = 1.f;
	UPROPERTY() bool bSubtitles = true;
	UPROPERTY() float MasterVolume = 1.f;
	UPROPERTY() float MusicVolume = 0.8f;
	UPROPERTY() float EffectsVolume = 1.f;
};
