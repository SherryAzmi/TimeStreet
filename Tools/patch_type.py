import io
ROOT = r'C:\ohq\unreal\Shahrat' + '\\'
def sub(f, a, b, n=1):
    p = ROOT + f
    s = io.open(p, encoding='utf-8', newline='').read()
    if '\r\n' in s: a, b = a.replace('\n', '\r\n'), b.replace('\n', '\r\n')
    assert s.count(a) == n, (f, a, s.count(a))
    io.open(p, 'w', encoding='utf-8', newline='').write(s.replace(a, b))
S = 'Source/Shahrat/'
M, D, E, G, W, H = (S + n for n in ('TSDreamDirector.cpp', 'TSScenarioDirector.cpp', 'TSEndingDirector.cpp', 'TSGameMode.cpp', 'TSWidgets.cpp', 'TSWidgets.h'))
# ---- shorter silences
sub(M, 'SetGlobalTimeDilation(this, 0.65f);', 'SetGlobalTimeDilation(this, 0.85f);')
sub(M, 'if (PhaseT >= 2.f) EnterWakeCard();', 'if (PhaseT >= 0.6f) EnterWakeCard();')
sub(M, '(bFlash ? 4.f : WakeSeconds)', '(bFlash ? 1.5f : WakeSeconds)')
sub(S + 'TSScenarioDirector.cpp', 'FPlatformTime::Seconds() + 2.5;', 'FPlatformTime::Seconds() + 1.2;')
sub(M, 'FPlatformTime::Seconds() + 2.5;', 'FPlatformTime::Seconds() + 1.2;')
sub(G, 'FailT >= FMath::Max(RestartDelay, 6.f)', 'FailT >= 2.f')
sub(G, 'else if (bRewinding && FailT >= 2.f)', 'else if (bRewinding && FailT >= 1.f)')
sub(D, 'Before < 6.f && SaveT >= 6.f', 'Before < 3.f && SaveT >= 3.f')
sub(D, 'SaveT < 6.f ?', 'SaveT < 3.f ?')
sub(D, 'CutT >= 0.9f', 'CutT >= 0.6f')
sub(D, 'if (CutT < 3.2f)', 'if (CutT < 2.2f)')
sub(D, 'FMath::SmoothStep(0.f, 3.2f, CutT)', 'FMath::SmoothStep(0.f, 2.2f, CutT)')
sub(D, 'CutT < 3.3f ? 1000.f', 'CutT < 2.3f ? 1000.f')
sub(D, 'if (CutT < 5.6f) return;', 'if (CutT < 4.f) return;')
sub(D, 'Seq == SeqWaitRed && SeqT >= 3.5f', 'Seq == SeqWaitRed && SeqT >= 2.f')
sub(D, '(Before > 2.6f && Before - DT <= 2.6f)', '(Before > 1.2f && Before - DT <= 1.2f)')
sub(D, 'Before > 2.6f && ReplyLeft <= 2.6f', 'Before > 1.2f && ReplyLeft <= 1.2f')
sub(D, 'if (ReplyLeft > 2.6f) return', 'if (ReplyLeft > 1.2f) return')
sub(D, 'ReplyLeft = 2.6f + 2.4f;', 'ReplyLeft = 1.2f + 1.2f;')
# ---- ending: move on soon after the words end
for a, b in (('EScene::Street, 8.f', 'EScene::Street, 7.f'), ('EScene::Play, 19.f', 'EScene::Play, 13.f'), ('EScene::Sit, 24.f', 'EScene::Sit, 19.f')):
    sub(E, a, b)
sub(E, '''		if (S >= 14.f) return FText::GetEmpty();
		if (S >= 11.f)''', '''		if (S >= 10.5f) return FText::GetEmpty();
		if (S >= 8.f)''')
sub(E, 'if (S >= 7.5f) return', 'if (S >= 5.5f) return')
sub(E, 'if (S >= 5.f) return FText::GetEmpty();', 'if (S >= 4.f) return FText::GetEmpty();')
sub(E, '(5.f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(5.6f,', '(4.f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(4.5f,')
sub(E, '(14.2f, TEXT("SW_DadLaugh")), TPair<float, const TCHAR*>(14.6f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(16.8f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(17.1f,',
        '(10.5f, TEXT("SW_DadLaugh")), TPair<float, const TCHAR*>(10.9f,')
