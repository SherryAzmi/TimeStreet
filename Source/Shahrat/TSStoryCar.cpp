#include "TSStoryCar.h"
#include "Shahrat.h"
#include "TSTrafficController.h"
#include "TSGameMode.h"
#include "Components/BoxComponent.h"
#include "Components/SplineComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "CollisionQueryParams.h"
#include "TSAudio.h"
#include "Components/AudioComponent.h"

ATSStoryCar::ATSStoryCar()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(RootComponent);
	Body->SetStaticMesh(TSShapes::Cube()); // placeholder box; swap for the sedan mesh in the editor
	Body->SetRelativeLocation(FVector(0, 0, 70));
	Body->SetRelativeScale3D(FVector(4.8f, 1.9f, 1.3f));
	Body->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	HitBox = CreateDefaultSubobject<UBoxComponent>(TEXT("HitBox"));
	HitBox->SetupAttachment(RootComponent);
	HitBox->SetBoxExtent(FVector(255, 105, 75));
	HitBox->SetRelativeLocation(FVector(0, 0, 80));
	HitBox->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	HitBox->SetGenerateOverlapEvents(true);
	EngineAudio = CreateDefaultSubobject<UAudioComponent>(TEXT("EngineAudio"));
	EngineAudio->SetupAttachment(RootComponent);
	EngineAudio->bAutoActivate = false;
}

void ATSStoryCar::BeginPlay()
{
	Super::BeginPlay();
	if (PathActor) Spline = PathActor->FindComponentByClass<USplineComponent>();
	if (Spline)
	{
		SplineLen = Spline->GetSplineLength();
		StopDist = Spline->GetDistanceAlongSplineAtSplinePoint(FMath::Clamp(StopPointIndex, 0, Spline->GetNumberOfSplinePoints() - 1));
		SnapToPath();
	}
	else UE_LOG(LogTimeStreet, Warning, TEXT("StoryCar has no path!"));
	HitBox->OnComponentBeginOverlap.AddDynamic(this, &ATSStoryCar::OnHitOverlap);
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
	Speed = 0.f; bStarted = true; bHit = false; bWasBlocked = false; WarnUntil = 0.f; bRolling = false; bHold = false; bFate = false;
	SnapToPath();
}

void ATSStoryCar::DriveToHit(float HitDist, float Seconds)
{
	Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);   // DriveFate turned it off last try
	const float Travel = HitDist / FMath::Max(MaxSpeed, 1.f);
	SetStartDelay(FMath::Max(0.f, Seconds - Travel));
	bRolling = true;
	if (Seconds <= Travel)
	{
		Dist = FMath::Clamp(HitDist - MaxSpeed * Seconds, 0.f, SplineLen);
		Speed = MaxSpeed; bStarted = true;
		SnapToPath();
	}
	else SetActorHiddenInGame(true);
}

float ATSStoryCar::HitDistanceFor(const FVector& Point) const
{
	if (!Spline) return 0.f;
	const float Key = Spline->FindInputKeyClosestToWorldLocation(Point);
	return FMath::Max(0.f, Spline->GetDistanceAlongSplineAtSplineInputKey(Key) - HalfLength - 20.f);
}

void ATSStoryCar::ApproachStop(float From)
{
	bFate = false; bRolling = false; bHold = true; bStarted = true; WarnUntil = 0.f;
	if (Dist < StopDist - From) Dist = StopDist - From;
	Speed = MaxSpeed;
	SetActorHiddenInGame(false);
	SnapToPath();
}

bool ATSStoryCar::HoldAtStop()
{
	// it must still have room to brake before the stop line
	if (bHit || Dist > StopDist - 60.f - (Speed > 0.f ? MaxSpeed * MaxSpeed / (2.f * Brake * 0.6f) : 0.f)) return false;
	bHold = true;
	return true;
}

