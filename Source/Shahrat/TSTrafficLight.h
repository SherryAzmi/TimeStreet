#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "TSTrafficLight.generated.h"

class UMaterialInstanceDynamic;

UCLASS()
class SHAHRAT_API ATSTrafficLight : public AActor
{
	GENERATED_BODY()
public:
	ATSTrafficLight();
	UFUNCTION(BlueprintCallable, Category = "Traffic") void SetCarGreen();
	UFUNCTION(BlueprintCallable, Category = "Traffic") void SetCarYellow();
	UFUNCTION(BlueprintCallable, Category = "Traffic") void SetCarRed();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
private:
	UPROPERTY() USceneComponent* Root;
	UPROPERTY() UStaticMeshComponent* Pole;
	UPROPERTY() UStaticMeshComponent* CarHead;
	UPROPERTY() UStaticMeshComponent* LampRed;
	UPROPERTY() UStaticMeshComponent* LampYellow;
	UPROPERTY() UStaticMeshComponent* LampGreen;
	UPROPERTY() UStaticMeshComponent* PedHead;
	UPROPERTY() UStaticMeshComponent* PedRed;
	UPROPERTY() UStaticMeshComponent* PedGreen;
	UMaterialInstanceDynamic* Mid(UStaticMeshComponent* C, FLinearColor Col, float Glow);
	void EnsureMaterials();
	void Show(bool R, bool Y, bool G);
	bool bBuilt = false;
	UPROPERTY(Transient) UMaterialInstanceDynamic* MRed = nullptr;
	UPROPERTY(Transient) UMaterialInstanceDynamic* MYel = nullptr;
	UPROPERTY(Transient) UMaterialInstanceDynamic* MGrn = nullptr;
	UPROPERTY(Transient) UMaterialInstanceDynamic* MPedR = nullptr;
	UPROPERTY(Transient) UMaterialInstanceDynamic* MPedG = nullptr;
};
