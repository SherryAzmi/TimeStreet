import io
def sub(f, a, b, n=1):
    p = r'C:\ohq\unreal\Shahrat\\' + f
    s = io.open(p, encoding='utf-8', newline='').read()
    if '\r\n' in s: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
    assert s.count(a) == n, (f, a, s.count(a))
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(a, b))
S = 'Source/Shahrat/'
A = S + 'TSAudio.h'
sub(A, '	inline double VoiceHoldUntil = 0.0;\n', '''	inline double VoiceHoldUntil = 0.0;
	/** The HUD keeps this ahead of the clock while a line is being read, so scenes can wait for it. */
	inline double SpeakingUntil = 0.0;
	inline bool Speaking() { return FPlatformTime::Seconds() < SpeakingUntil; }
	/** Set when the player skips: drop whatever is being read. */
	inline bool bCutVoice = false;
	/** Everything but the voices is turned down, so the story is always on top. */
	constexpr float SfxGain = 0.5f;
''')
sub(A, 'S, Loc, FRotator::ZeroRotator, Vol, Pitch', 'S, Loc, FRotator::ZeroRotator, Vol * SfxGain, Pitch')
sub(A, 'PlaySound2D(Ctx, S, Vol, Pitch)', 'PlaySound2D(Ctx, S, Vol * SfxGain, Pitch)')
sub(A, 'SpawnSound2D(Ctx, S, Vol, 1.f', 'SpawnSound2D(Ctx, S, Vol * SfxGain, 1.f')

W = S + 'TSWidgets.cpp'
sub(W, '	bool bKeptOld = false;\n', '')
sub(W, 'if (Heard[Channel].Contains(L)) { bKeptOld = true; continue; }', 'if (Heard[Channel].Contains(L)) continue;')
sub(W, 'else if (Say.RemoveFromStart(TEXT("You: "))) Who = TEXT("K");', '''// in quotes = a memory of the child; without = the grown son talking to Dad
		else if (Say.RemoveFromStart(TEXT("You: "))) Who = Say.StartsWith(TEXT("\\"")) ? TEXT("K") : TEXT("Y");''')
s = io.open(r'C:\ohq\unreal\Shahrat\\' + W, encoding='utf-8', newline='').read()
a = s.index('	// the old words are gone'); b = s.index('	for (USoundBase* S : Fresh) VoiceQueue.Add')
io.open(r'C:\ohq\unreal\Shahrat\\' + W, 'w', encoding='utf-8', newline='').write(s[:a] + s[b:])
sub(W, '	Narrate(0, NowCard);', '''	// a line is always read to the end; only skipping cuts it
	if (TSAudio::bCutVoice)
	{
		TSAudio::bCutVoice = false;
		VoiceQueue.Empty();
		if (Voice) { Voice->FadeOut(0.3f, 0.f); Voice = nullptr; }
	}
	Narrate(0, NowCard);''')
sub(W, '	if (FPlatformTime::Seconds() < TSAudio::VoiceHoldUntil)', '''	if (VoiceQueue.Num() > 0 || (Voice && Voice->IsPlaying())) TSAudio::SpeakingUntil = FPlatformTime::Seconds() + 0.6;   // + a breath after each line
	if (FPlatformTime::Seconds() < TSAudio::VoiceHoldUntil)''')
sub(W, 'VoiceQueue[0].Sound, 1.5f)', 'VoiceQueue[0].Sound, 2.0f)')

G = S + 'TSGameMode.cpp'
sub(G, '	if (RoundState != ETSRoundState::Running || bClockHeld) return;', '''	if (RoundState == ETSRoundState::Failed && FailT >= 0.f)
	{
		// the morning starts over only after the story has been read to the end
		FailT += DT;
		if (!bRewinding && FailT >= FMath::Max(RestartDelay, 6.f) && (!TSAudio::Speaking() || FailT > 30.f))
		{
			bRewinding = true; FailT = 0.f;
			TSAudio::TwoD(this, TEXT("SW_Rewind"), 0.8f);
			if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) { Fx->Fringe(6.f, 2.f); Fx->Flash(FLinearColor(0.6f, 0.7f, 1.3f), 2.f); }
		}
		else if (bRewinding && FailT >= 2.f) { FailT = -1.f; ReloadLevel(); }
	}
	if (RoundState != ETSRoundState::Running || bClockHeld) return;''')
