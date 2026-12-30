#include "TSMenu.h"
#include "TSWidgets.h"
#include "TSGameInstance.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpectatorPawn.h"

ATSMenuGameMode::ATSMenuGameMode()
{
	HUDClass = ATSMenuHUD::StaticClass();
	DefaultPawnClass = ASpectatorPawn::StaticClass();
}

void ATSMenuHUD::BeginPlay()
{
	AHUD::BeginPlay(); // skip the gameplay HUD widgets
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) GI->ApplyAudio(this);
	CreateMenu();
	if (Menu) Menu->ShowPage(ETSMenuPage::Main);
	SetCursor(true);
}

void ATSMenuHUD::DrawHUD()
{
	AHUD::DrawHUD();
	if (!Menu) return;
	const bool N = Edge(EKeys::N, bPrevN), C = Edge(EKeys::C, bPrevC), Q = Edge(EKeys::Q, bPrevQ);
	if (Menu->GetPage() != ETSMenuPage::Main)
	{
		if (Edge(EKeys::Escape, bPrevPause) && Menu->GetPage() == ETSMenuPage::Settings) Menu->OnBack();
		return;
	}
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	if (N) StartNewGame();
	else if (C && GI && GI->AttemptsUsed > 0 && GI->AttemptsUsed < 3) ContinueGame();
	else if (Q) QuitGame();
}
