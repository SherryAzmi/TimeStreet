#include "TSStoryCharacter.h"
#include "Shahrat.h"
#include "TSPath.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Animation/AnimationAsset.h"
#include "TSBlendAnim.h"
#include "TSPlayerCharacter.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "Engine/SkinnedAssetCommon.h"
#include "Engine/SkeletalMesh.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "Rendering/SkeletalMeshLODRenderData.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TSAudio.h"
#include "Camera/CameraActor.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"

ATSStoryCharacter::ATSStoryCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	Capsule = CreateDefaultSubobject<UCapsuleComponent>(TEXT("Capsule"));
	Capsule->InitCapsuleSize(34.f, 90.f);
	Capsule->SetCollisionProfileName(TEXT("Pawn"));
	Capsule->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	Capsule->SetGenerateOverlapEvents(true);
	RootComponent = Capsule;
	Mesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Mesh"));
	Mesh->SetupAttachment(Capsule);
	Mesh->SetRelativeLocation(FVector(0, 0, -90));
	Mesh->SetRelativeRotation(FRotator(0, -90, 0));
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Placeholder = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Placeholder"));
	Placeholder->SetupAttachment(Capsule);
	Placeholder->SetStaticMesh(TSShapes::Cylinder());
	Placeholder->SetRelativeScale3D(FVector(0.6f, 0.6f, 1.8f));
	Placeholder->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Phone = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Phone"));
	Phone->SetupAttachment(Mesh, TEXT("RightHand"));
	Phone->SetStaticMesh(TSShapes::Cube());
	Phone->SetRelativeLocationAndRotation(PhoneOffset, PhoneRotation);
	Phone->SetRelativeScale3D(PhoneScale);
	Phone->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Phone->SetCastShadow(false);
	Phone->SetHiddenInGame(true);
	Phone->SetVisibility(false);
}

void ATSStoryCharacter::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	if (PlaceholderMaterial) Placeholder->SetMaterial(0, PlaceholderMaterial);
	UpdateVisibility();
}

void ATSStoryCharacter::UpdateVisibility()
{
	Placeholder->SetVisibility(Mesh->GetSkeletalMeshAsset() == nullptr);
}

void ATSStoryCharacter::AddMirroredShoe()
{
	// The Asian boy model only ships with a LEFT shoe. Show it again, mirrored, on the other foot.
	USkeletalMesh* Asset = Mesh->GetSkeletalMeshAsset();
	if (!Asset || MirroredShoe || !Asset->GetName().Contains(TEXT("Asian_Boy"))) return;
	static const TCHAR* ShoeSlots[] = { TEXT("Sole"), TEXT("AnklePadding"), TEXT("Sidewalls"), TEXT("Ties"), TEXT("Socks"), TEXT("SideWallTrim"),
		TEXT("SideWallStripe"), TEXT("ToeCap"), TEXT("TieEdge"), TEXT("TongueEdge"), TEXT("AnklePaddingStripe"), TEXT("SockStripe1"), TEXT("SockStripe2"), TEXT("Tongue") };
	MirroredShoe = NewObject<USkeletalMeshComponent>(this, TEXT("MirroredShoe"));
	MirroredShoe->SetSkeletalMeshAsset(Asset);
	MirroredShoe->SetupAttachment(Mesh);
	MirroredShoe->SetRelativeScale3D(FVector(-1.f, 1.f, 1.f));
	MirroredShoe->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	MirroredShoe->RegisterComponent();
	if (const FSkeletalMeshRenderData* RD = Asset->GetResourceForRendering())
	{
		if (RD->LODRenderData.Num() > 0)
		{
			const FSkeletalMeshLODRenderData& LOD = RD->LODRenderData[0];
			for (int32 S = 0; S < LOD.RenderSections.Num(); ++S)
			{
				const int32 MatIdx = LOD.RenderSections[S].MaterialIndex;
				const FName Slot = Asset->GetMaterials().IsValidIndex(MatIdx) ? Asset->GetMaterials()[MatIdx].MaterialSlotName : NAME_None;
				bool bShoe = false;
				for (const TCHAR* N : ShoeSlots) { if (Slot == FName(N)) { bShoe = true; break; } }
				MirroredShoe->ShowMaterialSection(MatIdx, S, bShoe, 0);
			}
		}
	}
}

