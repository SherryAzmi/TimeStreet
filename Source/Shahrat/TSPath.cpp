#include "TSPath.h"

ATSPath::ATSPath()
{
	PrimaryActorTick.bCanEverTick = false;
	Spline = CreateDefaultSubobject<USplineComponent>(TEXT("Spline"));
	RootComponent = Spline;
}

void ATSPath::RebuildSpline()
{
	if (Points.Num() < 2) return;
	Spline->SetSplinePoints(Points, ESplineCoordinateSpace::World, true);
	for (int32 i = 0; i < Spline->GetNumberOfSplinePoints(); ++i)
		Spline->SetSplinePointType(i, ESplinePointType::Linear, false);
	Spline->UpdateSpline();
}

void ATSPath::OnConstruction(const FTransform& T) { Super::OnConstruction(T); RebuildSpline(); }
void ATSPath::BeginPlay() { Super::BeginPlay(); RebuildSpline(); }
