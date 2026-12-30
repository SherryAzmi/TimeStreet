#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "TSGameMode.generated.h"

UENUM(BlueprintType)
enum class ETSRoundState : uint8 { Waiting, Running, Won, Failed, GameOver };

UENUM(BlueprintType)
enum class ETSEnding : uint8 { None, FatherHit, SavedAtCost, SavedClean };

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTSOnRoundStateChanged, ETSRoundState, NewState);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTSOnEndingReached, ETSEnding, Ending);

UCLASS()
class SHAHRAT_API ATSGameMode : public AGameModeBase
{
	GENERATED_BODY()
private:
	bool bTock = false;
public:
	ATSGameMode();
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Round") float RoundSeconds = 60.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Round") int32 MaxAttempts = 3;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Round") bool bAutoStartRound = true;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Round") float RestartDelay = 6.f;
	float FailT = -1.f;
	bool bRewinding = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Round") TArray<FText> Hints;
	UPROPERTY(BlueprintAssignable) FTSOnRoundStateChanged OnRoundStateChanged;
	UPROPERTY(BlueprintAssignable) FTSOnEndingReached OnEndingReached;

	UFUNCTION(BlueprintCallable) void StartRound();
	UFUNCTION(BlueprintCallable) void WinRound(bool bClean);
	UFUNCTION(BlueprintCallable) void FailRound(FText Reason);

	UFUNCTION(BlueprintPure) float GetTimeLeft() const { return TimeLeft; }
	UFUNCTION(BlueprintPure) float GetElapsed() const { return RoundSeconds - TimeLeft; }
	UFUNCTION(BlueprintPure) ETSRoundState GetRoundState() const { return RoundState; }
	UFUNCTION(BlueprintPure) int32 GetAttemptNumber() const;
	UFUNCTION(BlueprintPure) FText GetCurrentHint() const;
	UFUNCTION(BlueprintPure) FText GetCenterMessage() const { return CenterMessage; }
	UFUNCTION(BlueprintPure) ETSEnding GetEnding() const { return Ending; }
	UFUNCTION(BlueprintCallable) void ReloadLevel();

	/** True while the player is talking: the clock waits. */
	bool bClockHeld = false;

	virtual void BeginPlay() override;
	/** Every film sound, loaded before anything happens: the crash must not make the picture stop. */
	UPROPERTY() TArray<class USoundBase*> FilmSounds;
	UPROPERTY() TArray<UObject*> FilmCast;
	virtual void Tick(float DT) override;
private:
	ETSRoundState RoundState = ETSRoundState::Waiting;
	ETSEnding Ending = ETSEnding::None;
	float TimeLeft = 60.f;
	FText CenterMessage;
	FTimerHandle RestartTimer;
	float TickAcc = 0.f;
	UPROPERTY() class UAudioComponent* Beat = nullptr;
	void SetState(ETSRoundState S);
	void BeginIntro();
	void PlayEnding();
};