void ATSStoryCar::DriveFate(const FVector& Target, float HitIn)
{
	if (!Spline) return;
	const float Near = Spline->GetDistanceAlongSplineAtSplineInputKey(Spline->FindInputKeyClosestToWorldLocation(Target));
	const FVector OnRoad = Spline->GetLocationAtDistanceAlongSpline(Near, ESplineCoordinateSpace::World);
	F2 = FVector(Target.X, Target.Y, OnRoad.Z);
	// come down the other lane, on the target's side of the road, so it never drives through a car that stopped
	const FVector Side = (F2 - OnRoad).GetSafeNormal2D() * FMath::Min(350.f, FVector::Dist2D(F2, OnRoad));
	F0 = Spline->GetLocationAtDistanceAlongSpline(FMath::Max(Near - 3000.f, 0.f), ESplineCoordinateSpace::World) + Side;
	F1 = Spline->GetLocationAtDistanceAlongSpline(FMath::Max(Near - 800.f, 0.f), ESplineCoordinateSpace::World) + Side;
	FateLen = FMath::Max(100.f, FVector::Dist(F0, F1) + FVector::Dist(F1, F2));
	FateT = 0.f; bFate = true; bStarted = true; bHit = false; WarnUntil = 0.f; Speed = MaxSpeed * 1.1f;
	SetActorHiddenInGame(false);
	SetActorEnableCollision(true);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetActorLocationAndRotation(F0, (F1 - F0).Rotation());
	if (HitIn > 0.f)
	{
		Speed = MaxSpeed * 1.6f;
		FateT = FMath::Clamp(1.f - Speed * HitIn / FateLen, 0.f, 0.9f);
		StepFate(0.f);
	}
	TSAudio::At(this, HornSound, GetActorLocation(), 1.4f);
}

void ATSStoryCar::StepFate(float DT)
{
	if (bHit) Speed = FMath::FInterpConstantTo(Speed, 0.f, DT, Brake);
	FateT += Speed * DT / FateLen;
	const float T = FMath::Min(FateT, 1.f);
	FVector Loc = FMath::Lerp(FMath::Lerp(F0, F1, T), FMath::Lerp(F1, F2, T), T);
	const FVector Tangent = FMath::Lerp(F1 - F0, F2 - F1, T).GetSafeNormal2D();
	if (FateT > 1.f) Loc = F2 + Tangent * (FateT - 1.f) * FateLen;
	SetActorLocationAndRotation(Loc, FRotator(0, Tangent.Rotation().Yaw, 0));
	if (!bHit && FateT > 1.f) Speed = 0.f;
}

void ATSStoryCar::UpdateEngine()
{
	if (!EngineAudio || !EngineSound) return;
	const float S01 = FMath::Clamp(Speed / FMath::Max(MaxSpeed, 1.f), 0.f, 1.f);
	EngineAudio->SetVolumeMultiplier(bStarted ? FMath::Lerp(0.3f, 1.f, S01) : 0.f);
	EngineAudio->SetPitchMultiplier(0.65f + 1.15f * S01);
}

void ATSStoryCar::SnapToPath()
{
	if (!Spline) return;
	SetActorLocationAndRotation(Spline->GetLocationAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World),
		FRotator(0, Spline->GetDirectionAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World).Rotation().Yaw, 0));
}

void ATSStoryCar::Warn(float Seconds) { WarnUntil = GetWorld()->GetTimeSeconds() + Seconds; TSAudio::At(this, HornSound, GetActorLocation(), 1.2f); }

void ATSStoryCar::Tick(float DT)
{
	Super::Tick(DT);
	// sub-step so braking stays accurate at low frame rates
	float Rem = DT;
	while (Rem > KINDA_SMALL_NUMBER) { const float S = FMath::Min(Rem, 0.033f); Step(S); Rem -= S; }
	const float Acc = DT > KINDA_SMALL_NUMBER ? (Speed - LastSpeed) / DT : 0.f;
	LastSpeed = Speed;
	Dive = FMath::FInterpTo(Dive, FMath::Clamp(Acc / 900.f, -1.f, 0.6f) * 1.9f, DT, 6.f);
	if (bStarted) { FRotator R = GetActorRotation(); R.Pitch = Dive; SetActorRotation(R); }
	UpdateEngine();
}

