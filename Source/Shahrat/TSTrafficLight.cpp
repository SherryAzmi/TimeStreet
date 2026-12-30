#include "TSTrafficLight.h"
#include "Shahrat.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

static UStaticMeshComponent* MakePart(AActor* O, USceneComponent* P, const TCHAR* Name, UStaticMesh* M, FVector Loc, FVector Scale, bool bCollide)
{
	UStaticMeshComponent* C = O->CreateDefaultSubobject<UStaticMeshComponent>(Name);
	C->SetStaticMesh(M);
	C->SetupAttachment(P);
	C->SetRelativeLocation(Loc);
	C->SetRelativeScale3D(Scale);
	C->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	return C;
}

ATSTrafficLight::ATSTrafficLight()
{
	PrimaryActorTick.bCanEverTick = false;
	Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = Root;
	Pole = MakePart(this, Root, TEXT("Pole"), TSShapes::Cylinder(), FVector(0, 0, 225), FVector(0.18f, 0.18f, 4.5f), true);
	CarHead = MakePart(this, Root, TEXT("CarHead"), TSShapes::Cube(), FVector(0, 0, 420), FVector(0.3f, 0.3f, 1.05f), false);
	LampRed = MakePart(this, Root, TEXT("LampRed"), TSShapes::Sphere(), FVector(20, 0, 455), FVector(0.24f), false);
	LampYellow = MakePart(this, Root, TEXT("LampYellow"), TSShapes::Sphere(), FVector(20, 0, 420), FVector(0.24f), false);
	LampGreen = MakePart(this, Root, TEXT("LampGreen"), TSShapes::Sphere(), FVector(20, 0, 385), FVector(0.24f), false);
	PedHead = MakePart(this, Root, TEXT("PedHead"), TSShapes::Cube(), FVector(0, 0, 262), FVector(0.25f, 0.25f, 0.62f), false);
	PedRed = MakePart(this, Root, TEXT("PedRed"), TSShapes::Sphere(), FVector(16, 0, 278), FVector(0.2f), false);
	PedGreen = MakePart(this, Root, TEXT("PedGreen"), TSShapes::Sphere(), FVector(16, 0, 247), FVector(0.2f), false);
}

UMaterialInstanceDynamic* ATSTrafficLight::Mid(UStaticMeshComponent* C, FLinearColor Col, float Glow)
{
	UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/TimeGame/Materials/M_SignalLamp.M_SignalLamp"));
	if (!Base) return nullptr;
	UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Base, this);
	M->SetVectorParameterValue(TEXT("Color"), Col);
	M->SetScalarParameterValue(TEXT("Glow"), Glow);
	C->SetMaterial(0, M);
	return M;
}

void ATSTrafficLight::EnsureMaterials()
{
	if (bBuilt) return;
	bBuilt = true;
	const FLinearColor Dark(0.03f, 0.03f, 0.03f);
	Mid(Pole, FLinearColor(0.12f, 0.12f, 0.13f), 0.f);
	Mid(CarHead, Dark, 0.f);
	Mid(PedHead, Dark, 0.f);
	MRed = Mid(LampRed, FLinearColor(1, 0.05f, 0.02f), 0.05f);
	MYel = Mid(LampYellow, FLinearColor(1, 0.6f, 0), 0.05f);
	MGrn = Mid(LampGreen, FLinearColor(0.1f, 1, 0.2f), 0.05f);
	MPedR = Mid(PedRed, FLinearColor(1, 0.05f, 0.02f), 0.05f);
	MPedG = Mid(PedGreen, FLinearColor(0.9f, 1, 0.9f), 0.05f);
}

void ATSTrafficLight::Show(bool R, bool Y, bool G)
{
	EnsureMaterials();
	const float On = 40.f, Off = 0.05f;
	if (MRed) MRed->SetScalarParameterValue(TEXT("Glow"), R ? On : Off);
	if (MYel) MYel->SetScalarParameterValue(TEXT("Glow"), Y ? On : Off);
	if (MGrn) MGrn->SetScalarParameterValue(TEXT("Glow"), G ? On : Off);
	// pedestrians walk (green) only while the car light is red
	if (MPedR) MPedR->SetScalarParameterValue(TEXT("Glow"), R ? Off : On);
	if (MPedG) MPedG->SetScalarParameterValue(TEXT("Glow"), R ? On : Off);
}

void ATSTrafficLight::SetCarGreen() { Show(false, false, true); }
void ATSTrafficLight::SetCarYellow() { Show(false, true, false); }
void ATSTrafficLight::SetCarRed() { Show(true, false, false); }

void ATSTrafficLight::OnConstruction(const FTransform& T) { Super::OnConstruction(T); bBuilt = false; SetCarRed(); }
void ATSTrafficLight::BeginPlay() { Super::BeginPlay(); EnsureMaterials(); }
