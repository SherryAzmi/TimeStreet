#include "TSEndingDirector.h"
#include "Shahrat.h"
#include "TSStoryCharacter.h"
#include "TSStoryCar.h"
#include "TSScenarioDirector.h"
#include "TSPlayerCharacter.h"
#include "TSBalloon.h"
#include "TSGameInstance.h"
#include "Engine/DirectionalLight.h"
#include "Components/LightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TSAudio.h"
#include "Animation/AnimationAsset.h"
#include "Engine/SkeletalMesh.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

ATSEndingDirector::ATSEndingDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void ATSEndingDirector::Add(EScene Scene, float Duration, const TCHAR* Text)
{
	Shots.Add({ Scene, Duration, FString(Text) });
	Total += Duration;
}

void ATSEndingDirector::Play(ETSEnding InEnding)
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (!PC) return;
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It)
	{
		Father = It->Father; Boy = It->Boy;
		break;
	}
	if (!Father || !Boy) return;

	int32 Kind = 0;
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { Kind = It->GetFateKind(); break; }
	Add(EScene::Street, 7.f, Kind == 3 ? TEXT("The balloon, the button, the phone... every time, the road found him.") :TEXT("However you tried, the morning ended the same way."));
	Add(EScene::Walk, 10.f, TEXT("He always walked on the side of the road, so you would not have to."));
	Add(EScene::Play, 13.f, TEXT("He let you win. Every time."));
	Add(EScene::Sit, 19.f, TEXT("Sometimes you only talked, and that was enough."));
	Add(EScene::Card, 9.f, TEXT("He is gone,\nbut every walk beside him is still yours."));

	Where = Father->GetActorLocation();
	Cam = GetWorld()->SpawnActor<ACameraActor>(Where + FVector(-380, -400, 260), FRotator::ZeroRotator);
	if (!Cam) return;
	Cam->GetCameraComponent()->bConstrainAspectRatio = false;
	if (ATSPlayerCharacter* P = Cast<ATSPlayerCharacter>(PC->GetPawn())) { P->SetInputLocked(true); P->SetActorHiddenInGame(true); }
	// the street fades to black first; the first scene opens from there
	if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeOut, FLinearColor::Black, false, true);
	T = -FadeOut;
	bPlaying = true;
}

