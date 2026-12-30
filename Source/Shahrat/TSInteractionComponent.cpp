#include "TSInteractionComponent.h"
#include "TSInteractable.h"
#include "TSPlayerCharacter.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Engine/World.h"

UTSInteractionComponent::UTSInteractionComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UTSInteractionComponent::BeginPlay()
{
	Super::BeginPlay();
	if (AActor* O = GetOwner())
	{
		Handle = NewObject<UPhysicsHandleComponent>(O, TEXT("TSPhysicsHandle"));
		Handle->RegisterComponent();
		Handle->SetLinearDamping(200.f);
		Handle->SetAngularDamping(500.f);
		Handle->SetInterpolationSpeed(30.f);
	}
}

bool UTSInteractionComponent::IsHolding() const { return Handle && Handle->GetGrabbedComponent(); }

FText UTSInteractionComponent::GetPromptText() const
{
	if (IsHolding()) return FText::FromString(TEXT("[E] Drop"));
	if (!FocusActor.IsValid()) return FText::GetEmpty();
	if (bFocusInteractable) return FText::FromString(FString::Printf(TEXT("[E] %s"), *FocusPrompt.ToString()));
	return FText::FromString(TEXT("[E] Pick up"));
}

void UTSInteractionComponent::PressInteract()
{
	if (IsHolding()) { Handle->ReleaseComponent(); return; }
	AActor* A = FocusActor.Get();
	if (!A) return;
	if (bFocusInteractable) { ITSInteractable::Execute_Interact(A, GetOwner()); return; }
	if (UPrimitiveComponent* C = FocusComp.Get())
		Handle->GrabComponentAtLocationWithRotation(C, NAME_None, C->GetComponentLocation(), C->GetComponentRotation());
}

void UTSInteractionComponent::TickComponent(float DT, ELevelTick T, FActorComponentTickFunction* F)
{
	Super::TickComponent(DT, T, F);
	APawn* P = Cast<APawn>(GetOwner());
	APlayerController* PC = P ? Cast<APlayerController>(P->GetController()) : nullptr;
	if (!PC || !Handle) return;
	const ATSPlayerCharacter* TP = Cast<ATSPlayerCharacter>(P);
	const bool bLocked = TP && TP->IsInputLocked();

	FVector L; FRotator R;
	PC->GetPlayerViewPoint(L, R);
	const FVector Dir = R.Vector();

	if (IsHolding())
	{
		Handle->SetTargetLocationAndRotation(L + Dir * HoldDistance, R);
		FocusActor.Reset(); FocusComp.Reset();
	}
	else
	{
		FocusActor.Reset(); FocusComp.Reset(); bFocusInteractable = false;
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(TSInteract), false, GetOwner());
		if (!bLocked && GetWorld()->LineTraceSingleByChannel(Hit, L, L + Dir * InteractRange, ECC_Visibility, Q))
		{
			AActor* H = Hit.GetActor();
			if (H && H->Implements<UTSInteractable>() && ITSInteractable::Execute_CanInteract(H, GetOwner()))
			{
				FocusActor = H; bFocusInteractable = true;
				FocusPrompt = ITSInteractable::Execute_GetInteractPrompt(H);
			}
			else if (UPrimitiveComponent* C = Hit.GetComponent())
			{
				if (C->IsSimulatingPhysics() && C->GetMass() <= MaxCarryMass) { FocusActor = H; FocusComp = C; }
			}
		}
	}

	if (!bLocked && PC->WasInputKeyJustPressed(InteractKey)) PressInteract();
}
