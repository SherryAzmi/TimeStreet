#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSFx.generated.h"

class UPostProcessComponent;
class UCameraComponent;
class UPointLightComponent;
class UStaticMeshComponent;

/** Screen effects for the whole game: flashes, shakes, slow motion and the red "danger" look. One per world. */
UCLASS()
class SHAHRAT_API ATSScreenFx : public AActor
{
	GENERATED_BODY()
public:
	ATSScreenFx();
	static ATSScreenFx* Get(const UObject* Ctx);
	/** Brief colour flash (gain > 1 brightens: white flash for a hit, warm for a save). */
	void Flash(FLinearColor Gain, float Seconds);
	void Shake(float Strength, float Seconds);
	/** Everything slows down for a moment (real seconds). */
	void SlowMo(float Dilation, float Seconds);
	/** Colour fringe spike (dream, waking up). */
	void Fringe(float Amount, float Seconds);
	/** 0..1 danger look (red vignette, less colour). Danger = the car is coming, Urgency = the clock is running out. */
	void SetDanger(float V) { Danger = V; }
	void SetUrgency(float V) { Urgency = V; }
	virtual void Tick(float DT) override;
	virtual void EndPlay(const EEndPlayReason::Type R) override;
private:
	UPROPERTY() UPostProcessComponent* PP = nullptr;
	FLinearColor FlashGain = FLinearColor::White;
	float FlashT = 0.f, FlashLen = 1.f;
	float ShakeT = 0.f, ShakeLen = 1.f, ShakeAmp = 0.f;
	float SlowT = 0.f;
	float FringeT = 0.f, FringeLen = 1.f, FringeAmt = 0.f;
	float Danger = 0.f, Urgency = 0.f, Look = 0.f;
	TWeakObjectPtr<UCameraComponent> ShakeCam;
	FVector ShakeOff = FVector::ZeroVector;
	FRotator ShakeRot = FRotator::ZeroRotator;
	void ClearShake();
};

/** A little burst of pieces (dust, sparkles, confetti) that fly out, fall or float, shrink and vanish. */
UCLASS()
class SHAHRAT_API ATSBurst : public AActor
{
	GENERATED_BODY()
public:
	ATSBurst();
	/** Gravity < 0 makes the pieces float up (sparkles). LightIntensity > 0 adds a fading glow. */
	static void Spawn(const UObject* Ctx, FVector Loc, int32 Count, FLinearColor Color, float Speed, float Size, float Life,
		float Gravity = 900.f, float LightIntensity = 0.f, bool bCubes = false, float UpBias = 0.5f);
	virtual void Tick(float DT) override;
private:
	struct FPiece { UStaticMeshComponent* C; FVector V; FRotator Spin; float S; };
	TArray<FPiece> Pieces;
	UPROPERTY() TArray<UStaticMeshComponent*> Keep;
	UPROPERTY() UPointLightComponent* Light = nullptr;
	float T = 0.f, Life = 1.f, Gravity = 900.f, LightMax = 0.f, GroundZ = 0.f;
};
