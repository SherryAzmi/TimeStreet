#include "TSDreamDirector.h"
#include "Shahrat.h"
#include "TSAudio.h"
#include "TSFx.h"
#include "TSGameInstance.h"
#include "TSPlayerCharacter.h"
#include "TSGameMode.h"
#include "TSScenarioDirector.h"
#include "TSStoryCharacter.h"
#include "TSStoryCar.h"
#include "TSBalloon.h"
#include "TSTrafficController.h"
#include "TSPath.h"
#include "Components/SplineComponent.h"
#include "EngineUtils.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/AudioComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

ATSDreamDirector::ATSDreamDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	IntroLines = {
		FText::FromString(TEXT("You fall asleep...")),
		FText::FromString(TEXT("and you dream about your father.")),
	};
	RetryIntroLines = {
		FText::FromString(TEXT("You fall asleep again...")),
		FText::FromString(TEXT("and the same dream comes back.")),
	};
	WakeLines = {
		FText::FromString(TEXT("You wake up.")),
		FText::FromString(TEXT("It was only a dream... but it felt real.")),
		FText::FromString(TEXT("In one minute, a car will hit your father.")),
		FText::FromString(TEXT("You have three tries. Save him.")),
	};
}

bool ATSDreamDirector::CanSkip() const
{
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	return bAlwaysSkippable || (GI && GI->AttemptsUsed > 0);
}

const TArray<FText>& ATSDreamDirector::Lines() const
{
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	return (GI && GI->AttemptsUsed > 0 && RetryIntroLines.Num() > 0) ? RetryIntroLines : IntroLines;
}

FText ATSDreamDirector::ProgressiveText(const TArray<FText>& L, float T, float Total) const
{
	FString Out;
	const float Step = (Total * 0.8f) / FMath::Max(1, L.Num());
	for (int32 i = 0; i < L.Num(); ++i)
	{
		if (T >= i * Step) { if (!Out.IsEmpty()) Out += TEXT("\n\n"); Out += L[i].ToString(); }
	}
	return FText::FromString(Out);
}

FText ATSDreamDirector::GetCardText() const
{
	if (Phase == ETSDreamPhase::Intro) return ProgressiveText(Lines(), PhaseT, IntroSeconds);
	if (Phase == ETSDreamPhase::WakeCard)
		return bFlash ? FText::FromString(TEXT("You wake up again.\n\nSave him.")) : ProgressiveText(WakeLines, PhaseT, WakeSeconds);
	return FText::GetEmpty();
}

namespace
{
	// the east corner of the crossing (same spots as the walk to work)
	const FVector DButtonSpot(-10700.f, 1389.f, 0.f);
	const FVector DButtonStand(-10590.f, 1389.f, 0.f);
	const FVector DCurbSpot(-10650.f, 1010.f, 0.f);
	const FVector DLaneSpot(-11185.f, 1010.f, 0.f);
}

FText ATSDreamDirector::GetCaption() const
{
	if (Phase != ETSDreamPhase::Dream) return FText::GetEmpty();
	if (Replay == 1)
		return FText::FromString(bReplayCar ? TEXT("But the light was still green for the cars.") : ReplayStep == 0 ? TEXT("You dream it again. He presses the button...")
			: TEXT("...and walks out, sure the cars have red."));
	if (Replay == 2)
		return FText::FromString(bReplayCar ? TEXT("He never looks up.") : ReplayStep < 2 ? TEXT("You dream it again. He is on the phone...")
			: TEXT("...and walks out without waiting for the light."));
	float A = 0.f;
	for (const FTSDreamShot& S : Shots)
	{
		if (D < A + S.Duration) return S.Caption;
		A += S.Duration;
	}
	return Shots.Num() ? Shots.Last().Caption : FText::GetEmpty();
}

