#include "TSScenarioDirector.h"
#include "Shahrat.h"
#include "TSStoryCharacter.h"
#include "TSStoryCar.h"
#include "TSTrafficController.h"
#include "TSPath.h"
#include "TSPlayerCharacter.h"
#include "TSGameInstance.h"
#include "TSAudio.h"
#include "TSFx.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Components/SplineComponent.h"
#include "Sound/AmbientSound.h"
#include "EngineUtils.h"

ATSScenarioDirector::ATSScenarioDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ATSScenarioDirector::BeginPlay()
{
	Super::BeginPlay();
	// no street noise bed: only the music, the cars and the people
	for (TActorIterator<AAmbientSound> It(GetWorld()); It; ++It)
		if (UAudioComponent* AC = It->GetAudioComponent()) { AC->SetAutoActivate(false); AC->Stop(); }
	if (Father)
	{
		static const TCHAR* Anims = TEXT("/Game/TimeGame/Characters/Mixamo/Anims/");
		// texting: the phone held in front of him, standing and walking
		Father->PhoneAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_PhoneStandTalk.AS_PhoneStandTalk"), Anims));
		if (!Father->PhoneWalkAnim) Father->PhoneWalkAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_PhoneWalkTalk.AS_PhoneWalkTalk"), Anims));
		if (!Father->HitAnim) Father->HitAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_HitByCar.AS_HitByCar"), Anims));
		if (!Father->PressAnim) Father->PressAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_PressButton.AS_PressButton"), Anims));
		if (!Father->PickUpAnim) Father->PickUpAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_BendPick.AS_BendPick"), Anims));
		if (!Father->RunReachAnim) Father->RunReachAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_RunReach.AS_RunReach"), Anims));
		Father->Tags.AddUnique(TEXT("Father"));
		HomeLoc = Father->GetActorLocation(); HomeRot = Father->GetActorRotation();
		Father->OnArrived.AddDynamic(this, &ATSScenarioDirector::OnFatherArrived);
		Father->OnUsed.AddDynamic(this, &ATSScenarioDirector::OnFatherUsed);
	}
	if (Balloon) Balloon->OnStateChanged.AddDynamic(this, &ATSScenarioDirector::OnBalloonState);
	if (Car) Car->OnHitFather.AddDynamic(this, &ATSScenarioDirector::OnCarHit);
	if (Controller) Controller->OnWalkRequested.AddDynamic(this, &ATSScenarioDirector::OnWalkButton);
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>())
	{
		GM->OnRoundStateChanged.AddDynamic(this, &ATSScenarioDirector::OnRoundState);
		if (GM->GetRoundState() == ETSRoundState::Running) InitScenario();
	}
}

void ATSScenarioDirector::OnRoundState(ETSRoundState S)
{
	if (S == ETSRoundState::Running && !bInit) InitScenario();
	if (S != ETSRoundState::Running)
	{
		StopLoops(4.f);
		if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->SetDanger(0.f);
	}
}

void ATSScenarioDirector::StopLoops(float Fade)
{
	if (MorningMusic) { MorningMusic->FadeOut(Fade, 0.f); MorningMusic = nullptr; }
	if (Heartbeat) { Heartbeat->FadeOut(Fade * 0.5f, 0.f); Heartbeat = nullptr; }
}

void ATSScenarioDirector::FadeSadMusic(float Seconds)
{
	if (SadMusic) { SadMusic->FadeOut(Seconds, 0.f); SadMusic = nullptr; }
}

void ATSScenarioDirector::Speak(const TCHAR* Line, float Seconds)
{
	Say = Line; SayLeft = Seconds;
}

