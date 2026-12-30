#include "TSFx.h"
#include "Components/PostProcessComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"

// ---------------------------------------------------------------- screen effects

ATSScreenFx::ATSScreenFx()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = false;
	PP = CreateDefaultSubobject<UPostProcessComponent>(TEXT("PP"));
	RootComponent = PP;
	PP->bUnbound = true;
	PP->Priority = 50.f;
	PP->BlendWeight = 1.f;
}

ATSScreenFx* ATSScreenFx::Get(const UObject* Ctx)
{
	UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
	if (!W) return nullptr;
	for (TActorIterator<ATSScreenFx> It(W); It; ++It) return *It;
	FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	return W->SpawnActor<ATSScreenFx>(FVector::ZeroVector, FRotator::ZeroRotator, P);
}

void ATSScreenFx::Flash(FLinearColor Gain, float Seconds) { FlashGain = Gain; FlashLen = FMath::Max(0.05f, Seconds); FlashT = FlashLen; }
void ATSScreenFx::Shake(float Strength, float Seconds) { ShakeAmp = FMath::Max(ShakeAmp * (ShakeT > 0.f ? 1.f : 0.f), Strength); ShakeLen = FMath::Max(0.05f, Seconds); ShakeT = ShakeLen; }
void ATSScreenFx::Fringe(float Amount, float Seconds) { FringeAmt = Amount; FringeLen = FMath::Max(0.05f, Seconds); FringeT = FringeLen; }
void ATSScreenFx::SlowMo(float Dilation, float Seconds)
{
	UGameplayStatics::SetGlobalTimeDilation(this, FMath::Clamp(Dilation, 0.05f, 1.f));
	SlowT = Seconds;
}

void ATSScreenFx::ClearShake()
{
	if (UCameraComponent* C = ShakeCam.Get())
	{
		C->AddRelativeLocation(-ShakeOff);
		C->AddRelativeRotation(ShakeRot.GetInverse());
	}
	ShakeOff = FVector::ZeroVector; ShakeRot = FRotator::ZeroRotator; ShakeCam = nullptr;
}

void ATSScreenFx::EndPlay(const EEndPlayReason::Type R)
{
	ClearShake();
	if (SlowT > 0.f) UGameplayStatics::SetGlobalTimeDilation(this, 1.f);
	Super::EndPlay(R);
}

void ATSScreenFx::Tick(float DT)
{
	Super::Tick(DT);
	const float Real = GetWorld()->DeltaRealTimeSeconds > 0.f ? FMath::Min(GetWorld()->DeltaRealTimeSeconds, 0.1f) : DT;
	if (SlowT > 0.f)
	{
		SlowT -= Real;
		if (SlowT <= 0.f) UGameplayStatics::SetGlobalTimeDilation(this, 1.f);
	}
	FlashT = FMath::Max(0.f, FlashT - Real);
	FringeT = FMath::Max(0.f, FringeT - Real);
	Look = FMath::FInterpTo(Look, FMath::Max(Danger, Urgency * 0.45f), Real, Danger > Look ? 3.f : 1.2f);

	FPostProcessSettings& S = PP->Settings;
	const float F = FlashT / FlashLen;                     // 1 -> 0
	const float FE = F * F;
	S.bOverride_ColorGain = FE > 0.001f || Look > 0.01f;
	const FLinearColor DangerGain(1.f + 0.25f * Look, 1.f - 0.2f * Look, 1.f - 0.25f * Look);
	S.ColorGain = FVector4(FMath::Lerp(DangerGain.R, FlashGain.R, FE), FMath::Lerp(DangerGain.G, FlashGain.G, FE), FMath::Lerp(DangerGain.B, FlashGain.B, FE), 1.f);
	S.bOverride_ColorSaturation = Look > 0.01f;
	S.ColorSaturation = FVector4(1.f - 0.45f * Look, 1.f - 0.45f * Look, 1.f - 0.45f * Look, 1.f);
	S.bOverride_VignetteIntensity = Look > 0.01f;
	S.VignetteIntensity = 0.4f + 0.9f * Look;
	const float Fr = FringeT / FringeLen;
	S.bOverride_SceneFringeIntensity = Fr > 0.001f || Look > 0.01f;
	S.SceneFringeIntensity = FringeAmt * Fr + 1.2f * Look;

	// shake whatever camera we are looking through
	ClearShake();
	if (ShakeT > 0.f)
	{
		ShakeT = FMath::Max(0.f, ShakeT - Real);
		const float A = ShakeAmp * (ShakeT / ShakeLen);
		APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		AActor* VT = PC ? PC->GetViewTarget() : nullptr;
		if (UCameraComponent* C = VT ? VT->FindComponentByClass<UCameraComponent>() : nullptr)
		{
			const float Tm = GetWorld()->GetRealTimeSeconds() * 38.f;
			ShakeOff = FVector(0.f, FMath::Sin(Tm * 1.3f), FMath::Sin(Tm * 1.7f + 1.f)) * 6.f * A;
			ShakeRot = FRotator(FMath::Sin(Tm * 1.1f + 2.f) * 1.6f * A, FMath::Sin(Tm * 0.9f) * 1.6f * A, FMath::Sin(Tm * 1.5f) * 1.2f * A);
			C->AddRelativeLocation(ShakeOff);
			C->AddRelativeRotation(ShakeRot);
			ShakeCam = C;
		}
	}
}

