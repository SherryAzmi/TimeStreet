import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')
def sub(p, a, b):
    s = open(p, encoding='utf8').read(); assert a in s, (p, a[:70]); open(p, 'w', encoding='utf8').write(s.replace(a, b, 1))
sub('TSStoryCharacter.cpp', '''void ATSStoryCharacter::Knockdown(FVector Impulse)
{
	CurPath = nullptr; FallLeft = 0.f;
	State = ETSCharState::KnockedDown;''', '''void ATSStoryCharacter::Knockdown(FVector Impulse)
{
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
		Mesh->PlayAnimation(FallAnim, false);
		Mesh->SetPosition(FMath::Min(Upright, 0.97f) * FallAnim->GetPlayLength(), false);
		Mesh->SetPlayRate(1.3f);
	}
	CurPath = nullptr; FallLeft = 0.f; GetUpLeft = 0.f;
	State = ETSCharState::KnockedDown;''')
sub('TSStoryCharacter.cpp', 'KnockVel = FVector(Impulse.X, Impulse.Y, FMath::Max(Impulse.Z, 120.f));', 'KnockVel = FVector(Impulse.X, Impulse.Y, FMath::Max(Impulse.Z, 150.f));')
sub('TSStoryCharacter.cpp', 'const float Friction = FMath::Exp(-4.f * DT);', 'const float Friction = FMath::Exp(-5.5f * DT);')
print('ok')
