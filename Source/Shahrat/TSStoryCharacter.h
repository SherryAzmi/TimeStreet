#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSInteractable.h"
#include "TSTrafficController.h"
#include "TSStoryCharacter.generated.h"

class UCapsuleComponent;
class USkeletalMeshComponent;
class UAnimationAsset;
class ATSPath;

UENUM(BlueprintType)
enum class ETSCharState : uint8 { Idle, Walking, Running, Fallen, KnockedDown, Posing };

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FTSCharEvent, ATSStoryCharacter*, Character);

/** A scripted person (father, boy, mother, passers-by). No AI: only does what it is told. */
UCLASS()
class SHAHRAT_API ATSStoryCharacter : public AActor, public ITSInteractable
{
	GENERATED_BODY()
public:
	ATSStoryCharacter();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UCapsuleComponent* Capsule;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) USkeletalMeshComponent* Mesh;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* Placeholder;
	UPROPERTY() USkeletalMeshComponent* MirroredShoe = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* IdleAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* WalkAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* RunAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* FallAnim = nullptr;
	/** Played after the fall; the time it takes is part of the fall time given to Fall(). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* GetUpAnim = nullptr;
	/** Looping "lying on the ground, breathing" animation, played once the fall has finished (and after a hit). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* LyingAnim = nullptr;
	/** Stretching up for the balloon. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* ReachAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* SitAnim = nullptr;
	/** Story beats: talking on the phone, pressing the crosswalk button, dropping something and picking it up. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* PhoneAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* PressAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* PickUpAnim = nullptr;
	/** Walking while looking at the phone (used instead of WalkAnim while the phone is in hand). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* PhoneWalkAnim = nullptr;
	/** Hit by a car (used instead of the ragdoll); starts at HitAnimStart, holds the last frame. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* HitAnim = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") float HitAnimStart = 2.45f;
	/** Where the phone sits in the right hand. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Phone") FVector PhoneOffset = FVector(-0.48f, -9.66f, 1.7f);   // both from Tools/phone_grip.py
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Phone") FRotator PhoneRotation = FRotator(4.308f, -163.972f, 6.605f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Phone") FVector PhoneScale = FVector(0.065f, 0.135f, 0.012f);
	/** Running after the balloon with a hand up. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* RunReachAnim = nullptr;
	/** While true, running uses RunReachAnim. */
	UPROPERTY(BlueprintReadWrite) bool bChaseReach = false;
	/** Someone in the crowd looking at a phone: the phone stays in the right hand. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Phone") bool bTextingPhone = false;
	/** The phone slips out of his pocket and falls to the ground (tumbles and bounces). */
	UFUNCTION(BlueprintCallable) void FallPhone();
	UFUNCTION(BlueprintPure) FVector GetPhoneLocation() const;
	UFUNCTION(BlueprintPure) bool IsPhoneFalling() const { return bPhoneFalling; }
	/** While posing (reaching for the balloon), keep turning to face this. */
	UPROPERTY(BlueprintReadWrite) AActor* PoseLookAt = nullptr;
	/** A small phone in the right hand (hidden unless SetPhone). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* Phone;
	/** How fast the walk / run animations travel by themselves (cm/s); the play rate is matched to the real speed. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") float WalkAnimSpeed = 150.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") float RunAnimSpeed = 380.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Look") UMaterialInterface* PlaceholderMaterial = nullptr;
	/** Height of the placeholder (relative to the capsule centre) while the character lies on the ground. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Look") float PlaceholderLyingZ = -60.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float WalkSpeed = 140.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float RunSpeed = 420.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Crossing") ATSPath* CrossingPath = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Crossing") ATSTrafficController* CrossOnWalkOf = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction") FText InteractText;
	UPROPERTY(BlueprintAssignable) FTSCharEvent OnArrived;
	UPROPERTY(BlueprintAssignable) FTSCharEvent OnUsed;

	UFUNCTION(BlueprintCallable) void MoveAlong(ATSPath* Path, bool bRun, bool bReverse, bool bFromCurrent = false);
	UFUNCTION(BlueprintCallable) void StopMoving();
	/** Become somebody else: another body with its own animations. */
	void BecomeKid(class USkeletalMesh* Body, float Scale, UAnimationAsset* Idle, UAnimationAsset* Walk, UAnimationAsset* Run, UAnimationAsset* Sit);
	/** Already on the other side (used at a film cut). */
	void FinishCrossing();
	UFUNCTION(BlueprintCallable) void Fall(float Seconds);
	UFUNCTION(BlueprintCallable) void Knockdown(FVector Impulse);
	/** Hold a given animation where we stand (reaching, or the memories in the ending). */
	UFUNCTION(BlueprintCallable) void Pose(UAnimationAsset* Anim, float Rate = 1.f);
	/** Turns to face a point like a person does; bNow is for film cuts. */
	UFUNCTION(BlueprintCallable) void FaceTowards(FVector Point, bool bNow = false);
	/** Seconds this person needs for a stretch, with picking up speed and slowing down. */
	float TravelTime(float Length, bool bRun) const { const float V = FMath::Max(bRun ? RunSpeed : WalkSpeed, 1.f); return Length / V + V / (bRun ? RunAccel : WalkAccel); }
	static constexpr float RunAccel = 900.f;
	static constexpr float WalkAccel = 260.f;
	/** Keep looking at somebody (the memories); otherwise people look at the player when he is near. */
	UPROPERTY(BlueprintReadWrite) AActor* LookAtActor = nullptr;
	UFUNCTION(BlueprintPure) class UTSBlendAnim* Blend() const;
	/** Play an animation once where we stand (pressing the button, picking something up). */
	UFUNCTION(BlueprintCallable) void PoseOnce(UAnimationAsset* Anim, float Rate = 1.f);
	/** Walk in a straight line to a point on the ground; OnArrived fires there. */
	UFUNCTION(BlueprintCallable) void WalkTo(FVector Point);
	/** Phone in hand (true) or put away (false). */
	UFUNCTION(BlueprintCallable) void SetPhone(bool bInHand);
	/** The phone slips out of his hand and lands on the ground here. */
	UFUNCTION(BlueprintCallable) void DropPhone(FVector Where);
	/** Back to standing at Home: used after the dream replayed the accident. */
	UFUNCTION(BlueprintCallable) void ResetState(const FTransform& Home);
	UFUNCTION(BlueprintPure) ETSCharState GetCharState() const { return State; }

	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DT) override;
	virtual void Interact_Implementation(AActor* I) override;
	virtual FText GetInteractPrompt_Implementation() const override { return InteractText; }
	virtual bool CanInteract_Implementation(AActor* I) const override { return !InteractText.IsEmpty() && State != ETSCharState::KnockedDown; }
