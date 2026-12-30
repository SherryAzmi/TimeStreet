#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "TSHUD.h"
#include "TSMenu.generated.h"

/** HUD of the MainMenu level: shows the main menu. N / C / Q also work. */
UCLASS()
class SHAHRAT_API ATSMenuHUD : public ATSHUD
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void DrawHUD() override;
private:
	bool bPrevN = false, bPrevC = false, bPrevQ = false;
};

/** Game mode for the MainMenu level: no gameplay. */
UCLASS()
class SHAHRAT_API ATSMenuGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	ATSMenuGameMode();
};
