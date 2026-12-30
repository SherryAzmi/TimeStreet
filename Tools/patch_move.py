S='C:/ohq/unreal/Shahrat/Source/Shahrat/'
def patch(f, subs):
    t=open(S+f,'rb').read().decode('utf8'); crlf='\r\n' in t; t=t.replace('\r\n','\n')
    for a,b in subs:
        assert t.count(a)==1,(f,a[:80],t.count(a)); t=t.replace(a,b)
    open(S+f,'wb').write((t.replace('\n','\r\n') if crlf else t).encode('utf8'))
patch('TSStoryCharacter.h',[
('	UFUNCTION(BlueprintCallable) void FaceTowards(FVector Point);','''	/** Turns to face a point like a person does; bNow is for film cuts. */
	UFUNCTION(BlueprintCallable) void FaceTowards(FVector Point, bool bNow = false);
	/** Seconds this person needs for a stretch, with picking up speed and slowing down. */
	float TravelTime(float Length, bool bRun) const { const float V = FMath::Max(bRun ? RunSpeed : WalkSpeed, 1.f); return Length / V + V / (bRun ? RunAccel : WalkAccel); }
	static constexpr float RunAccel = 900.f, WalkAccel = 260.f;
	/** Keep looking at somebody (the memories); otherwise people look at the player when he is near. */
	UPROPERTY(BlueprintReadWrite) AActor* LookAtActor = nullptr;
	UFUNCTION(BlueprintPure) class UTSBlendAnim* Blend() const;'''),
('	void PlayAnim(UAnimationAsset* A, bool bLoop, float Rate = 1.f);','''	void PlayAnim(UAnimationAsset* A, bool bLoop, float Rate = 1.f, float BlendTime = 0.4f, float Start = 0.f);
	void TickLook(float DT);
	void TickSteps();
	/** Speed right now, easing towards the wanted one; Remaining is the way left to the stop. */
	float StepSpeed(float DT, float Remaining);
	float CurSpeed = 0.f, LastPhase = 0.f, TurnTo = 0.f;
	bool bTurning = false;
	FVector PathOffset = FVector::ZeroVector;'''),
('	float StepAcc = 0.f;\n',''),
])
patch('TSStoryCharacter.cpp',[
('#include "Animation/AnimSingleNodeInstance.h"','#include "TSBlendAnim.h"\n#include "TSPlayerCharacter.h"'),
('	if (A && Mesh->GetSkeletalMeshAsset()) { Mesh->PlayAnimation(A, bLoop); Mesh->SetPlayRate(Rate); }\n','''	if (!A || !Mesh->GetSkeletalMeshAsset()) return;
	auto On = [&](USkeletalMeshComponent* M, float From)
	{
		if (!Cast<UTSBlendAnim>(M->GetAnimInstance())) M->SetAnimInstanceClass(UTSBlendAnim::StaticClass());
		if (UTSBlendAnim* B = Cast<UTSBlendAnim>(M->GetAnimInstance())) B->Play(A, bLoop, Rate, BlendTime, From);
	};
	On(Mesh, Start);
'''),
('	if (A && MirroredShoe) { MirroredShoe->PlayAnimation(A, bLoop); MirroredShoe->SetPlayRate(Rate); MirroredShoe->SetPosition(A->GetPlayLength() * 0.5f, false); }\n}','''	if (MirroredShoe) On(MirroredShoe, A->GetPlayLength() * 0.5f);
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
}'''),
("	// the mirrored shoe is the left shoe flipped, so it has to be half a step ahead to sit on the right foot\n",""),
('void ATSStoryCharacter::PlayAnim(UAnimationAsset* A, bool bLoop, float Rate)','void ATSStoryCharacter::PlayAnim(UAnimationAsset* A, bool bLoop, float Rate, float BlendTime, float Start)'),
('''	State = S;
	switch (S)''','''	State = S;
	if (S != ETSCharState::Walking && S != ETSCharState::Running) CurSpeed = 0.f;
	else bTurning = false;
	switch (S)'''),
('PlayAnim(PhoneWalkAnim, true, 1.f);','PlayAnim(PhoneWalkAnim, true, 0.5f);'),
('PlayAnim(WalkAnim, true, WalkSpeed / FMath::Max(WalkAnimSpeed, 1.f));','PlayAnim(WalkAnim, true, 0.5f);'),
('RunAnim, true, RunSpeed / FMath::Max(RunAnimSpeed, 1.f)); break;','RunAnim, true, 0.5f, 0.3f); break;'),
('PlayAnim(FallAnim, false); break;','PlayAnim(FallAnim, false, 1.f, 0.15f); break;'),
('''	SetState(bRun ? ETSCharState::Running : ETSCharState::Walking);
}''','''	// starts from where he really stands and drifts onto the path (a far jump is a film cut)
	PathOffset = GetActorLocation() - FVector(0, 0, Capsule->GetScaledCapsuleHalfHeight()) - Path->Spline->GetLocationAtDistanceAlongSpline(Dist, ESplineCoordinateSpace::World);
	PathOffset.Z = 0.f;
	if (PathOffset.Size() > 160.f) PathOffset = FVector::ZeroVector;
	CurSpeed *= bFromCurrent ? 0.25f : 1.f;
	SetState(bRun ? ETSCharState::Running : ETSCharState::Walking);
}'''),
('	Mesh->EmptyOverrideMaterials();\n','	if (UTSBlendAnim* B = Blend()) B->Clear();\n	Mesh->EmptyOverrideMaterials();\n'),
('	SideStep = 0.f;\n	SetActorLocation(CurPath','	SideStep = 0.f; PathOffset = FVector::ZeroVector;\n	SetActorLocation(CurPath'),
('''		PlayAnim(HitAnim, false, 1.f);
		Mesh->SetPosition(FMath::Min(HitAnimStart, HitAnim->GetPlayLength() - 0.1f), false);
''','''		bTurning = false; CurSpeed = 0.f;
		PlayAnim(HitAnim, false, 1.f, 0.07f, FMath::Min(HitAnimStart, HitAnim->GetPlayLength() - 0.1f));
'''),
('''		Mesh->PlayAnimation(FallAnim, false);
		Mesh->SetPosition(FMath::Min(Upright, 0.97f) * FallAnim->GetPlayLength(), false);
		Mesh->SetPlayRate(1.3f);
''','''		PlayAnim(FallAnim, false, 1.3f, 0.1f, FMath::Min(Upright, 0.97f) * FallAnim->GetPlayLength());
'''),
('''void ATSStoryCharacter::FaceTowards(FVector Point)
{
	FVector D = Point - GetActorLocation(); D.Z = 0;
	if (!D.IsNearlyZero()) SetActorRotation(FRotator(0, D.Rotation().Yaw, 0));
}''','''void ATSStoryCharacter::FaceTowards(FVector Point, bool bNow)
{
	FVector D = Point - GetActorLocation(); D.Z = 0;
	if (D.IsNearlyZero()) return;
	TurnTo = D.Rotation().Yaw; bTurning = !bNow;
	if (bNow) SetActorRotation(FRotator(0, TurnTo, 0));
}'''),
('	UpdatePlaceholderPose(DT);\n	if (bKnockActive)','''	UpdatePlaceholderPose(DT);
	TickLook(DT);
	TickSteps();
	if (bTurning)
	{
		const FRotator Goal(0, TurnTo, 0);
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), Goal, DT, 5.5f));
		if (FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw - TurnTo)) < 0.3f) bTurning = false;
	}
	if (bKnockActive)'''),
('''	// Dad's footsteps (only his: a whole crowd stepping would be noise)
	if ((State == ETSCharState::Walking || State == ETSCharState::Running) && ActorHasTag(TEXT("Father")))
	{
		StepAcc += DT;
		const float Every = State == ETSCharState::Running ? 0.3f : 0.52f;
		if (StepAcc >= Every)
		{
			StepAcc = 0.f;
			TSAudio::At(this, *FString::Printf(TEXT("SW_Step%d"), FMath::RandRange(1, 6)), GetActorLocation() - FVector(0, 0, 85), State == ETSCharState::Running ? 0.9f : 0.6f, FMath::FRandRange(0.95f, 1.02f));
		}
	}
''',''),
('''PhoneAnim->GetPlayLength() > 10.f && Mesh->GetSingleNodeInstance()
		&& Mesh->GetSingleNodeInstance()->GetAnimationAsset() == PhoneAnim)
	{
		const float P = Mesh->GetPosition();
		if (P < 2.8f || P > 20.3f) Mesh->SetPosition(3.f, false);
	}''','''PhoneAnim->GetPlayLength() > 10.f && Blend() && Blend()->Current() == PhoneAnim)
	{
		const float P = Blend()->Position();
		if (P < 2.8f || P > 20.3f) PlayAnim(PhoneAnim, false, 1.f, 0.5f, 3.f);
	}'''),
('Phone->GetAttachParent() == Mesh && Mesh->GetSingleNodeInstance()\n		&& (Mesh->GetSingleNodeInstance()->GetAnimationAsset() == PhoneAnim || Mesh->GetSingleNodeInstance()->GetAnimationAsset() == PhoneWalkAnim))','Phone->GetAttachParent() == Mesh && Blend() && Blend()->Current()\n		&& (Blend()->Current() == PhoneAnim || Blend()->Current() == PhoneWalkAnim))'),
('		const float Step = WalkSpeed * DT;\n','		const float Step = StepSpeed(DT, To.Size()) * DT;\n'),
('FRotator(0, To.Rotation().Yaw, 0), DT, 8.f);','FRotator(0, To.Rotation().Yaw, 0), DT, 5.f);'),
('		Dist += Dir * (State == ETSCharState::Running ? RunSpeed : WalkSpeed) * DT;\n','		Dist += Dir * StepSpeed(DT, Dir > 0.f ? Len - Dist : Dist) * DT;\n'),
('		SetActorLocationAndRotation(Loc, FRotator(0, Yaw, 0));\n		if (bEnd)','''		else Yaw = FMath::RInterpTo(GetActorRotation(), FRotator(0, Yaw, 0), DT, 6.f).Yaw;
		PathOffset = FMath::VInterpTo(PathOffset, FVector::ZeroVector, DT, 2.5f);
		SetActorLocationAndRotation(Loc + PathOffset, FRotator(0, Yaw, 0));
		if (bEnd)'''),
('	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; FallBlend = 0.f; GetUpLeft = 0.f;\n	SetPhone(bTextingPhone);','	CurPath = nullptr; bWalkTo = false; FallLeft = 0.f; FallBlend = 0.f; GetUpLeft = 0.f;\n	bTurning = false; CurSpeed = 0.f; PathOffset = FVector::ZeroVector; LookAtActor = nullptr;\n	if (UTSBlendAnim* B = Blend()) B->Clear();   // a new scene starts clean\n	SetPhone(bTextingPhone);'),
])
patch('TSScenarioDirector.cpp',[
('		RunTime = Len / FMath::Max(Father->RunSpeed, 1.f);','		RunTime = Father->TravelTime(Len, true);'),
('FatherChasePath->Spline->GetSplineLength() / FMath::Max(Father->RunSpeed, 1.f) : 2.f','Father->TravelTime(FatherChasePath->Spline->GetSplineLength(), true) : 2.f'),
])
patch('TSDreamDirector.cpp',[
('FatherRunAt - D + Len / FMath::Max(Father->RunSpeed, 1.f) + ReachBeforeHit','FatherRunAt - D + Father->TravelTime(Len, true) + ReachBeforeHit'),
('FatherRunAt - BalloonReleaseAt + Len / FMath::Max(Father->RunSpeed, 1.f) + 0.15f','FatherRunAt - BalloonReleaseAt + Father->TravelTime(Len, true) + 0.15f'),
('Father->FaceTowards(DButtonSpot + Z);','Father->FaceTowards(DButtonSpot + Z, true);'),
])
patch('TSEndingDirector.cpp',[
('		Boy->Pose(Boy->WalkAnim, 0.68f);','		Father->LookAtActor = Boy; Boy->LookAtActor = Father;   // they only have eyes for each other\n		Boy->Pose(Boy->WalkAnim, 0.68f);'),
])
patch('TSDoor.cpp',[
('R.Yaw = FMath::FInterpConstantTo(R.Yaw, Target, DT, SwingSpeed);','''// a push, a swing, and it settles slowly
		Swing = FMath::FInterpConstantTo(Swing, SwingSpeed, DT, SwingSpeed * 3.f);
		const float Near = FMath::Max(14.f, 3.2f * FMath::Abs(Target - R.Yaw));
		R.Yaw = FMath::FInterpConstantTo(R.Yaw, Target, DT, FMath::Min(Swing, Near));'''),
('		Hinge->SetRelativeRotation(R);\n	}\n','		Hinge->SetRelativeRotation(R);\n	}\n	else Swing = 0.f;\n'),
])