void ATSStoryCharacter::BeginPlay()
{
	Super::BeginPlay();
	UpdateVisibility();
	PlaceholderBaseRot = Placeholder->GetRelativeRotation().Quaternion();
	PlaceholderBaseLoc = Placeholder->GetRelativeLocation();
	MeshBaseLoc = Mesh->GetRelativeLocation();
	MeshBaseRot = Mesh->GetRelativeRotation();
	AnimPhase = float(GetUniqueID() % 997) * 0.07f;
	AddMirroredShoe();
	PhoneHandLoc = Phone->GetRelativeLocation(); PhoneHandRot = Phone->GetRelativeRotation();
	if (UMaterialInstanceDynamic* M = Phone->CreateDynamicMaterialInstance(0)) M->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.02f, 0.02f, 0.025f));
	if (CrossOnWalkOf) CrossOnWalkOf->OnStateChanged.AddDynamic(this, &ATSStoryCharacter::OnLight);
	if (bTextingPhone) SetPhone(true);
	// everybody starts somewhere else in the loop, so the street never moves in step
	PlayAnim(IdleAnim, true, 1.f, 0.f, IdleAnim && !ActorHasTag(TEXT("Father")) ? FMath::FRand() * IdleAnim->GetPlayLength() : 0.f);
	bHasFace = Mesh->GetSkeletalMeshAsset() && Mesh->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("Blink"));
}

void ATSStoryCharacter::OnLight(ETSLightState S)
{
	if (S == ETSLightState::CarRed && CrossingPath && State == ETSCharState::Idle)
	{
		// nobody starts to cross while a film camera is up: the path runs right past some of them
		const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		if (PC && PC->GetViewTarget() && PC->GetViewTarget()->IsA<ACameraActor>()) return;
		MoveAlong(CrossingPath, false, bCrossReverse);
		bCrossReverse = !bCrossReverse;
	}
}

void ATSStoryCharacter::PlayAnim(UAnimationAsset* A, bool bLoop, float Rate, float BlendTime, float Start)
{
	if (!A || !Mesh->GetSkeletalMeshAsset()) return;
	auto On = [&](USkeletalMeshComponent* M, float From)
	{
		if (!Cast<UTSBlendAnim>(M->GetAnimInstance())) M->SetAnimInstanceClass(UTSBlendAnim::StaticClass());
		if (UTSBlendAnim* B = Cast<UTSBlendAnim>(M->GetAnimInstance())) B->Play(A, bLoop, Rate, BlendTime, From);
	};
	On(Mesh, Start);
	if (MirroredShoe) On(MirroredShoe, A->GetPlayLength() * 0.5f);
}

UTSBlendAnim* ATSStoryCharacter::Blend() const { return Cast<UTSBlendAnim>(Mesh->GetAnimInstance()); }

float ATSStoryCharacter::StepSpeed(float DT, float Remaining)
{
	const bool bRun = State == ETSCharState::Running;
	const float Want = bRun ? RunSpeed : WalkSpeed, Acc = bRun ? RunAccel : WalkAccel;
	CurSpeed = FMath::FInterpConstantTo(CurSpeed, Want, DT, Acc);
	CurSpeed = FMath::Min(CurSpeed, FMath::Max(30.f, FMath::Sqrt(2.f * Acc * FMath::Max(Remaining, 0.f))));
	// the feet keep up with the ground, so they do not slide
	const float Stride = FMath::Max(bRun ? RunAnimSpeed : WalkAnimSpeed, 1.f);
	const float Rate = FMath::Max(CurSpeed / Stride, 0.35f);
	if (UTSBlendAnim* B = Blend()) B->SetRate(Rate);
	if (MirroredShoe) if (UTSBlendAnim* B = Cast<UTSBlendAnim>(MirroredShoe->GetAnimInstance())) B->SetRate(Rate);
	return CurSpeed;
}

void ATSStoryCharacter::TickLook(float DT)
{
	UTSBlendAnim* B = Blend();
	if (!B) return;
	FVector2D Want = FVector2D::ZeroVector;
	const bool bUp = State != ETSCharState::Fallen && State != ETSCharState::KnockedDown;
	FVector At = FVector::ZeroVector;
	bool bSee = false;
	if (bUp && LookAtActor)
	{
		At = LookAtActor->GetActorLocation() + FVector(0, 0, 45.f);
		if (const ATSStoryCharacter* C = Cast<ATSStoryCharacter>(LookAtActor)) At = C->Mesh->GetSocketLocation(TEXT("head"));
		bSee = true;
	}
	else if (bUp && State == ETSCharState::Idle && !PhoneInHand())
	{
		// someone walks up to you: you look
		const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		const APawn* P = PC ? PC->GetPawn() : nullptr;
		if (P && PC->GetViewTarget() == P) { At = P->GetActorLocation() + FVector(0, 0, 64.f); bSee = FVector::Dist2D(At, GetActorLocation()) < 420.f; }
	}
	if (bSee)
	{
		const FVector Head = GetActorLocation() + FVector(0, 0, FMath::Max(20.f, Mesh->GetSocketLocation(TEXT("head")).Z - GetActorLocation().Z));
		const FRotator R = (At - Head).Rotation();
		const float Yaw = FRotator::NormalizeAxis(R.Yaw - GetActorRotation().Yaw);
		if (FMath::Abs(Yaw) < 105.f) Want = FVector2D(FMath::Clamp(Yaw, -62.f, 62.f), FMath::Clamp(R.Pitch, -32.f, 28.f));
	}
	B->LookWanted = Want;
}

