import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')
def sub(p, a, b):
    s = open(p, encoding='utf8').read()
    assert a in s, (p, a[:70])
    open(p, 'w', encoding='utf8').write(s.replace(a, b, 1))

# ---------- header
sub('TSStoryCharacter.h', '	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* FallAnim = nullptr;',
'''	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* FallAnim = nullptr;
	/** Played after the fall; the time it takes is part of the fall time given to Fall(). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* GetUpAnim = nullptr;
	/** How fast the walk / run animations travel by themselves (cm/s); the play rate is matched to the real speed. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") float WalkAnimSpeed = 150.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") float RunAnimSpeed = 380.f;''')
sub('TSStoryCharacter.h', '	void PlayAnim(UAnimationAsset* A, bool bLoop);', '	void PlayAnim(UAnimationAsset* A, bool bLoop, float Rate = 1.f);')
sub('TSStoryCharacter.h', '	float AnimTime = 0.f, AnimPhase = 0.f, FallBlend = 0.f;',
    '	float AnimTime = 0.f, AnimPhase = 0.f, FallBlend = 0.f, GetUpLeft = 0.f;\n	FVector MeshBaseLoc = FVector::ZeroVector;\n	FRotator MeshBaseRot = FRotator::ZeroRotator;')

# ---------- implementation
sub('TSStoryCharacter.cpp', '''void ATSStoryCharacter::PlayAnim(UAnimationAsset* A, bool bLoop)
{
	if (A && Mesh->GetSkeletalMeshAsset()) Mesh->PlayAnimation(A, bLoop);
}''', '''void ATSStoryCharacter::PlayAnim(UAnimationAsset* A, bool bLoop, float Rate)
{
	if (A && Mesh->GetSkeletalMeshAsset()) { Mesh->PlayAnimation(A, bLoop); Mesh->SetPlayRate(Rate); }
}''')
sub('TSStoryCharacter.cpp', '	case ETSCharState::Walking: PlayAnim(WalkAnim, true); break;\n	case ETSCharState::Running: PlayAnim(RunAnim, true); break;',
    '	case ETSCharState::Walking: PlayAnim(WalkAnim, true, WalkSpeed / FMath::Max(WalkAnimSpeed, 1.f)); break;\n	case ETSCharState::Running: PlayAnim(RunAnim, true, RunSpeed / FMath::Max(RunAnimSpeed, 1.f)); break;')
sub('TSStoryCharacter.cpp', '	PlaceholderBaseLoc = Placeholder->GetRelativeLocation();\n',
    '	PlaceholderBaseLoc = Placeholder->GetRelativeLocation();\n	MeshBaseLoc = Mesh->GetRelativeLocation();\n	MeshBaseRot = Mesh->GetRelativeRotation();\n')
sub('TSStoryCharacter.cpp', '''void ATSStoryCharacter::StopMoving()
{
	CurPath = nullptr; FallLeft = 0.f;''', '''void ATSStoryCharacter::StopMoving()
{
	CurPath = nullptr; FallLeft = 0.f; GetUpLeft = 0.f;''')
sub('TSStoryCharacter.cpp', '''	CurPath = nullptr; FallLeft = Seconds;
	SetPlaceholderDown(true);''', '''	CurPath = nullptr;
	// lying + getting up take Seconds in total
	const float GetUp = (GetUpAnim && Mesh->GetSkeletalMeshAsset()) ? GetUpAnim->GetPlayLength() : 0.f;
	FallLeft = FMath::Max(0.5f, Seconds - GetUp);
	GetUpLeft = GetUp;
	SetPlaceholderDown(true);''')
sub('TSStoryCharacter.cpp', '''		FallLeft -= DT;
		if (FallLeft <= 0.f) { SetPlaceholderDown(false); SetState(ETSCharState::Idle); }
		return;''', '''		if (FallLeft > 0.f)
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
		return;''')
sub('TSStoryCharacter.cpp', '''	CurPath = nullptr; FallLeft = 0.f; FallBlend = 0.f;
	Capsule->SetCollisionProfileName(TEXT("Pawn"));''', '''	CurPath = nullptr; FallLeft = 0.f; FallBlend = 0.f; GetUpLeft = 0.f;
	if (Mesh->GetSkeletalMeshAsset())
	{
		// undo a ragdoll: stop the physics and put the body back on the capsule
		Mesh->SetAllBodiesSimulatePhysics(false);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->AttachToComponent(Capsule, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		Mesh->SetRelativeLocationAndRotation(MeshBaseLoc, MeshBaseRot);
	}
	Capsule->SetCollisionProfileName(TEXT("Pawn"));''')
print('patched OK')