void ATSEndingDirector::BeginPlay()
{
	Super::BeginPlay();
	// loaded early, so the memory opens without a hitch
	KidBody = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy.SM_cartoon_young_boy"));
	for (const TCHAR* N : { TEXT("Hold"), TEXT("Walk"), TEXT("Run"), TEXT("Sit") })
		KidAnims.Add(LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_%s.AS_Kid_%s"), N, N)));
}

int32 ATSEndingDirector::CurrentShot(float& OutAlpha) const
{
	float Start = 0.f;
	for (int32 i = 0; i < Shots.Num(); ++i)
	{
		if (T < Start + Shots[i].Duration) { OutAlpha = (T - Start) / Shots[i].Duration; return i; }
		Start += Shots[i].Duration;
	}
	OutAlpha = 1.f;
	return Shots.Num() - 1;
}

FText ATSEndingDirector::GetCaption() const
{
	if (T < 0.f) return FText::GetEmpty();
	float A = 0.f;
	const int32 I = CurrentShot(A);
	if (!Shots.IsValidIndex(I) || Shots[I].Scene == EScene::Card) return FText::GetEmpty();
	if (Shots[I].Scene == EScene::Sit)
	{
		// a small talk on the bench, then the line for the memory
		static const TCHAR* Talk[] = {
			TEXT("You: \"Dad, why is the sky blue?\""),
			TEXT("Dad: \"So the balloons have somewhere nice to go.\""),
			TEXT("You: \"Will you always sit here with me?\""),
			TEXT("Dad: \"As long as I can, kiddo. As long as I can.\"") };
		const int32 Line = FMath::FloorToInt(A * 5.f);
		if (Line < 4) return FText::FromString(Talk[Line]);
	}
	if (Shots[I].Scene == EScene::Play)
	{
		// the story first, then they laugh, talk, and laugh again
		const float S = A * Shots[I].Duration;
		if (S >= 10.5f) return FText::GetEmpty();
		if (S >= 8.f) return FText::FromString(TEXT("Dad: \"I'm gonna get you!\""));
		if (S >= 5.5f) return FText::FromString(TEXT("You: \"You can't catch me, Dad!\""));
		if (S >= 4.f) return FText::GetEmpty();
	}
	return FText::FromString(Shots[I].Text);
}

FText ATSEndingDirector::GetCardText() const
{
	float A = 0.f;
	const int32 I = CurrentShot(A);
	return Shots.IsValidIndex(I) && Shots[I].Scene == EScene::Card ? FText::FromString(Shots[I].Text) : FText::GetEmpty();
}

void ATSEndingDirector::EnterShot(int32 Index)
{
	ShownShot = Index; SceneT = 0.f;
	const EScene Scene = Shots[Index].Scene;
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	if (PC && PC->PlayerCameraManager && Scene != EScene::Card) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black);

	FPostProcessSettings& PP = Cam->GetCameraComponent()->PostProcessSettings;
	PP.bOverride_VignetteIntensity = true;
	PP.bOverride_ColorSaturation = true;
	PP.bOverride_BloomIntensity = true;
	if (Scene == EScene::Street)
	{
		// same washed-out look as the dream
		PP.ColorSaturation = FVector4(0.25f, 0.25f, 0.25f, 1.f); PP.VignetteIntensity = 1.2f; PP.BloomIntensity = 0.7f;
		return;
	}
	// memories are warm and soft
	PP.ColorSaturation = FVector4(1.1f, 1.f, 0.85f, 1.f); PP.VignetteIntensity = 0.9f; PP.BloomIntensity = 1.6f;
	if (Scene == EScene::Card) return;

	if (Scene == EScene::Walk)
	{
		// an empty street: only the two of them
		const FVector Home = Father->GetActorLocation();
		for (TActorIterator<ATSStoryCharacter> It(GetWorld()); It; ++It)
			if (*It != Father && *It != Boy) It->SetActorHiddenInGame(true);
		for (TActorIterator<ATSStoryCar> It(GetWorld()); It; ++It) It->SetActorHiddenInGame(true);
		for (TActorIterator<ATSBalloon> It(GetWorld()); It; ++It) { It->ResetToHeld(); Balloon = *It; }
		if (UAudioComponent* Mu = TSAudio::Music(this, TEXT("SW_MusicMemory"), 1.f)) { Mu->Stop(); Mu->FadeIn(4.f, 1.f); }
		if (UAudioComponent* Am = TSAudio::Music(this, TEXT("SW_AmbMemory"), 0.8f)) { Am->Stop(); Am->FadeIn(5.f, 1.f); }
		for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) It->FadeSadMusic(4.f);
		Where = FVector(-10450.f, 200.f, 0.f);
		FatherZ = 102.f; BoyZ = Boy->GetActorLocation().Z;
		Father->ResetState(FTransform(FVector(Where.X, Where.Y, FatherZ)));
		Father->Pose(Father->WalkAnim, 0.75f);
		if (KidAnims.Num() == 4) Boy->BecomeKid(KidBody, 0.6f, KidAnims[0], KidAnims[1], KidAnims[2], KidAnims[3]);
		Father->LookAtActor = Boy; Boy->LookAtActor = Father;   // they only have eyes for each other
		Boy->Pose(Boy->WalkAnim, 1.f);   // his walk is made for this speed
		BuildScenery();
	}
	else if (Scene == EScene::Play)
	{
		// father and son laughing all the way, from the first step, under the storyteller's voice
		static const float When[] = { 0.5f, 3.2f, 9.6f, 11.2f };
		for (int32 i = 0; i < 4; ++i)
		{
			FTimerHandle H;
			const TCHAR* Name = i % 2 ? TEXT("SW_DadLaugh") : TEXT("SW_KidLaugh1");
			GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this, Name, Index]()
			{
				// not if the player has skipped on
				if (ShownShot == Index) if (USoundBase* Snd = TSAudio::Load(Name)) UGameplayStatics::PlaySound2D(this, Snd, 0.4f);
			}), When[i], false);
		}
		Father->Pose(Father->RunAnim, 0.6f);
		Boy->Pose(Boy->RunAnim, 0.6f);
	}
	else if (Scene == EScene::Sit)
	{
		Father->Pose(Father->SitAnim);
		Boy->Pose(Boy->SitAnim);
		Father->SetActorLocationAndRotation(FVector(Where.X, Where.Y + 45.f, FatherZ), FRotator(0, 208, 0));
		Boy->SetActorLocationAndRotation(FVector(Where.X, Where.Y - 45.f, BoyZ + 16.f), FRotator(0, 150, 0));
		// a wooden bench: seat, back and legs
		const FLinearColor Wood(0.16f, 0.07f, 0.025f), Iron(0.015f, 0.015f, 0.017f);
		for (int32 i = 0; i < 3; ++i) AddBox(FVector(Where.X + 12.f + 16.f * i, Where.Y, 52.f), FVector(13, 200, 6), Wood);
		for (int32 i = 0; i < 2; ++i) AddBox(FVector(Where.X + 56.f, Where.Y, 74.f + 22.f * i), FVector(5, 200, 15), Wood);
		for (float Side : { -92.f, 92.f })
		{
			AddBox(FVector(Where.X + 14.f, Where.Y + Side, 31.f), FVector(7, 8, 40), Iron);
			AddBox(FVector(Where.X + 54.f, Where.Y + Side, 58.f), FVector(7, 8, 94), Iron);
		}
	}
}