void ATSDreamDirector::Begin()
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	ATSScenarioDirector* SD = nullptr;
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { SD = *It; break; }
	ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
	if (!PC) { if (GM) GM->StartRound(); return; }
	ATSPlayerCharacter* Pawn = Cast<ATSPlayerCharacter>(PC->GetPawn());
	if (!SD || !SD->Father || !SD->Car || Shots.Num() == 0)
	{
		if (Pawn) Pawn->BeginWake(true); else if (GM) GM->StartRound();
		return;
	}
	Father = SD->Father; Boy = SD->Boy; Balloon = SD->Balloon; Car = SD->Car; Controller = SD->Controller; ChasePath = SD->FatherChasePath;
	TotalShots = 0.f;
	for (const FTSDreamShot& S : Shots) TotalShots += S.Duration;
	FatherHome = Father->GetActorTransform();
	bRestored = false;

	// stage the dream with the real actors: the car is already on its way from far off
	if (Controller) Controller->AlignGreenTo(IntroSeconds + GreenAt);
	Father->OnArrived.AddDynamic(this, &ATSDreamDirector::OnFatherArrived);
	Car->OnHitFather.AddDynamic(this, &ATSDreamDirector::OnCarHit);

	Cam = GetWorld()->SpawnActor<ACameraActor>(Shots[0].From, FRotator::ZeroRotator);
	UCameraComponent* C = Cam->GetCameraComponent();
	FPostProcessSettings& PP = C->PostProcessSettings;
	PP.bOverride_ColorSaturation = true; PP.ColorSaturation = FVector4(0.3f, 0.3f, 0.3f, 1.f);
	PP.bOverride_VignetteIntensity = true; PP.VignetteIntensity = 1.2f;
	PP.bOverride_FilmGrainIntensity = true; PP.FilmGrainIntensity = 0.5f;
	PP.bOverride_SceneFringeIntensity = true; PP.SceneFringeIntensity = 2.f;
	PP.bOverride_BloomIntensity = true; PP.BloomIntensity = 1.5f;
	C->PostProcessBlendWeight = 1.f;
	PC->SetViewTargetWithBlend(Cam, 0.f);
	if (Pawn) Pawn->SetInputLocked(true);
	MusicComp = TSAudio::Music(this, TEXT("SW_MusicDream"), 0.85f);
	if (MusicComp) { MusicComp->Stop(); MusicComp->FadeIn(4.f, 1.0f); }

	Phase = ETSDreamPhase::Intro; PhaseT = 0.f; D = 0.f; HitAt = -1.f;
	bBalloon = bRun = bHorn = bHit = false;
	SkipLock = 0.5f;
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	bFlash = GI && GI->AttemptsUsed > 0;
	Replay = bFlash ? FMath::Clamp(GI->AttemptsUsed, 1, 2) : 0;
	if (bFlash) StartDream();
}

void ATSDreamDirector::StartDream()
{
	Phase = ETSDreamPhase::Dream; PhaseT = 0.f; D = bFlash ? FatherRunAt - 0.3f : 0.f;
	TSAudio::TwoD(this, TEXT("SW_Whoosh"), 0.6f);
	UGameplayStatics::SetGlobalTimeDilation(this, 0.85f);   // a dream moves slowly, and the story can keep up
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->Fringe(5.f, 1.2f);
	if (Replay > 0)
	{
		StartReplay();
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
			if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black);
		return;
	}
	if (Controller) Controller->AlignGreenTo(GreenAt);
	if (Car && Father && ChasePath && ChasePath->Spline)
	{
		const float Len = ChasePath->Spline->GetSplineLength();
		const FVector Spot = ChasePath->Spline->GetLocationAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World);
		Car->DriveToHit(Car->HitDistanceFor(Spot), FatherRunAt - D + Father->TravelTime(Len, true) + ReachBeforeHit);
	}
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black);
}

void ATSDreamDirector::StartReplay()
{
	D = 0.f; ReplayStep = 0; bReplayCar = false; ReplayCarT = -1.f;
	if (Car) Car->Park();
	const FVector Z(0.f, 0.f, FatherHome.GetLocation().Z);
	if (Replay == 1)
	{
		// the first morning's end: he presses the button himself and goes
		if (Controller) Controller->ForceState(ETSLightState::CarGreen, 60.f);
		Father->SetActorLocation(DButtonStand + Z);
		Father->FaceTowards(DButtonSpot + Z, true);
		Father->PoseOnce(Father->PressAnim);
	}
	else
	{
		// the second morning's end: on the phone, straight into the road
		if (Controller) Controller->ForceState(ETSLightState::CarYellow, 60.f);
		Father->SetPhone(true);
		Father->Pose(Father->PhoneAnim);
	}
	if (Cam) Cam->SetActorLocation(FVector(-10180.f, 1500.f, 230.f));
}

void ATSDreamDirector::TickReplay(float DT)
{
	const FVector Z(0.f, 0.f, Father->GetActorLocation().Z);
	if (ReplayStep == 0 && D >= (Replay == 1 ? 2.3f : 1.5f))
	{
		ReplayStep = 1;
		Father->WalkTo(DCurbSpot + Z);
	}
	if (bReplayCar) ReplayCarT += DT;
	// the camera stays on him, then takes in the car as well
	if (Cam)
	{
		FVector Look = Father->GetActorLocation() + FVector(0, 0, 30.f);
		if (bReplayCar && Car && ReplayCarT > 1.f) Look = FMath::Lerp(Look, Car->GetActorLocation() + FVector(0, 0, 60.f), 0.45f);
		const FVector From = FMath::Lerp(FVector(-10180.f, 1500.f, 230.f), FVector(-10420.f, 1300.f, 190.f), FMath::Clamp(D / 9.f, 0.f, 1.f));
		Cam->SetActorLocation(From);
		Cam->SetActorRotation(FMath::RInterpTo(Cam->GetActorRotation(), (Look - From).Rotation(), DT, D < 0.1f ? 1000.f : 4.f));
	}
	if (HitAt >= 0.f && D >= HitAt + BlackDelayAfterHit) CutToBlack();
	else if (D >= 25.f) CutToBlack();   // safety
}

