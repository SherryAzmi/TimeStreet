import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')

def sub(p, a, b, count=1):
    s = open(p, encoding='utf8').read()
    assert a in s, (p, a[:80])
    open(p, 'w', encoding='utf8').write(s.replace(a, b, count))

# ---------------- dream director: car is placed when the dream (not the intro card) starts
sub('TSDreamDirector.h', '	float HitAt = -1.f;', '	float HitAt = -1.f;\n	float SkipLock = 0.f;')
sub('TSDreamDirector.cpp', '	Car->TeleportToDistance(Car->GetStopDistance() - 70.f);\n	Father->OnArrived', '	Father->OnArrived')
sub('TSDreamDirector.cpp', '	if (Controller) Controller->AlignGreenTo(GreenAt);\n	if (APlayerController* PC',
    '	if (Controller) Controller->AlignGreenTo(GreenAt);\n	if (Car) Car->TeleportToDistance(Car->GetStopDistance() - 70.f);   // waits at the red light\n	if (APlayerController* PC')

# ---------------- car: engine sound, teleport for the dream, default sounds
sub('TSStoryCar.h', 'class USplineComponent;', 'class USplineComponent;\nclass UAudioComponent;')
sub('TSStoryCar.h', '	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") USoundBase* BrakeSound = nullptr;',
    '	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") USoundBase* BrakeSound = nullptr;\n	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") USoundBase* EngineSound = nullptr;')
sub('TSStoryCar.h', 'void SetStartDelay(float Seconds) { StartDelay = Seconds; Clock = 0.f; bStarted = false; Speed = 0.f; Dist = 0.f; SnapToPath(); }',
    'void SetStartDelay(float Seconds) { StartDelay = Seconds; Clock = 0.f; bStarted = false; Speed = 0.f; Dist = 0.f; bHit = false; bWasBlocked = false; SnapToPath(); }')
sub('TSStoryCar.h', '	UFUNCTION(BlueprintCallable) void StartDriving() { bStarted = true; }',
    '	UFUNCTION(BlueprintCallable) void StartDriving() { bStarted = true; }\n	/** Put the car on its route at this distance, stopped, and let it drive from there (used by the dream). */\n	UFUNCTION(BlueprintCallable) void TeleportToDistance(float NewDist);\n	UFUNCTION(BlueprintPure) float GetStopDistance() const { return StopDist; }')
sub('TSStoryCar.h', '	void Step(float DT);', '	void Step(float DT);\n	void UpdateEngine();\n	UPROPERTY() UAudioComponent* EngineAudio = nullptr;')
sub('TSStoryCar.cpp', '#include "CollisionQueryParams.h"', '#include "CollisionQueryParams.h"\n#include "TSAudio.h"\n#include "Components/AudioComponent.h"')
sub('TSStoryCar.cpp', '	HitBox->SetGenerateOverlapEvents(true);\n}', '''	HitBox->SetGenerateOverlapEvents(true);
	EngineAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("EngineAudio"));
	EngineAudio->SetupAttachment(RootComponent);
	EngineAudio->bAutoActivate = false;
}''')
sub('TSStoryCar.cpp', '	HitBox->OnComponentBeginOverlap.AddDynamic(this, &ATSStoryCar::OnHitOverlap);\n}', '''	HitBox->OnComponentBeginOverlap.AddDynamic(this, &ATSStoryCar::OnHitOverlap);
	if (!HornSound) HornSound = TSAudio::Load(TEXT("SW_CarHorn"));
	if (!BrakeSound) BrakeSound = TSAudio::Load(TEXT("SW_TireScreech"));
	if (!EngineSound) EngineSound = TSAudio::Load(TEXT("SW_CarEngine"));
	if (EngineSound)
	{
		EngineAudio->SetSound(EngineSound);
		EngineAudio->bAllowSpatialization = true;
		EngineAudio->bOverrideAttenuation = true;
		EngineAudio->AttenuationOverrides.bAttenuate = true;
		EngineAudio->AttenuationOverrides.bSpatialize = true;
		EngineAudio->AttenuationOverrides.AttenuationShape = EAttenuationShape::Sphere;
		EngineAudio->AttenuationOverrides.AttenuationShapeExtents = FVector(900.f, 0.f, 0.f);
		EngineAudio->AttenuationOverrides.FalloffDistance = 6500.f;
		EngineAudio->SetVolumeMultiplier(0.f);
		EngineAudio->Play();
	}
}

void ATSStoryCar::TeleportToDistance(float NewDist)
{
	Dist = FMath::Clamp(NewDist, 0.f, SplineLen);
	Speed = 0.f; bStarted = true; bHit = false; bWasBlocked = false;
	SnapToPath();
}

void ATSStoryCar::UpdateEngine()
{
	if (!EngineAudio || !EngineSound) return;
	const float S01 = FMath::Clamp(Speed / FMath::Max(MaxSpeed, 1.f), 0.f, 1.f);
	EngineAudio->SetVolumeMultiplier(bStarted ? FMath::Lerp(0.3f, 1.f, S01) : 0.f);
	EngineAudio->SetPitchMultiplier(0.65f + 1.15f * S01);
}''')
sub('TSStoryCar.cpp', 'if (HornSound) UGameplayStatics::PlaySoundAtLocation(this, HornSound, GetActorLocation()); }', 'TSAudio::At(this, HornSound, GetActorLocation(), 1.2f); }')
sub('TSStoryCar.cpp', '	while (Rem > KINDA_SMALL_NUMBER) { const float S = FMath::Min(Rem, 0.033f); Step(S); Rem -= S; }',
    '	while (Rem > KINDA_SMALL_NUMBER) { const float S = FMath::Min(Rem, 0.033f); Step(S); Rem -= S; }\n	UpdateEngine();')