sub(E, '	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);\n	// Enter or Space', '''	// once the words are over, two quiet seconds are enough
	if (Shots.IsValidIndex(I) && Shots[I].Scene != EScene::Play && Shots[I].Scene != EScene::Sit
		&& A * Shots[I].Duration > 3.f && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 1.4)
		T += (1.f - A) * Shots[I].Duration + 0.01f;

	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	// Enter or Space''')
# ---- eyes opening
sub(S + 'TSAudio.h', '	inline bool bCutVoice = false;\n', '''	inline bool bCutVoice = false;
	/** When the player last woke up: the HUD draws the eyes opening from this moment. */
	inline double EyesOpenAt = -100.0;
	constexpr float EyesSeconds = 2.2f;
''')
P = S + 'TSPlayerCharacter.cpp'
sub(P, 'if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.5f, FLinearColor::Black, false, true);',
       'if (PC->PlayerCameraManager) PC->PlayerCameraManager->StopCameraFade();\n		TSAudio::EyesOpenAt = FPlatformTime::Seconds();')
sub(P, '(WakeT - 1.0f) / 2.0f, 0.f, 1.f); // lie 1s, then rise over 2s', '(WakeT - 1.8f) / 1.3f, 0.f, 1.f); // open the eyes, then sit up')
sub(M, 'if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 0.8f, FLinearColor::Black);',
       'if (PC->PlayerCameraManager) PC->PlayerCameraManager->StopCameraFade();\n	TSAudio::EyesOpenAt = FPlatformTime::Seconds();')
