import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')
def sub(p, a, b):
    s = open(p, encoding='utf8').read(); assert a in s, (p, a[:60]); open(p, 'w', encoding='utf8').write(s.replace(a, b, 1))
sub('TSDreamDirector.h', '	void Finish();', '	void Finish();\n	void Abort();')
sub('TSDreamDirector.cpp', 'void ATSDreamDirector::Skip()', '''void ATSDreamDirector::Abort()
{
	// a round started while the dream was still playing (nothing to restore: the round set everything up itself)
	Phase = ETSDreamPhase::Done;
	bRestored = true;
	if (Father) Father->OnArrived.RemoveDynamic(this, &ATSDreamDirector::OnFatherArrived);
	if (Car) Car->OnHitFather.RemoveDynamic(this, &ATSDreamDirector::OnCarHit);
	if (MusicComp) MusicComp->FadeOut(0.3f, 0.f);
	if (Cam) { Cam->Destroy(); Cam = nullptr; }
	if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
	{
		if (APawn* P = PC->GetPawn()) PC->SetViewTargetWithBlend(P, 0.f);
		if (ATSPlayerCharacter* TP = Cast<ATSPlayerCharacter>(PC->GetPawn())) TP->SetInputLocked(false);
	}
}

void ATSDreamDirector::Skip()''')
sub('TSDreamDirector.cpp', '	if (!IsPlaying()) return;\n	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);\n	SkipLock', '''	if (!IsPlaying()) return;
	if (const ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>())
		if (GM->GetRoundState() == ETSRoundState::Running) { Abort(); return; }
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	SkipLock''')
print('ok')