void ATSDreamDirector::OnFatherArrived(ATSStoryCharacter* C)
{
	if (Phase == ETSDreamPhase::Dream && C == Father && Replay > 0)
	{
		const FVector Z(0.f, 0.f, Father->GetActorLocation().Z);
		if (ReplayStep == 1) { ReplayStep = 2; Father->WalkTo(DLaneSpot + Z); }
		else if (ReplayStep == 2 && Car && !bReplayCar)
		{
			ReplayStep = 3; bReplayCar = true; ReplayCarT = 0.f;
			if (Replay == 2) Father->Pose(Father->PhoneAnim);
			Car->DriveFate(Father->GetActorLocation());
			if (Replay == 1) Father->FaceTowards(Car->GetActorLocation());
		}
		return;
	}
	if (Phase == ETSDreamPhase::Dream && C == Father) { Father->bChaseReach = false; Father->Pose(Father->ReachAnim); Father->PoseLookAt = Balloon; }   // standing in the road, reaching for the balloon
}

void ATSDreamDirector::OnCarHit(AActor* A)
{
	if (Phase != ETSDreamPhase::Dream || bHit) return;
	bHit = true; HitAt = D;
	if (MusicComp) { MusicComp->FadeOut(0.7f, 0.f); MusicComp = nullptr; }
	TSAudio::Shock(this);
	TSAudio::VoiceHoldUntil = FPlatformTime::Seconds() + 1.2;
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) { Fx->Flash(FLinearColor(2.4f, 2.4f, 2.4f), 0.4f); Fx->Shake(1.f, 0.7f); Fx->SlowMo(0.3f, 0.6f); }
	if (Father) ATSBurst::Spawn(this, Father->GetActorLocation() - FVector(0, 0, 60), 16, FLinearColor(0.42f, 0.4f, 0.37f), 380.f, 0.05f, 1.4f, 900.f, 0.f, true, 0.8f);
}

void ATSDreamDirector::CutToBlack()
{
	Phase = ETSDreamPhase::HitBlack; PhaseT = 0.f;
	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.25f, FLinearColor::Black, false, true);
	if (MusicComp) MusicComp->FadeOut(3.f, 0.f);
}

void ATSDreamDirector::RestoreWorld()
{
	if (bRestored) return;
	bRestored = true;
	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);
	if (Father) { Father->OnArrived.RemoveDynamic(this, &ATSDreamDirector::OnFatherArrived); Father->ResetState(FatherHome); }
	if (Car) { Car->OnHitFather.RemoveDynamic(this, &ATSDreamDirector::OnCarHit); Car->SetStartDelay(1000000.f); }
	if (Balloon) Balloon->ResetToHeld();
	if (Cam) { Cam->Destroy(); Cam = nullptr; }
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		if (APawn* P = PC->GetPawn()) PC->SetViewTargetWithBlend(P, 0.f);
}

void ATSDreamDirector::EnterWakeCard()
{
	RestoreWorld();
	if (MusicComp) { MusicComp->FadeOut(3.f, 0.f); }
	Phase = ETSDreamPhase::WakeCard; PhaseT = 0.f;
	TSAudio::TwoD(this, TEXT("SW_Rewind"), 0.7f);
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->Fringe(5.f, 1.5f);
}

void ATSDreamDirector::Finish()
{
	Phase = ETSDreamPhase::Done;
	RestoreWorld();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		ATSPlayerCharacter* P = PC ? Cast<ATSPlayerCharacter>(PC->GetPawn()) : nullptr;
	if (!P) return;
	if (!bFlash) { P->BeginWake(true); return; }
	// later tries start just outside the front door, looking towards the crossing
	P->SetActorLocation(FVector(-10080.f, 3080.f, 100.f), false, nullptr, ETeleportType::TeleportPhysics);
	PC->SetControlRotation(FRotator(0.f, -100.f, 0.f));
	P->BeginGlide(2.6f);
}

