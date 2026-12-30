#include "TSGameMode.h"
#include "Shahrat.h"
#include "TSGameInstance.h"
#include "TSHUD.h"
#include "TSPlayerCharacter.h"
#include "TSScenarioDirector.h"
#include "TSDreamDirector.h"
#include "TSEndingDirector.h"
#include "TSAudio.h"
#include "TSFx.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"

ATSGameMode::ATSGameMode()
{
	PrimaryActorTick.bCanEverTick = true;
	HUDClass = ATSHUD::StaticClass();
	DefaultPawnClass = ATSPlayerCharacter::StaticClass();
	Hints.Add(FText::FromString(TEXT("Hint: the balloon starts it all. Take it from the boy before it slips away.")));
	Hints.Add(FText::FromString(TEXT("Hint: last time Dad walked out too early. Press the crosswalk button for him.")));
	Hints.Add(FText::FromString(TEXT("Hint: Dad never looks up from his phone. Go and talk to him.")));
	TimeLeft = RoundSeconds;
}

void ATSGameMode::BeginPlay()
{
	Super::BeginPlay();
	for (const TCHAR* N : { TEXT("SW_AmbHouse"), TEXT("SW_AmbMemory"), TEXT("SW_AmbStreet"), TEXT("SW_BalloonPop"), TEXT("SW_BodyFall"), TEXT("SW_ButtonBeep"), TEXT("SW_CarEngine"), TEXT("SW_CarHorn"), TEXT("SW_ClockTick"), TEXT("SW_ClockTock"), TEXT("SW_DadLaugh"), TEXT("SW_DoorClose"), TEXT("SW_DoorOpen"), TEXT("SW_Fail"), TEXT("SW_Grab"), TEXT("SW_Heartbeat"), TEXT("SW_Hint"), TEXT("SW_Impact"), TEXT("SW_KidLaugh1"), TEXT("SW_LightChange"), TEXT("SW_MusicClean"), TEXT("SW_MusicDream"), TEXT("SW_MusicMemory"), TEXT("SW_MusicMorning"), TEXT("SW_MusicSad"), TEXT("SW_PhoneDrop"), TEXT("SW_Rewind"), TEXT("SW_Ringing"), TEXT("SW_StingTwist"), TEXT("SW_TalkChoice"), TEXT("SW_TalkOpen"), TEXT("SW_TireScreech"), TEXT("SW_UiClick"), TEXT("SW_UiHover"), TEXT("SW_UiOpen"), TEXT("SW_Wake"), TEXT("SW_Whoosh"), TEXT("SW_Step1"), TEXT("SW_Step2"), TEXT("SW_Step3"), TEXT("SW_Step4"), TEXT("SW_Step5"), TEXT("SW_Step6"), TEXT("SW_Cloth1"), TEXT("SW_Cloth2"), TEXT("SW_Cloth3") })
		if (USoundBase* S = TSAudio::Load(N)) FilmSounds.Add(S);
	for (const TCHAR* N : { TEXT("/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy.SM_cartoon_young_boy"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Hold.AS_Kid_Hold"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Walk.AS_Kid_Walk"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Run.AS_Kid_Run"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Sit.AS_Kid_Sit") })
		if (UObject* O = LoadObject<UObject>(nullptr, N)) FilmCast.Add(O);
	TimeLeft = RoundSeconds;
	if (bAutoStartRound)
	{
		FTimerHandle H;
		GetWorldTimerManager().SetTimer(H, this, &ATSGameMode::BeginIntro, 0.3f, false);
	}
}

void ATSGameMode::BeginIntro()
{
	for (TActorIterator<ATSDreamDirector> It(GetWorld()); It; ++It) { It->Begin(); return; }
	if (ATSPlayerCharacter* P = Cast<ATSPlayerCharacter>(UGameplayStatics::GetPlayerPawn(this, 0))) P->BeginWake(true);
	else StartRound();
}

void ATSGameMode::SetState(ETSRoundState S)
{
	RoundState = S;
	OnRoundStateChanged.Broadcast(S);
}

int32 ATSGameMode::GetAttemptNumber() const
{
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	return GI ? GI->AttemptsUsed + 1 : 1;
}

FText ATSGameMode::GetCurrentHint() const
{
	if (Hints.Num() == 0) return FText::GetEmpty();
	return Hints[FMath::Clamp(GetAttemptNumber() - 1, 0, Hints.Num() - 1)];
}

void ATSGameMode::StartRound()
{
	TimeLeft = RoundSeconds;
	CenterMessage = FText::GetEmpty();
	Ending = ETSEnding::None;
	SetState(ETSRoundState::Running);
	UE_LOG(LogTimeStreet, Log, TEXT("Round started: attempt %d of %d"), GetAttemptNumber(), MaxAttempts);
}

