#include "TSHUD.h"
#include "TSWidgets.h"
#include "TSGameMode.h"
#include "TSGameInstance.h"
#include "TSInteractionComponent.h"
#include "TSDreamDirector.h"
#include "TSEndingDirector.h"
#include "TSScenarioDirector.h"
#include "TSStoryCharacter.h"
#include "TSBalloon.h"
#include "TSCrosswalkButton.h"
#include "Blueprint/UserWidget.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "TSPlayerCharacter.h"
#include "TSAudio.h"
#include "Camera/PlayerCameraManager.h"

#define LOCTEXT_NAMESPACE "TimeStreet"

bool ATSHUD::Edge(FKey K, bool& Prev)
{
	const bool Now = PlayerOwner && PlayerOwner->IsInputKeyDown(K);
	const bool E = Now && !Prev;
	Prev = Now;
	return E;
}

void ATSHUD::CreateMenu()
{
	if (Menu || !PlayerOwner) return;
	Menu = CreateWidget<UTSMenuWidget>(PlayerOwner, UTSMenuWidget::StaticClass());
	if (!Menu) return;
	Menu->OwnerHUD = this;
	Menu->AddToViewport(10);
	Menu->ShowPage(ETSMenuPage::None);
}

void ATSHUD::BeginPlay()
{
	Super::BeginPlay();
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) GI->ApplyAudio(this);
	if (!PlayerOwner) return;
	HUDWidget = CreateWidget<UTSHUDWidget>(PlayerOwner, UTSHUDWidget::StaticClass());
	if (HUDWidget) HUDWidget->AddToViewport(0);
	CreateMenu();
	SetCursor(false);
	// the opening starts on black, not on a glimpse of the room
	for (TActorIterator<ATSDreamDirector> It(GetWorld()); It; ++It)
	{
		const ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
		if (GM && GM->bAutoStartRound && PlayerOwner->PlayerCameraManager) PlayerOwner->PlayerCameraManager->StartCameraFade(1.f, 1.f, 0.01f, FLinearColor::Black, false, true);
		break;
	}
}

void ATSHUD::SetCursor(bool bShow)
{
	if (!PlayerOwner) return;
	PlayerOwner->SetShowMouseCursor(bShow);
	if (bShow)
	{
		FInputModeGameAndUI Mode;
		Mode.SetHideCursorDuringCapture(false);
		PlayerOwner->SetInputMode(Mode);
	}
	else PlayerOwner->SetInputMode(FInputModeGameOnly());
}

void ATSHUD::SetPaused(bool bPause)
{
	bPaused = bPause;
	UGameplayStatics::SetGamePaused(this, bPause);
	if (Menu) Menu->ShowPage(bPause ? ETSMenuPage::Pause : ETSMenuPage::None);
	SetCursor(bPause);
}

void ATSHUD::RestartAttempt()
{
	ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
	SetPaused(false);
	if (!GM) return;
	if (bRestartCountsAsFailure && GM->GetRoundState() == ETSRoundState::Running)
		GM->FailRound(LOCTEXT("GaveUp", "You gave up on this morning."));
	else GM->ReloadLevel();
}

void ATSHUD::StartNewGame()
{
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) GI->ResetProgress();
	UGameplayStatics::OpenLevel(this, TEXT("Street_Main"));
}

void ATSHUD::ContinueGame() { UGameplayStatics::OpenLevel(this, TEXT("Street_Main")); }

void ATSHUD::QuitGame() { UKismetSystemLibrary::QuitGame(this, PlayerOwner, EQuitPreference::Quit, false); }

void ATSHUD::GoToMainMenu()
{
	UGameplayStatics::SetGamePaused(this, false);
	UGameplayStatics::OpenLevel(this, TEXT("MainMenu"));
}

void ATSHUD::PlayAgain()
{
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) GI->ResetProgress();
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->ReloadLevel();
}

