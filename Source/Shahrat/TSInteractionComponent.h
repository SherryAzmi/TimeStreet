#pragma once
#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "InputCoreTypes.h"
#include "TSInteractionComponent.generated.h"

class UPhysicsHandleComponent;

UCLASS(ClassGroup = (TimeStreet), meta = (BlueprintSpawnableComponent))
class SHAHRAT_API UTSInteractionComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UTSInteractionComponent();
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float InteractRange = 260.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float HoldDistance = 160.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float MaxCarryMass = 60.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) FKey InteractKey = EKeys::E;

	UFUNCTION(BlueprintPure) FText GetPromptText() const;
	UFUNCTION(BlueprintPure) bool HasFocus() const { return FocusActor.IsValid(); }
	UFUNCTION(BlueprintPure) bool IsHolding() const;
	UFUNCTION(BlueprintCallable) void PressInteract();

	virtual void BeginPlay() override;
	virtual void TickComponent(float DT, ELevelTick T, FActorComponentTickFunction* F) override;
private:
	UPROPERTY() UPhysicsHandleComponent* Handle = nullptr;
	TWeakObjectPtr<AActor> FocusActor;
	TWeakObjectPtr<UPrimitiveComponent> FocusComp;
	bool bFocusInteractable = false;
	FText FocusPrompt;
};