sub(G, 'CenterMessage = FText::FromString(FString::Printf(TEXT("You failed level %s\\n%s\\nYou wake up again... (%d attempts left)"), Num[FMath::Clamp(Used - 1, 0, 2)], *Reason.ToString(), MaxAttempts - Used));\n		TSAudio::TwoD(this, TEXT("SW_Fail"), 0.9f);', '''// "failed" is only for a morning where nothing was done; after a save, fate just took him
		bool bSaved = false;
		for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { bSaved = It->HasSaved(); break; }
		FString Msg = FString::Printf(TEXT("%s\\nYou wake up again... (%d attempts left)"), *Reason.ToString(), MaxAttempts - Used);
		if (!bSaved)
		{
			Msg = FString::Printf(TEXT("You failed level %s\\n"), Num[FMath::Clamp(Used - 1, 0, 2)]) + Msg;
			TSAudio::TwoD(this, TEXT("SW_Fail"), 0.9f);
		}
		CenterMessage = FText::FromString(Msg);''')
s = io.open(r'C:\ohq\unreal\Shahrat\\' + G, encoding='utf-8', newline='').read()
a = s.index('		{', s.index('Fx->SetUrgency(0.f);', s.index('SetState(ETSRoundState::Failed)'))); b = s.index('ETSRoundState::Failed', 0)
a2 = s.index('ReloadLevel, RestartDelay, false);') + len('ReloadLevel, RestartDelay, false);')
io.open(r'C:\ohq\unreal\Shahrat\\' + G, 'w', encoding='utf-8', newline='').write(s[:a] + '		FailT = 0.f; bRewinding = false;' + s[a2:])
sub(S + 'TSGameMode.h', 'float RestartDelay = 4.f;', 'float RestartDelay = 6.f;\n	float FailT = -1.f;\n	bool bRewinding = false;')
sub(S + 'TSHUD.cpp', 'GM->GetCenterMessage(), RS == ETSRoundState::Failed);', 'GM->GetCenterMessage(), RS == ETSRoundState::Failed && GM->GetCenterMessage().ToString().StartsWith(TEXT("You failed")));')

D = S + 'TSScenarioDirector.cpp'
sub(S + 'TSScenarioDirector.h', '	void Speak(const TCHAR* Line, float Seconds);', '	void Speak(const TCHAR* Line, float Seconds);\npublic:\n	bool HasSaved() const { return SaveT >= 0.f; }\nprivate:')
sub(D, 'StopLoops(0.8f);\n		if (SaveMusic) SaveMusic->FadeOut(1.0f, 0.f);', 'StopLoops(4.f);\n		if (SaveMusic) SaveMusic->FadeOut(4.f, 0.f);')
sub(D, 'FadeIn(3.f, 0.5f)', 'FadeIn(5.f, 0.5f)')
sub(D, 'SaveMusic->FadeOut(2.5f, 0.f)', 'SaveMusic->FadeOut(5.f, 0.f)')
sub(D, 'SadMusic->FadeIn(2.5f, 0.75f)', 'SadMusic->FadeIn(5.f, 0.75f)')
sub(D, 'MorningMusic->FadeOut(0.5f, 0.f)', 'MorningMusic->FadeOut(4.f, 0.f)')
sub(D, 'SaveMusic = TSAudio::Music(this, TEXT("SW_MusicClean"), 0.6f);', 'SaveMusic = TSAudio::Music(this, TEXT("SW_MusicClean"), 0.6f);\n	if (SaveMusic) { SaveMusic->Stop(); SaveMusic->FadeIn(4.f, 1.f); }')
sub(D, '			const float Before = ReplyLeft;\n', '''			const float Before = ReplyLeft;
			// whoever is speaking finishes before the other answers
			if (TSAudio::Speaking() && ((Before > 2.6f && Before - DT <= 2.6f) || Before <= DT)) return;
''')
sub(D, 'if (SayLeft > 0.f) SayLeft -= DT;', 'if (SayLeft > 0.f && (SayLeft > 0.5f || !TSAudio::Speaking())) SayLeft -= DT;')
sub(D, 'if (Before < 3.f && SaveT >= 3.f) StartWalkToWork();', 'if (Before < 6.f && SaveT >= 6.f) StartWalkToWork();')
sub(D, 'SaveT < 3.5f ?', 'SaveT < 6.f ?')