sub('TSStoryCar.cpp', 'if (BrakeSound) UGameplayStatics::PlaySoundAtLocation(this, BrakeSound, GetActorLocation());', 'TSAudio::At(this, BrakeSound, GetActorLocation(), 1.2f);')

# ---------------- story character: procedural motion for static people, reset for the dream
sub('TSStoryCharacter.h', '	void SetPlaceholderDown(bool bDown);',
    '''	void SetPlaceholderDown(bool bDown);
	void UpdatePlaceholderPose(float DT);
	float AnimTime = 0.f, AnimPhase = 0.f, FallBlend = 0.f;''')
sub('TSStoryCharacter.h', '	UFUNCTION(BlueprintCallable) void FaceTowards(FVector Point);',
    '	UFUNCTION(BlueprintCallable) void FaceTowards(FVector Point);\n	/** Back to standing at Home: used after the dream replayed the accident. */\n	UFUNCTION(BlueprintCallable) void ResetState(const FTransform& Home);')
sub('TSStoryCharacter.cpp', '''	Placeholder->SetRelativeRotation(bDown ? FQuat(FRotator(-90.f, 0.f, 0.f)) * PlaceholderBaseRot : PlaceholderBaseRot);
	Placeholder->SetRelativeLocation(bDown ? FVector(PlaceholderBaseLoc.X, PlaceholderBaseLoc.Y, PlaceholderLyingZ) : PlaceholderBaseLoc);''',
    '	(void)bDown; // the pose is driven every frame from the character state, see UpdatePlaceholderPose')
