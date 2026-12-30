import re
src=open('C:/ohq/unreal/Shahrat/Tools/patch_move.py').read().split("patch('TSStoryCharacter.h'")[0]; exec(src)
patch('TSDoor.h',[('	bool bOpen = false;\n','	bool bOpen = false;\n	float Swing = 0.f;\n')])
patch('TSPlayerCharacter.h',[
('	float StepDist = 100.f;\n','''	/** The body behind the eyes: steps, breathing, weight. Only moves the picture, never the aim. */
	virtual void CalcCamera(float DT, struct FMinimalViewInfo& Out) override;
	virtual void Landed(const FHitResult& Hit) override;
	void TickBody(float DT);
	float StepPhase = 0.f, Stride = 0.f, RunBlend = 0.f, BreathT = 0.f, Lean = 0.f, Dip = 0.f, DipVel = 0.f, Tired = 0.f, WakeRoll = 0.f;
	FVector2D Mouse = FVector2D::ZeroVector;
'''),
])
patch('TSPlayerCharacter.cpp',[
('	GetCharacterMovement()->JumpZVelocity = 420.f;\n','''	GetCharacterMovement()->JumpZVelocity = 420.f;
	// a person has weight: a few steps to get going, a short glide to stop
	GetCharacterMovement()->MaxAcceleration = 1100.f;
	GetCharacterMovement()->BrakingDecelerationWalking = 900.f;
	GetCharacterMovement()->GroundFriction = 5.f;
	GetCharacterMovement()->bUseSeparateBrakingFriction = true;
	GetCharacterMovement()->BrakingFriction = 1.2f;
'''),
('void ATSPlayerCharacter::Tick(float DT)\n{\n	Super::Tick(DT);\n','''void ATSPlayerCharacter::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	DipVel -= FMath::Clamp(FMath::Abs(GetCharacterMovement()->Velocity.Z) * 0.16f, 0.f, 90.f);
	TSAudio::TwoD(this, TEXT("SW_Step2"), 1.1f, 0.88f);
}

void ATSPlayerCharacter::TickBody(float DT)
{
	const FVector V = GetVelocity();
	const float Spd = V.Size2D();
	const bool bGround = GetCharacterMovement()->IsMovingOnGround();
	const float Run01 = FMath::Clamp((Spd - WalkSpeed) / FMath::Max(RunSpeed - WalkSpeed, 1.f), 0.f, 1.f);
	RunBlend = FMath::FInterpTo(RunBlend, Run01, DT, 4.f);
	Stride = FMath::FInterpTo(Stride, bGround ? FMath::Clamp(Spd / WalkSpeed, 0.f, 1.f) : 0.f, DT, 7.f);
	Tired = FMath::Clamp(Tired + DT * (Run01 > 0.5f ? 0.16f : -0.1f), 0.f, 1.f);
	BreathT += DT * FMath::Lerp(1.5f, 3.6f, Tired);
	// one step for every half turn of the phase: the sound comes exactly when the view is lowest
	if (bGround && Spd > 40.f)
	{
		const float Before = StepPhase;
		StepPhase += Spd * DT / FMath::Lerp(145.f, 200.f, RunBlend);
		if (FMath::FloorToInt(StepPhase) != FMath::FloorToInt(Before))
		{
			static int32 LastStep = 0;
			LastStep = (LastStep + FMath::RandRange(1, 5)) % 6;
			TSAudio::TwoD(this, *FString::Printf(TEXT("SW_Step%d"), 1 + LastStep), FMath::Lerp(0.6f, 1.f, RunBlend), FMath::FRandRange(0.95f, 1.05f));
			if (FMath::RandBool()) TSAudio::TwoD(this, *FString::Printf(TEXT("SW_Cloth%d"), FMath::RandRange(1, 3)), FMath::Lerp(0.18f, 0.4f, RunBlend), FMath::FRandRange(0.92f, 1.08f));
		}
	}
	else StepPhase = FMath::FInterpTo(StepPhase, FMath::RoundToFloat(StepPhase) + 0.02f, DT, 4.f);
	const float Side = FVector::DotProduct(V, FRotationMatrix(FRotator(0, GetControlRotation().Yaw, 0)).GetUnitAxis(EAxis::Y)) / RunSpeed;
	Lean = FMath::FInterpTo(Lean, FMath::Clamp(Side * 1.6f + Mouse.X * 0.03f, -1.8f, 1.8f), DT, 4.f);
	// the knees: a damped spring
	DipVel += (-Dip * 130.f - DipVel * 16.f) * DT;
	Dip = FMath::Clamp(Dip + DipVel * DT, -14.f, 6.f);
}

void ATSPlayerCharacter::CalcCamera(float DT, FMinimalViewInfo& Out)
{
	Super::CalcCamera(DT, Out);
	const float Amp = Stride * FMath::Lerp(1.f, 1.9f, RunBlend);
	const float Up = -FMath::Abs(FMath::Cos(PI * StepPhase)) * 1.7f * Amp + 0.85f * Amp + Dip + FMath::Sin(BreathT) * FMath::Lerp(0.35f, 0.9f, Tired);
	const float Across = FMath::Sin(PI * StepPhase) * 0.9f * Amp;
	Out.Location += FVector(0, 0, Up) + FRotationMatrix(Out.Rotation).GetUnitAxis(EAxis::Y) * Across;
	Out.Rotation.Roll += Lean + FMath::Sin(PI * StepPhase) * 0.28f * Amp + WakeRoll;
	Out.Rotation.Pitch += FMath::Sin(BreathT - 0.6f) * FMath::Lerp(0.10f, 0.35f, Tired) + Dip * 0.12f;
	Out.FOV += 4.f * RunBlend;
}

void ATSPlayerCharacter::Tick(float DT)
{
	Super::Tick(DT);
	TickBody(DT);
'''),
('	TSAudio::TwoD(this, TEXT("SW_Breath"), 0.9f);','	TSAudio::TwoD(this, TEXT("SW_Wake"), 1.4f);   // a breath, the sheets, the bed, feet on the floor'),
('R.Pitch = FMath::Lerp(72.f, 0.f, Sit) - 9.f * FMath::Sin(PI * S); PC->SetControlRotation(R);','R.Pitch = FMath::Lerp(72.f, 0.f, Sit) - 9.f * FMath::Sin(PI * S); PC->SetControlRotation(R);\n		WakeRoll = 11.f * (1.f - Sit) - 3.5f * FMath::Sin(PI * S);   // the head comes off the pillow sideways'),
('			bWaking = false; bLocked = false;','			bWaking = false; bLocked = false; WakeRoll = 0.f;'),
('	AddControllerYawInput(DX * 0.07f * Sens);\n	AddControllerPitchInput(-DY * 0.07f * Sens);','	// a touch of smoothing (about two frames): soft, but never late\n	Mouse = FMath::Lerp(Mouse, FVector2D(DX, DY), 1.f - FMath::Exp(-38.f * DT));\n	AddControllerYawInput(Mouse.X * 0.07f * Sens);\n	AddControllerPitchInput(-Mouse.Y * 0.07f * Sens);'),
('	GetCharacterMovement()->MaxWalkSpeed = PC->IsInputKeyDown(EKeys::LeftShift) ? RunSpeed : WalkSpeed;','	GetCharacterMovement()->MaxWalkSpeed = FMath::FInterpTo(GetCharacterMovement()->MaxWalkSpeed, PC->IsInputKeyDown(EKeys::LeftShift) ? RunSpeed : WalkSpeed, DT, 4.f);'),
])
p=S+'TSPlayerCharacter.cpp'; t=open(p,'rb').read().decode('utf8'); a=t.index('	// footsteps'); b=t.index('	else StepDist = 100.f;'); e=t.index('\n',b)+1; t=t[:a].rstrip()+'\n'+t[e:]; t=t.replace('if (bLocked) return;','if (bLocked) { Mouse = FVector2D::ZeroVector; return; }',1); open(p,'wb').write(t.encode('utf8'))
patch('TSStoryCar.h',[('private:\n','private:\n	float Dive = 0.f, LastSpeed = 0.f;   // the nose goes down when it brakes\n')]) if open(S+'TSStoryCar.h',encoding='utf8').read().count('private:\n')==1 else print('CAR.H private count')
patch('TSStoryCar.cpp',[
('	UpdateEngine();\n}\n\nvoid ATSStoryCar::Step','''	const float Acc = DT > KINDA_SMALL_NUMBER ? (Speed - LastSpeed) / DT : 0.f;
	LastSpeed = Speed;
	Dive = FMath::FInterpTo(Dive, FMath::Clamp(Acc / 900.f, -1.f, 0.6f) * 1.9f, DT, 6.f);
	if (bStarted) { FRotator R = GetActorRotation(); R.Pitch = Dive; SetActorRotation(R); }
	UpdateEngine();
}

void ATSStoryCar::Step'''),
])
patch('TSAudio.h',[
('	inline UAudioComponent* Music(','''	/** Turn whole groups of sounds up or down for a while; the mix fades itself in and out. */
	inline void Mix(UObject* Ctx, const TCHAR* Name)
	{
		if (USoundMix* M = LoadObject<USoundMix>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Audio/%s.%s"), Name, Name))) UGameplayStatics::PushSoundMixModifier(Ctx, M);
	}
	/** The crash: the hit itself, then the world goes far away and only the ears ring. */
	inline void Shock(UObject* Ctx)
	{
		TwoD(Ctx, TEXT("SW_Impact"), 1.5f);
		TwoD(Ctx, TEXT("SW_Ringing"), 0.45f);
		Mix(Ctx, TEXT("SM_Shock"));
	}
	inline UAudioComponent* Music('''),
('#include "Sound/SoundBase.h"\n','#include "Sound/SoundBase.h"\n#include "Sound/SoundMix.h"\n'),
])
patch('TSGameInstance.cpp',[('	Set(TEXT("/Game/TimeGame/Audio/SC_Effects.SC_Effects"), MasterVolume * EffectsVolume);\n','	for (const TCHAR* C : { TEXT("SC_Effects"), TEXT("SC_Ambient"), TEXT("SC_Voice") })\n		Set(*FString::Printf(TEXT("/Game/TimeGame/Audio/%s.%s"), C, C), MasterVolume * EffectsVolume);\n')])
patch('TSGameMode.cpp',[
('			TSAudio::TwoD(this, TEXT("SW_Rewind"), 0.8f);\n','			TSAudio::TwoD(this, TEXT("SW_Rewind"), 0.8f);\n			for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) It->FadeSadMusic(0.9f);\n'),
('0.5f * (1.f + 0.6f * Urgency));','0.12f + 0.6f * Urgency);'),
])
patch('TSScenarioDirector.h',[('	void ClearTheRoad();','	void ClearTheRoad();\npublic:\n	void FadeSadMusic(float Seconds);\nprivate:')])
patch('TSScenarioDirector.cpp',[
('void ATSScenarioDirector::Speak(','''void ATSScenarioDirector::FadeSadMusic(float Seconds)
{
	if (SadMusic) { SadMusic->FadeOut(Seconds, 0.f); SadMusic = nullptr; }
}

void ATSScenarioDirector::Speak('''),
('	TSAudio::TwoD(this, TEXT("SW_Subtitle"), 0.5f);\n',''),
('	TSAudio::TwoD(this, TEXT("SW_RoundStart"), 0.6f);\n',''),
('MorningMusic->FadeIn(5.f, 0.5f);','MorningMusic->FadeIn(7.f, 0.8f);'),
('	// like a film: the happy music fades and a slow, sad piano and strings take over\n	if (SaveMusic) { SaveMusic->FadeOut(5.f, 0.f); SaveMusic = nullptr; }\n	TSAudio::TwoD(this, TEXT("SW_StingTwist"), 0.7f);','	// the music stops in the middle of its phrase; only the street, a low rumble and a heart are left\n	if (SaveMusic) { SaveMusic->FadeOut(1.6f, 0.f); SaveMusic = nullptr; }\n	TSAudio::TwoD(this, TEXT("SW_StingTwist"), 1.1f);\n	if (Heartbeat) Heartbeat->Stop();\n	Heartbeat = TSAudio::Music(this, TEXT("SW_Heartbeat"), 1.2f);\n	if (Heartbeat) { Heartbeat->Stop(); Heartbeat->FadeIn(1.5f, 1.f); }'),
('	if (SadMusic) SadMusic->Stop();\n	SadMusic = TSAudio::Music(this, TEXT("SW_MusicSad"), 0.75f);\n	if (SadMusic) { SadMusic->Stop(); SadMusic->FadeIn(5.f, 0.75f); }\n',''),
('SaveMusic->FadeIn(4.f, 1.f);','SaveMusic->FadeIn(3.f, 1.f);'),
('	TSAudio::TwoD(this, TEXT("SW_StingSaved"), 0.9f);\n',''),
('	TSAudio::TwoD(this, TEXT("SW_Impact"), 1.0f);\n','''	StopLoops(0.1f);
	if (SaveMusic) { SaveMusic->FadeOut(0.1f, 0.f); SaveMusic = nullptr; }
	TSAudio::Shock(this);
	// silence first; then one guitar, on its own
	FTimerHandle H;
	GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		if (SadMusic || !bFatherHit) return;
		SadMusic = TSAudio::Music(this, TEXT("SW_MusicSad"), 1.f);
		if (SadMusic) { SadMusic->Stop(); SadMusic->FadeIn(2.f, 1.f); }
	}), 2.6f, false);
'''),
])
patch('TSDreamDirector.cpp',[
('	TSAudio::TwoD(this, TEXT("SW_Impact"), 1.0f);\n','	if (MusicComp) { MusicComp->FadeOut(0.1f, 0.f); MusicComp = nullptr; }\n	TSAudio::Shock(this);\n'),
])
patch('TSEndingDirector.cpp',[
('MusicMemory"), 0.8f)) { Mu->Stop(); Mu->FadeIn(5.f, 1.f); }','MusicMemory"), 1.f)) { Mu->Stop(); Mu->FadeIn(4.f, 1.f); }\n		if (UAudioComponent* Am = TSAudio::Music(this, TEXT("SW_AmbMemory"), 0.8f)) { Am->Stop(); Am->FadeIn(5.f, 1.f); }\n		for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) It->FadeSadMusic(4.f);'),
('		for (int32 i = 0; i < 11; ++i)\n','		static const float When[] = { 0.5f, 3.2f, 9.6f, 11.2f };\n		for (int32 i = 0; i < 4; ++i)\n'),
('0.1f + 1.2f * i, false);','When[i], false);'),
('PlaySound2D(this, Snd, 0.6f);','PlaySound2D(this, Snd, 0.4f);'),
])
patch('TSStoryCharacter.cpp',[
('		KnockVel.Z = KnockVel.Z < -150.f','		if (KnockVel.Z < -150.f) TSAudio::At(this, TEXT("SW_BodyFall"), L, 1.3f);\n		KnockVel.Z = KnockVel.Z < -150.f'),
])