void ATSStoryCar::Step(float DT)
{
	if (!Spline) return;
	if (!bStarted)
	{
		Clock += DT;
		if (Clock < StartDelay) return;
		bStarted = true;
		if (bRolling) { Speed = MaxSpeed; SetActorHiddenInGame(false); }
	}
	if (bFate) { StepFate(DT); return; }
	float Target = MaxSpeed;

	// 1) the walk button was pressed in time (otherwise this driver never stops)
	if (bHold)
	{
		const float Gap = StopDist - Dist - 60.f;
		if (Gap >= -5.f) Target = FMath::Min(Target, FMath::Sqrt(2.f * Brake * 0.6f * FMath::Max(Gap, 0.f)));
	}

	// 2) the road ahead
	{
		const FVector Fwd = GetActorForwardVector();
		const FVector Start = GetActorLocation() + Fwd * HalfLength + FVector(0, 0, 60);
		const FVector End = Start + Fwd * LookAhead;
		FCollisionObjectQueryParams Obj;
		Obj.AddObjectTypesToQuery(ECC_Pawn); Obj.AddObjectTypesToQuery(ECC_PhysicsBody);
		Obj.AddObjectTypesToQuery(ECC_Vehicle); Obj.AddObjectTypesToQuery(ECC_WorldDynamic);
		FCollisionQueryParams Q(SCENE_QUERY_STAT(TSCarSweep), false, this);
		TArray<FHitResult> Hits;
		GetWorld()->SweepMultiByObjectType(Hits, Start, End, FQuat(GetActorRotation()), Obj, FCollisionShape::MakeBox(FVector(10, 95, 60)), Q);
		float Best = BIG_NUMBER;
		for (const FHitResult& H : Hits)
		{
			AActor* A = H.GetActor();
			UPrimitiveComponent* C = H.GetComponent();
			if (!A || A == this || !C) continue;
			if (A->ActorHasTag(FatherTag)) continue; // the driver never sees the father
			bool bBlock = false, bBlocker = false;
			if (Cast<APawn>(A) || C->GetCollisionObjectType() == ECC_Pawn) bBlock = true;
			else if (A->ActorHasTag(TEXT("Blocker")) || C->IsSimulatingPhysics()) { bBlock = true; bBlocker = true; }
			if (!bBlock) continue;
			if (bBlocker) bWasBlocked = true;
			Best = FMath::Min(Best, H.Distance - 120.f);
		}
		if (Best < BIG_NUMBER) Target = FMath::Min(Target, FMath::Sqrt(2.f * Brake * 0.6f * FMath::Max(Best, 0.f)));
	}

	// 3) warned
	if (GetWorld()->GetTimeSeconds() < WarnUntil) Target = 0.f;

	Speed = FMath::FInterpConstantTo(Speed, Target, DT, Target < Speed ? Brake : Accel);
	Dist = FMath::Min(Dist + Speed * DT, SplineLen);
	if (Dist >= SplineLen) Speed = 0.f;
	const FVector Loc = Spline->GetLocationAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World);
	const float Yaw = Spline->GetDirectionAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World).Rotation().Yaw;
	const FRotator NewR = FMath::RInterpTo(GetActorRotation(), FRotator(0, Yaw, 0), DT, 6.f);
	SetActorLocationAndRotation(Loc, NewR);
}

void ATSStoryCar::OnHitOverlap(UPrimitiveComponent* C, AActor* Other, UPrimitiveComponent* OC, int32 Idx, bool bSweep, const FHitResult& H)
{
	if (bHit || !Other || !Other->ActorHasTag(FatherTag) || Speed < HitSpeed) return;
	bHit = true;
	WarnUntil = GetWorld()->GetTimeSeconds() + 6.f;      // slam the brakes
	TSAudio::At(this, BrakeSound, GetActorLocation(), 0.8f);
	OnHitFather.Broadcast(Other);
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->FailRound(FText::FromString(HitReason));
}