void ATSScenarioDirector::InitScenario()
{
	bInit = true; Clock = 0.f; ReachLeft = 0.f; bFateSent = false;
	CutT = -1.f; FateKind = 0; Seq = -1; SeqT = 0.f; SayLeft = 0.f; TalkStep = -1; GoodAnswers = 0; ReplyLeft = 0.f; bTalked = false; bStaying = false; SaveT = -1.f;
	bReleased = false; bChasePending = false; bReturning = false; bFatherHit = false; Phase = ETSScenarioPhase::Calm;
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->bClockHeld = false;
	// a new morning: quiet music under the street, a soft chime
	StopLoops(0.3f);
	if (SadMusic) { SadMusic->FadeOut(0.5f, 0.f); SadMusic = nullptr; }
	if (PhoneCam) { PhoneCam->Destroy(); PhoneCam = nullptr; }
	if (HitCam)
	{
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0)) if (APawn* P = PC->GetPawn()) PC->SetViewTargetWithBlend(P, 0.f);
		HitCam->Destroy(); HitCam = nullptr;
	}
	MorningMusic = TSAudio::Music(this, TEXT("SW_MusicMorning"), 1.f);
	if (MorningMusic) { MorningMusic->Stop(); MorningMusic->FadeIn(7.f, 0.8f); }
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->SetDanger(0.f);
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		if (ATSPlayerCharacter* P = Cast<ATSPlayerCharacter>(PC->GetPawn())) P->SetInputLocked(false);
	const int32 Try = TryNumber();
	if (Father)
	{
		Father->ResetState(FTransform(HomeRot, HomeLoc));
		// from the second morning on he is busy on his phone; talking to him is the last try's step
		if (Try >= 2) { Father->SetPhone(true); Father->Pose(Father->PhoneAnim); }
		Father->InteractText = Try >= 3 ? FText::FromString(TEXT("Talk to Dad")) : FText::GetEmpty();
	}
	if (Balloon && Balloon->GetBalloonState() != ETSBalloonState::Held) Balloon->ResetToHeld();

	// work backwards from the moment of the accident
	float RunTime = 2.f;
	FVector Spot = HomeLoc;
	if (Father && FatherChasePath && FatherChasePath->Spline)
	{
		const float Len = FatherChasePath->Spline->GetSplineLength();
		RunTime = Father->TravelTime(Len, true);
		Spot = FatherChasePath->Spline->GetLocationAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World);
	}
	ReleaseAt = AccidentGreenAt - ReachBeforeHit - RunTime - FatherReaction;
	if (Controller) Controller->AlignGreenTo(ReleaseAt);
	if (Car) Car->DriveToHit(Car->HitDistanceFor(Spot), AccidentGreenAt);
	UE_LOG(LogTimeStreet, Log, TEXT("Scenario started: accident at %.0f s"), AccidentGreenAt);
}

bool ATSScenarioDirector::CanStillTalk() const
{
	// any time before he steps out into the street
	return Phase == ETSScenarioPhase::Calm || Phase == ETSScenarioPhase::BalloonLoose ||
		(Phase == ETSScenarioPhase::FatherChasing && !bReturning && Father && FVector::Dist2D(Father->GetActorLocation(), HomeLoc) < 220.f);
}

void ATSScenarioDirector::GuideBalloon(float ArriveIn)
{
	if (!Balloon || !FatherChasePath || !FatherChasePath->Spline) return;
	USplineComponent* Sp = FatherChasePath->Spline;
	const float Len = Sp->GetSplineLength();
	const FVector End = Sp->GetLocationAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World);
	const FVector Dir = Sp->GetDirectionAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World).GetSafeNormal2D();
	// a little ahead of where he stops, the balloon just above his outstretched fingers
	Balloon->GuideTo(FVector(End.X, End.Y, End.Z + 150.f) + Dir * 105.f, ArriveIn);
}

void ATSScenarioDirector::GoBack()
{
	if (Balloon) Balloon->EndGuide();
	Father->bChaseReach = false;
	ReachLeft = 0.f; bChasePending = false; bReturning = true;
	Phase = ETSScenarioPhase::FatherChasing;
	Father->MoveAlong(FatherChasePath, false, true, true); // turn around from where he is
}