// ---------------------------------------------------------------- bursts

ATSBurst::ATSBurst()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ATSBurst::Spawn(const UObject* Ctx, FVector Loc, int32 Count, FLinearColor Color, float Speed, float Size, float Life, float Gravity, float LightIntensity, bool bCubes, float UpBias)
{
	UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
	if (!W) return;
	static UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
	FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ATSBurst* B = W->SpawnActor<ATSBurst>(Loc, FRotator::ZeroRotator, P);
	if (!B) return;
	B->Life = FMath::Max(0.1f, Life); B->Gravity = Gravity;
	FHitResult G;
	B->GroundZ = W->LineTraceSingleByObjectType(G, Loc, Loc - FVector(0, 0, 2000.f), FCollisionObjectQueryParams(ECC_WorldStatic)) ? G.ImpactPoint.Z + 2.f : Loc.Z - 95.f;
	for (int32 i = 0; i < Count; ++i)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(B);
		C->SetStaticMesh(bCubes ? Cube : Sphere);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetupAttachment(B->RootComponent);
		C->RegisterComponent();
		const float S = Size * FMath::FRandRange(0.6f, 1.3f);
		C->SetWorldScale3D(FVector(S));
		C->SetWorldLocation(Loc + FMath::VRand() * 8.f);
		if (UMaterialInstanceDynamic* M = C->CreateDynamicMaterialInstance(0))
		{
			const float V = FMath::FRandRange(0.8f, 1.15f);
			M->SetVectorParameterValue(TEXT("Color"), FLinearColor(Color.R * V, Color.G * V, Color.B * V));
		}
		FVector Dir = FMath::VRand(); Dir.Z = FMath::Abs(Dir.Z) * UpBias + Dir.Z * (1.f - UpBias);
		B->Pieces.Add({ C, Dir.GetSafeNormal() * Speed * FMath::FRandRange(0.5f, 1.f), FRotator(FMath::FRandRange(-400.f, 400.f), FMath::FRandRange(-400.f, 400.f), 0.f), S });
		B->Keep.Add(C);
	}
	if (LightIntensity > 0.f)
	{
		B->Light = NewObject<UPointLightComponent>(B);
		B->Light->SetupAttachment(B->RootComponent);
		B->Light->RegisterComponent();
		B->Light->SetLightColor(Color);
		B->Light->SetAttenuationRadius(500.f);
		B->Light->SetIntensity(LightIntensity);
		B->Light->SetCastShadows(false);
		B->LightMax = LightIntensity;
	}
	B->SetLifeSpan(Life + 0.2f);
}

void ATSBurst::Tick(float DT)
{
	Super::Tick(DT);
	T += DT;
	const float K = FMath::Clamp(1.f - T / Life, 0.f, 1.f);
	for (FPiece& P : Pieces)
	{
		if (!P.C) continue;
		P.V.Z -= Gravity * DT;
		P.V *= FMath::Exp(-1.6f * DT);   // air drag
		FVector L = P.C->GetComponentLocation() + P.V * DT;
		if (Gravity > 0.f && L.Z < GroundZ) { L.Z = GroundZ; P.V.Z = FMath::Abs(P.V.Z) * 0.25f; P.V *= 0.6f; }
		P.C->SetWorldLocation(L);
		P.C->AddLocalRotation(P.Spin * DT);
		P.C->SetWorldScale3D(FVector(P.S * FMath::Sqrt(K)));
	}
	if (Light) Light->SetIntensity(LightMax * K * K);
}
