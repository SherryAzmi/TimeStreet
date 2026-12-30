#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "TSPlayerCharacter.generated.h"

class UCameraComponent;
class UTSInteractionComponent;

/** First-person son. Input is polled from keys (WASD, Shift, Space, mouse) so no input assets are needed. */
UCLASS()
class SHAHRAT_API ATSPlayerCharacter : public ACharacter
{
	GENERATED_BODY()
public:
	/** The player can walk only inside this box (the street, the crossing and the house). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Limits") FVector2D PlayMin = FVector2D(-13300.f, -2200.f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Limits") FVector2D PlayMax = FVector2D(-8000.f, 4650.f);
	/** True for a moment after walking into the edge of the play area. */
	bool IsAtEdge() const { return GetWorld() && GetWorld()->GetTimeSeconds() < EdgeUntil; }
	ATSPlayerCharacter();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UCameraComponent* Camera;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UTSInteractionComponent* Interaction;
	UPROPERTY(EditAnywhere) float WalkSpeed = 350.f;
	UPROPERTY(EditAnywhere) float RunSpeed = 620.f;

	bool IsInputLocked() const { return bLocked; }
	void SetInputLocked(bool b) { bLocked = b; }
	/** Lie in bed looking at the ceiling, then rise; starts the round when finished. */
	void BeginWake(bool bStartRoundAfter);
	/** The film camera drifts from behind him into his eyes; then the player has control and the round starts. */
	void BeginGlide(float Seconds);
	bool IsWaking() const { return bWaking || GlideLeft > 0.f; }

	virtual void Tick(float DT) override;
	virtual void BeginPlay() override;
private:
	bool bLocked = false;
	bool bWaking = false;
	bool bStartRoundAfterWake = true;
	float WakeT = 0.f;
	float GlideLeft = 0.f;
	/** The body behind the eyes: steps, breathing, weight. Only moves the picture, never the aim. */
	virtual void CalcCamera(float DT, struct FMinimalViewInfo& Out) override;
	virtual void Landed(const FHitResult& Hit) override;
	void TickBody(float DT);
	float StepPhase = 0.f, Stride = 0.f, RunBlend = 0.f, BreathT = 0.f, Lean = 0.f, Dip = 0.f, DipVel = 0.f, Tired = 0.f, WakeRoll = 0.f;
	FVector2D Mouse = FVector2D::ZeroVector;
private:
	float EdgeUntil = -10.f;
};
