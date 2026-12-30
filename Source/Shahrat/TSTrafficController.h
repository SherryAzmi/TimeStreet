#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSTrafficController.generated.h"

UENUM(BlueprintType)
enum class ETSLightState : uint8 { CarGreen, CarYellow, CarRed };

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTSOnLightStateChanged, ETSLightState, NewState);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FTSOnWalkRequested);

UCLASS()
class SHAHRAT_API ATSTrafficController : public AActor
{
	GENERATED_BODY()
public:
	ATSTrafficController();
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic") TArray<AActor*> Lights;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic") float GreenTime = 15.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic") float YellowTime = 3.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic") float RedTime = 12.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic") ETSLightState StartState = ETSLightState::CarGreen;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic") float StartOffset = 0.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Crosswalk") float WalkExtension = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Crosswalk") float MaxRedTime = 40.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Crosswalk") float GreenCutTo = 3.f;
	UPROPERTY(BlueprintAssignable) FTSOnLightStateChanged OnStateChanged;

	UFUNCTION(BlueprintCallable) void RequestWalk();
	UPROPERTY(BlueprintAssignable) FTSOnWalkRequested OnWalkRequested;
	void ForceRed(float Seconds) { Enter(ETSLightState::CarRed, Seconds); }
	void ForceState(ETSLightState S, float Seconds) { Enter(S, Seconds); }
	UFUNCTION(BlueprintCallable) void AlignGreenTo(float Seconds);
	UFUNCTION(BlueprintPure) ETSLightState GetState() const { return State; }
	UFUNCTION(BlueprintPure) bool IsCarGreen() const { return State == ETSLightState::CarGreen; }
	UFUNCTION(BlueprintPure) float GetTimeLeftInState() const { return TimeLeft; }
	UFUNCTION(BlueprintPure) float GetCycleLength() const { return GreenTime + YellowTime + RedTime; }

	virtual void BeginPlay() override;
	virtual void Tick(float DT) override;
private:
	ETSLightState State = ETSLightState::CarGreen;
	float TimeLeft = 15.f;
	float RedElapsed = 0.f;
	bool bAligned = false;
	float DurationOf(ETSLightState S) const;
	void Enter(ETSLightState S, float Left);
	void Apply();
	float ChirpAcc = 0.f;
};
