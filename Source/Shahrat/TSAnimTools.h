#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "TSAnimTools.generated.h"

class USkeleton;

UCLASS()
class SHAHRAT_API UTSAnimTools : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Every character keeps its own bone lengths; only the hips take their movement from the animation. */
	UFUNCTION(BlueprintCallable) static void KeepBodyProportions(USkeleton* Skeleton);
	/** Editor only: adds a face shape to a body. Points are in the mesh's own space; each vertex takes the move of the point it sits on. Returns how many moved. */
	UFUNCTION(BlueprintCallable) static int32 AddFaceShape(class USkeletalMesh* Body, FName Name, const TArray<FVector>& Points, const TArray<FVector>& Moves);
};