void ATSGameMode::Tick(float DT)
{
	Super::Tick(DT);
	if (RoundState == ETSRoundState::Failed && FailT >= 0.f)
	{
		// the morning starts over only after the story has been read to the end
		FailT += DT;
		if (!bRewinding && FailT >= 4.f && (!TSAudio::Speaking() || FailT > 30.f))
		{
			bRewinding = true; FailT = 0.f;
			TSAudio::TwoD(this, TEXT("SW_Rewind"), 0.8f);
			for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) It->FadeSadMusic(0.9f);
			TSAudio::Mix(this, TEXT("SM_Out"));   // the street goes quiet with the picture, not with a cut
			if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->Fringe(6.f, 2.f);
			// fade to black here; the next morning opens on black too
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
				if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.9f, FLinearColor::Black, false, true);
		}
		else if (bRewinding && FailT >= 1.f) { FailT = -1.f; ReloadLevel(); }
	}
	if (Beat && (RoundState != ETSRoundState::Running || bClockHeld)) { Beat->FadeOut(0.5f, 0.f); Beat = nullptr; }
	if (RoundState != ETSRoundState::Running || bClockHeld) return;
	TimeLeft = FMath::Max(0.f, TimeLeft - DT);
	// ticking clock: 1 tick a second, then up to 3 a second and twice as loud (+6 dB) in the last 30 seconds
	const float Urgency = FMath::Clamp((15.f - TimeLeft) / 15.f, 0.f, 1.f);
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->SetUrgency(Urgency);
	TickAcc += DT * (1.f + 2.f * Urgency);
	if (TickAcc >= 1.f && TimeLeft > 0.f)
	{
		TickAcc = 0.f;
		bTock = !bTock;
		TSAudio::TwoD(this, bTock ? TEXT("SW_ClockTock") : TEXT("SW_ClockTick"), 0.4f + 0.6f * Urgency);
	}
	if (!Beat && TimeLeft <= 15.f && TimeLeft > 0.f)
	{
		Beat = TSAudio::Music(this, TEXT("SW_Heartbeat"), 0.9f);
		if (Beat) { Beat->Stop(); Beat->FadeIn(6.f, 1.f); }
	}
	if (TimeLeft <= 0.f)
	{
		for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { It->ResolveTimeUp(); return; }
		FailRound(FText::FromString(TEXT("Time is up.")));
	}
}

void ATSGameMode::WinRound(bool bClean)
{
	if (RoundState != ETSRoundState::Running) return;
	Ending = bClean ? ETSEnding::SavedClean : ETSEnding::SavedAtCost;
	CenterMessage = FText::FromString(bClean ? TEXT("Your father is safe.") : TEXT("Your father is safe... but not without a cost."));
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance()))
	{
		GI->BestEnding = FMath::Max(GI->BestEnding, bClean ? 3 : 2);
		GI->SaveProgress();
	}
	SetState(ETSRoundState::Won);
	OnEndingReached.Broadcast(Ending);
	PlayEnding();
}

void ATSGameMode::FailRound(FText Reason)
{
	if (RoundState != ETSRoundState::Running) return;
	UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	int32 Used = 1;
	if (GI)
	{
		GI->AttemptsUsed += 1;
		GI->HintsUnlocked = FMath::Min(GI->AttemptsUsed, Hints.Num());
		if (GI->BestEnding < 1 && GI->AttemptsUsed >= MaxAttempts) GI->BestEnding = 1;
		GI->SaveProgress();
		Used = GI->AttemptsUsed;
	}
	if (Used >= MaxAttempts)
	{
		Ending = ETSEnding::FatherHit;
		CenterMessage = FText::FromString(TEXT("Your father is gone.\nBut you were there with him."));
		SetState(ETSRoundState::GameOver);
		OnEndingReached.Broadcast(Ending);
		PlayEnding();
	}
	else
	{
		static const TCHAR* Num[] = { TEXT("one"), TEXT("two"), TEXT("three") };
		// "failed" is only for a morning where nothing was done; after a save, fate just took him
		bool bSaved = false;
		for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { bSaved = It->HasSaved(); break; }
		FString Msg = Reason.ToString();
		if (!bSaved)
		{
			Msg = FString::Printf(TEXT("You failed level %s\n"), Num[FMath::Clamp(Used - 1, 0, 2)]) + Msg;
			TSAudio::TwoD(this, TEXT("SW_Fail"), 0.9f);
		}
		CenterMessage = FText::FromString(Msg);
		SetState(ETSRoundState::Failed);
		if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->SetUrgency(0.f);
		FailT = 0.f; bRewinding = false;
	}
}

void ATSGameMode::PlayEnding()
{
	if (ATSEndingDirector* D = GetWorld()->SpawnActor<ATSEndingDirector>()) D->Play(Ending);
}

void ATSGameMode::ReloadLevel()
{
	UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)));
}
