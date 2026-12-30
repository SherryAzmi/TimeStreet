exec(open(r'C:\ohq\unreal\Shahrat\Tools\patch_type.py', encoding='utf-8').read().split("S = 'Source/Shahrat/'")[0])
S = 'Source/Shahrat/'
M, D, E, G = (S + n for n in ('TSDreamDirector.cpp', 'TSScenarioDirector.cpp', 'TSEndingDirector.cpp', 'TSGameMode.cpp'))
# no "wake up again / attempts" text in the game; the dream story already says it
sub(G, 'FString Msg = FString::Printf(TEXT("%s' + chr(92) + 'nYou wake up again... (%d attempts left)"), *Reason.ToString(), MaxAttempts - Used);', 'FString Msg = Reason.ToString();')
# about 4 seconds of breathing room
sub(G, 'FailT >= 2.f', 'FailT >= 4.f')
sub(D, 'Before < 3.f && SaveT >= 3.f', 'Before < 4.f && SaveT >= 4.f')
sub(D, 'SaveT < 3.f ?', 'SaveT < 4.f ?')
sub(E, 'FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 1.4)', 'FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 3.4)')
sub(E, 'A * Shots[I].Duration > 3.f', 'A * Shots[I].Duration > 4.f')
sub(M, 'PhaseT >= IntroSeconds && !TSAudio::Speaking()', 'PhaseT >= IntroSeconds && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 2.0')
sub(M, '(bFlash ? 1.5f : WakeSeconds) && !TSAudio::Speaking()', '(bFlash ? 4.f : WakeSeconds) && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 2.0')
sub(M, 'if (PhaseT >= 0.6f) EnterWakeCard();', 'if (PhaseT >= 1.5f) EnterWakeCard();')
# laughing from the first step of the run, quieter than the storyteller
p = ROOT + E
s = io.open(p, encoding='utf-8', newline='').read()
a = s.index('		// father and son laughing while they run'); b = s.index('		Father->Pose(Father->RunAnim, 0.6f);')
new = '''		// father and son laughing all the way, from the first step, under the storyteller's voice
		for (int32 i = 0; i < 11; ++i)
		{
			FTimerHandle H;
			const TCHAR* Name = i % 2 ? TEXT("SW_DadLaugh") : TEXT("SW_KidLaugh1");
			GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this, Name, Index]()
			{
				// not if the player has skipped on
				if (ShownShot == Index) if (USoundBase* Snd = TSAudio::Load(Name)) UGameplayStatics::PlaySound2D(this, Snd, 0.6f);
			}), 0.1f + 1.2f * i, false);
		}
'''
if '\r\n' in s: new = new.replace('\n', '\r\n')
io.open(p, 'w', encoding='utf-8', newline='').write(s[:a] + new + s[b:])
print('patched')
