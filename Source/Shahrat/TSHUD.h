#pragma once
#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "TSHUD.generated.h"

class UTSHUDWidget;
class UTSMenuWidget;

/** Owns the UMG widgets and decides what is on screen. DrawHUD runs even while paused. */
UCLASS()
class SHAHRAT_API ATSHUD : public AHUD
{
	GENERATED_BODY()
public:
	/** Restarting from the pause menu costs an attempt, so the 3-attempt rule holds. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "TimeStreet") bool bRestartCountsAsFailure = true;

	virtual void BeginPlay() override;
	virtual void DrawHUD() override;

	UFUNCTION(BlueprintCallable) void SetPaused(bool bPause);
	UFUNCTION(BlueprintCallable) void RestartAttempt();
	UFUNCTION(BlueprintCallable) void StartNewGame();
	UFUNCTION(BlueprintCallable) void ContinueGame();
	UFUNCTION(BlueprintCallable) void QuitGame();
	UFUNCTION(BlueprintCallable) void GoToMainMenu();
	UFUNCTION(BlueprintCallable) void PlayAgain();

protected:
	UPROPERTY() UTSHUDWidget* HUDWidget = nullptr;
	UPROPERTY() UTSMenuWidget* Menu = nullptr;
	bool bPaused = false;
	bool bEndingShown = false;
	bool bPrevPause = false, bPrevP = false, bPrevM = false, bPrevR = false;

	void CreateMenu();
	void SetCursor(bool bShow);
	bool Edge(FKey K, bool& Prev);
};
