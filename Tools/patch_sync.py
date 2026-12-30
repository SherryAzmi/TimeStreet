# the voice starts when its words appear, and words stay until the voice is done; clock louder + heartbeat at the end
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent / 'Source' / 'Shahrat'
def rep(f, old, new, count=1):
    p = R / f; s = p.read_text(encoding='utf8')
    assert s.count(old) == count, (f, old, s.count(old))
    p.write_text(s.replace(old, new), encoding='utf8')
def cut(f, start, end, new):
    p = R / f; s = p.read_text(encoding='utf8'); a = s.index(start); b = s.index(end)
    p.write_text(s[:a] + new + s[b:], encoding='utf8')
H = 'TSWidgets.h'
rep(H, 'void Narrate(int32 Channel, const FString& Text);', '''/** Read a block of text aloud, one clip per line; called the moment the text appears. */
	void Narrate(const FString& Text);
	class USoundBase* VoiceFor(const FString& Line) const;
	bool VoiceBusy() const;
	bool SyncFade(FFade& F, FString Want, float DT, float In, float Out);''')
rep(H, 'struct FVoiceLine { int32 Channel; class USoundBase* Sound; FString Text; };', 'struct FVoiceLine { class USoundBase* Sound; FString Text; };')
rep(H, '\tTArray<FString> Heard[4];\n', '')
rep(H, '\tint32 VoiceChannel = -1;\n', '')
W = 'TSWidgets.cpp'
cut(W, 'bool UTSHUDWidget::LineBusy', 'void UTSHUDWidget::TickText', '''bool UTSHUDWidget::LineBusy(const FString& Line) const
{
	if (Voice && Voice->IsPlaying() && VoiceText == Line) return true;
	return VoiceQueue.ContainsByPredicate([&Line](const FVoiceLine& V) { return V.Text == Line; });
}

bool UTSHUDWidget::VoiceBusy() const { return VoiceQueue.Num() > 0 || (Voice && Voice->IsPlaying()); }

bool UTSHUDWidget::SyncFade(FFade& F, FString Want, float DT, float In, float Out)
{
	if (Want != F.Shown)
	{
		// the words on screen stay until they have been said
		if (VoiceBusy()) Want = F.Shown;
		// right after a crash: no new words until the voice may speak them
		else if (FPlatformTime::Seconds() < TSAudio::VoiceHoldUntil) Want.Empty();
	}
	if (!StepFade(F, Want, DT, In, Out)) return false;
	Narrate(F.Shown);
	return true;
}

''')
for a, b in (('StepFade(CardFade,', 'SyncFade(CardFade,'), ('StepFade(SubFade,', 'SyncFade(SubFade,'),
             ('StepFade(CenterFade,', 'SyncFade(CenterFade,'), ('StepFade(BannerFade,', 'SyncFade(BannerFade,')):
    rep(W, a, b)
cut(W, 'void UTSHUDWidget::Narrate', 'void UTSHUDWidget::NativeTick', '''USoundBase* UTSHUDWidget::VoiceFor(const FString& Line) const
{
	// Dad has his own voice; the player's answer choices are not read
	if (Line.IsEmpty() || Line.StartsWith(TEXT("["))) return nullptr;
	FString Say = Line, Who = TEXT("N");
	if (Say.RemoveFromStart(TEXT("Dad: "))) Who = TEXT("D");
	// in quotes = a memory of the child; without = the grown son talking to Dad
	else if (Say.RemoveFromStart(TEXT("You: "))) Who = Say.StartsWith(TEXT("\\"")) ? TEXT("K") : TEXT("Y");
	Say.RemoveFromStart(TEXT("(on the phone) "));
	const int32 Left = Say.Find(TEXT(" ("));
	if (Left != INDEX_NONE && Say.EndsWith(TEXT("left)"))) Say.LeftInline(Left);
	const FString Name = TEXT("V_") + FMD5::HashAnsiString(*(Who + TEXT("|") + Say)).Left(12);
	return LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Audio/Voice/%s.%s"), *Name, *Name), nullptr, LOAD_Quiet | LOAD_NoWarn);
}

void UTSHUDWidget::Narrate(const FString& Text)
{
	TArray<FString> Lines;
	Text.ParseIntoArray(Lines, TEXT("\\n"), true);
	for (FString L : Lines)
	{
		L.TrimStartAndEndInline();
		if (USoundBase* S = VoiceFor(L)) VoiceQueue.Add({ S, L });
	}
}

''')
rep(W, '\tNarrate(0, NowCard);\n\tNarrate(1, NowCaption);\n\tNarrate(2, NowTalk);\n\tNarrate(3, LastMessage);\n', '')
rep(W, '\t\tVoiceChannel = VoiceQueue[0].Channel;\n', '')
# time: a clock you can hear, and a heartbeat under the last seconds
G = 'TSGameMode.cpp'
rep(G, '\tif (RoundState != ETSRoundState::Running || bClockHeld) return;\n', '''	if (Beat && (RoundState != ETSRoundState::Running || bClockHeld)) { Beat->FadeOut(0.5f, 0.f); Beat = nullptr; }
	if (RoundState != ETSRoundState::Running || bClockHeld) return;
''')
rep(G, '0.12f + 0.6f * Urgency);\n\t}\n', '''0.4f + 0.6f * Urgency);
	}
	if (!Beat && TimeLeft <= 15.f && TimeLeft > 0.f)
	{
		Beat = TSAudio::Music(this, TEXT("SW_Heartbeat"), 0.9f);
		if (Beat) { Beat->Stop(); Beat->FadeIn(6.f, 1.f); }
	}
''')
rep('TSGameMode.h', '\tfloat TickAcc = 0.f;\n', '\tfloat TickAcc = 0.f;\n\tUPROPERTY() class UAudioComponent* Beat = nullptr;\n')
t = pathlib.Path(__file__).resolve().parent / 'make_voice.py'; s = t.read_text(encoding='utf8')
s = s.replace("'Some people we cannot save.', 'We can only be there while they are here.',", "'He is gone,', 'but every walk beside him is still yours.',")
s = s.replace(" 'You cannot change time.', 'But the five minutes you had with him were yours.',", "")
t.write_text(s, encoding='utf8')
