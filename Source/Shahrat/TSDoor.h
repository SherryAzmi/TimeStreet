#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSInteractable.h"
#include "TSDoor.generated.h"

UCLASS()
class SHAHRAT_API ATSDoor : public AActor, public ITSInteractable
{
	GENERATED_BODY()
public:
	ATSDoor();
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) USceneComponent* Hinge;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* DoorMesh;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float OpenAngle = 95.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float SwingSpeed = 220.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bStartOpen = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bLocked = false;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) USoundBase* OpenSound = nullptr;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) USoundBase* CloseSound = nullptr;
	UFUNCTION(BlueprintPure) bool IsOpen() const { return bOpen; }

	virtual void BeginPlay() override;
	virtual void Tick(float DT) override;
	virtual void Interact_Implementation(AActor* I) override;
	virtual FText GetInteractPrompt_Implementation() const override;
	virtual bool CanInteract_Implementation(AActor* I) const override { return true; }
private:
	bool bOpen = false;
	float Swing = 0.f;
};