void ATSScenarioDirector::Tick(float DT)
{
	Super::Tick(DT);
	if (!bInit) return;
	ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
	if (!GM || GM->GetRoundState() != ETSRoundState::Running) return;
	if (CutT >= 0.f) { TickCut(DT); return; }
	if (IsTalking() || SaveT >= 0.f) HideBystanders();
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (IsTalking())
	{
		// the morning holds its breath while they talk
		if (ReplyLeft > 0.f)
		{
			const float Before = ReplyLeft;
			// whoever is speaking finishes before the other answers
			if (TSAudio::Speaking() && ((Before > 1.2f && Before - DT <= 1.2f) || Before <= DT)) return;
			ReplyLeft -= DT;
			if (TalkStep == 0 && Before > 1.2f && ReplyLeft <= 1.2f && Father)
			{
				Father->SetPhone(false);            // "I'll call you back. There. It's in my pocket."
				Father->Pose(Father->IdleAnim);
			}
			if (ReplyLeft <= 0.f && ++TalkStep >= 3) EndTalk();
		}
		else if (PC)
		{
			if (PC->WasInputKeyJustPressed(EKeys::One) || PC->WasInputKeyJustPressed(EKeys::NumPadOne)) ChooseTalk(0);
			else if (PC->WasInputKeyJustPressed(EKeys::Two) || PC->WasInputKeyJustPressed(EKeys::NumPadTwo)) ChooseTalk(1);
		}
		return;
	}
	Clock += DT;

	// a car that was stopped (button or something in the road) counts as a save
	if (SaveT < 0.f && !bFatherHit && !bFateSent && Car && Car->HasStopped()) Saved();
	if (SayLeft > 0.f && (SayLeft > 0.5f || !TSAudio::Speaking())) SayLeft -= DT;
	if (SaveT >= 0.f && !bFatherHit)
	{
		const float Before = SaveT;
		SaveT += DT;
		// he simply sets off for work
		if (Before < 1.5f && SaveT >= 1.5f) StartWalkToWork();
		if (Seq >= 0) TickWalk(DT);
		// the camera follows Dad on his way; when the car comes, first what he is doing, then both him and the car
		if (Father && PC && PC->PlayerCameraManager)
		{
			FVector Look = Father->GetActorLocation() + FVector(0, 0, 30.f);
			if (bFateSent && Car && SeqT > 1.4f) Look = FMath::Lerp(Look, Car->GetActorLocation() + FVector(0, 0, 60.f), 0.45f);
			if (HitCam)
			{
				// Dad and the car, until the hit; then stay on Dad
				FVector L = Father->GetActorLocation() + FVector(0, 0, 20.f);
				if (Car && !bFatherHit) L = FMath::Lerp(L, Car->GetActorLocation() + FVector(0, 0, 60.f), FMath::Clamp(0.15f * SeqT, 0.f, 0.35f));
				HitCam->SetActorRotation(FMath::RInterpTo(HitCam->GetActorRotation(), (L - HitCam->GetActorLocation()).Rotation(), DT, 3.f));
			}
			else PC->SetControlRotation(FMath::RInterpTo(PC->GetControlRotation(), (Look - PC->PlayerCameraManager->GetCameraLocation()).Rotation(), DT, 3.5f));
		}
		return;
	}

	if (!bReleased && Clock >= ReleaseAt)
	{
		bReleased = true;
		if (Balloon) Balloon->Release();
	}
	if (bChasePending && !bStaying && Clock >= ChaseAt && Father && !bFatherHit)
	{
		bChasePending = false;
		Phase = ETSScenarioPhase::FatherChasing;
		Father->bChaseReach = true;
		Father->MoveAlong(FatherChasePath, true, false);
	}
	if (Father && !Father->InteractText.IsEmpty() && Phase != ETSScenarioPhase::Calm && !CanStillTalk()) Father->InteractText = FText::GetEmpty();
	// the car never came: he gives up on the balloon and walks back
	if (ReachLeft > 0.f && !bFatherHit)
	{
		ReachLeft -= DT;
		if (ReachLeft <= 0.f && Father) GoBack();
	}
	// the car never reached him (something stopped it): he still has to go to work
	if (SaveT < 0.f && !bFateSent && !bFatherHit && Clock >= AccidentGreenAt + FateDelay) Saved();
}

int32 ATSScenarioDirector::TryNumber() const
{
	const ATSGameMode* G = GetWorld()->GetAuthGameMode<ATSGameMode>();
	return G ? G->GetAttemptNumber() : 1;
}

