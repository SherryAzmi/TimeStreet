exec(open(r'C:\ohq\unreal\Shahrat\Tools\patch_pace.py', encoding='utf-8').read().split("S = 'Source/Shahrat/'")[0])
sub('Source/Shahrat/TSWidgets.cpp', 'TSAudio::VoiceHoldUntil) { if (Voice) { Voice->Stop(); Voice = nullptr; } return; }', 'TSAudio::VoiceHoldUntil) return;   // no new line right on top of a crash')
M = 'Source/Shahrat/TSDreamDirector.cpp'
sub(M, '	TSAudio::TwoD(this, TEXT("SW_Whoosh"), 0.6f);\n', '	TSAudio::TwoD(this, TEXT("SW_Whoosh"), 0.6f);\n	UGameplayStatics::SetGlobalTimeDilation(this, 0.65f);   // a dream moves slowly, and the story can keep up\n')
sub(M, '	Phase = ETSDreamPhase::HitBlack; PhaseT = 0.f;\n', '	Phase = ETSDreamPhase::HitBlack; PhaseT = 0.f;\n	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);\n')
sub(M, '	bRestored = true;\n	if (Father) { Father->OnArrived', '	bRestored = true;\n	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);\n	if (Father) { Father->OnArrived')
sub(M, '	Phase = ETSDreamPhase::Done;\n	bRestored = true;\n', '	Phase = ETSDreamPhase::Done;\n	bRestored = true;\n	UGameplayStatics::SetGlobalTimeDilation(this, 1.f);\n')
