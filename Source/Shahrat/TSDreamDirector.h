#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSDreamDirector.generated.h"

class ACameraActor;
class ATSStoryCharacter;
class ATSStoryCar;
class ATSBalloon;
class ATSTrafficController;
class ATSPath;
class UAudioComponent;

UENUM(BlueprintType)
enum class ETSDreamFollow : uint8 { None, Father, Car, Boy };

USTRUCT(BlueprintType)
struct FTSDreamShot
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector From = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector To = FVector::ZeroVector;
	/** Where the camera looks, unless Follow is set. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector LookAt = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) ETSDreamFollow Follow = ETSDreamFollow::None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FVector FollowOffset = FVector::ZeroVector;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Duration = 4.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FText Caption;
};

enum class ETSDreamPhase : uint8 { Idle, Intro, Dream, HitBlack, WakeCard, Done };

/**
 * The opening: a black "you fall asleep" card, then the dream (the real actors replay the accident:
 * the balloon slips, the father runs into the street and reaches for it, a car coming from far away hits him),
 * then a black "you wake up, you have 5 minutes" card, then the wake-up and the round.
 */
UCLASS()
class SHAHRAT_API ATSDreamDirector : public AActor
{
	GENERATED_BODY()
public:
	ATSDreamDirector();
	UPROPERTY(EditAnywhere, BlueprintReadWrite) TArray<FTSDreamShot> Shots;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cards") TArray<FText> IntroLines;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cards") TArray<FText> RetryIntroLines;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cards") TArray<FText> WakeLines;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cards") float IntroSeconds = 5.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cards") float WakeSeconds = 12.f;
	/** Dream clock (seconds after the dream starts). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dream") float GreenAt = 6.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dream") float ReachBeforeHit = 1.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dream") float BalloonReleaseAt = 6.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dream") float FatherRunAt = 7.7f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dream") float BlackDelayAfterHit = 1.2f;
	/** When false the dream can only be skipped after the first attempt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bAlwaysSkippable = true;

	void Begin();
	bool IsPlaying() const { return Phase != ETSDreamPhase::Idle && Phase != ETSDreamPhase::Done; }
	bool CanSkip() const;
	FText GetCaption() const;
	/** Text for the black full-screen cards (empty while the dream itself is on screen). */
	FText GetCardText() const;
	void Skip();
	virtual void Tick(float DT) override;
private:
	ETSDreamPhase Phase = ETSDreamPhase::Idle;
	float PhaseT = 0.f, D = 0.f, TotalShots = 0.f;
	float HitAt = -1.f;
	float SkipLock = 0.f;
	bool bFlash = false;
	/** Later dreams replay the last death: 1 he walked out after pressing the button, 2 he walked out on the phone. 0 = the balloon dream. */
	int32 Replay = 0;
	int32 ReplayStep = 0;
	bool bReplayCar = false;
	float ReplayCarT = -1.f;
	void StartReplay();
	void TickReplay(float DT);
	bool bBalloon = false, bRun = false, bHorn = false, bHit = false, bRestored = true;
	UPROPERTY() ACameraActor* Cam = nullptr;
	UPROPERTY() ATSStoryCharacter* Father = nullptr;
	UPROPERTY() ATSStoryCharacter* Boy = nullptr;
	UPROPERTY() ATSBalloon* Balloon = nullptr;
	UPROPERTY() ATSStoryCar* Car = nullptr;
	UPROPERTY() ATSTrafficController* Controller = nullptr;
	UPROPERTY() ATSPath* ChasePath = nullptr;
	UPROPERTY() UAudioComponent* MusicComp = nullptr;
	FTransform FatherHome;
	UFUNCTION() void OnFatherArrived(ATSStoryCharacter* C);
	UFUNCTION() void OnCarHit(AActor* A);
	void StartDream();
	void CutToBlack();
	void EnterWakeCard();
	void RestoreWorld();
	void Finish();
	void Abort();
	const TArray<FText>& Lines() const;
	FText ProgressiveText(const TArray<FText>& L, float T, float Total) const;
};