void ATSStoryCharacter::TickSteps()
{
	// a step sounds when a foot really lands (only Dad and the boy: a whole crowd would be noise)
	const UTSBlendAnim* B = Blend();
	const UAnimSequenceBase* A = B ? B->Current() : nullptr;
	const bool bDad = ActorHasTag(TEXT("Father"));
	if (!A || (!bDad && !LookAtActor)) return;
	const bool bRun = A == RunAnim || A == RunReachAnim;
	if (!bRun && A != WalkAnim && A != PhoneWalkAnim) { LastPhase = 0.f; return; }
	const float Phase = B->Position() / FMath::Max(A->GetPlayLength(), 0.01f);
	static const float Two[] = { 0.34f, 0.84f }, Six[] = { 0.11f, 0.28f, 0.44f, 0.62f, 0.78f, 0.95f };
	const TArrayView<const float> Marks = A->GetPlayLength() > 1.6f ? TArrayView<const float>(Six) : TArrayView<const float>(Two);
	for (const float M : Marks)
		if (LastPhase <= Phase ? (LastPhase < M && M <= Phase) : (M > LastPhase || M <= Phase))
			TSAudio::At(this, *FString::Printf(TEXT("SW_Step%d"), FMath::RandRange(1, 6)), GetActorLocation() - FVector(0, 0, 85), (bRun ? 1.f : 0.7f) * (bDad ? 1.f : 0.45f), FMath::FRandRange(0.94f, 1.04f) * (bDad ? 0.95f : 1.2f));
	LastPhase = Phase;
}

void ATSStoryCharacter::TickFace(float DT)
{
	if (!bHasFace) return;
	// a blink: shut fast, open slower, now and then two in a row
	float Lid = 0.f;
	if (BlinkT >= 0.f)
	{
		BlinkT += DT;
		Lid = BlinkT < 0.07f ? BlinkT / 0.07f : 1.f - (BlinkT - 0.09f) / 0.14f;
		if (BlinkT > 0.23f) { BlinkT = -1.f; BlinkIn = FMath::FRand() < 0.18f ? 0.12f : FMath::FRandRange(1.8f, 5.2f); }
	}
	else if ((BlinkIn -= DT) <= 0.f && State != ETSCharState::KnockedDown) BlinkT = 0.f;
	Mesh->SetMorphTarget(TEXT("Blink"), FMath::SmoothStep(0.f, 1.f, FMath::Clamp(Lid, 0.f, 1.f)));
	// the mouth follows how loud his voice is right now
	float Want = 0.f;
	const float T = GetWorld()->GetTimeSeconds();
	if (State == ETSCharState::KnockedDown) Want = 0.f;
	else if (TSAudio::bDadSpeaks) Want = FMath::Clamp((TSAudio::DadLoud - 0.015f) * 4.5f, 0.f, 0.55f) * (0.8f + 0.2f * FMath::Sin(T * 21.f));
	else if (PhoneInHand() && !bTextingPhone && !TSAudio::Speaking() && FMath::Sin(T * 0.9f) > -0.1f)
		Want = 0.2f * FMath::Max(0.f, FMath::Sin(T * 13.f) * FMath::Sin(T * 5.3f + 1.f) + 0.25f);   // quietly, to whoever is on the line
	Jaw = FMath::FInterpTo(Jaw, Want, DT, Want > Jaw ? 28.f : 16.f);
	Mesh->SetMorphTarget(TEXT("Jaw"), Jaw);
}

bool ATSStoryCharacter::PhoneInHand() const { return Phone->IsVisible() && Phone->GetAttachParent() == Mesh; }

FVector ATSStoryCharacter::GetPhoneLocation() const { return Phone->GetComponentLocation(); }

void ATSStoryCharacter::FallPhone()
{
	const FVector Fwd = GetActorForwardVector(), Right = GetActorRightVector();
	Phone->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	// out of the right trouser pocket
	Phone->SetWorldLocationAndRotation(GetActorLocation() + Fwd * 10.f + Right * 19.f - FVector(0, 0, 4.f), FRotator(75.f, GetActorRotation().Yaw + 20.f, 0.f));
	Phone->SetWorldScale3D(PhoneScale);
	Phone->SetHiddenInGame(false);
	Phone->SetVisibility(true);
	PhoneVel = Fwd * 85.f - Right * 12.f + FVector(0, 0, 40.f);
	PhoneSpin = FRotator(-520.f, 70.f, 300.f);
	PhoneGroundZ = GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
	FHitResult G;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(TSPhoneGround), false, this);
	if (GetWorld()->LineTraceSingleByObjectType(G, GetActorLocation(), GetActorLocation() - FVector(0, 0, 300), FCollisionObjectQueryParams(ECC_WorldStatic), Q))
		PhoneGroundZ = G.ImpactPoint.Z;
	PhoneGroundZ += PhoneScale.Z * 50.f;
	PhoneBounces = 0;
	bPhoneFalling = true;
}