sub('TSStoryCharacter.cpp', '	PlaceholderBaseLoc = Placeholder->GetRelativeLocation();\n', '	PlaceholderBaseLoc = Placeholder->GetRelativeLocation();\n	AnimPhase = float(GetUniqueID() % 997) * 0.07f;\n')
sub('TSStoryCharacter.cpp', 'void ATSStoryCharacter::Tick(float DT)\n{\n	Super::Tick(DT);', 'void ATSStoryCharacter::Tick(float DT)\n{\n	Super::Tick(DT);\n	AnimTime += DT;\n	UpdatePlaceholderPose(DT);')
open('TSStoryCharacter.cpp', 'a', encoding='utf8').write('''
void ATSStoryCharacter::UpdatePlaceholderPose(float DT)
{
	// Static models cannot play animations, so give them life with motion: weight shifts and head turns when idle,
	// bounce, sway and a forward lean when walking or running, and a proper fall and stand-up.
	if (Mesh->GetSkeletalMeshAsset()) return;
	const bool bDown = State == ETSCharState::Fallen || State == ETSCharState::KnockedDown;
	FallBlend = FMath::FInterpConstantTo(FallBlend, bDown ? 1.f : 0.f, DT, bDown ? 3.2f : 1.0f);
	const float Ease = FMath::SmoothStep(0.f, 1.f, FallBlend);
	const float T = AnimTime + AnimPhase;
	float Bob = 0.f, Lean = 0.f, Roll = 0.f, Yaw = 0.f;
	if (!bDown)
	{
		if (State == ETSCharState::Walking || State == ETSCharState::Running)
		{
			const bool bRun = State == ETSCharState::Running;
			const float Speed = bRun ? RunSpeed : WalkSpeed;
			const float StepHz = FMath::Clamp(Speed / 85.f, 1.5f, 3.4f);
			const float Phase = PI * StepHz * T;
			Bob = (bRun ? 4.5f : 2.4f) * FMath::Abs(FMath::Sin(Phase));
			Lean = bRun ? 13.f : 3.f;
			Roll = (bRun ? 4.f : 2.2f) * FMath::Sin(Phase);
			Yaw = (bRun ? 3.f : 2.f) * FMath::Sin(Phase + 0.8f);
		}
		else
		{
			Yaw = 7.f * FMath::Sin(T * 0.31f) * FMath::Sin(T * 0.113f + 1.f);
			Roll = 0.9f * FMath::Sin(T * 0.8f);
			Bob = 0.5f * FMath::Sin(T * 1.35f);
			Lean = 0.8f * FMath::Sin(T * 0.5f);
		}
	}
	// negative pitch about the character's own side-to-side axis leans or falls forward
	const FQuat Q = FQuat(FRotator(-(Lean + 90.f * Ease), 0.f, 0.f)) * FQuat(FRotator(0.f, Yaw, 0.f)) * FQuat(FRotator(0.f, 0.f, Roll)) * PlaceholderBaseRot;
	const float Z = FMath::Lerp(PlaceholderBaseLoc.Z, PlaceholderLyingZ, Ease) + Bob;
	Placeholder->SetRelativeLocationAndRotation(FVector(PlaceholderBaseLoc.X, PlaceholderBaseLoc.Y, Z), Q);
}

void ATSStoryCharacter::ResetState(const FTransform& Home)
{
	CurPath = nullptr; FallLeft = 0.f; FallBlend = 0.f;
	Capsule->SetCollisionProfileName(TEXT("Pawn"));
	Capsule->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	Capsule->SetGenerateOverlapEvents(true);
	SetActorTransform(Home);
	SetState(ETSCharState::Idle);
}
''')

# ---------------- balloon: back to the boy's hand
sub('TSBalloon.h', '	virtual void OnConstruction(const FTransform& T) override;', '	virtual void OnConstruction(const FTransform& T) override;\n	virtual void BeginPlay() override;\n	/** Put the balloon back in the boy\'s hand (after the dream). */\n	UFUNCTION(BlueprintCallable) void ResetToHeld();')
sub('TSBalloon.h', '	float Time = 0.f;', '	float Time = 0.f;\n	UPROPERTY() USceneComponent* HeldParent = nullptr;\n	FName HeldSocket;\n	FVector HeldRelLoc = FVector::ZeroVector;\n	FRotator HeldRelRot = FRotator::ZeroRotator;')
sub('TSBalloon.cpp', '#include "Kismet/GameplayStatics.h"', '#include "Kismet/GameplayStatics.h"\n#include "TSAudio.h"')
sub('TSBalloon.cpp', 'void ATSBalloon::SetState(ETSBalloonState S)', '''void ATSBalloon::BeginPlay()
{
	Super::BeginPlay();
	if (!PopSound) PopSound = TSAudio::Load(TEXT("SW_BalloonPop"));
	if (USceneComponent* P = RootComponent->GetAttachParent())
	{
		HeldParent = P; HeldSocket = RootComponent->GetAttachSocketName();
		HeldRelLoc = RootComponent->GetRelativeLocation(); HeldRelRot = RootComponent->GetRelativeRotation();
	}
}

void ATSBalloon::ResetToHeld()
{
	Holder = nullptr; Dist = 0.f;
	SetActorHiddenInGame(false);
	SetActorEnableCollision(true);
	if (HeldParent)
	{
		AttachToComponent(HeldParent, FAttachmentTransformRules::KeepRelativeTransform, HeldSocket);
		RootComponent->SetRelativeLocation(HeldRelLoc);
		RootComponent->SetRelativeRotation(HeldRelRot);
	}
	State = ETSBalloonState::Held;
}

void ATSBalloon::SetState(ETSBalloonState S)''')
sub('TSBalloon.cpp', 'if (PopSound) UGameplayStatics::PlaySoundAtLocation(this, PopSound, GetActorLocation());', 'TSAudio::At(this, PopSound, GetActorLocation(), 1.2f);')

