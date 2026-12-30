import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')
def sub(p, a, b):
    s = open(p, encoding='utf8').read()
    assert a in s, (p, a[:70])
    open(p, 'w', encoding='utf8').write(s.replace(a, b, 1))

sub('TSStoryCharacter.h', '	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* GetUpAnim = nullptr;',
'''	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* GetUpAnim = nullptr;
	/** Looping "lying on the ground, breathing" animation, played once the fall has finished (and after a hit). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* LyingAnim = nullptr;''')
sub('TSStoryCharacter.h', '	float AnimTime = 0.f, AnimPhase = 0.f, FallBlend = 0.f, GetUpLeft = 0.f;',
    '	float AnimTime = 0.f, AnimPhase = 0.f, FallBlend = 0.f, GetUpLeft = 0.f;\n	float FallElapsed = 0.f, KnockAnimLeft = 0.f;\n	bool bLyingStarted = false;')

# Fall(): remember when the fall started
sub('TSStoryCharacter.cpp', '	FallLeft = FMath::Max(0.5f, Seconds - GetUp);\n	GetUpLeft = GetUp;',
    '	FallLeft = FMath::Max(0.5f, Seconds - GetUp);\n	GetUpLeft = GetUp;\n	FallElapsed = 0.f; bLyingStarted = false;')

# Tick: lying animation after the fall, also after a hit
sub('TSStoryCharacter.cpp', '	if (State == ETSCharState::Fallen)\n	{\n		if (FallLeft > 0.f)\n		{\n			FallLeft -= DT;',
'''	if (State == ETSCharState::KnockedDown && LyingAnim && !bLyingStarted && KnockAnimLeft > 0.f)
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
			FallLeft -= DT;''')

# Knockdown(): when does the replayed fall end?
sub('TSStoryCharacter.cpp', '		Mesh->SetPlayRate(1.3f);\n	}', '		Mesh->SetPlayRate(1.3f);\n		KnockAnimLeft = FMath::Max(0.05f, (FallAnim->GetPlayLength() - FMath::Min(Upright, 0.97f) * FallAnim->GetPlayLength()) / 1.3f);\n		bLyingStarted = false;\n	}')
sub('TSStoryCharacter.cpp', '	bKnockActive = false; KnockVel = FVector::ZeroVector; KnockSpin = 0.f;', '	bKnockActive = false; KnockVel = FVector::ZeroVector; KnockSpin = 0.f; bLyingStarted = false; KnockAnimLeft = 0.f; FallElapsed = 0.f;')
print('patched OK')