M = S + 'TSDreamDirector.cpp'
sub(M, 'MusicComp->FadeIn(2.0f, 1.0f)', 'MusicComp->FadeIn(4.f, 1.0f)')
sub(M, 'MusicComp->FadeOut(0.6f, 0.f)', 'MusicComp->FadeOut(3.f, 0.f)')
sub(M, 'MusicComp->FadeOut(0.4f, 0.f)', 'MusicComp->FadeOut(3.f, 0.f)')
sub(M, 'if (PhaseT >= IntroSeconds) StartDream();', 'if (PhaseT >= IntroSeconds && !TSAudio::Speaking()) StartDream();')
sub(M, 'if (PhaseT >= 0.8f) EnterWakeCard();', 'if (PhaseT >= 2.f) EnterWakeCard();')
sub(M, 'if (PhaseT >= (bFlash ? 2.5f : WakeSeconds)) Finish();', 'if (PhaseT >= (bFlash ? 4.f : WakeSeconds) && !TSAudio::Speaking()) Finish();')
sub(M, '	SkipLock = 0.45f;\n', '	SkipLock = 0.45f;\n	TSAudio::bCutVoice = true;\n')

E = S + 'TSEndingDirector.cpp'
for a, b in (('EScene::Street, 5.f', 'EScene::Street, 8.f'), ('EScene::Card, 7.f', 'EScene::Card, 10.f'), ('EScene::Walk, 7.f', 'EScene::Walk, 10.f'),
             ('EScene::Play, 7.f', 'EScene::Play, 19.f'), ('EScene::Sit, 15.f', 'EScene::Sit, 24.f')):
    sub(E, a, b)
sub(E, 'EScene::Card, 6.f', 'EScene::Card, 9.f', 2)
sub(E, '	return FText::FromString(Shots[I].Text);\n}\n\nFText ATSEndingDirector::GetCardText', '''	if (Shots[I].Scene == EScene::Play)
	{
		// the story first, then they laugh, talk, and laugh again
		const float S = A * Shots[I].Duration;
		if (S >= 14.f) return FText::GetEmpty();
		if (S >= 11.f) return FText::FromString(TEXT("Dad: \\"I'm gonna get you!\\""));
		if (S >= 7.5f) return FText::FromString(TEXT("You: \\"You can't catch me, Dad!\\""));
		if (S >= 5.f) return FText::GetEmpty();
	}
	return FText::FromString(Shots[I].Text);
}

FText ATSEndingDirector::GetCardText''')
s = io.open(r'C:\ohq\unreal\Shahrat\\' + E, encoding='utf-8', newline='').read()
a = s.index('		// the boy laughing as his dad'); b = s.index('		Father->Pose(Father->RunAnim, 0.6f);')
new = '''		// father and son laughing while they run
		for (const TPair<float, const TCHAR*>& L : { TPair<float, const TCHAR*>(5.f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(5.6f, TEXT("SW_DadLaugh")),
			TPair<float, const TCHAR*>(14.2f, TEXT("SW_DadLaugh")), TPair<float, const TCHAR*>(14.6f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(16.8f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(17.1f, TEXT("SW_DadLaugh")) })
		{
			FTimerHandle H;
			const TCHAR* Name = L.Value;
			GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this, Name, Index]()
			{
				// not if the player has skipped on; at voice level, not turned down like the effects
				if (ShownShot == Index) if (USoundBase* Snd = TSAudio::Load(Name)) UGameplayStatics::PlaySound2D(this, Snd, 1.6f);
			}), L.Key, false);
		}
'''
io.open(r'C:\ohq\unreal\Shahrat\\' + E, 'w', encoding='utf-8', newline='').write(s[:a] + new.replace('\n', '\r\n' if '\r\n' in s else '\n') + s[b:])
sub(E, 'TSAudio::Music(this, TEXT("SW_MusicMemory"), 0.8f);', 'if (UAudioComponent* Mu = TSAudio::Music(this, TEXT("SW_MusicMemory"), 0.8f)) { Mu->Stop(); Mu->FadeIn(5.f, 1.f); }')
sub(E, 'const float Angle = Time * 1.7f;', 'const float Angle = Time * 1.4f;')
sub(E, '	T += DT;\n\n	float A = 0.f;', '''	// a part does not end while its words are still being read
	float Now = 0.f;
	const int32 Cur = CurrentShot(Now);
	if (!(Shots.IsValidIndex(Cur) && (1.f - Now) * Shots[Cur].Duration <= DT && TSAudio::Speaking())) T += DT;

	float A = 0.f;''')
