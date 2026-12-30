#include "TSCrosswalkButton.h"
#include "TSFx.h"
#include "Shahrat.h"
#include "TSTrafficController.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "TSAudio.h"

ATSCrosswalkButton::ATSCrosswalkButton()
{
	PrimaryActorTick.bCanEverTick = false;
	Box = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Box"));
	Box->SetStaticMesh(TSShapes::Cube());
	Box->SetRelativeScale3D(FVector(0.08f, 0.14f, 0.2f));
	Box->SetCollisionProfileName(TEXT("BlockAll"));
	RootComponent = Box;
	Knob = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Knob"));
	Knob->SetStaticMesh(TSShapes::Cylinder());
	Knob->SetupAttachment(Box);
	Knob->SetRelativeLocation(FVector(55.f, 0, 10.f));
	Knob->SetRelativeRotation(FRotator(0, 0, 90));
	Knob->SetRelativeScale3D(FVector(0.6f, 0.6f, 0.35f));
	Knob->SetCollisionProfileName(TEXT("BlockAll"));
}

void ATSCrosswalkButton::Interact_Implementation(AActor* I)
{
	const float Now = GetWorld()->GetTimeSeconds();
	if (!Controller || Now - LastPress < Cooldown) return;
	LastPress = Now;
	Controller->RequestWalk();
	TSAudio::At(this, PressSound ? PressSound : TSAudio::Load(TEXT("SW_ButtonBeep")), GetActorLocation(), 1.f);
	ATSBurst::Spawn(this, GetActorLocation(), 8, FLinearColor(0.3f, 1.f, 0.4f), 90.f, 0.025f, 0.7f, -30.f, 900.f);
	UE_LOG(LogTimeStreet, Log, TEXT("Crosswalk button pressed"));
}
