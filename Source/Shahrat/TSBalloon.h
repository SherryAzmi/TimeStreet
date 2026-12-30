#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSInteractable.h"
#include "TSBalloon.generated.h"

class ATSPath;

UENUM(BlueprintType)
enum class ETSBalloonState : uint8 { Held, Floating, Caught, Popped, Gone };

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTSBalloonStateChanged, ETSBalloonState, NewState);

UCLASS()
class SHAHRAT_API ATSBalloon : public AActor, public ITSInteractable
{
	GENERATED_BODY()
public:
	/** Float in a straight line to this point (arriving after Seconds), then hover there just out of reach. */
	UFUNCTION(BlueprintCallable) void GuideTo(FVector Point, float Seconds);
	/** Let go: rise up and away. */
	UFUNCTION(BlueprintCallable) void EndGuide();
	ATSBalloon();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* Ball;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* StringMesh;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) ATSPath* FloatPath = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float FloatSpeed = 160.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float RiseSpeed = 120.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) USoundBase* PopSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) UMaterialInterface* BallMaterial = nullptr;
	UPROPERTY(BlueprintAssignable) FTSBalloonStateChanged OnStateChanged;

	UFUNCTION(BlueprintCallable) void Release();
	UFUNCTION(BlueprintPure) ETSBalloonState GetBalloonState() const { return State; }
	UFUNCTION(BlueprintPure) float GetFloatProgress() const;

	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	/** Put the balloon back in the boy's hand (after the dream). */
	UFUNCTION(BlueprintCallable) void ResetToHeld();
	virtual void Tick(float DT) override;
	virtual void Interact_Implementation(AActor* I) override;
	virtual FText GetInteractPrompt_Implementation() const override;
	virtual bool CanInteract_Implementation(AActor* I) const override { return State == ETSBalloonState::Held || State == ETSBalloonState::Floating || State == ETSBalloonState::Caught; }
private:
	ETSBalloonState State = ETSBalloonState::Held;
	float Dist = 0.f;
	float Time = 0.f;
	UPROPERTY() USceneComponent* HeldParent = nullptr;
	FName HeldSocket;
	FVector HeldRelLoc = FVector::ZeroVector;
	FRotator HeldRelRot = FRotator::ZeroRotator;
	UPROPERTY() AActor* Holder = nullptr;
	void SetState(ETSBalloonState S);
private:
	bool bGuided = false;
	FVector GuideFrom = FVector::ZeroVector, GuidePoint = FVector::ZeroVector;
	float GuideT = 0.f, GuideDur = 1.f;
};
