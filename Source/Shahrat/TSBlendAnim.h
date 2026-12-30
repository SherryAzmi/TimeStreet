#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "TSBlendAnim.generated.h"

class UAnimSequenceBase;

/** One animation in the stack; each new one fades in over what is below it. */
USTRUCT()
struct FTSAnimLayer
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UAnimSequenceBase> Anim = nullptr;
	float Time = 0.f, Rate = 1.f, Fade = 0.f, FadeTime = 0.3f;
	bool bLoop = true;
};

struct FTSBlendProxy : public FAnimInstanceProxy
{
	FTSBlendProxy() {}
	FTSBlendProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float DT) override;
	virtual bool Evaluate(FPoseContext& Output) override;
	TArray<FTSAnimLayer> Layers;
	FVector2D Look = FVector2D::ZeroVector;   // yaw, pitch in degrees
};

/** Plays single animations like PlayAnimation does, but melts from one into the next, and lets the head look around. */
UCLASS(Transient)
class SHAHRAT_API UTSBlendAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	void Play(UAnimationAsset* A, bool bLoop, float Rate, float Blend, float Start = 0.f);
	void Clear() { Layers.Reset(); Look = LookWanted = FVector2D::ZeroVector; }
	UAnimSequenceBase* Current() const { return Layers.Num() ? Layers.Last().Anim.Get() : nullptr; }
	float Position() const { return Layers.Num() ? Layers.Last().Time : 0.f; }
	void SetRate(float R) { if (Layers.Num()) Layers.Last().Rate = R; }
	UFUNCTION(BlueprintPure) int32 NumLayers() const { return Layers.Num(); }
	UFUNCTION(BlueprintPure) FString CurrentName() const { return Current() ? Current()->GetName() : FString(); }
	/** Where the head should turn (degrees from straight ahead); it eases there. */
	FVector2D LookWanted = FVector2D::ZeroVector;
	UPROPERTY() TArray<FTSAnimLayer> Layers;
	FVector2D Look = FVector2D::ZeroVector;
protected:
	virtual void NativeUpdateAnimation(float DT) override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FTSBlendProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete static_cast<FTSBlendProxy*>(P); }
};