# ---------------- scenario: start every round from a clean slate (the dream moved things around)
sub('TSScenarioDirector.cpp', '	bInit = true; Clock = 0.f;', '''	bInit = true; Clock = 0.f;
	bReleased = false; bChasePending = false; bReturning = false; bFatherHit = false; Phase = ETSScenarioPhase::Calm;
	if (Father) Father->ResetState(FTransform(HomeRot, HomeLoc));
	if (Balloon && Balloon->GetBalloonState() != ETSBalloonState::Held) Balloon->ResetToHeld();''')

# ---------------- doors and button: default sounds, heard by distance
sub('TSDoor.cpp', '#include "Kismet/GameplayStatics.h"', '#include "Kismet/GameplayStatics.h"\n#include "TSAudio.h"')
sub('TSDoor.cpp', '	bOpen = bStartOpen;', '	bOpen = bStartOpen;\n	if (!OpenSound) OpenSound = TSAudio::Load(TEXT("SW_DoorOpen"));\n	if (!CloseSound) CloseSound = TSAudio::Load(TEXT("SW_DoorClose"));')
sub('TSDoor.cpp', 'if (USoundBase* S = bOpen ? OpenSound : CloseSound) UGameplayStatics::PlaySoundAtLocation(this, S, GetActorLocation());', 'TSAudio::At(this, bOpen ? OpenSound : CloseSound, GetActorLocation(), 1.f);')
sub('TSCrosswalkButton.cpp', '#include "Kismet/GameplayStatics.h"', '#include "Kismet/GameplayStatics.h"\n#include "TSAudio.h"')
sub('TSCrosswalkButton.cpp', 'if (PressSound) UGameplayStatics::PlaySoundAtLocation(this, PressSound, GetActorLocation());', 'TSAudio::At(this, PressSound ? PressSound : TSAudio::Load(TEXT("SW_ButtonBeep")), GetActorLocation(), 1.f);')

# ---------------- player: footsteps and a breath when waking
sub('TSPlayerCharacter.h', '	float WakeT = 0.f;', '	float WakeT = 0.f;\n	float StepDist = 100.f;')
sub('TSPlayerCharacter.cpp', '#include "TSGameInstance.h"', '#include "TSGameInstance.h"\n#include "TSAudio.h"')
sub('TSPlayerCharacter.cpp', '	Camera->SetRelativeLocation(FVector(0, 0, -40.f));\n}', '	Camera->SetRelativeLocation(FVector(0, 0, -40.f));\n	TSAudio::TwoD(this, TEXT("SW_Breath"), 0.9f);\n}')
sub('TSPlayerCharacter.cpp', '	if (PC->WasInputKeyJustPressed(EKeys::SpaceBar)) Jump();', '''	if (PC->WasInputKeyJustPressed(EKeys::SpaceBar)) Jump();

	// footsteps
	const float Spd = GetVelocity().Size2D();
	if (GetCharacterMovement()->IsMovingOnGround() && Spd > 60.f)
	{
		StepDist += Spd * DT;
		if (StepDist >= (Spd > 450.f ? 190.f : 140.f))
		{
			StepDist = 0.f;
			TSAudio::TwoD(this, TEXT("SW_Footstep"), 0.5f, FMath::FRandRange(0.88f, 1.12f));
		}
	}
	else StepDist = 100.f;''')

# ---------------- game mode: the ticking clock gets louder and faster
sub('TSGameMode.h', '	FTimerHandle RestartTimer;', '	FTimerHandle RestartTimer;\n	float TickAcc = 0.f;')
sub('TSGameMode.cpp', '#include "TSEndingDirector.h"', '#include "TSEndingDirector.h"\n#include "TSAudio.h"')
sub('TSGameMode.cpp', '	TimeLeft = FMath::Max(0.f, TimeLeft - DT);', '''	TimeLeft = FMath::Max(0.f, TimeLeft - DT);
	// ticking clock: 1 tick a second, then up to 3 a second and twice as loud (+6 dB) in the last 30 seconds
	const float Urgency = FMath::Clamp((30.f - TimeLeft) / 30.f, 0.f, 1.f);
	TickAcc += DT * (1.f + 2.f * Urgency);
	if (TickAcc >= 1.f && TimeLeft > 0.f)
	{
		TickAcc = 0.f;
		TSAudio::TwoD(this, TEXT("SW_ClockTick"), 0.45f * (1.f + Urgency), 1.f + 0.15f * Urgency);
	}''')