void ATSStoryCharacter::SetState(ETSCharState S)
{
	State = S;
	if (S != ETSCharState::Walking && S != ETSCharState::Running) CurSpeed = 0.f;
	else bTurning = false;
	switch (S)
	{
	case ETSCharState::Idle: PlayAnim(PhoneInHand() && PhoneAnim && !bTextingPhone ? PhoneAnim : IdleAnim, true); break;
	case ETSCharState::Walking:
		// with the phone in hand he walks looking down at it
		if (PhoneWalkAnim && Phone->IsVisible() && Phone->GetAttachParent() == Mesh) PlayAnim(PhoneWalkAnim, true, 0.5f);
		else PlayAnim(WalkAnim, true, 0.5f);
		break;
	case ETSCharState::Running: PlayAnim(bChaseReach && RunReachAnim ? RunReachAnim : RunAnim, true, 0.5f, 0.3f); break;
	case ETSCharState::Fallen: PlayAnim(FallAnim, false, 1.f, 0.15f); break;
	default: break;
	}
}

void ATSStoryCharacter::SetPlaceholderDown(bool bDown)
{
	// falls forward (face down) about the character's own side-to-side axis, keeping the model's own turn
	(void)bDown; // the pose is driven every frame from the character state, see UpdatePlaceholderPose
}

void ATSStoryCharacter::MoveAlong(ATSPath* Path, bool bRun, bool bReverse, bool bFromCurrent)
{
	if (!Path || !Path->Spline || State == ETSCharState::KnockedDown) return;
	SetPlaceholderDown(false);
	FallLeft = 0.f;
	CurPath = Path; bWalkTo = false;
	const float Len = Path->Spline->GetSplineLength();
	Dir = bReverse ? -1.f : 1.f;
	if (bFromCurrent)
	{
		const float Key = Path->Spline->FindInputKeyClosestToWorldLocation(GetActorLocation() - FVector(0, 0, Capsule->GetScaledCapsuleHalfHeight()));
		Dist = Path->Spline->GetDistanceAlongSplineAtSplineInputKey(Key);
	}
	else Dist = bReverse ? Len : 0.f;
	// starts from where he really stands and drifts onto the path (a far jump is a film cut)
	PathOffset = GetActorLocation() - FVector(0, 0, Capsule->GetScaledCapsuleHalfHeight()) - Path->Spline->GetLocationAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World);
	PathOffset.Z = 0.f;
	if (PathOffset.Size() > 160.f) PathOffset = FVector::ZeroVector;
	CurSpeed *= bFromCurrent ? 0.25f : 1.f;
	SetState(bRun ? ETSCharState::Running : ETSCharState::Walking);
}

void ATSStoryCharacter::StopMoving()
{
	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; GetUpLeft = 0.f;
	SetPlaceholderDown(false);
	if (State != ETSCharState::KnockedDown) SetState(ETSCharState::Idle);
}

void ATSStoryCharacter::BecomeKid(USkeletalMesh* Body, float Scale, UAnimationAsset* Idle, UAnimationAsset* Walk, UAnimationAsset* Run, UAnimationAsset* Sit)
{
	if (!Body || !Idle || !Walk || !Run || !Sit) return;
	if (MirroredShoe) { MirroredShoe->DestroyComponent(); MirroredShoe = nullptr; }
	if (UTSBlendAnim* B = Blend()) B->Clear();
	Mesh->EmptyOverrideMaterials();
	Mesh->SetSkeletalMeshAsset(Body);
	Mesh->SetRelativeScale3D(FVector(Scale));
	IdleAnim = Idle; WalkAnim = Walk; RunAnim = Run; SitAnim = Sit;
	UpdateVisibility();
}

void ATSStoryCharacter::FinishCrossing()
{
	if (!CurPath || !CurPath->Spline || State != ETSCharState::Walking) return;
	SideStep = 0.f; PathOffset = FVector::ZeroVector;
	SetActorLocation(CurPath->Spline->GetLocationAtDistanceAlongSpline(Dir > 0.f ? CurPath->Spline->GetSplineLength() : 0.f, ESplineCoordinateSpace::World) + FVector(0, 0, Capsule->GetScaledCapsuleHalfHeight()));
	StopMoving();
}

