#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSGameMode.h"
#include "TSEndingDirector.generated.h"

class ACameraActor;
class ATSStoryCharacter;

/** The ending after the last attempt: the accident, a quote about time, then memories of the boy's father. */
UCLASS()
class SHAHRAT_API ATSEndingDirector : public AActor
{
	GENERATED_BODY()
public:
	ATSEndingDirector();
	void Play(ETSEnding InEnding);
	bool IsPlaying() const { return bPlaying; }
	FText GetCaption() const;
	/** Text for the black cards (empty while a scene is on screen). */
	FText GetCardText() const;
	virtual void Tick(float DT) override;
private:
	enum class EScene : uint8 { Street, Card, Walk, Play, Sit };
	struct FShot { EScene Scene; float Duration; FString Text; };
	TArray<FShot> Shots;
	bool bPlaying = false;
	float T = 0.f;
	float Total = 0.f;
	int32 FadedShot = -1;
	/** Seconds of fade to black at the end of each part (and before the first one). */
	static constexpr float FadeOut = 0.9f;
	int32 ShownShot = -1;
	FVector Where = FVector::ZeroVector;
	float FatherZ = 0.f, BoyZ = 0.f;
	UPROPERTY() ACameraActor* Cam = nullptr;
	UPROPERTY() ATSStoryCharacter* Father = nullptr;
	UPROPERTY() ATSStoryCharacter* Boy = nullptr;
	/** You as a child: only seen in the memories. */
	UPROPERTY() class USkeletalMesh* KidBody = nullptr;
	UPROPERTY() TArray<class UAnimationAsset*> KidAnims;
	UPROPERTY() class ATSBalloon* Balloon = nullptr;
	virtual void BeginPlay() override;
	/** Runs on without a stop inside a scene, whatever the words do. */
	float SceneT = 0.f;
	void BuildScenery();
	void AddBox(const FVector& At, const FVector& Size, const FLinearColor& Color);
	void Add(EScene Scene, float Duration, const TCHAR* Text);
	int32 CurrentShot(float& OutAlpha) const;
	void EnterShot(int32 Index);
	void Animate(const FShot& S, float Time, float Alpha);
	void Finish();
};