void ATSHUD::DrawHUD()
{
	Super::DrawHUD();
	// waking up: two eyelids open, blink once, and open fully
	const float Eye = float(FPlatformTime::Seconds() - TSAudio::EyesOpenAt) / TSAudio::EyesSeconds;
	if (Canvas && Eye >= 0.f && Eye < 1.f)
	{
		const float Open = Eye < 0.35f ? FMath::InterpEaseOut(0.f, 0.35f, Eye / 0.35f, 2.f)
			: Eye < 0.5f ? FMath::Lerp(0.35f, 0.04f, (Eye - 0.35f) / 0.15f)
			: FMath::InterpEaseIn(0.04f, 1.6f, (Eye - 0.5f) / 0.5f, 2.f);
		const float Wide = Canvas->ClipX, High = Canvas->ClipY;
		const int32 Slices = 64;
		// a few see-through layers give the lids a soft edge
		for (int32 Layer = 0; Layer < 6; ++Layer)
		{
			TArray<FCanvasUVTri> Tris;
			const FLinearColor Col(0.f, 0.f, 0.f, Layer == 0 ? 1.f : 0.3f);
			auto Quad = [&](FVector2D A, FVector2D B, FVector2D C, FVector2D Dn)
			{
				FCanvasUVTri T; T.V0_Color = T.V1_Color = T.V2_Color = Col;
				T.V0_Pos = A; T.V1_Pos = B; T.V2_Pos = C; Tris.Add(T);
				T.V0_Pos = A; T.V1_Pos = C; T.V2_Pos = Dn; Tris.Add(T);
			};
			auto Half = [&](float X) { const float N = 2.f * X / Wide - 1.f; return High * (Open * FMath::Sqrt(FMath::Max(0.f, 1.f - 0.8f * N * N)) + Layer * 0.018f * Open); };
			for (int32 i = 0; i < Slices; ++i)
			{
				const float X0 = Wide * i / Slices, X1 = Wide * (i + 1) / Slices;
				const float H0 = FMath::Max(0.f, High * 0.5f - Half(X0)), H1 = FMath::Max(0.f, High * 0.5f - Half(X1));
				Quad({ X0, 0.f }, { X1, 0.f }, { X1, H1 }, { X0, H0 });
				Quad({ X0, High - H0 }, { X1, High - H1 }, { X1, High }, { X0, High });
			}
			Canvas->K2_DrawTriangle(nullptr, Tris);
		}
	}
	ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
	if (!GM || !HUDWidget || !Menu) return;
	const ETSRoundState RS = GM->GetRoundState();
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	const bool bSubtitles = !GI || GI->bSubtitles;

	// Esc or P: pause, back out of settings, resume. (In the editor Esc stops Play, so use P there.)
	const bool bEsc = Edge(EKeys::Escape, bPrevPause);
	const bool bPKey = Edge(EKeys::P, bPrevP);
	if (bEsc || bPKey)
	{
		if (bPaused)
		{
			if (Menu->GetPage() == ETSMenuPage::Settings) Menu->OnBack();
			else SetPaused(false);
		}
		else if (RS == ETSRoundState::Running) SetPaused(true);
	}
	if (bPaused)
	{
		HUDWidget->ShowGameplay(false);
		HUDWidget->SetCinematic(false, FText::GetEmpty(), false);
		return;
	}

	HUDWidget->SetTalk(FText::GetEmpty());
	HUDWidget->SetBanner(FText::GetEmpty(), false);
	HUDWidget->SetCenterMessage(FText::GetEmpty());

	// the opening dream
	for (TActorIterator<ATSDreamDirector> It(GetWorld()); It; ++It)
	{
		if (!It->IsPlaying()) continue;
		const FText Card = It->GetCardText();
		HUDWidget->SetStoryCard(Card);
		HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), It->CanSkip());
		HUDWidget->ShowGameplay(false);
		HUDWidget->SetDreamHint(FText::GetEmpty());   // nothing but the story; the hint comes with the round
		return;
	}
	HUDWidget->SetDreamHint(FText::GetEmpty());
	HUDWidget->SetStoryCard(FText::GetEmpty());

	if (RS == ETSRoundState::Won || RS == ETSRoundState::GameOver)
	{
		HUDWidget->ShowGameplay(false);
		// cinematic first, result screen afterwards
		for (TActorIterator<ATSEndingDirector> It(GetWorld()); It; ++It)
		{
			if (It->IsPlaying())
			{
				HUDWidget->SetStoryCard(It->GetCardText());
				HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), true);
				return;
			}
		}
		HUDWidget->SetCinematic(false, FText::GetEmpty(), false);
		if (!bEndingShown)
		{
			bEndingShown = true;
			Menu->EndMessage = GM->GetCenterMessage();
			Menu->EndName = GM->GetEnding() == ETSEnding::SavedClean ? LOCTEXT("EndClean", "Ending: Father saved")
				: (GM->GetEnding() == ETSEnding::SavedAtCost ? LOCTEXT("EndCost", "Ending: Father saved at a cost") : LOCTEXT("EndHit", "Ending: Time cannot be changed"));
			Menu->EndAttempts = (GI ? GI->AttemptsUsed : 0) + (RS == ETSRoundState::Won ? 1 : 0);
			Menu->ShowPage(ETSMenuPage::Ending);
			SetCursor(true);
		}
		if (Edge(EKeys::R, bPrevR)) PlayAgain();
		if (Edge(EKeys::M, bPrevM)) GoToMainMenu();
		return;
	}

	// waking up, talking to Dad and everything after a save play as film: bars, no clock
	const ATSPlayerCharacter* Me = Cast<ATSPlayerCharacter>(GetOwningPawn());
	bool bFilm = Me && Me->IsWaking();
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { bFilm |= It->IsTalking(); break; }
	HUDWidget->SetCinematic(bFilm, FText::GetEmpty(), false);
	bool bAfterSave = false;
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { bAfterSave = It->HasSaved(); break; }
	HUDWidget->ShowGameplay(!bFilm && !bAfterSave && (Eye < 0.f || Eye >= 1.f));   // no clock over closed eyes
	const bool bRunning = RS == ETSRoundState::Running;
	const float Elapsed = GM->GetElapsed();
	HUDWidget->SetClock(GM->GetTimeLeft(), bRunning);
	HUDWidget->SetAttempt(GM->GetAttemptNumber(), GM->MaxAttempts);
	// the hint panel stays for the first 8 s of attempts 2 and 3, then shrinks to a line
	bool bCut = false, bStory = false; FText CutCaption;
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It)
	{
		bCut = It->IsInCutscene(); CutCaption = It->GetCutCaption();
		bStory = It->GetWalkStep() >= 0 || It->HasSaved() || It->IsTalking();   // saved: the clock is stopped, the hint and intro are done
		break;
	}
	if (bCut) { HUDWidget->ShowGameplay(false); HUDWidget->SetCinematic(true, CutCaption, false); return; }
	HUDWidget->SetHint(RS == ETSRoundState::Failed || bStory ? FText::GetEmpty() : GM->GetCurrentHint(), bRunning && Elapsed < 8.f);
	HUDWidget->SetRoundIntro(bStory ? 100.f : Elapsed, bRunning, GI && GI->AttemptsUsed == 0);
	HUDWidget->SetCenterMessage(GM->GetCenterMessage(), RS == ETSRoundState::Failed && GM->GetCenterMessage().ToString().StartsWith(TEXT("You failed")));

	const APawn* Pawn = GetOwningPawn();
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It && bRunning; ++It)
	{
		HUDWidget->SetTalk(It->GetTalkText());
		// objective marker over the one thing this try is about
		auto Mark = [this, Pawn](const AActor* A, float Up, int32 Icon)
		{
			if (!A || A->IsHidden() || !Pawn || !Canvas || !PlayerOwner) return;
			const float Dist = FVector::Dist(A->GetActorLocation(), Pawn->GetActorLocation());
			const FVector World = A->GetActorLocation() + FVector(0, 0, Up);
			FVector CamLoc; FRotator CamRot;
			PlayerOwner->GetPlayerViewPoint(CamLoc, CamRot);
			const FVector Rel = CamRot.UnrotateVector(World - CamLoc);
			const float K = FMath::Max(0.6f, Canvas->ClipY / 900.f);
			const FVector S = Project(World, false);
			FVector2D P(S.X, S.Y - 26.f * K);
			const float Edge = 70.f * K;
			const bool bOff = Rel.X <= 0.f || P.X < Edge || P.X > Canvas->ClipX - Edge || P.Y < Edge || P.Y > Canvas->ClipY - Edge;
			if (bOff)
			{
				// slide it round the edge towards where the thing is
				const FVector2D Half(Canvas->ClipX * 0.5f - Edge, Canvas->ClipY * 0.5f - Edge);
				FVector2D Dir(Rel.Y, -Rel.Z);
				if (Rel.X <= 0.f) Dir.Y = FMath::Max(Dir.Y, FMath::Abs(Dir.X) * 0.6f + 1.f);
				Dir.Normalize();
				const float Reach = FMath::Min(Half.X / FMath::Max(FMath::Abs(Dir.X), 0.001f), Half.Y / FMath::Max(FMath::Abs(Dir.Y), 0.001f));
				P = FVector2D(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f) + Dir * Reach;
			}
			const FLinearColor Gold(1.f, 0.66f, 0.2f, 1.f), Pale(1.f, 0.92f, 0.72f, 1.f), Dark(0.015f, 0.01f, 0.006f, 0.72f);
			const double Now = FPlatformTime::Seconds();
			auto Fill = [this](const TArray<FVector2D>& V, FVector2D C, FLinearColor Col)
			{
				TArray<FCanvasUVTri> Tris;
				for (int32 i = 0; i < V.Num(); ++i)
				{
					FCanvasUVTri X; X.V0_Pos = C; X.V1_Pos = V[i]; X.V2_Pos = V[(i + 1) % V.Num()];
					X.V0_Color = X.V1_Color = X.V2_Color = Col; Tris.Add(X);
				}
				Canvas->K2_DrawTriangle(nullptr, Tris);
			};
			auto Diamond = [](FVector2D C, float R) { return TArray<FVector2D>{ C + FVector2D(0, -R), C + FVector2D(R, 0), C + FVector2D(0, R), C + FVector2D(-R, 0) }; };
			auto Loop = [this](const TArray<FVector2D>& V, float Width, FLinearColor Col)
			{
				for (int32 i = 0; i < V.Num(); ++i) Canvas->K2_DrawLine(V[i], V[(i + 1) % V.Num()], Width, Col);
			};
			auto Ring = [](FVector2D C, float R) { TArray<FVector2D> V; for (int32 i = 0; i < 16; ++i) V.Add(C + FVector2D(FMath::Cos(i * PI / 8), FMath::Sin(i * PI / 8)) * R); return V; };
			// one slow wave going out, like a ping
			const float Wave = FMath::Frac(float(Now) / 1.8f);
			Loop(Diamond(P, (22.f + 16.f * Wave) * K), 1.2f * K, FLinearColor(Gold.R, Gold.G, Gold.B, 0.55f * (1.f - Wave)));
			Fill(Diamond(P, 22.f * K), P, Dark);
			Loop(Diamond(P, 22.f * K), 2.f * K, Gold);
			Loop(Diamond(P, 17.f * K), 1.f * K, FLinearColor(Gold.R, Gold.G, Gold.B, 0.35f));
			if (Icon == 0)        // balloon and its string
			{
				const FVector2D B = P + FVector2D(0, -3) * K;
				Fill(Ring(B, 6.f * K), B, Pale);
				Canvas->K2_DrawLine(B + FVector2D(0, 6) * K, B + FVector2D(2, 12) * K, 1.4f * K, Pale);
			}
			else if (Icon == 1)   // push button
			{
				Loop(Ring(P, 8.f * K), 1.6f * K, Pale);
				Fill(Ring(P, 3.5f * K), P, Pale);
			}
			else                  // speech
			{
				const TArray<FVector2D> Box = { P + FVector2D(-9, -7) * K, P + FVector2D(9, -7) * K, P + FVector2D(9, 4) * K, P + FVector2D(-9, 4) * K };
				Fill(Box, P + FVector2D(0, -1.5f) * K, Pale);
				Fill({ P + FVector2D(-5, 4) * K, P + FVector2D(1, 4) * K, P + FVector2D(-6, 10) * K }, P + FVector2D(-3, 6) * K, Pale);
			}
			const FString Far = FString::Printf(TEXT("%d m"), FMath::Max(1, FMath::RoundToInt(Dist / 100.f)));
			Canvas->K2_DrawText(GEngine->GetSmallFont(), Far, P + FVector2D(0, 31) * K, FVector2D(1.15f * K), Pale, 0.f, FLinearColor(0, 0, 0, 0.8f), FVector2D(1, 1), true);
		};
		if (!It->IsTalking() && !It->HasSaved() && It->GetWalkStep() < 0)
		{
			// only the thing this try is about
			const int32 Try = GM->GetAttemptNumber();
			if (Try <= 1) Mark(It->Balloon, 130.f, 0);
			else if (Try == 2) { for (TActorIterator<ATSCrosswalkButton> B(GetWorld()); B; ++B) Mark(*B, 30.f, 1); }
			else Mark(It->Father, 125.f, 2);
		}
		break;
	}
	if (const ATSPlayerCharacter* PCh = Cast<ATSPlayerCharacter>(Pawn))
		if (PCh->IsAtEdge()) HUDWidget->SetBanner(FText::FromString(TEXT("You can't go that way.")), true);
	const UTSInteractionComponent* IC = Pawn ? Pawn->FindComponentByClass<UTSInteractionComponent>() : nullptr;
	HUDWidget->SetPrompt(IC ? IC->GetPromptText() : FText::GetEmpty(), IC && (IC->HasFocus() || IC->IsHolding()));
}

#undef LOCTEXT_NAMESPACE