void ATSEndingDirector::AddBox(const FVector& At, const FVector& Size, const FLinearColor& Color)
{
	AStaticMeshActor* B = GetWorld()->SpawnActor<AStaticMeshActor>(At, FRotator::ZeroRotator);
	if (!B) return;
	B->SetMobility(EComponentMobility::Movable);
	UStaticMeshComponent* M = B->GetStaticMeshComponent();
	M->SetStaticMesh(TSShapes::Cube());
	B->SetActorScale3D(Size / 100.f);
	UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	if (UMaterialInstanceDynamic* Mat = UMaterialInstanceDynamic::Create(Base, B))
	{
		Mat->SetVectorParameterValue(TEXT("Color"), Color);
		M->SetMaterial(0, Mat);
	}
}

void ATSEndingDirector::BuildScenery()
{
	// evening sun, low and gold
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It)
	{
		if (ULightComponent* L = It->GetLightComponent())
		{
			L->SetMobility(EComponentMobility::Movable);
			It->SetActorRotation(FRotator(-22.f, 35.f, 0.f));
			L->SetUseTemperature(false);   // the evening colour is set by hand
			L->SetLightColor(FLinearColor(1.f, 0.66f, 0.38f));
		}
	}
}

void ATSEndingDirector::Animate(const FShot& S, float Time, float Alpha)
{
	const float A = FMath::SmoothStep(0.f, 1.f, Alpha);
	FVector From, To, Look;
	if (S.Scene == EScene::Street)
	{
		From = Where + FVector(-380, -400, 260); To = Where + FVector(-280, -290, 200); Look = Where;
	}
	else if (S.Scene == EScene::Walk)
	{
		const float Y = Where.Y + Time * 100.f;
		Father->SetActorLocationAndRotation(FVector(Where.X - 40.f, Y, FatherZ), FRotator(0, 90, 0));
		Boy->SetActorLocationAndRotation(FVector(Where.X + 40.f, Y, BoyZ), FRotator(0, 90, 0));
		Look = FVector(Where.X, Y, 90.f);
		From = Look + FVector(-380, 330, 60); To = Look + FVector(-300, 380, 30);
	}
	else if (S.Scene == EScene::Play)
	{
		const FVector C = FVector(Where.X, Where.Y + 350.f, 0.f);
		const float Angle = Time * 1.4f;
		auto Place = [&C](ATSStoryCharacter* Who, float An, float Z)
		{
			Who->SetActorLocationAndRotation(C + FVector(130.f * FMath::Cos(An), 130.f * FMath::Sin(An), Z), FRotator(0, FMath::RadiansToDegrees(An) + 90.f, 0));
		};
		Place(Boy, Angle, BoyZ);
		Place(Father, Angle - 1.5f, FatherZ);
		Look = C + FVector(0, 0, 80);
		From = C + FVector(-520, -150, 220); To = C + FVector(-470, 150, 180);
	}
	else // sitting
	{
		Look = FVector(Where.X, Where.Y, 80.f);
		From = Look + FVector(-420, -90, 70); To = Look + FVector(-250, -40, 35);
	}
	// a balloon pulls straight up, however he turns his hand
	if (Balloon && S.Scene != EScene::Street)
	{
		Balloon->SetActorRelativeLocation(FVector(9.f, 0.f, 0.f));
		Balloon->SetActorRotation(FRotator(4.f * FMath::Sin(Time * 1.3f), 0.f, 4.f * FMath::Sin(Time * 1.7f + 1.f)));
	}
	const FVector Loc = FMath::Lerp(From, To, A);
	Cam->SetActorLocationAndRotation(Loc, (Look - Loc).Rotation());
}