# ---------------- endings: music for the two saved endings, silence for the bad one
sub('TSEndingDirector.cpp', '#include "TSPlayerCharacter.h"', '#include "TSPlayerCharacter.h"\n#include "TSAudio.h"')
sub('TSEndingDirector.cpp', '	if (ATSPlayerCharacter* P = Cast<ATSPlayerCharacter>(PC->GetPawn())) P->SetInputLocked(true);',
    '''	if (InEnding == ETSEnding::SavedClean) TSAudio::Music(this, TEXT("SW_MusicClean"), 0.8f);
	else if (InEnding == ETSEnding::SavedAtCost) TSAudio::Music(this, TEXT("SW_MusicCost"), 0.8f);
	if (ATSPlayerCharacter* P = Cast<ATSPlayerCharacter>(PC->GetPawn())) P->SetInputLocked(true);''')

# ---------------- widgets: full-screen story card
sub('TSWidgets.h', '	void SetDreamHint(const FText& Hint);', '	void SetDreamHint(const FText& Hint);\n	void SetStoryCard(const FText& Text);')
sub('TSWidgets.h', '	UPROPERTY() UCanvasPanel* Cinematic = nullptr;', '	UPROPERTY() UBorder* CardPanel = nullptr;\n	UPROPERTY() UTextBlock* CardText = nullptr;\n	UPROPERTY() UCanvasPanel* Cinematic = nullptr;')
sub('TSWidgets.cpp', '	// cinematic bars and captions (dream and endings)', '''	// full-screen black story cards ("you fall asleep...", "you wake up...")
	CardPanel = T->ConstructWidget<UBorder>();
	CardPanel->SetBrushColor(FLinearColor::Black);
	CardPanel->SetHorizontalAlignment(HAlign_Center);
	CardPanel->SetVerticalAlignment(VAlign_Center);
	USizeBox* CardWidth = T->ConstructWidget<USizeBox>();
	CardWidth->SetWidthOverride(1100.f);
	CardText = MakeText(T, FText::GetEmpty(), 36);
	CardText->SetAutoWrapText(true);
	CardWidth->SetContent(CardText);
	CardPanel->SetContent(CardWidth);
	Fill(Root, CardPanel);

	// cinematic bars and captions (dream and endings)''')
sub('TSWidgets.cpp', '	Visible(DreamCard, false);\n	Visible(Cinematic, false);', '	Visible(DreamCard, false);\n	Visible(CardPanel, false);\n	Visible(Cinematic, false);')
sub('TSWidgets.cpp', 'void UTSHUDWidget::SetDreamHint(const FText& Hint)', '''void UTSHUDWidget::SetStoryCard(const FText& InText)
{
	if (!CardPanel) return;
	CardText->SetText(InText);
	Visible(CardPanel, !InText.IsEmpty());
}

void UTSHUDWidget::SetDreamHint(const FText& Hint)''')
sub('TSHUD.cpp', '''		HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), It->CanSkip());
		// on later attempts the new hint is already shown during the dream
		const FText Hint = GM->GetCurrentHint();
		HUDWidget->ShowGameplay(false);
		HUDWidget->SetDreamHint(Hint);
		return;''', '''		const FText Card = It->GetCardText();
		HUDWidget->SetStoryCard(Card);
		HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), It->CanSkip());
		// on later attempts the new hint is already shown during the dream
		HUDWidget->ShowGameplay(false);
		HUDWidget->SetDreamHint(Card.IsEmpty() ? GM->GetCurrentHint() : FText::GetEmpty());
		return;''')
sub('TSHUD.cpp', '	HUDWidget->SetDreamHint(FText::GetEmpty());\n\n	if (RS == ETSRoundState::Won', '	HUDWidget->SetDreamHint(FText::GetEmpty());\n	HUDWidget->SetStoryCard(FText::GetEmpty());\n\n	if (RS == ETSRoundState::Won')
print('patched OK')