namespace
{
	// the east corner of the crossing: the button pole, the curb, and the near lane where the cars come
	const FVector ButtonSpot(-10700.f, 1389.f, 0.f);   // straight ahead of him, so he faces due west
	const FVector ButtonStand(-10590.f, 1389.f, 0.f);  // his right fingertip lands on the knob
	// a little north of the people crossing at y=870, so they pass beside him, not into him
	const FVector CurbSpot(-10650.f, 1010.f, 0.f);
	const FVector LaneSpot(-11185.f, 1010.f, 0.f);
}

void ATSScenarioDirector::StartWalkToWork()
{
	if (!Father || bFatherHit) return;
	const int32 Try = TryNumber();
	FateKind = FMath::Clamp(Try, 1, 3);
	bReturning = false; bChasePending = false; ReachLeft = 0.f; Phase = ETSScenarioPhase::Resolved;
	Father->InteractText = FText::GetEmpty();
	const FVector Z(0.f, 0.f, Father->GetActorLocation().Z);
	if (Try <= 1)
	{
		Speak(TEXT("Thanks, kiddo. Now I really have to go to work."), 4.f);
		if (Controller) Controller->ForceState(ETSLightState::CarGreen, 60.f);
		Seq = SeqToButton; Father->WalkTo(ButtonStand + Z);
	}
	else if (Try == 2)
	{
		// busy on the phone: straight to the road, no looking, no waiting
		Speak(TEXT("(on the phone) Yes, yes, I'm on my way... I'm crossing now."), 4.5f);
		Father->SetPhone(true);
		Seq = SeqToCurb; Father->WalkTo(CurbSpot + Z);
	}
	else
	{
		Speak(TEXT("Okay, off to work. I'll cross the right way, I promise."), 4.f);
		Seq = SeqToButton; Father->WalkTo(ButtonStand + Z);
	}
	SeqT = 0.f;
}

void ATSScenarioDirector::OnWalkArrived()
{
	const int32 Try = TryNumber();
	const FVector Z(0.f, 0.f, Father->GetActorLocation().Z);
	SeqT = 0.f;
	switch (Seq)
	{
	case SeqToButton:
		Father->FaceTowards(ButtonSpot + Z);
		Father->PoseOnce(Father->PressAnim);
		Seq = SeqPressing;
		{
			// the button beeps and glows when his finger reaches it
			FTimerHandle H;
			GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this]()
			{
				const FVector B(-10629.f, 1380.f, 132.f);
				TSAudio::At(this, TEXT("SW_ButtonBeep"), B, 1.f);
				ATSBurst::Spawn(this, B, 8, FLinearColor(0.3f, 1.f, 0.4f), 90.f, 0.025f, 0.7f, -30.f, 900.f);
			}), 1.1f, false);
		}
		break;
	case SeqToCurb:
		Seq = SeqToLane;
		Father->WalkTo(LaneSpot + Z);
		break;
	case SeqToLane:
		Seq = SeqCar;
		if (Try <= 1)
		{
			// he thinks the cars have red now
			SendCar(TEXT("He pressed the button and walked out right away.\nThe light was still green for the cars."));
			Father->FaceTowards(Car->GetActorLocation());
		}
		else if (Try == 2)
		{
			Father->Pose(Father->PhoneAnim);   // still talking, never looks up
			SendCar(TEXT("He was busy on the phone and never looked up.\nHe walked out before the light changed."));
		}
		else
		{
			// the phone slips out of his pocket; a camera low on the road watches it fall
			Seq = SeqPhoneFall;
			Father->SetPhone(false);
			Father->Pose(Father->IdleAnim);
			Father->FallPhone();
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
			{
				const FVector F = Father->GetActorForwardVector(), R = Father->GetActorRightVector();
				const FVector From = Father->GetActorLocation() + F * 230.f - R * 200.f - FVector(0, 0, 40.f);
				PhoneCam = GetWorld()->SpawnActor<ACameraActor>(From, (Father->GetActorLocation() - FVector(0, 0, 30) - From).Rotation());
				if (PhoneCam) { PhoneCam->GetCameraComponent()->bConstrainAspectRatio = false; PhoneCam->GetCameraComponent()->SetFieldOfView(70.f); PC->SetViewTargetWithBlend(PhoneCam, 0.f); ClearTheRoad(); }
			}
		}
		break;
	default: break;
	}
}