void ATSEndingDirector::Tick(float DT)
{
	Super::Tick(DT);
	if (!bPlaying || !Cam) return;
	// a part does not end while its words are still being read
	if (T < 0.f)
	{
		T += DT;
		if (T < 0.f) return;
		T = 0.f;
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0)) PC->SetViewTargetWithBlend(Cam, 0.f);
	}
	float Now = 0.f;
	const int32 Cur = CurrentShot(Now);
	const float Left = Shots.IsValidIndex(Cur) ? (1.f - Now) * Shots[Cur].Duration : 0.f;
	if (!(Left <= FadeOut + DT && FadedShot != Cur && TSAudio::Speaking()))
	{
		T += DT;
		if (Left <= FadeOut + DT && FadedShot != Cur)
		{
			FadedShot = Cur;
			APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			if (PC && PC->PlayerCameraManager && Shots.IsValidIndex(Cur) && Shots[Cur].Scene != EScene::Card)
				PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeOut, FLinearColor::Black, false, true);
		}
	}

	float A = 0.f;
	const int32 I = CurrentShot(A);
	if (Shots.IsValidIndex(I))
	{
		while (ShownShot < I) EnterShot(ShownShot + 1);
		if (Shots[I].Scene != EScene::Card) { SceneT += DT; Animate(Shots[I], SceneT, FMath::Min(SceneT / Shots[I].Duration, 1.f)); }
	}

	// once the words are over, two quiet seconds are enough
	if (Shots.IsValidIndex(I) && Shots[I].Scene != EScene::Play && Shots[I].Scene != EScene::Sit
		&& A * Shots[I].Duration > 4.f && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 3.4)
		T += FMath::Max(0.f, (1.f - A) * Shots[I].Duration - FadeOut);   // straight to this part's fade

	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	// Enter or Space moves on to the next part
	if (PC && T > 0.6f && (PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar)))
	{
		TSAudio::bCutVoice = true;
		T += (1.f - A) * Shots[I].Duration + 0.01f;
	}
	if (T >= Total) Finish();
}

void ATSEndingDirector::Finish()
{
	// keep the last camera view behind the result screen
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 2.f, FLinearColor::Black);
	bPlaying = false;
}