Hd = S + 'TSHUD.cpp'
sub(Hd, '#include "TSPlayerCharacter.h"\n', '#include "TSPlayerCharacter.h"\n#include "TSAudio.h"\n')
sub(Hd, '	Super::DrawHUD();\n', '''	Super::DrawHUD();
	// waking up: two eyelids open, blink once, and open fully
	const float Eye = float(FPlatformTime::Seconds() - TSAudio::EyesOpenAt) / TSAudio::EyesSeconds;
	if (Canvas && Eye >= 0.f && Eye < 1.f)
	{
		const float Open = Eye < 0.35f ? FMath::InterpEaseOut(0.f, 0.35f, Eye / 0.35f, 2.f)
			: Eye < 0.5f ? FMath::Lerp(0.35f, 0.04f, (Eye - 0.35f) / 0.15f)
			: FMath::InterpEaseIn(0.04f, 1.6f, (Eye - 0.5f) / 0.5f, 2.f);
		const float Wide = Canvas->ClipX, High = Canvas->ClipY;
		const int32 Slices = 64;
		// a few see-through layers give the lids a soft edge
		for (int32 Layer = 0; Layer < 6; ++Layer)
		{
			TArray<FCanvasUVTri> Tris;
			const FLinearColor Col(0.f, 0.f, 0.f, Layer == 0 ? 1.f : 0.3f);
			auto Quad = [&](FVector2D A, FVector2D B, FVector2D C, FVector2D Dn)
			{
				FCanvasUVTri T; T.V0_Color = T.V1_Color = T.V2_Color = Col;
				T.V0_Pos = A; T.V1_Pos = B; T.V2_Pos = C; Tris.Add(T);
				T.V0_Pos = A; T.V1_Pos = C; T.V2_Pos = Dn; Tris.Add(T);
			};
			auto Half = [&](float X) { const float N = 2.f * X / Wide - 1.f; return High * (Open * FMath::Sqrt(FMath::Max(0.f, 1.f - 0.8f * N * N)) + Layer * 0.018f * Open); };
			for (int32 i = 0; i < Slices; ++i)
			{
				const float X0 = Wide * i / Slices, X1 = Wide * (i + 1) / Slices;
				const float H0 = FMath::Max(0.f, High * 0.5f - Half(X0)), H1 = FMath::Max(0.f, High * 0.5f - Half(X1));
				Quad({ X0, 0.f }, { X1, 0.f }, { X1, H1 }, { X0, H0 });
				Quad({ X0, High - H0 }, { X1, High - H1 }, { X1, High }, { X0, High });
			}
			Canvas->K2_DrawTriangle(nullptr, Tris);
		}
	}
''')
# ---- typed text
sub(H, '	void Narrate(int32 Channel, const FString& Text);\n', '''	void Narrate(int32 Channel, const FString& Text);
	/** Words appear letter by letter, with a key click. */
	struct FTyped { FString Full; double Since = 0.0; int32 Shown = 0; };
	FTyped Typed[5];
	void Type(int32 Slot, UTextBlock* Block, const FString& Full);
	double LastClick = 0.0;
	UPROPERTY() class UBackgroundBlur* WakeBlur = nullptr;
''')
sub(W, '	CardText->SetText(InText);\n', '')
sub(W, '	TalkLabel->SetText(InText);\n', '')
sub(W, '	Banner->SetText(InText);\n', '	if (InText.IsEmpty()) Banner->SetText(InText);\n	NowBanner = InText.ToString();\n')
sub(H, 'FString NowCard, NowTalk, NowCaption;', 'FString NowCard, NowTalk, NowCaption, NowBanner;')
sub(W, 'MessageSince = FPlatformTime::Seconds(); Center->SetText(Message); }', 'MessageSince = FPlatformTime::Seconds(); }')
sub(W, '	Caption->SetText(InCaption);\n', '')
sub(W, 'void UTSHUDWidget::Narrate(int32 Channel', '''void UTSHUDWidget::Type(int32 Slot, UTextBlock* Block, const FString& Full)
{
	if (!Block) return;
	FTyped& T = Typed[Slot];
	const double Now = FPlatformTime::Seconds();
	if (Full != T.Full)
	{
		// a card that gains a line keeps what is already written
		if (T.Full.IsEmpty() || !Full.StartsWith(T.Full)) T.Shown = 0;
		T.Full = Full; T.Since = Now - T.Shown / 28.0;
		Block->SetText(FText::FromString(Full.Left(T.Shown)));
	}
	if (T.Shown >= Full.Len()) return;
	int32 N = FMath::Min(Full.Len(), int32((Now - T.Since) * 28.0));
	// the answer choices appear at once
	const int32 Choices = Full.Find(TEXT("\\n["));
	if (Choices != INDEX_NONE && N >= Choices) N = Full.Len();
	if (N <= T.Shown) return;
	T.Shown = N;
	Block->SetText(FText::FromString(Full.Left(N)));
	if (Now - LastClick > 0.07 && !FChar::IsWhitespace(Full[N - 1]))
	{
		LastClick = Now;
		TSAudio::TwoD(this, *FString::Printf(TEXT("SW_Key%d"), FMath::RandRange(1, 3)), 0.5f, FMath::FRandRange(0.92f, 1.08f));
	}
}

void UTSHUDWidget::Narrate(int32 Channel''')
sub(W, '	Narrate(0, NowCard);', '''	Type(0, CardText, NowCard);
	Type(1, Caption, NowCaption);
	Type(2, TalkLabel, NowTalk);
	Type(3, Center, Center && Center->IsVisible() ? LastMessage : FString());
	Type(4, Banner, NowBanner);
	// still sleepy: the world comes into focus as the eyes open
	if (WakeBlur)
	{
		const float Left = 1.f - float(FPlatformTime::Seconds() - TSAudio::EyesOpenAt) / (TSAudio::EyesSeconds + 0.6f);
		Visible(WakeBlur, Left > 0.f && Left <= 1.f);
		WakeBlur->SetBlurStrength(18.f * FMath::Clamp(Left, 0.f, 1.f));
	}
	Narrate(0, NowCard);''')
sub(W, '	// cinematic bars and captions (dream and endings)\n', '''	WakeBlur = T->ConstructWidget<UBackgroundBlur>();
	Fill(Root, WakeBlur);
	Visible(WakeBlur, false);

	// cinematic bars and captions (dream and endings)
''')
sub(W, '#include "TSAudio.h"\n', '#include "TSAudio.h"\n#include "Components/BackgroundBlur.h"\n')
# ---- footsteps a bit louder, never the same one twice
sub(P, 'FString::Printf(TEXT("SW_Step%d"), FMath::RandRange(1, 6)), 0.55f', 'FString::Printf(TEXT("SW_Step%d"), LastStep = (LastStep + FMath::RandRange(1, 5)) % 6 + 1 - 1), 0.9f') if False else None
sub(P, '*FString::Printf(TEXT("SW_Step%d"), FMath::RandRange(1, 6)), 0.55f', '*FString::Printf(TEXT("SW_Step%d"), 1 + (LastStep = (LastStep + FMath::RandRange(1, 5)) % 6)), 0.9f')
sub(P, '		// footsteps\n' if False else '	// footsteps\n', '	// footsteps\n	static int32 LastStep = 0;\n')
print('patched')