void ATSDreamDirector::Abort()
{
	// a round started while the dream was still playing (nothing to restore: the round set everything up itself)
	Phase = ETSDreamPhase::Done;
	bRestored = true;
	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);
	if (Father) Father->OnArrived.RemoveDynamic(this, &ATSDreamDirector::OnFatherArrived);
	if (Car) Car->OnHitFather.RemoveDynamic(this, &ATSDreamDirector::OnCarHit);
	if (MusicComp) MusicComp->FadeOut(0.3f, 0.f);
	if (Cam) { Cam->Destroy(); Cam = nullptr; }
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StopCameraFade();
		if (APawn* P = PC->GetPawn()) PC->SetViewTargetWithBlend(P, 0.f);
		if (ATSPlayerCharacter* TP = Cast<ATSPlayerCharacter>(PC->GetPawn())) TP->SetInputLocked(false);
	}
}

void ATSDreamDirector::Skip()
{
	SkipLock = 0.45f;
	TSAudio::bCutVoice = true;
	switch (Phase)
	{
	case ETSDreamPhase::Intro: StartDream(); break;
	case ETSDreamPhase::Dream:
	case ETSDreamPhase::HitBlack:
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
			if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 1.f, 0.01f, FLinearColor::Black, false, true);
		EnterWakeCard();
		break;
	case ETSDreamPhase::WakeCard: Finish(); break;
	default: break;
	}
}

void ATSDreamDirector::Tick(float DT)
{
	Super::Tick(DT);
	if (!IsPlaying()) return;
	if (const ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>())
		if (GM->GetRoundState() == ETSRoundState::Running) { Abort(); return; }
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	SkipLock = FMath::Max(0.f, SkipLock - DT);
	if (CanSkip() && SkipLock <= 0.f && PC && (PC->WasInputKeyJustPressed(EKeys::SpaceBar) || PC->WasInputKeyJustPressed(EKeys::Enter)))
	{
		Skip();
		return;
	}

	switch (Phase)
	{
	case ETSDreamPhase::Intro:
		PhaseT += DT;
		if (PhaseT >= IntroSeconds && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 2.0) StartDream();
		break;

	case ETSDreamPhase::Dream:
	{
		PhaseT += DT; D += DT;
		if (Replay > 0) { TickReplay(DT); break; }
		if (!bBalloon && D >= BalloonReleaseAt)
		{
			bBalloon = true;
			if (Balloon && Father && ChasePath && ChasePath->Spline)
			{
				Balloon->Release();
				USplineComponent* Sp = ChasePath->Spline;
				const float Len = Sp->GetSplineLength();
				const FVector End = Sp->GetLocationAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World);
				const FVector Dir = Sp->GetDirectionAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World).GetSafeNormal2D();
				Balloon->GuideTo(FVector(End.X, End.Y, End.Z + 150.f) + Dir * 105.f, FatherRunAt - BalloonReleaseAt + Father->TravelTime(Len, true) + 0.15f);
			}
		}
		if (!bRun && D >= FatherRunAt) { bRun = true; if (Father && ChasePath) { Father->bChaseReach = true; Father->MoveAlong(ChasePath, true, false); } }
		if (!bHorn && Car && Father && Car->GetSpeed() > 150.f && FMath::Abs(Car->GetActorLocation().Y - Father->GetActorLocation().Y) < 950.f)
		{
			bHorn = true;
			TSAudio::At(this, TEXT("SW_CarHorn"), Car->GetActorLocation(), 0.85f);
		}
		// camera
		float A0 = 0.f;
		for (const FTSDreamShot& S : Shots)
		{
			if (D < A0 + S.Duration || &S == &Shots.Last())
			{
				const float Alpha = FMath::Clamp((D - A0) / FMath::Max(S.Duration, 0.01f), 0.f, 1.f);
				const FVector Loc = FMath::Lerp(S.From, S.To, FMath::SmoothStep(0.f, 1.f, Alpha));
				FVector Target = S.LookAt;
				const AActor* F = S.Follow == ETSDreamFollow::Father ? (AActor*)Father : S.Follow == ETSDreamFollow::Car ? (AActor*)Car : S.Follow == ETSDreamFollow::Boy ? (AActor*)Boy : nullptr;
				if (F) Target = F->GetActorLocation() + S.FollowOffset;
				if (Cam) Cam->SetActorLocationAndRotation(Loc, (Target - Loc).Rotation());
				break;
			}
			A0 += S.Duration;
		}
		if (HitAt >= 0.f && D >= HitAt + BlackDelayAfterHit) CutToBlack();
		else if (D >= TotalShots + 3.f) CutToBlack();    // safety: never get stuck if the car misses
		break;
	}

	case ETSDreamPhase::HitBlack:
		PhaseT += DT;
		if (PhaseT >= 1.5f) EnterWakeCard();
		break;

	case ETSDreamPhase::WakeCard:
		PhaseT += DT;
		if (PhaseT >= (bFlash ? 4.f : WakeSeconds) && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 2.0) Finish();
		break;
	default: break;
	}
}
