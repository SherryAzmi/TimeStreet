#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/SplineComponent.h"
#include "TSPath.generated.h"

UCLASS()
class SHAHRAT_API ATSPath : public AActor
{
	GENERATED_BODY()
public:
	ATSPath();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) USplineComponent* Spline;
	/** World-space points. Stored on the actor so they survive level reloads. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Path") TArray<FVector> Points;
	UFUNCTION(BlueprintCallable) void RebuildSpline();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
};