void ATSStoryCharacter::WalkTo(FVector Point)
{
	if (State == ETSCharState::KnockedDown) return;
	CurPath = nullptr; FallLeft = 0.f; GetUpLeft = 0.f;
	bWalkTo = true; WalkTarget = Point;
	SetState(ETSCharState::Walking);
}

void ATSStoryCharacter::PoseOnce(UAnimationAsset* Anim, float Rate)
{
	if (State == ETSCharState::KnockedDown) return;
	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; GetUpLeft = 0.f;
	State = ETSCharState::Posing;
	PlayAnim(Anim ? Anim : IdleAnim, Anim == nullptr, Rate);
}

void ATSStoryCharacter::SetPhone(bool bInHand)
{
	if (bInHand)
	{
		Phone->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale, TEXT("RightHand"));
		Phone->SetRelativeLocationAndRotation(PhoneOffset, PhoneRotation);
		Phone->SetRelativeScale3D(PhoneScale);
	}
	Phone->SetHiddenInGame(!bInHand);
	Phone->SetVisibility(bInHand);
}

void ATSStoryCharacter::DropPhone(FVector Where)
{
	Phone->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	Phone->SetWorldLocationAndRotation(Where + FVector(0, 0, PhoneScale.Z * 50.f), FRotator(0.f, GetActorRotation().Yaw + 35.f, 0.f));   // lying flat (thin side up)
	Phone->SetWorldScale3D(PhoneScale);
	Phone->SetHiddenInGame(false);
	Phone->SetVisibility(true);
}

void ATSStoryCharacter::Fall(float Seconds)
{
	if (State == ETSCharState::KnockedDown) return;
	CurPath = nullptr;
	// lying + getting up take Seconds in total
	const float GetUp = (GetUpAnim && Mesh->GetSkeletalMeshAsset()) ? GetUpAnim->GetPlayLength() : 0.f;
	FallLeft = FMath::Max(0.5f, Seconds - GetUp);
	GetUpLeft = GetUp;
	FallElapsed = 0.f; bLyingStarted = false;
	SetPlaceholderDown(true);
	SetState(ETSCharState::Fallen);
}

void ATSStoryCharacter::Knockdown(FVector Impulse)
{
	if (HitAnim && Mesh->GetSkeletalMeshAsset())
	{
		// the real hit animation: it throws him to his right, so turn him to have the car on his left
		FVector D = Impulse; D.Z = 0.f;
		if (!D.IsNearlyZero()) SetActorRotation(FRotator(0.f, D.Rotation().Yaw - 90.f, 0.f));
		if (Phone->IsVisible() && Phone->GetAttachParent() == Mesh)
			DropPhone(GetActorLocation() + D.GetSafeNormal() * 260.f + FVector(0, 0, -Capsule->GetScaledCapsuleHalfHeight() + 1.f));
		bTurning = false; CurSpeed = 0.f;
		PlayAnim(HitAnim, false, 1.f, 0.07f, FMath::Min(HitAnimStart, HitAnim->GetPlayLength() - 0.1f));
		bLyingStarted = true; KnockAnimLeft = 0.f;   // stays as the animation ends
		// carried by the bumper, then thrown ahead of the car (never inside it)
		KnockVel = Impulse; KnockSpin = 0.f; KnockGroundZ = GetActorLocation().Z; bKnockActive = true;
		CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; GetUpLeft = 0.f;
		State = ETSCharState::KnockedDown;
		Capsule->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		return;
	}
	// Knocked off his feet: play the fall again, starting from the point that matches how upright he is now
	// (standing -> the start of the fall; already lying -> the end of it; getting up -> in between).
	if (Mesh->GetSkeletalMeshAsset() && FallAnim)
	{
		float Upright = 0.f;      // 0 = standing, 1 = lying
		if (State == ETSCharState::Fallen)
		{
			if (FallLeft > 0.f) Upright = 1.f;
			else if (GetUpAnim && GetUpAnim->GetPlayLength() > 0.f) Upright = FMath::Clamp(GetUpLeft / GetUpAnim->GetPlayLength(), 0.f, 1.f);
		}
		PlayAnim(FallAnim, false, 1.3f, 0.1f, FMath::Min(Upright, 0.97f) * FallAnim->GetPlayLength());
		KnockAnimLeft = FMath::Max(0.05f, (FallAnim->GetPlayLength() - FMath::Min(Upright, 0.97f) * FallAnim->GetPlayLength()) / 1.3f);
		bLyingStarted = false;
	}
	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; GetUpLeft = 0.f;
	State = ETSCharState::KnockedDown;
	Capsule->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (Mesh->GetSkeletalMeshAsset() && Mesh->GetPhysicsAsset())
	{
		Mesh->SetCollisionProfileName(TEXT("Ragdoll"));
		Mesh->SetAllBodiesSimulatePhysics(true);
		Mesh->WakeAllRigidBodies();
		Mesh->AddImpulse(Impulse, NAME_None, true);
	}
	else
	{
		// no physics body: thrown by the car with a small hop, then slides to a stop while turning a little
		SetPlaceholderDown(true);
		KnockVel = FVector(Impulse.X, Impulse.Y, FMath::Max(Impulse.Z, 150.f));
		KnockSpin = 150.f;
		KnockGroundZ = GetActorLocation().Z;
		bKnockActive = true;
	}
}

