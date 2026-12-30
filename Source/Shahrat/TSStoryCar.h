#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSStoryCar.generated.h"

class ATSTrafficController;
class UBoxComponent;
class USplineComponent;
class UAudioComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTSOnHitFather, AActor*, Father);

UCLASS()
class SHAHRAT_API ATSStoryCar : public AActor
{
	GENERATED_BODY()
public:
	ATSStoryCar();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* Body;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UBoxComponent* HitBox;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") AActor* PathActor = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") ATSTrafficController* Controller = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") int32 StopPointIndex = 3;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float StartDelay = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float MaxSpeed = 1000.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float Accel = 300.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float Brake = 2500.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float LookAhead = 1200.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float HalfLength = 250.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") FName FatherTag = TEXT("Father");
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") float HitSpeed = 250.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") USoundBase* HornSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") USoundBase* BrakeSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Car") USoundBase* EngineSound = nullptr;
	UPROPERTY(BlueprintAssignable) FTSOnHitFather OnHitFather;
	FString HitReason = TEXT("The car hit your father.");

	/** Drive, already at full speed, so that the car is at HitDist after Seconds. Waits out of sight if there is time to spare. */
	UFUNCTION(BlueprintCallable) void DriveToHit(float HitDist, float Seconds);
	/** Stopped short of the crossing by the button or by something in the road. */
	bool HasStopped() const { return bStarted && !bHit && !bFate && Speed < 5.f && (bHold || bWasBlocked); }
	/** The crosswalk button: drive in from a little way back and stop at the red light. */
	void ApproachStop(float From);
	bool CanStillStop() const { return !bHit && !bFate && Dist < StopDist - 700.f; }
	/** Route distance at which the front of the car reaches this point. */
	float HitDistanceFor(const FVector& Point) const;
	/** The crosswalk button: stop at the stop line. Returns false when it is too late to stop. */
	bool HoldAtStop();
	/** Off the road and out of sight until told to drive again. */
	void Park() { SetStartDelay(1.e9f); SetActorHiddenInGame(true); }
	/** Fate: leave the route, swerve to the target and hit it. Nothing can stop this. */
	/** HitIn > 0: already close and fast, arriving in that many seconds. */
	void DriveFate(const FVector& Target, float HitIn = -1.f);

	UFUNCTION(BlueprintPure) float GetSpeed() const { return Speed; }
	UFUNCTION(BlueprintPure) float GetDistance() const { return Dist; }
	UFUNCTION(BlueprintPure) bool WasBlocked() const { return bWasBlocked; }
	UFUNCTION(BlueprintCallable) void SetStartDelay(float Seconds) { bRolling = false; bHold = false; bFate = false; SetActorHiddenInGame(false); StartDelay = Seconds; Clock = 0.f; bStarted = false; Speed = 0.f; Dist = 0.f; bHit = false; bWasBlocked = false; WarnUntil = 0.f; SnapToPath(); }
	UFUNCTION(BlueprintCallable) void StartDriving() { bStarted = true; }
	/** Put the car on its route at this distance, stopped, and let it drive from there (used by the dream). */
	UFUNCTION(BlueprintCallable) void TeleportToDistance(float NewDist);
	UFUNCTION(BlueprintPure) float GetStopDistance() const { return StopDist; }
	UFUNCTION(BlueprintCallable) void Warn(float Seconds);

	virtual void BeginPlay() override;
	virtual void Tick(float DT) override;
private:
	float Dive = 0.f, LastSpeed = 0.f;   // the nose goes down when it brakes
	UFUNCTION() void OnHitOverlap(UPrimitiveComponent* C, AActor* Other, UPrimitiveComponent* OC, int32 Idx, bool bSweep, const FHitResult& H);
	USplineComponent* Spline = nullptr;
	float StopDist = 0.f, Dist = 0.f, Speed = 0.f, Clock = 0.f, WarnUntil = 0.f, SplineLen = 0.f;
	bool bStarted = false, bWasBlocked = false, bHit = false;
	bool bRolling = false, bHold = false, bFate = false;
	FVector F0, F1, F2;
	float FateT = 0.f, FateLen = 1.f;
	void StepFate(float DT);
	void SnapToPath();
	void Step(float DT);
	void UpdateEngine();
	UPROPERTY() UAudioComponent* EngineAudio = nullptr;
};