void ATSScenarioDirector::TickWalk(float DT)
{
	SeqT += DT;
	const FVector Z(0.f, 0.f, Father->GetActorLocation().Z);
	if (Seq == SeqPhoneFall || Seq == SeqBending)
	{
		if (PhoneCam)
		{
			const FVector Look = FMath::Lerp(Father->GetPhoneLocation(), Father->GetActorLocation() - FVector(0, 0, 20), Seq == SeqBending ? 0.5f : 0.25f);
			PhoneCam->SetActorRotation(FMath::RInterpTo(PhoneCam->GetActorRotation(), (Look - PhoneCam->GetActorLocation()).Rotation(), DT, 5.f));
		}
		if (Seq == SeqPhoneFall && SeqT >= 0.5f && SayLeft <= 0.f) Speak(TEXT("Oh no, my phone!"), 3.f);
		if (Seq == SeqPhoneFall && SeqT >= 1.f && !Father->IsPhoneFalling())
		{
			Seq = SeqBending; SeqT = 0.f;
			Father->FaceTowards(Father->GetPhoneLocation());
			Father->PoseOnce(Father->PickUpAnim);
		}
		else if (Seq == SeqBending && SeqT >= 0.35f)
		{
			Seq = SeqCar;
			if (Controller) Controller->ForceState(ETSLightState::CarGreen, 60.f);
			SendCar(TEXT("His phone fell on the crossing. He bent down to pick it up\nand did not see the light turn green."), 0.95f);   // it lands as his fingers reach the phone
		}
		return;
	}
	if (Seq == SeqPressing && SeqT >= 2.3f)
	{
		SeqT = 0.f;
		if (TryNumber() <= 1)
		{
			// the button was pressed, so the cars must have red... but the light has not changed yet
			Speak(TEXT("There. Now it's red for the cars."), 3.f);
			Seq = SeqToCurb; Father->WalkTo(CurbSpot + Z);
		}
		else
		{
			if (Controller) Controller->ForceState(ETSLightState::CarRed, 60.f);
			Speak(TEXT("Now we wait for the green man... there it is."), 3.5f);
			Seq = SeqWaitRed; Father->Pose(Father->IdleAnim);
		}
	}
	else if (Seq == SeqWaitRed && SeqT >= 2.f)
	{
		Seq = SeqToCurb; Father->WalkTo(CurbSpot + Z);
	}
}

void ATSScenarioDirector::SendCar(const TCHAR* Reason, float HitIn)
{
	if (!Car || bFateSent) return;
	bFateSent = true;
	// the music stops in the middle of its phrase; only the street, a low rumble and a heart are left
	if (MorningMusic) { MorningMusic->FadeOut(2.8f, 0.f); MorningMusic = nullptr; }
	TSAudio::TwoD(this, TEXT("SW_StingTwist"), 1.1f);
	if (Heartbeat) Heartbeat->Stop();
	Heartbeat = TSAudio::Music(this, TEXT("SW_Heartbeat"), 1.2f);
	if (Heartbeat) { Heartbeat->Stop(); Heartbeat->FadeIn(1.5f, 1.f); }
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->SetDanger(1.f);
	// a film camera across the road: Dad in the lane and the car coming, nothing in between
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		const FVector From(-11700.f, 260.f, 230.f);
		HitCam = GetWorld()->SpawnActor<ACameraActor>(From, (Father->GetActorLocation() - From).Rotation());
		if (HitCam) { HitCam->GetCameraComponent()->bConstrainAspectRatio = false; HitCam->GetCameraComponent()->SetFieldOfView(80.f); PC->SetViewTargetWithBlend(HitCam, 0.f); ClearTheRoad(); }
		if (PhoneCam) { PhoneCam->SetLifeSpan(1.5f); PhoneCam = nullptr; }
	}
	Car->HitReason = Reason;
	Car->DriveFate(Father->GetActorLocation(), HitIn);
	UE_LOG(LogTimeStreet, Log, TEXT("Walk to work: car sent (try %d)"), TryNumber());
}

void ATSScenarioDirector::HideBystanders()
{
	for (TActorIterator<ATSStoryCharacter> It(GetWorld()); It; ++It)
		if (*It != Father && *It != Boy) It->SetActorHiddenInGame(true);
}