void ATSStoryCharacter::TickKnock(float DT)
{
	KnockVel.Z -= 1200.f * DT;
	FVector L = GetActorLocation() + KnockVel * DT;
	if (L.Z <= KnockGroundZ)
	{
		L.Z = KnockGroundZ;
		if (KnockVel.Z < -150.f) TSAudio::At(this, TEXT("SW_BodyFall"), L, 1.3f);
		KnockVel.Z = KnockVel.Z < -150.f ? -KnockVel.Z * 0.22f : 0.f;
		const float Friction = FMath::Exp(-5.5f * DT);
		KnockVel.X *= Friction; KnockVel.Y *= Friction;
		KnockSpin *= FMath::Exp(-5.f * DT);
	}
	else
	{
		const float Drag = FMath::Exp(-0.5f * DT);
		KnockVel.X *= Drag; KnockVel.Y *= Drag;
	}
	AddActorWorldRotation(FRotator(0.f, KnockSpin * DT, 0.f));
	SetActorLocation(L);
	if (L.Z <= KnockGroundZ + 0.1f && KnockVel.Size2D() < 6.f && FMath::Abs(KnockVel.Z) < 1.f) bKnockActive = false;
}

void ATSStoryCharacter::Pose(UAnimationAsset* Anim, float Rate)
{
	if (State == ETSCharState::KnockedDown) return;
	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; GetUpLeft = 0.f;
	State = ETSCharState::Posing;
	// standing still with the phone in hand means he is on a call
	if ((!Anim || Anim == IdleAnim) && PhoneInHand() && PhoneAnim && !bTextingPhone) Anim = PhoneAnim;
	PlayAnim(Anim ? Anim : IdleAnim, true, Rate);
}

void ATSStoryCharacter::FaceTowards(FVector Point, bool bNow)
{
	FVector D = Point - GetActorLocation(); D.Z = 0;
	if (D.IsNearlyZero()) return;
	TurnTo = D.Rotation().Yaw; bTurning = !bNow;
	if (bNow) SetActorRotation(FRotator(0, TurnTo, 0));
}

