#include "TSDoor.h"
#include "Shahrat.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "TSAudio.h"

ATSDoor::ATSDoor()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Hinge"));
	Hinge->SetupAttachment(RootComponent);
	DoorMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("DoorMesh"));
	DoorMesh->SetupAttachment(Hinge);
	DoorMesh->SetStaticMesh(TSShapes::Cube());
	DoorMesh->SetRelativeLocation(FVector(0, 50, 110));
	DoorMesh->SetRelativeScale3D(FVector(0.08f, 1.f, 2.2f));
	DoorMesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
}

void ATSDoor::BeginPlay()
{
	Super::BeginPlay();
	bOpen = bStartOpen;
	if (!OpenSound) OpenSound = TSAudio::Load(TEXT("SW_DoorOpen"));
	if (!CloseSound) CloseSound = TSAudio::Load(TEXT("SW_DoorClose"));
	Hinge->SetRelativeRotation(FRotator(0, bOpen ? OpenAngle : 0.f, 0));
}

void ATSDoor::Tick(float DT)
{
	Super::Tick(DT);
	FRotator R = Hinge->GetRelativeRotation();
	const float Target = bOpen ? OpenAngle : 0.f;
	if (!FMath::IsNearlyEqual(R.Yaw, Target, 0.01f))
	{
		// a push, a swing, and it settles slowly
		Swing = FMath::FInterpConstantTo(Swing, SwingSpeed, DT, SwingSpeed * 3.f);
		const float Near = FMath::Max(14.f, 3.2f * FMath::Abs(Target - R.Yaw));
		R.Yaw = FMath::FInterpConstantTo(R.Yaw, Target, DT, FMath::Min(Swing, Near));
		Hinge->SetRelativeRotation(R);
	}
	else Swing = 0.f;
}

void ATSDoor::Interact_Implementation(AActor* I)
{
	if (bLocked) return;
	bOpen = !bOpen;
	TSAudio::At(this, bOpen ? OpenSound : CloseSound, GetActorLocation(), 1.f);
}

FText ATSDoor::GetInteractPrompt_Implementation() const
{
	return FText::FromString(bLocked ? TEXT("Locked") : (bOpen ? TEXT("Close door") : TEXT("Open door")));
}
