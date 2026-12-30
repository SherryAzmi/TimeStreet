#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSInteractable.h"
#include "TSCrosswalkButton.generated.h"

class ATSTrafficController;

UCLASS()
class SHAHRAT_API ATSCrosswalkButton : public AActor, public ITSInteractable
{
	GENERATED_BODY()
public:
	ATSCrosswalkButton();
	UPROPERTY(EditAnywhere, BlueprintReadWrite) ATSTrafficController* Controller = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float Cooldown = 1.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) USoundBase* PressSound = nullptr;
	virtual void Interact_Implementation(AActor* I) override;
	virtual FText GetInteractPrompt_Implementation() const override { return FText::FromString(TEXT("Press crosswalk button")); }
	virtual bool CanInteract_Implementation(AActor* I) const override { return Controller != nullptr; }
private:
	UPROPERTY() UStaticMeshComponent* Box;
	UPROPERTY() UStaticMeshComponent* Knob;
	float LastPress = -100.f;
};