void ATSStoryCharacter::Tick(float DT)
{
	Super::Tick(DT);
	AnimTime += DT;
	UpdatePlaceholderPose(DT);
	TickLook(DT);
	TickSteps();
	TickFace(DT);
	if (bTurning)
	{
		const FRotator Goal(0, TurnTo, 0);
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), Goal, DT, 5.5f));
		if (FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw - TurnTo)) < 0.3f) bTurning = false;
	}
	if (bKnockActive) TickKnock(DT);
	if (bPhoneFalling)
	{
		PhoneVel.Z -= 980.f * DT;
		FVector L = Phone->GetComponentLocation() + PhoneVel * DT;
		FRotator R = Phone->GetComponentRotation() + PhoneSpin * DT;
		if (PhoneBounces > 0) R = FMath::RInterpTo(R, FRotator(0.f, R.Yaw, 0.f), DT, 9.f);
		if (L.Z <= PhoneGroundZ)
		{
			L.Z = PhoneGroundZ;
			TSAudio::At(this, TEXT("SW_PhoneDrop"), L, PhoneBounces == 0 ? 1.1f : 0.5f, PhoneBounces == 0 ? 1.f : 1.15f);
			++PhoneBounces;
			if (PhoneVel.Z < -90.f && PhoneBounces < 3)
			{
				PhoneVel.Z = -PhoneVel.Z * 0.3f; PhoneVel.X *= 0.45f; PhoneVel.Y *= 0.45f; PhoneSpin *= 0.35f;
			}
			else { bPhoneFalling = false; R = FRotator(0.f, R.Yaw, 0.f); }
		}
		Phone->SetWorldLocationAndRotation(L, R);
	}
	if (State == ETSCharState::KnockedDown && LyingAnim && !bLyingStarted && KnockAnimLeft > 0.f)
	{
		KnockAnimLeft -= DT;
		if (KnockAnimLeft <= 0.f) { bLyingStarted = true; PlayAnim(LyingAnim, true); }
	}
	if (State == ETSCharState::Fallen)
	{
		FallElapsed += DT;
		if (LyingAnim && FallAnim && !bLyingStarted && FallLeft > 0.f && FallElapsed >= FallAnim->GetPlayLength() - 0.03f)
		{
			bLyingStarted = true;
			PlayAnim(LyingAnim, true);       // keeps breathing while he waits in the road
		}
		if (FallLeft > 0.f)
		{
			FallLeft -= DT;
			if (FallLeft <= 0.f)
			{
				if (GetUpLeft > 0.f) PlayAnim(GetUpAnim, false);
				else SetState(ETSCharState::Idle);
			}
		}
		else if (GetUpLeft > 0.f)
		{
			GetUpLeft -= DT;
			if (GetUpLeft <= 0.f) SetState(ETSCharState::Idle);
		}
		else SetState(ETSCharState::Idle);
		return;
	}
	// the texting animation starts and ends with the arms down: keep him in the middle part, phone up
	if (State == ETSCharState::Posing && PhoneAnim && PhoneAnim->GetPlayLength() > 10.f && Blend() && Blend()->Current() == PhoneAnim)
	{
		const float P = Blend()->Position();
		if (P < 2.8f || P > 20.3f) PlayAnim(PhoneAnim, false, 1.f, 0.5f, 3.f);
	}
	if (State == ETSCharState::Posing && PoseLookAt)
	{
		FVector D = PoseLookAt->GetActorLocation() - GetActorLocation(); D.Z = 0.f;
		if (D.Size() > 20.f) SetActorRotation(FMath::RInterpTo(GetActorRotation(), FRotator(0, D.Rotation().Yaw, 0), DT, 5.f));
	}
	if (State != ETSCharState::Posing) PoseLookAt = nullptr;
	if (State == ETSCharState::Walking && bWalkTo)
	{
		// straight to the point, keeping the feet on whatever ground is below (sidewalk, curb, road)
		FVector Loc = GetActorLocation();
		FVector To = WalkTarget - Loc; To.Z = 0.f;
		const float Step = StepSpeed(DT, To.Size()) * DT;
		const bool bEnd = To.Size() <= Step;
		Loc += bEnd ? To : To.GetSafeNormal() * Step;
		// look for the ground from just above the feet (a curb is at most a step high)
		FHitResult G;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(TSWalkGround), false, this);
		const float Half = Capsule->GetScaledCapsuleHalfHeight();
		const FVector Feet = Loc - FVector(0, 0, Half);
		if (GetWorld()->LineTraceSingleByObjectType(G, Feet + FVector(0, 0, 30), Feet - FVector(0, 0, 100), FCollisionObjectQueryParams(ECC_WorldStatic), Q))
			Loc.Z = FMath::FInterpTo(GetActorLocation().Z, G.ImpactPoint.Z + Half, DT, 12.f);
		const FRotator R = To.IsNearlyZero() ? GetActorRotation() : FMath::RInterpTo(GetActorRotation(), FRotator(0, To.Rotation().Yaw, 0), DT, 5.f);
		SetActorLocationAndRotation(Loc, R);
		if (bEnd)
		{
			bWalkTo = false;
			SetState(ETSCharState::Idle);
			OnArrived.Broadcast(this);
		}
		return;
	}
	if ((State == ETSCharState::Walking || State == ETSCharState::Running) && CurPath && CurPath->Spline)
	{
		USplineComponent* S = CurPath->Spline;
		const float Len = S->GetSplineLength();
		Dist += Dir * StepSpeed(DT, Dir > 0.f ? Len - Dist : Dist) * DT;
		const bool bEnd = (Dir > 0 && Dist >= Len) || (Dir < 0 && Dist <= 0.f);
		Dist = FMath::Clamp(Dist, 0.f, Len);
		FVector Loc = S->GetLocationAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World);
		Loc.Z += Capsule->GetScaledCapsuleHalfHeight();
		FVector Fwd = S->GetDirectionAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World) * Dir;
		float Yaw = Fwd.Rotation().Yaw;
		if (CurPath == CrossingPath)
		{
			// walk around the player instead of through the camera
			float Want = 0.f;
			const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			const FVector Side = FVector(-Fwd.Y, Fwd.X, 0.f).GetSafeNormal();
			if (PC && PC->PlayerCameraManager)
			{
				constexpr float Room = 150.f, Notice = 330.f;
				const FVector Rel = Loc - PC->PlayerCameraManager->GetCameraLocation();
				const float Along = FMath::Abs(FVector::DotProduct(Rel, Fwd.GetSafeNormal2D())), Across = FVector::DotProduct(Rel, Side);
				if (FMath::Abs(SideStep) < 1.f) SideSign = Across >= 0.f ? 1.f : -1.f;
				const float Near = 1.f - FMath::SmoothStep(Room, Notice, Along);
				Want = SideSign * FMath::Max(0.f, Room - SideSign * Across) * Near;
			}
			const float Before = SideStep;
			SideStep = FMath::FInterpConstantTo(SideStep, Want, DT, 130.f);
			Loc += Side * SideStep;
			if (DT > KINDA_SMALL_NUMBER) Yaw += FMath::RadiansToDegrees(FMath::Atan2((SideStep - Before) / DT, WalkSpeed));
			Yaw = FMath::RInterpTo(GetActorRotation(), FRotator(0, Yaw, 0), DT, 7.f).Yaw;
		}
		else Yaw = FMath::RInterpTo(GetActorRotation(), FRotator(0, Yaw, 0), DT, 6.f).Yaw;
		PathOffset = FMath::VInterpTo(PathOffset, FVector::ZeroVector, DT, 2.5f);
		SetActorLocationAndRotation(Loc + PathOffset, FRotator(0, Yaw, 0));
		if (bEnd)
		{
			CurPath = nullptr;
			SetState(ETSCharState::Idle);
			OnArrived.Broadcast(this);
		}
	}
}