sub(E, '		T += (1.f - A) * Shots[I].Duration + 0.01f;', '	{\n		TSAudio::bCutVoice = true;\n		T += (1.f - A) * Shots[I].Duration + 0.01f;\n	}')

V = 'Tools/make_voice.py'
sub(V, "('N', NARRATOR, NARR_ID, 1.15), ('D', DAD, DAD_ID, 1.05)", "('N', NARRATOR, NARR_ID, 1.35), ('D', DAD, DAD_ID, 1.25)")
sub(V, "'--sentence_silence', '0.35'", "'--sentence_silence', '0.6'")
sub(V, "'\"As long as I can, kiddo. As long as I can.\"',", "'\"As long as I can, kiddo. As long as I can.\"', '\"I\\'m gonna get you!\"',")
K = 'Tools/make_kid_voice.py'
sub(K, "KID_SPEAKER, DAD_SPEAKER, NARR = 60, 52, 0", "KID_SPEAKER, DAD_SPEAKER, NARR, SON = 60, 52, 0, 35   # SON: young man for the talk with Dad")
sub(K, """       '"Dad, why is the sky blue?"', '"Will you always sit here with me?"']""", """       ]
MEMORY = ['"Dad, why is the sky blue?"', '"Will you always sit here with me?"', '"You can\\'t catch me, Dad!"']""")
sub(K, "for t in KID: speak(t.replace('\"', ''), os.path.join(V, name('K', t) + '.wav'), KID_SPEAKER, 1.3, 1.25)",
       "for t in KID: speak(t, os.path.join(V, name('Y', t) + '.wav'), SON, 1.25)\nfor t in MEMORY: speak(t.replace('\"', ''), os.path.join(V, name('K', t) + '.wav'), KID_SPEAKER, 1.5, 1.25)")
sub(K, "NARR, 1.15)", "NARR, 1.35)")
s = io.open(r'C:\ohq\unreal\Shahrat\\' + K, encoding='utf-8', newline='').read()
a = s.index("speak(\"Hee hee"); 
io.open(r'C:\ohq\unreal\Shahrat\\' + K, 'w', encoding='utf-8', newline='').write(s[:a] + '''speak('Ha ha ha! Oh ho ho, ha ha!', os.path.join(A, 'SW_DadLaugh.wav'), DAD_SPEAKER, 0.95)
# make every voice loud and even: raise to a common level, soften the peaks
import array, math, glob
for f in glob.glob(os.path.join(V, '*.wav')) + [os.path.join(A, n) for n in ('SW_KidLaugh1.wav', 'SW_DadLaugh.wav')]:
    with wave.open(f) as w: p = w.getparams(); d = array.array('h', w.readframes(w.getnframes()))
    loud = [v for v in d if abs(v) > 500]
    g = 0.27 * 32767 / math.sqrt(sum(v * v for v in loud) / len(loud))
    out = array.array('h', (int(32000 * math.tanh(v * g / 32000)) for v in d))
    with wave.open(f, 'wb') as w: w.setparams(p); w.writeframes(out.tobytes())
print('voices made')
''')
io.open(r'C:\ohq\unreal\Shahrat\Tools\imp_pace.py', 'w').write('''exec(open('C:/ohq/unreal/Shahrat/Tools/imp_voice.py').read())
ts = []
for n in ('SW_KidLaugh1', 'SW_DadLaugh'):
    t = unreal.AssetImportTask()
    t.filename = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/%s.wav' % n; t.destination_path = '/Game/TimeGame/Audio/Sounds'
    t.automated = True; t.save = True; t.replace_existing = True; ts.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(ts)
fx = unreal.load_asset('/Game/TimeGame/Audio/SC_Effects')
for n in ('SW_KidLaugh1', 'SW_DadLaugh'):
    w = unreal.load_asset('/Game/TimeGame/Audio/Sounds/' + n); w.set_editor_property('sound_class_object', fx); unreal.EditorAssetLibrary.save_loaded_asset(w, False)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.load_level('/Game/Street/Street_Main')
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSDreamDirector):
        a.set_editor_property('intro_seconds', 8.0); a.set_editor_property('wake_seconds', 16.0); a.set_editor_property('black_delay_after_hit', 2.5)
        print('shots', [(str(s.caption), s.duration) for s in a.get_editor_property('shots')])
print('saved level', les.save_current_level())
''')
print('patched')
