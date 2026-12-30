#include "TSBalloon.h"
#include "Shahrat.h"
#include "TSPath.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TSAudio.h"
#include "TSFx.h"

ATSBalloon::ATSBalloon()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Ball = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Ball"));
	Ball->SetupAttachment(RootComponent);
	Ball->SetStaticMesh(TSShapes::Sphere());
	Ball->SetRelativeLocation(FVector(0, 0, 75));
	Ball->SetRelativeScale3D(FVector(0.32f, 0.32f, 0.4f));
	Ball->SetCollisionProfileName(TEXT("BlockAll"));
	Ball->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	Ball->SetCastShadow(false);
	StringMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("String"));
	StringMesh->SetupAttachment(RootComponent);
	StringMesh->SetStaticMesh(TSShapes::Cylinder());
	StringMesh->SetRelativeLocation(FVector(0, 0, 30));
	StringMesh->SetRelativeScale3D(FVector(0.01f, 0.01f, 0.6f));
	StringMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	StringMesh->SetCastShadow(false);
}

void ATSBalloon::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	if (BallMaterial) Ball->SetMaterial(0, BallMaterial);
}

void ATSBalloon::BeginPlay()
{
	Super::BeginPlay();
	if (!PopSound) PopSound = TSAudio::Load(TEXT("SW_BalloonPop"));
	if (USceneComponent* P = RootComponent->GetAttachParent())
	{
		HeldParent = P; HeldSocket = RootComponent->GetAttachSocketName();
		HeldRelLoc = RootComponent->GetRelativeLocation(); HeldRelRot = RootComponent->GetRelativeRotation();
	}
}

void ATSBalloon::ResetToHeld()
{
	Holder = nullptr; Dist = 0.f; bGuided = false;
	SetActorHiddenInGame(false);
	SetActorEnableCollision(true);
	if (HeldParent)
	{
		AttachToComponent(HeldParent, FAttachmentTransformRules::KeepRelativeTransform, HeldSocket);
		RootComponent->SetRelativeLocation(HeldRelLoc);
		RootComponent->SetRelativeRotation(HeldRelRot);
	}
	State = ETSBalloonState::Held;
}

void ATSBalloon::GuideTo(FVector Point, float Seconds)
{
	bGuided = true; GuideFrom = GetActorLocation(); GuidePoint = Point; GuideT = 0.f; GuideDur = FMath::Max(Seconds, 0.5f);
}

void ATSBalloon::EndGuide()
{
	if (!bGuided) return;
	bGuided = false;
	if (FloatPath && FloatPath->Spline) Dist = FloatPath->Spline->GetSplineLength();   // straight up from here
}

void ATSBalloon::SetState(ETSBalloonState S) { State = S; OnStateChanged.Broadcast(S); }

float ATSBalloon::GetFloatProgress() const
{
	if (!FloatPath || !FloatPath->Spline) return 0.f;
	return FMath::Clamp(Dist / FMath::Max(FloatPath->Spline->GetSplineLength(), 1.f), 0.f, 1.f);
}

void ATSBalloon::Release()
{
	if (State != ETSBalloonState::Held) return;
	DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	Dist = 0.f;
	SetState(ETSBalloonState::Floating);
}

FText ATSBalloon::GetInteractPrompt_Implementation() const
{
	return FText::FromString(State == ETSBalloonState::Caught ? TEXT("Pop balloon") : TEXT("Grab balloon"));
}

void ATSBalloon::Interact_Implementation(AActor* I)
{
	if (State == ETSBalloonState::Held || State == ETSBalloonState::Floating)
	{
		DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
		bGuided = false;
		Holder = I ? I : UGameplayStatics::GetPlayerPawn(this, 0);
		SetState(ETSBalloonState::Caught);
		TSAudio::At(this, TEXT("SW_Grab"), GetActorLocation(), 1.f);
		ATSBurst::Spawn(this, GetActorLocation() + FVector(0, 0, 75), 10, FLinearColor(1.f, 0.85f, 0.5f), 120.f, 0.02f, 0.8f, -40.f, 600.f);
	}
	else if (State == ETSBalloonState::Caught)
	{
		SetActorHiddenInGame(true);
		SetActorEnableCollision(false);
		TSAudio::At(this, PopSound, GetActorLocation(), 1.2f);
		ATSBurst::Spawn(this, GetActorLocation() + FVector(0, 0, 75), 22, FLinearColor(0.9f, 0.08f, 0.08f), 420.f, 0.035f, 1.5f, 500.f, 0.f, true, 0.3f);
		SetState(ETSBalloonState::Popped);
	}
}

void ATSBalloon::Tick(float DT)
{
	Super::Tick(DT);
	Time += DT;
	Ball->SetRelativeLocation(FVector(0, 0, 75.f + 4.f * FMath::Sin(Time * 2.f)));

	if (State == ETSBalloonState::Floating && bGuided)
	{
		// drifts ahead of the father, just above his fingers, swaying so he almost gets it
		GuideT += DT;
		const float A = FMath::Clamp(GuideT / GuideDur, 0.f, 1.f);
		const FVector Flat = FMath::Lerp(GuideFrom, GuidePoint, FMath::InterpEaseOut(0.f, 1.f, A, 1.6f));
		const float Hover = FMath::Clamp(GuideT - GuideDur, 0.f, 2.f) / 2.f;
		const FVector Sway(12.f * FMath::Sin(Time * 1.7f) * Hover, 9.f * FMath::Sin(Time * 1.1f + 1.f) * Hover, 6.f * FMath::Sin(Time * 2.3f));
		SetActorLocation(Flat + Sway);
	}
	else if (State == ETSBalloonState::Floating && FloatPath && FloatPath->Spline)
	{
		USplineComponent* S = FloatPath->Spline;
		const float Len = S->GetSplineLength();
		if (Dist < Len)
		{
			Dist = FMath::Min(Dist + FloatSpeed * DT, Len);
			SetActorLocation(S->GetLocationAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World));
		}
		else
		{
			SetActorLocation(GetActorLocation() + FVector(0, 0, RiseSpeed * DT));
			if (GetActorLocation().Z > 6000.f) { SetActorHiddenInGame(true); SetActorEnableCollision(false); SetState(ETSBalloonState::Gone); }
		}
	}
	else if (State == ETSBalloonState::Caught && Holder)
	{
		FVector L; FRotator R;
		if (APawn* P = Cast<APawn>(Holder))
			if (APlayerController* PC = Cast<APlayerController>(P->GetController()))
			{
				PC->GetPlayerViewPoint(L, R);
				const FRotationMatrix M(R);
				SetActorLocation(L + M.GetUnitAxis(EAxis::X) * 60.f + M.GetUnitAxis(EAxis::Y) * 35.f - M.GetUnitAxis(EAxis::Z) * 70.f);
			}
	}
}
