#pragma once
#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "TSInteractable.generated.h"

UINTERFACE(BlueprintType)
class UTSInteractable : public UInterface { GENERATED_BODY() };

class SHAHRAT_API ITSInteractable
{
	GENERATED_BODY()
public:
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	void Interact(AActor* InteractInstigator);
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	FText GetInteractPrompt() const;
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "Interaction")
	bool CanInteract(AActor* InteractInstigator) const;
};
