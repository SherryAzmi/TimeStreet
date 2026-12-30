#pragma once
#include "CoreMinimal.h"
DECLARE_LOG_CATEGORY_EXTERN(LogTimeStreet, Log, All);

namespace TSShapes
{
	inline UStaticMesh* Cube() { static ConstructorHelpers::FObjectFinder<UStaticMesh> F(TEXT("/Engine/BasicShapes/Cube.Cube")); return F.Object; }
	inline UStaticMesh* Cylinder() { static ConstructorHelpers::FObjectFinder<UStaticMesh> F(TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); return F.Object; }
	inline UStaticMesh* Sphere() { static ConstructorHelpers::FObjectFinder<UStaticMesh> F(TEXT("/Engine/BasicShapes/Sphere.Sphere")); return F.Object; }
}
