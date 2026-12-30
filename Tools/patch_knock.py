import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')
def sub(p, a, b):
    s = open(p, encoding='utf8').read()
    assert a in s, (p, a[:70])
    open(p, 'w', encoding='utf8').write(s.replace(a, b, 1))

# ---------- character: a smooth knock-back instead of a teleport
sub('TSStoryCharacter.h', '	void UpdatePlaceholderPose(float DT);', '	void UpdatePlaceholderPose(float DT);\n	void TickKnock(float DT);\n	bool bKnockActive = false;\n	FVector KnockVel = FVector::ZeroVector;\n	float KnockSpin = 0.f, KnockGroundZ = 0.f;')
sub('TSStoryCharacter.cpp', '''	else
	{
		SetPlaceholderDown(true);
		SetActorLocation(GetActorLocation() + Impulse.GetSafeNormal2D() * 150.f);
	}
}''', '''	else
	{
		// no physics body: thrown by the car with a small hop, then slides to a stop while turning a little
		SetPlaceholderDown(true);
		KnockVel = FVector(Impulse.X, Impulse.Y, FMath::Max(Impulse.Z, 120.f));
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
		KnockVel.Z = KnockVel.Z < -150.f ? -KnockVel.Z * 0.22f : 0.f;
		const float Friction = FMath::Exp(-4.f * DT);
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
}''')
sub('TSStoryCharacter.cpp', '	AnimTime += DT;\n	UpdatePlaceholderPose(DT);', '	AnimTime += DT;\n	UpdatePlaceholderPose(DT);\n	if (bKnockActive) TickKnock(DT);')
sub('TSStoryCharacter.cpp', '	CurPath = nullptr; FallLeft = 0.f; FallBlend = 0.f; GetUpLeft = 0.f;', '	CurPath = nullptr; FallLeft = 0.f; FallBlend = 0.f; GetUpLeft = 0.f;\n	bKnockActive = false; KnockVel = FVector::ZeroVector; KnockSpin = 0.f;')

# ---------- car: brakes hard after the hit instead of driving through him
sub('TSStoryCar.cpp', '	bHit = true;\n	TSAudio::At(this, BrakeSound, GetActorLocation(), 1.2f);', '	bHit = true;\n	WarnUntil = GetWorld()->GetTimeSeconds() + 6.f;      // slam the brakes\n	TSAudio::At(this, BrakeSound, GetActorLocation(), 1.2f);')
sub('TSStoryCar.h', 'Speed = 0.f; Dist = 0.f; bHit = false; bWasBlocked = false; SnapToPath(); }', 'Speed = 0.f; Dist = 0.f; bHit = false; bWasBlocked = false; WarnUntil = 0.f; SnapToPath(); }')
sub('TSStoryCar.cpp', '	Speed = 0.f; bStarted = true; bHit = false; bWasBlocked = false;', '	Speed = 0.f; bStarted = true; bHit = false; bWasBlocked = false; WarnUntil = 0.f;')
print('patched OK')