void ATSScenarioDirector::ClearTheRoad()
{
	for (TActorIterator<ATSStoryCharacter> It(GetWorld()); It; ++It)
		if (*It != Father) It->FinishCrossing();
}

FText ATSScenarioDirector::GetCutCaption() const
{
	return FText::FromString(TEXT("The light starts to change..."));
}

void ATSScenarioDirector::OnWalkButton()
{
	// pressing the button is the second morning's step
	if (!bInit || TryNumber() != 2 || bFatherHit || bFateSent || IsTalking() || CutT >= 0.f || SaveT >= 0.f) return;
	CutT = 0.f; bLightChanged = false;
	TSAudio::TwoD(this, TEXT("SW_Whoosh"), 0.7f);
	for (AActor* A : { (AActor*)Father, (AActor*)Boy, (AActor*)Balloon }) if (A) A->CustomTimeDilation = 0.f;
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->bClockHeld = true;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (ATSPlayerCharacter* P = PC ? Cast<ATSPlayerCharacter>(PC->GetPawn()) : nullptr) P->SetInputLocked(true);
	CutCam = GetWorld()->SpawnActor<ACameraActor>(FVector(-10930.f, 1820.f, 360.f), FRotator::ZeroRotator);
	if (CutCam && PC) { CutCam->GetCameraComponent()->bConstrainAspectRatio = false; PC->SetViewTargetWithBlend(CutCam, 0.9f, VTBlend_EaseInOut, 2.f); }
}

void ATSScenarioDirector::TickCut(float DT)
{
	CutT += DT;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (CutCam)
	{
		if (!bLightChanged && CutT >= 1.f)
		{
			bLightChanged = true;
			ClearTheRoad();
			if (Controller) Controller->ForceState(ETSLightState::CarYellow, 60.f);
		}
		if (CutT < 2.2f)
		{
			// close on the lamps of the light by the button the player pressed, as green goes to yellow
			const FVector Light(-10650.f, 1400.f, 430.f);
			const FVector From = FMath::Lerp(FVector(-10560.f, 1690.f, 470.f), FVector(-10615.f, 1545.f, 445.f), FMath::SmoothStep(0.f, 2.2f, CutT));
			CutCam->SetActorLocationAndRotation(From, (Light - From).Rotation());
		}
		else
		{
			// and Dad, on the phone, does not even look
			const FVector From(-10760.f, 1180.f, 190.f);
			const FVector Look = Father ? Father->GetActorLocation() + FVector(0, 0, 40) : FVector(-10450.f, 760.f, 140.f);
			CutCam->SetActorLocationAndRotation(From, FMath::RInterpTo(CutCam->GetActorRotation(), (Look - From).Rotation(), DT, CutT < 2.3f ? 1000.f : 6.f));
		}
	}
	if (CutT < 4.f) return;
	CutT = -1.f;
	for (AActor* A : { (AActor*)Father, (AActor*)Boy, (AActor*)Balloon }) if (A) A->CustomTimeDilation = 1.f;
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->bClockHeld = false;
	if (ATSPlayerCharacter* P = PC ? Cast<ATSPlayerCharacter>(PC->GetPawn()) : nullptr) { P->SetInputLocked(false); PC->SetViewTargetWithBlend(P, 1.3f, VTBlend_EaseInOut, 2.f); }
	if (CutCam) { CutCam->SetLifeSpan(2.f); CutCam = nullptr; }   // it has to stay while the view glides back
	Saved();
}

void ATSScenarioDirector::OnBalloonState(ETSBalloonState S)
{
	if (S == ETSBalloonState::Floating)
	{
		Phase = ETSScenarioPhase::BalloonLoose;
		bChasePending = true; ChaseAt = Clock + FatherReaction;
		const float Run = (FatherChasePath && FatherChasePath->Spline && Father) ? Father->TravelTime(FatherChasePath->Spline->GetSplineLength(), true) : 2.f;
		GuideBalloon(FatherReaction + Run + 0.15f);
	}
	else if (S == ETSBalloonState::Caught || S == ETSBalloonState::Popped)
	{
		if (bFatherHit || bFateSent) return;
		if (Phase == ETSScenarioPhase::Calm || Phase == ETSScenarioPhase::BalloonLoose) { bChasePending = false; Phase = ETSScenarioPhase::Resolved; }
		Saved();
	}
}

