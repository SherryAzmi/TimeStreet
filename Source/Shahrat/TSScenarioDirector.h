#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSBalloon.h"
#include "TSGameMode.h"
#include "TSScenarioDirector.generated.h"

class ATSStoryCharacter;
class ATSStoryCar;
class ATSTrafficController;
class ATSPath;

UENUM(BlueprintType)
enum class ETSScenarioPhase : uint8 { Calm, BalloonLoose, FatherChasing, FatherDown, Resolved };

/** Runs the same fixed morning every attempt. */
UCLASS()
class SHAHRAT_API ATSScenarioDirector : public AActor
{
	GENERATED_BODY()
public:
	ATSScenarioDirector();
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Actors") ATSStoryCharacter* Father = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Actors") ATSStoryCharacter* Boy = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Actors") ATSBalloon* Balloon = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Actors") ATSStoryCar* Car = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Actors") ATSTrafficController* Controller = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Actors") ATSPath* FatherChasePath = nullptr;
	/** Round time at which the car reaches the crossing (also when the cars' light is green). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Timing") float AccidentGreenAt = 59.f;
	/** Time between the balloon slipping and the father running: the window for "Talk to Dad". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Timing") float FatherReaction = 3.5f;
	/** How long he stretches for the balloon before the car gets there. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Timing") float ReachBeforeHit = 1.5f;
	/** If he was saved, the second car comes this long after the first one would have hit him. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Timing") float FateDelay = 6.f;

	UFUNCTION(BlueprintCallable) void ResolveTimeUp();
	/** Answer the open conversation: 0 or 1. */
	UFUNCTION(BlueprintCallable) void ChooseTalk(int32 Choice);
	UFUNCTION(BlueprintPure) bool IsTalking() const { return TalkStep >= 0; }
	/** The conversation box (empty when not talking). */
	UFUNCTION(BlueprintPure) FText GetTalkText() const;
	/** Which try's walk to work took him: 0 none (the balloon accident), 1 too early after the button, 2 on the phone, 3 picking up the phone. */
	UFUNCTION(BlueprintPure) int32 GetFateKind() const { return FateKind; }
	bool IsInCutscene() const { return CutT >= 0.f; }
	FText GetCutCaption() const;
	/** Where he is in his walk to work (-1 not started). */
	UFUNCTION(BlueprintPure) int32 GetWalkStep() const { return Seq; }
	UFUNCTION(BlueprintPure) ETSScenarioPhase GetPhase() const { return Phase; }
	UFUNCTION(BlueprintPure) bool WasFatherHit() const { return bFatherHit; }

	virtual void BeginPlay() override;
	virtual void Tick(float DT) override;
private:
	ETSScenarioPhase Phase = ETSScenarioPhase::Calm;
	bool bInit = false, bReleased = false, bChasePending = false, bReturning = false, bFatherHit = false, bFateSent = false;
	float Clock = 0.f, ChaseAt = 0.f, ReleaseAt = 0.f, ReachLeft = 0.f;
	UFUNCTION() void OnWalkButton();
	void GoBack();
	bool CanStillTalk() const;
	int32 TalkStep = -1, GoodAnswers = 0;
	float ReplyLeft = 0.f;
	FString Reply;
	bool bTalked = false, bStaying = false, bWasChasing = false;
	float SaveT = -1.f;
	void StartTalk();
	float CutT = -1.f;
	int32 FateKind = 0;
	/** The walk to work after a save. */
	enum ESeq : int32 { SeqToButton = 1, SeqPressing, SeqWaitRed, SeqToCurb, SeqToLane, SeqCar, SeqPhoneFall, SeqBending };
	int32 Seq = -1;
	float SeqT = 0.f;
	FString Say;
	float SayLeft = 0.f;
	void Speak(const TCHAR* Line, float Seconds);
public:
	bool HasSaved() const { return SaveT >= 0.f; }
private:
	UPROPERTY() class UAudioComponent* MorningMusic = nullptr;
	UPROPERTY() class UAudioComponent* Heartbeat = nullptr;
	void StopLoops(float Fade);
	void StartWalkToWork();
	void TickWalk(float DT);
	void OnWalkArrived();
	void SendCar(const TCHAR* Reason, float HitIn = -1.f);
	int32 TryNumber() const;
	UPROPERTY() class ACameraActor* CutCam = nullptr;
	UPROPERTY() class ACameraActor* PhoneCam = nullptr;
	FString Ask;
	bool bLightChanged = false;
	void GuideBalloon(float ArriveIn);
	/** Film camera for the walk into the road and the hit (clear of the light pole). */
	UPROPERTY() class ACameraActor* HitCam = nullptr;
	UPROPERTY() class UAudioComponent* SadMusic = nullptr;
	void TickCut(float DT);
	/** Nobody else is in the road while a film camera is watching it. */
	void ClearTheRoad();
	void HideBystanders();
public:
	void FadeSadMusic(float Seconds);
private:
	void EndTalk();
	void Freeze(bool bFreeze);
	void Saved();
	FVector HomeLoc; FRotator HomeRot;
	UFUNCTION() void OnRoundState(ETSRoundState S);
	UFUNCTION() void OnBalloonState(ETSBalloonState S);
	UFUNCTION() void OnFatherArrived(ATSStoryCharacter* C);
	UFUNCTION() void OnFatherUsed(ATSStoryCharacter* C);
	UFUNCTION() void OnCarHit(AActor* A);
	void InitScenario();
};
