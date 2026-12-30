#include "TSPlayerCharacter.h"
#include "TSInteractionComponent.h"
#include "TSGameMode.h"
#include "TSGameInstance.h"
#include "TSAudio.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

namespace
{
	// lying on the pillow of the bed at his right side, then sitting up in it, seen from where he will stand
	const FVector InBed(-95.f, 140.f, -14.f), SatUp(-50.f, 135.f, 34.f), Standing(0.f, 0.f, 64.f);
}

ATSPlayerCharacter::ATSPlayerCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(34.f, 88.f);
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetRelativeLocation(FVector(0, 0, 64.f));
	Camera->bUsePawnControlRotation = true;
	bUseControllerRotationYaw = true;
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
	GetCharacterMovement()->JumpZVelocity = 420.f;
	// a person has weight: a few steps to get going, a short glide to stop
	GetCharacterMovement()->MaxAcceleration = 1100.f;
	GetCharacterMovement()->BrakingDecelerationWalking = 900.f;
	GetCharacterMovement()->GroundFriction = 5.f;
	GetCharacterMovement()->bUseSeparateBrakingFriction = true;
	GetCharacterMovement()->BrakingFriction = 1.2f;
	Interaction = CreateDefaultSubobject<UTSInteractionComponent>(TEXT("Interaction"));
	AutoPossessPlayer = EAutoReceiveInput::Player0;
}

void ATSPlayerCharacter::BeginPlay()
{
	Super::BeginPlay();
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
}

void ATSPlayerCharacter::BeginWake(bool bStartRoundAfter)
{
	bWaking = true; bLocked = true; WakeT = 0.f; bStartRoundAfterWake = bStartRoundAfter;
	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		FRotator R = PC->GetControlRotation(); R.Pitch = 75.f; PC->SetControlRotation(R);
		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StopCameraFade();
		TSAudio::EyesOpenAt = FPlatformTime::Seconds();
	}
	Camera->SetRelativeLocation(InBed);
	TSAudio::TwoD(this, TEXT("SW_Wake"), 1.4f);   // a breath, the sheets, the bed, feet on the floor
}

void ATSPlayerCharacter::BeginGlide(float Seconds)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	const FRotator Look = PC ? PC->GetControlRotation() : FRotator::ZeroRotator;
	const FVector Eyes = GetActorLocation() + FVector(0, 0, 64.f);
	const FVector From = Eyes - Look.Vector() * 260.f + FRotationMatrix(Look).GetUnitAxis(EAxis::Y) * -70.f + FVector(0, 0, 55.f);
	ACameraActor* Cam = PC ? GetWorld()->SpawnActor<ACameraActor>(From, (Eyes + Look.Vector() * 500.f - From).Rotation()) : nullptr;
	if (!Cam)
	{
		bLocked = false;
		if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->StartRound();
		return;
	}
	Cam->GetCameraComponent()->bConstrainAspectRatio = false;
	Cam->SetLifeSpan(Seconds + 1.f);
	PC->SetViewTarget(Cam);
	PC->SetViewTargetWithBlend(this, Seconds, VTBlend_EaseInOut, 2.f);
	if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.1f, FLinearColor::Black);
	bLocked = true; GlideLeft = Seconds;
}

void ATSPlayerCharacter::Landed(const FHitResult& Hit)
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
	APlayerController* PC = Cast<APlayerController>(GetController());
	if (!PC) return;

	if (GlideLeft > 0.f)
	{
		GlideLeft -= DT;
		if (GlideLeft <= 0.f)
		{
			bLocked = false;
			ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
			if (GM && GM->GetRoundState() != ETSRoundState::Running) GM->StartRound();
		}
		return;
	}
	if (bWaking)
	{
		WakeT += DT;
		// open the eyes, sit up in the bed, then get out of it: one unbroken move into the player's own view
		const float Sit = FMath::SmoothStep(0.f, 1.f, FMath::Clamp((WakeT - 1.7f) / 1.3f, 0.f, 1.f));
		const float A = FMath::Clamp((WakeT - 2.7f) / 1.5f, 0.f, 1.f);
		const float S = FMath::SmoothStep(0.f, 1.f, A);
		Camera->SetRelativeLocation(FMath::Lerp(FMath::Lerp(InBed, SatUp, Sit), Standing, S));
		FRotator R = PC->GetControlRotation(); R.Pitch = FMath::Lerp(72.f, 0.f, Sit) - 9.f * FMath::Sin(PI * S); PC->SetControlRotation(R);
		WakeRoll = 11.f * (1.f - Sit) - 3.5f * FMath::Sin(PI * S);   // the head comes off the pillow sideways
		if (A >= 1.f)
		{
			bWaking = false; bLocked = false; WakeRoll = 0.f;
			if (bStartRoundAfterWake)
				if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->StartRound();
		}
		return;
	}
	if (bLocked) { Mouse = FVector2D::ZeroVector; return; }

	float Sens = 1.f;
	if (const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) Sens = GI->MouseSensitivity;
	float DX = 0, DY = 0;
	PC->GetInputMouseDelta(DX, DY);
	// a touch of smoothing (about two frames): soft, but never late
	Mouse = FMath::Lerp(Mouse, FVector2D(DX, DY), 1.f - FMath::Exp(-38.f * DT));
	AddControllerYawInput(Mouse.X * 0.07f * Sens);
	AddControllerPitchInput(-Mouse.Y * 0.07f * Sens);

	const FRotator Yaw(0, PC->GetControlRotation().Yaw, 0);
	const FVector Fwd = FRotationMatrix(Yaw).GetUnitAxis(EAxis::X);
	const FVector Right = FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y);
	float F = 0, Rt = 0;
	if (PC->IsInputKeyDown(EKeys::W) || PC->IsInputKeyDown(EKeys::Up)) F += 1;
	if (PC->IsInputKeyDown(EKeys::S) || PC->IsInputKeyDown(EKeys::Down)) F -= 1;
	if (PC->IsInputKeyDown(EKeys::D)) Rt += 1;
	if (PC->IsInputKeyDown(EKeys::A)) Rt -= 1;
	GetCharacterMovement()->MaxWalkSpeed = FMath::FInterpTo(GetCharacterMovement()->MaxWalkSpeed, PC->IsInputKeyDown(EKeys::LeftShift) ? RunSpeed : WalkSpeed, DT, 4.f);
	// an invisible wall at the edge of town: the push outwards is taken away, and the player is told
	FVector Move = Fwd * F + Right * Rt;
	const FVector Here = GetActorLocation();
	const float Pad = 30.f;
	auto Wall = [&](double Pos, double Lo, double Hi, double& Comp)
	{
		if ((Pos <= Lo + Pad && Comp < 0.f) || (Pos >= Hi - Pad && Comp > 0.f)) { Comp = 0.f; EdgeUntil = GetWorld()->GetTimeSeconds() + 1.5f; }
	};
	Wall(Here.X, PlayMin.X, PlayMax.X, Move.X);
	Wall(Here.Y, PlayMin.Y, PlayMax.Y, Move.Y);
	AddMovementInput(Move.GetClampedToMaxSize(1.f), 1.f);
	if (Here.X < PlayMin.X || Here.X > PlayMax.X || Here.Y < PlayMin.Y || Here.Y > PlayMax.Y)
		SetActorLocation(FVector(FMath::Clamp(Here.X, PlayMin.X, PlayMax.X), FMath::Clamp(Here.Y, PlayMin.Y, PlayMax.Y), Here.Z), true);
	if (PC->WasInputKeyJustPressed(EKeys::SpaceBar)) Jump();
}