void ATSStoryCharacter::Interact_Implementation(AActor* I) { OnUsed.Broadcast(this); }

void ATSStoryCharacter::UpdatePlaceholderPose(float DT)
{
	// Static models cannot play animations, so give them life with motion: weight shifts and head turns when idle,
	// bounce, sway and a forward lean when walking or running, and a proper fall and stand-up.
	if (Mesh->GetSkeletalMeshAsset()) return;
	const bool bDown = State == ETSCharState::Fallen || State == ETSCharState::KnockedDown;
	FallBlend = FMath::FInterpConstantTo(FallBlend, bDown ? 1.f : 0.f, DT, bDown ? 3.2f : 1.0f);
	const float Ease = FMath::SmoothStep(0.f, 1.f, FallBlend);
	const float T = AnimTime + AnimPhase;
	float Bob = 0.f, Lean = 0.f, Roll = 0.f, Yaw = 0.f;
	if (!bDown)
	{
		if (State == ETSCharState::Walking || State == ETSCharState::Running)
		{
			const bool bRun = State == ETSCharState::Running;
			const float Speed = bRun ? RunSpeed : WalkSpeed;
			const float StepHz = FMath::Clamp(Speed / 85.f, 1.5f, 3.4f);
			const float Phase = PI * StepHz * T;
			Bob = (bRun ? 4.5f : 2.4f) * FMath::Abs(FMath::Sin(Phase));
			Lean = bRun ? 13.f : 3.f;
			Roll = (bRun ? 4.f : 2.2f) * FMath::Sin(Phase);
			Yaw = (bRun ? 3.f : 2.f) * FMath::Sin(Phase + 0.8f);
		}
		else
		{
			Yaw = 7.f * FMath::Sin(T * 0.31f) * FMath::Sin(T * 0.113f + 1.f);
			Roll = 0.9f * FMath::Sin(T * 0.8f);
			Bob = 0.5f * FMath::Sin(T * 1.35f);
			Lean = 0.8f * FMath::Sin(T * 0.5f);
		}
	}
	// negative pitch about the character's own side-to-side axis leans or falls forward
	const FQuat Q = FQuat(FRotator(-(Lean + 90.f * Ease), 0.f, 0.f)) * FQuat(FRotator(0.f, Yaw, 0.f)) * FQuat(FRotator(0.f, 0.f, Roll)) * PlaceholderBaseRot;
	const float Z = FMath::Lerp(PlaceholderBaseLoc.Z, PlaceholderLyingZ, Ease) + Bob;
	Placeholder->SetRelativeLocationAndRotation(FVector(PlaceholderBaseLoc.X, PlaceholderBaseLoc.Y, Z), Q);
}

void ATSStoryCharacter::ResetState(const FTransform& Home)
{
	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; FallBlend = 0.f; GetUpLeft = 0.f;
	bTurning = false; CurSpeed = 0.f; PathOffset = FVector::ZeroVector; LookAtActor = nullptr;
	if (UTSBlendAnim* B = Blend()) B->Clear();   // a new scene starts clean
	SetPhone(bTextingPhone);
	bChaseReach = false; bPhoneFalling = false;
	bKnockActive = false; KnockVel = FVector::ZeroVector; KnockSpin = 0.f; bLyingStarted = false; KnockAnimLeft = 0.f; FallElapsed = 0.f;
	if (Mesh->GetSkeletalMeshAsset())
	{
		// undo a ragdoll: stop the physics and put the body back on the capsule
		Mesh->SetAllBodiesSimulatePhysics(false);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->AttachToComponent(Capsule, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		Mesh->SetRelativeLocationAndRotation(MeshBaseLoc, MeshBaseRot);
	}
	Capsule->SetCollisionProfileName(TEXT("Pawn"));
	Capsule->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
	Capsule->SetGenerateOverlapEvents(true);
	SetActorTransform(Home);
	SetState(ETSCharState::Idle);
}