void ATSScenarioDirector::OnFatherArrived(ATSStoryCharacter* C)
{
	if (Seq >= 0) { if (!bFatherHit) OnWalkArrived(); return; }
	if (bFatherHit || bFateSent) return;
	if (bReturning)
	{
		bReturning = false;
		Phase = ETSScenarioPhase::Resolved;
		return;
	}
	if (Phase == ETSScenarioPhase::FatherChasing)
	{
		Phase = ETSScenarioPhase::FatherDown;   // standing in the road, reaching for the balloon
		Father->bChaseReach = false;
		Father->Pose(Father->ReachAnim);
		Father->PoseLookAt = Balloon;   // reach towards the balloon, not along the path
		ReachLeft = ReachBeforeHit + 3.f;
	}
}

void ATSScenarioDirector::OnFatherUsed(ATSStoryCharacter* C)
{
	if (bFatherHit || bFateSent || bTalked || IsTalking() || !CanStillTalk()) return;
	StartTalk();
}

void ATSScenarioDirector::Freeze(bool bFreeze)
{
	const float Rate = bFreeze ? 0.f : 1.f;
	if (Car) Car->CustomTimeDilation = Rate;
	if (Balloon) Balloon->CustomTimeDilation = Rate;
	if (Controller) Controller->CustomTimeDilation = Rate;
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->bClockHeld = bFreeze;
}

void ATSScenarioDirector::StartTalk()
{
	TalkStep = 0; GoodAnswers = 0; ReplyLeft = 0.f; Reply.Empty(); bTalked = true;
	TSAudio::TwoD(this, TEXT("SW_TalkOpen"), 0.7f);
	Father->InteractText = FText::GetEmpty();
	bWasChasing = Phase == ETSScenarioPhase::FatherChasing;
	Father->StopMoving();
	Freeze(true);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (ATSPlayerCharacter* P = PC ? Cast<ATSPlayerCharacter>(PC->GetPawn()) : nullptr)
	{
		P->SetInputLocked(true);
		Father->FaceTowards(P->GetActorLocation());
		PC->SetControlRotation((Father->GetActorLocation() + FVector(0, 0, 55) - P->Camera->GetComponentLocation()).Rotation());
	}
}

namespace
{
	const TCHAR* TalkAsk[3][2] = {
		{ TEXT("Dad, can you put the phone away? Talk to me."), TEXT("Is that work again?") },
		{ TEXT("Tell me about when you were little."), TEXT("Do you really have to go today?") },
		{ TEXT("Promise you'll look at the road, not your phone."), TEXT("Dad... I love you.") } };
	const TCHAR* TalkReply[3][2] = {
		{ TEXT("...I'll call you back. There. It's in my pocket."), TEXT("It's always work, kiddo. Sorry.") },
		{ TEXT("Me? I once chased a kite for a whole afternoon."), TEXT("I do. But I'll be home for dinner.") },
		{ TEXT("I promise. Eyes on the road."), TEXT("I love you too, kiddo. Always.") } };
}

FText ATSScenarioDirector::GetTalkText() const
{
	if (!IsTalking()) return SayLeft > 0.f && !bFatherHit ? FText::FromString(FString::Printf(TEXT("Dad: %s"), *Say)) : FText::GetEmpty();
	if (ReplyLeft > 1.2f) return FText::FromString(FString::Printf(TEXT("You: %s"), *Ask));
	if (ReplyLeft > 0.f) return FText::FromString(FString::Printf(TEXT("Dad: %s"), *Reply));
	static const TCHAR* Opening[3] = { TEXT("Dad: (on the phone) Hold on... What is it, kiddo?"), TEXT("Dad: Anything else?"), TEXT("Dad: I have to go to work soon...") };
	return FText::FromString(FString::Printf(TEXT("%s\n\n[1]  %s\n[2]  %s"), Opening[TalkStep], TalkAsk[TalkStep][0], TalkAsk[TalkStep][1]));
}