private:
	UFUNCTION() void OnLight(ETSLightState S);
	ETSCharState State = ETSCharState::Idle;
	UPROPERTY() ATSPath* CurPath = nullptr;
	float Dist = 0.f, Dir = 1.f, FallLeft = 0.f;
	FQuat PlaceholderBaseRot = FQuat::Identity;
	FVector PlaceholderBaseLoc = FVector::ZeroVector;
	void AddMirroredShoe();
	bool bCrossReverse = false;
	float SideStep = 0.f, SideSign = 1.f;
	bool bWalkTo = false;
	FVector WalkTarget = FVector::ZeroVector;
	FVector PhoneHandLoc = FVector::ZeroVector;
	FRotator PhoneHandRot = FRotator::ZeroRotator;
	void SetState(ETSCharState S);
	void PlayAnim(UAnimationAsset* A, bool bLoop, float Rate = 1.f, float BlendTime = 0.4f, float Start = 0.f);
	void TickLook(float DT);
	void TickSteps();
	/** Blinking, and a mouth that moves with the voice (only bodies that have the shapes: Dad). */
	void TickFace(float DT);
	bool bHasFace = false;
	float BlinkIn = 2.f, BlinkT = -1.f, Jaw = 0.f;
	/** Speed right now, easing towards the wanted one; Remaining is the way left to the stop. */
	float StepSpeed(float DT, float Remaining);
	float CurSpeed = 0.f, LastPhase = 0.f, TurnTo = 0.f;
	bool bTurning = false;
	FVector PathOffset = FVector::ZeroVector;
	void SetPlaceholderDown(bool bDown);
	void UpdatePlaceholderPose(float DT);
	void TickKnock(float DT);
	bool bKnockActive = false;
	FVector KnockVel = FVector::ZeroVector;
	float KnockSpin = 0.f, KnockGroundZ = 0.f;
	float AnimTime = 0.f, AnimPhase = 0.f, FallBlend = 0.f, GetUpLeft = 0.f;
	float FallElapsed = 0.f, KnockAnimLeft = 0.f;
	bool bLyingStarted = false;
	FVector MeshBaseLoc = FVector::ZeroVector;
	FRotator MeshBaseRot = FRotator::ZeroRotator;
	void UpdateVisibility();
	bool PhoneInHand() const;
	bool bPhoneFalling = false;
	FVector PhoneVel = FVector::ZeroVector;
	FRotator PhoneSpin = FRotator::ZeroRotator;
	float PhoneGroundZ = 0.f;
	int32 PhoneBounces = 0;
};