void ATSScenarioDirector::ChooseTalk(int32 Choice)
{
	if (!IsTalking() || ReplyLeft > 0.f || Choice < 0 || Choice > 1) return;
	Reply = TalkReply[TalkStep][Choice];
	Ask = TalkAsk[TalkStep][Choice];
	TSAudio::TwoD(this, TEXT("SW_TalkChoice"), 0.7f);
	ReplyLeft = 1.2f + 1.2f;   // first the boy's words, then Dad's answer
	if (Choice == 0) ++GoodAnswers;   // the answers that keep him close
	if (TalkStep == 2 && Choice == 1)
		if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) { GI->bToldLove = true; GI->SaveProgress(); }
}

void ATSScenarioDirector::EndTalk()
{
	TalkStep = -1;
	Freeze(false);
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (ATSPlayerCharacter* P = PC ? Cast<ATSPlayerCharacter>(PC->GetPawn()) : nullptr) P->SetInputLocked(false);
	if (GoodAnswers > 0)
	{
		Father->SetPhone(false);   // he put the phone away for you
		bStaying = true; bChasePending = false;
		if (bWasChasing) GoBack();
		else { Phase = ETSScenarioPhase::Resolved; Father->StopMoving(); }
		Saved();
	}
	else if (bWasChasing) Father->MoveAlong(FatherChasePath, true, false, true);
	else { Father->SetActorRotation(HomeRot); Father->Pose(Father->IdleAnim); }
}

void ATSScenarioDirector::Saved()
{
	if (SaveT >= 0.f || bFatherHit || bFateSent) return;
	SaveT = 0.f; bStaying = true; bChasePending = false;
	// this morning's danger is gone: the car is off the road and the clock stops
	if (Car) Car->Park();
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->bClockHeld = true;
	// from here on it plays like a scene: the player watches Dad
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		if (ATSPlayerCharacter* P = Cast<ATSPlayerCharacter>(PC->GetPawn())) P->SetInputLocked(true);
	if ((Phase == ETSScenarioPhase::FatherChasing || Phase == ETSScenarioPhase::FatherDown) && Father && !bReturning) GoBack();
}

void ATSScenarioDirector::OnCarHit(AActor* A)
{
	const ATSStoryCar* By = Car;
	// the hit: a white flash, the world slows for a heartbeat, the screen shakes, dust
	if (Heartbeat) { Heartbeat->FadeOut(0.15f, 0.f); Heartbeat = nullptr; }
	StopLoops(0.7f);
	TSAudio::Shock(this);
	// silence first; then one guitar, on its own
	FTimerHandle H;
	GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		if (SadMusic || !bFatherHit) return;
		SadMusic = TSAudio::Music(this, TEXT("SW_MusicSad"), 1.2f);
		if (SadMusic) { SadMusic->Stop(); SadMusic->FadeIn(2.f, 1.f); }
	}), 2.6f, false);
	TSAudio::VoiceHoldUntil = FPlatformTime::Seconds() + 1.2;
	if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) { Fx->Flash(FLinearColor(2.4f, 2.4f, 2.4f), 0.45f); Fx->Shake(1.f, 0.8f); Fx->SlowMo(0.3f, 0.7f); Fx->Fringe(4.f, 1.f); }
	if (Father) ATSBurst::Spawn(this, Father->GetActorLocation() - FVector(0, 0, 60), 18, FLinearColor(0.42f, 0.4f, 0.37f), 380.f, 0.05f, 1.4f, 900.f, 0.f, true, 0.8f);
	bFatherHit = true; Phase = ETSScenarioPhase::Resolved;
	bChasePending = false; ReachLeft = 0.f;
	if (Balloon) Balloon->EndGuide();
	if (Father && By) Father->Knockdown(By->GetActorForwardVector() * FMath::Clamp(By->GetSpeed() * 0.95f, 650.f, 950.f) + FVector(0, 0, 230.f));
}

void ATSScenarioDirector::ResolveTimeUp()
{
	// let a car that is on its way arrive
	if (SaveT >= 0.f || bFateSent) return;
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>())
		GM->FailRound(FText::FromString(TEXT("Time is up.")));
}
