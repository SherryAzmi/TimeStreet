import io
S = 'C:/ohq/unreal/Shahrat/Source/Shahrat/'
def patch(f, subs):
    p = S + f; raw = open(p, 'rb').read(); crlf = b'\r\n' in raw
    t = raw.decode('utf8').replace('\r\n', '\n')
    for a, b in subs:
        assert t.count(a) == 1, (f, t.count(a), a[:90])
        t = t.replace(a, b)
    out[p] = (t.replace('\n', '\r\n') if crlf else t).encode('utf8')
out = {}
def between(f, a, b):
    t = open(S + f, 'rb').read().decode('utf8').replace('\r\n', '\n'); i = t.index(a); return t[i:t.index(b, i)]

# ------------------------------------------------ widgets
patch('TSWidgets.h', [
('''	/** Words appear letter by letter, with a key click. */
	struct FTyped { FString Full; double Since = 0.0; int32 Shown = 0; };
	FTyped Typed[5];
	void Type(int32 Index, UTextBlock* Block, const FString& Full);
	double LastClick = 0.0;
''', '''	/** Film text: the old line fades out, then the new one fades in. */
	struct FFade { FString Shown; float A = 0.f; };
	static bool StepFade(FFade& F, const FString& Want, float DT, float In = 0.45f, float Out = 0.25f);
	FFade SubFade, CardFade, ChoiceFade, CenterFade, BannerFade;
	/** Story cards show one line at a time, each for as long as it is being read. */
	FString CardKey;
	int32 CardIdx = 0;
	double CardSince = 0.0;
	float CardAlpha = 0.f, BarsAlpha = 0.f, GameAlpha = 0.f;
	bool bBarsWanted = false, bGameWanted = false;
	bool LineBusy(const FString& Line) const;
	void TickText(float DT);
	UPROPERTY() UWidget* SubRow = nullptr;
	UPROPERTY() UTextBlock* SubName = nullptr;
	UPROPERTY() UBorder* BarTop = nullptr;
	UPROPERTY() UBorder* BarBottom = nullptr;
'''),
('struct FVoiceLine { int32 Channel; class USoundBase* Sound; };', 'struct FVoiceLine { int32 Channel; class USoundBase* Sound; FString Text; };\n	FString VoiceText;'),
('	double MessageSince = 0.0;\n', ''),
])
ty = between('TSWidgets.cpp', 'void UTSHUDWidget::Type(', 'void UTSHUDWidget::Narrate(')
patch('TSWidgets.cpp', [
(ty, '''bool UTSHUDWidget::StepFade(FFade& F, const FString& Want, float DT, float In, float Out)
{
	if (F.Shown != Want)
	{
		F.A = F.Shown.IsEmpty() ? 0.f : F.A - DT / Out;
		if (F.A > 0.f) return false;
		F.A = 0.f; F.Shown = Want;
		return true;
	}
	if (!F.Shown.IsEmpty()) F.A = FMath::Min(1.f, F.A + DT / In);
	return false;
}

bool UTSHUDWidget::LineBusy(const FString& Line) const
{
	if (Voice && Voice->IsPlaying() && VoiceText == Line) return true;
	return VoiceQueue.ContainsByPredicate([&Line](const FVoiceLine& V) { return V.Text == Line; });
}

void UTSHUDWidget::TickText(float DT)
{
	DT = FMath::Min(DT, 0.05f);   // a loading hitch must not eat a fade
	const double Now = FPlatformTime::Seconds();
	auto Ease = [](float A) { return FMath::SmoothStep(0.f, 1.f, A); };

	// ---- story cards: black, one quiet line at a time
	TArray<FString> Lines;
	NowCard.ParseIntoArray(Lines, TEXT("\\n"), true);
	if (Lines.Num() == 0) { CardKey.Empty(); CardIdx = 0; }
	else
	{
		if (!NowCard.StartsWith(CardKey)) { CardIdx = 0; CardSince = Now; }
		CardKey = NowCard;
		if (CardIdx + 1 < Lines.Num() && CardFade.Shown == Lines[CardIdx] && Now - CardSince > 2.4 && !LineBusy(Lines[CardIdx])) ++CardIdx;
	}
	if (StepFade(CardFade, Lines.IsValidIndex(CardIdx) ? Lines[CardIdx] : FString(), DT, 0.9f, 0.45f))
	{
		CardSince = Now;
		CardText->SetText(FText::FromString(CardFade.Shown));
	}
	CardText->SetRenderOpacity(Ease(CardFade.A));
	CardText->SetRenderScale(FVector2D(1.f + 0.004f * FMath::Min(float(Now - CardSince), 8.f)));   // the slow push of a film title
	const bool bCard = Lines.Num() > 0;
	if (bCard && GetWorld() && GetWorld()->GetTimeSeconds() < 3.f) CardAlpha = 1.f;                  // the game opens on black
	CardAlpha = FMath::FInterpConstantTo(CardAlpha, bCard ? 1.f : 0.f, DT, 1.8f);
	CardPanel->SetRenderOpacity(Ease(CardAlpha));
	Visible(CardPanel, CardAlpha > 0.f);

	// ---- the black bars slide in and out
	BarsAlpha = FMath::FInterpConstantTo(BarsAlpha, bBarsWanted ? 1.f : 0.f, DT, 1.1f);
	BarTop->SetRenderScale(FVector2D(1.f, Ease(BarsAlpha)));
	BarBottom->SetRenderScale(FVector2D(1.f, Ease(BarsAlpha)));
	Visible(Cinematic, BarsAlpha > 0.f);
	// ---- the clock and hints only come back once the bars are nearly gone
	GameAlpha = FMath::FInterpConstantTo(GameAlpha, bGameWanted && BarsAlpha < 0.35f ? 1.f : 0.f, DT, 2.2f);
	Gameplay->SetRenderOpacity(Ease(GameAlpha));
	Visible(Gameplay, GameAlpha > 0.f);

	// ---- subtitles: who speaks, then what is said
	FString Said = NowTalk, Choices;
	const int32 Cut = NowTalk.Find(TEXT("\\n\\n["));
	if (Cut != INDEX_NONE)
	{
		Said = NowTalk.Left(Cut);
		Choices = NowTalk.Mid(Cut + 2).Replace(TEXT("[1]"), TEXT("1 ")).Replace(TEXT("[2]"), TEXT("2 ")).Replace(TEXT("\\n"), TEXT("\\n\\n"));
	}
	if (!NowCaption.IsEmpty()) Said = NowCaption;
	if (StepFade(SubFade, Said, DT, 0.3f, 0.18f))
	{
		FString Name, Body = SubFade.Shown;
		if (Body.RemoveFromStart(TEXT("Dad: "))) Name = TEXT("DAD");
		else if (Body.RemoveFromStart(TEXT("You: "))) Name = TEXT("YOU");
		if (!Name.IsEmpty()) Body = Body.TrimQuotes();
		SubName->SetText(FText::FromString(Name));
		Visible(SubName, !Name.IsEmpty());
		FSlateFontInfo Font = Caption->GetFont();
		Font.TypefaceFontName = Name.IsEmpty() ? FName(TEXT("Italic")) : FName(TEXT("Regular"));   // the storyteller is in italics
		Caption->SetFont(Font);
		Caption->SetText(FText::FromString(Body));
	}
	SubRow->SetRenderOpacity(Ease(SubFade.A));
	Visible(SubRow, SubFade.A > 0.f);
	if (StepFade(ChoiceFade, Choices, DT, 0.5f, 0.2f)) TalkLabel->SetText(FText::FromString(ChoiceFade.Shown));
	TalkPanel->SetRenderOpacity(Ease(ChoiceFade.A));
	Visible(TalkPanel, ChoiceFade.A > 0.f);

	// ---- quiet titles in the middle of the picture
	if (StepFade(CenterFade, LastMessage, DT, 0.9f, 0.4f)) Center->SetText(FText::FromString(CenterFade.Shown));
	Center->SetRenderOpacity(Ease(CenterFade.A));
	Visible(Center, CenterFade.A > 0.f);
	if (StepFade(BannerFade, NowBanner, DT, 0.7f, 0.5f)) Banner->SetText(FText::FromString(BannerFade.Shown));
	Banner->SetRenderOpacity(Ease(BannerFade.A));
	Visible(Banner, BannerFade.A > 0.f);
}

'''),
('	TArray<USoundBase*> Fresh;\n', '	TArray<FVoiceLine> Fresh;\n'),
('			Fresh.Add(S);', '			Fresh.Add({ Channel, S, L });'),
('	for (USoundBase* S : Fresh) VoiceQueue.Add({ Channel, S });\n', '	VoiceQueue.Append(Fresh);\n'),
('''	Type(0, CardText, NowCard);
	Type(1, Caption, NowCaption);
	Type(2, TalkLabel, NowTalk);
	Type(3, Center, Center && Center->IsVisible() ? LastMessage : FString());
	Type(4, Banner, NowBanner);
''', ''),
('	Narrate(3, Center && Center->IsVisible() ? LastMessage : FString());\n', '	Narrate(3, LastMessage);\n	TickText(DT);\n'),
('		VoiceChannel = VoiceQueue[0].Channel;\n', '		VoiceChannel = VoiceQueue[0].Channel;\n		VoiceText = VoiceQueue[0].Text;\n'),
('void UTSHUDWidget::ShowGameplay(bool bShow) { Visible(Gameplay, bShow); }', 'void UTSHUDWidget::ShowGameplay(bool bShow) { bGameWanted = bShow; }'),
('''	const FString T = InText.ToString();
	NowTalk = T;
	Visible(TalkPanel, !InText.IsEmpty());
''', '	NowTalk = InText.ToString();\n'),
('''	if (InText.IsEmpty()) Banner->SetText(InText);
	NowBanner = InText.ToString();
	Banner->SetColorAndOpacity(FSlateColor(bDanger ? FLinearColor(1.f, 0.05f, 0.03f) : Warm));
	Visible(Banner, !InText.IsEmpty());
''', '''	NowBanner = InText.ToString();
	if (!InText.IsEmpty()) Banner->SetColorAndOpacity(FSlateColor(bDanger ? FLinearColor(0.85f, 0.12f, 0.09f) : FLinearColor(0.95f, 0.9f, 0.8f)));
'''),
('''	const FString S = InText.ToString();
	NowCard = S;
	Visible(CardPanel, !InText.IsEmpty());
''', '	NowCard = InText.ToString();\n'),
('''	Center->SetColorAndOpacity(FSlateColor(bFail ? FLinearColor(1.f, 0.06f, 0.04f) : FLinearColor::White));
	const FString S = Message.ToString();
	if (S != LastMessage) { LastMessage = S; MessageSince = FPlatformTime::Seconds(); }
	Visible(Center, !S.IsEmpty());
	Center->SetRenderOpacity(FMath::Clamp(float(FPlatformTime::Seconds() - MessageSince) / 0.6f, 0.f, 1.f));
''', '''	LastMessage = Message.ToString();
	if (!LastMessage.IsEmpty()) Center->SetColorAndOpacity(FSlateColor(bFail ? FLinearColor(0.85f, 0.12f, 0.09f) : FLinearColor(0.92f, 0.92f, 0.9f)));
'''),
('''	Visible(Cinematic, bOn);
	NowCaption = InCaption.ToString();
	Visible(SkipRow, bOn && bShowSkip);
	// gentle pulse so the prompt is noticed
	const float Pulse = 0.78f + 0.22f * FMath::Sin(FPlatformTime::Seconds() * 4.0);
	if (SkipKeyA) SkipKeyA->SetRenderOpacity(Pulse);
	if (SkipKeyB) SkipKeyB->SetRenderOpacity(Pulse);
''', '''	bBarsWanted = bOn;
	NowCaption = InCaption.ToString();
	Visible(SkipRow, bOn && bShowSkip);
'''),
# layout
('''	Center = MakeText(T, FText::GetEmpty(), 30);
	Place(Gameplay, Center, FVector2D(0.5f, 0.4f)''', '''	Center = MakeText(T, FText::GetEmpty(), 27);
	FilmFont(Center, TEXT("Light"), 40);
	Place(Root, Center, FVector2D(0.5f, 0.42f)'''),
('	CardText = MakeText(T, FText::GetEmpty(), 36);\n', '	CardText = MakeText(T, FText::GetEmpty(), 30, FLinearColor(0.88f, 0.87f, 0.84f));\n	FilmFont(CardText, TEXT("Light"), 60);\n'),
('''	UBorder* Top = T->ConstructWidget<UBorder>();
''', '''	UBorder* Top = BarTop = T->ConstructWidget<UBorder>();
	Top->SetRenderTransformPivot(FVector2D(0.5f, 0.f));
'''),
('''	UBorder* Bottom = T->ConstructWidget<UBorder>();
''', '''	UBorder* Bottom = BarBottom = T->ConstructWidget<UBorder>();
	Bottom->SetRenderTransformPivot(FVector2D(0.5f, 1.f));
'''),
('''	Caption = MakeText(T, FText::GetEmpty(), 24);
	Place(Cinematic, Caption, FVector2D(0.5f, 0.84f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
''', '''	// subtitles: small, low, no box; the speaker's name in a soft colour
	UHorizontalBox* Sub = T->ConstructWidget<UHorizontalBox>();
	SubName = MakeText(T, FText::GetEmpty(), 19, FLinearColor(0.95f, 0.68f, 0.32f));
	FilmFont(SubName, TEXT("Bold"), 60);
	UHorizontalBoxSlot* SN = Sub->AddChildToHorizontalBox(SubName);
	SN->SetPadding(FMargin(0, 1, 14, 0));
	SN->SetVerticalAlignment(VAlign_Top);
	Caption = MakeText(T, FText::GetEmpty(), 20, FLinearColor(0.95f, 0.95f, 0.93f));
	Caption->SetWrapTextAt(900.f);
	Sub->AddChildToHorizontalBox(Caption)->SetVerticalAlignment(VAlign_Top);
	SubRow = Sub;
	Place(Root, Sub, FVector2D(0.5f, 0.88f), FVector2D(0.5f, 1.f), FVector2D::ZeroVector);
'''),
('	SkipRow = SkipBox;\n', '	SkipRow = SkipBox;\n	SkipBox->SetRenderOpacity(0.4f);\n	SkipBox->SetRenderTransformPivot(FVector2D(1.f, 0.5f));\n	SkipBox->SetRenderScale(FVector2D(0.75f));\n'),
('''	TalkPanel = MakePanel(T, PanelColor, 14.f, FMargin(30, 20));''', '''	TalkPanel = MakePanel(T, FLinearColor(0.f, 0.f, 0.f, 0.35f), 4.f, FMargin(28, 18));'''),
('''	TalkWidth->SetWidthOverride(720.f);
	TalkLabel = MakeText(T, FText::GetEmpty(), 22);
''', '''	TalkWidth->SetWidthOverride(560.f);
	TalkLabel = MakeText(T, FText::GetEmpty(), 19);
'''),
('	Place(Root, TalkPanel, FVector2D(0.5f, 0.78f), FVector2D(0.5f, 0.5f)', '	Place(Root, TalkPanel, FVector2D(0.5f, 0.8f), FVector2D(0.5f, 1.f)'),
('	Banner = MakeText(T, FText::GetEmpty(), 52, Warm);\n', '	Banner = MakeText(T, FText::GetEmpty(), 34);\n	FilmFont(Banner, TEXT("Light"), 80);\n'),
('''	UBorder* MakePanel(UWidgetTree* Tree''', '''	/** Thin, widely spaced letters, like film titles. */
	void FilmFont(UTextBlock* W, const TCHAR* Face, int32 Spacing)
	{
		FSlateFontInfo Font = W->GetFont();
		Font.TypefaceFontName = Face;
		Font.LetterSpacing = Spacing;
		W->SetFont(Font);
	}

	UBorder* MakePanel(UWidgetTree* Tree'''),
])

# ------------------------------------------------ HUD
patch('TSHUD.cpp', [
('''	CreateMenu();
	SetCursor(false);
}

void ATSHUD::SetCursor''', '''	CreateMenu();
	SetCursor(false);
	// the opening starts on black, not on a glimpse of the room
	for (TActorIterator<ATSDreamDirector> It(GetWorld()); It; ++It)
	{
		const ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
		if (GM && GM->bAutoStartRound && PlayerOwner->PlayerCameraManager) PlayerOwner->PlayerCameraManager->StartCameraFade(1.f, 1.f, 0.01f, FLinearColor::Black, false, true);
		break;
	}
}

void ATSHUD::SetCursor'''),
('	HUDWidget->SetBanner(FText::GetEmpty(), false);\n\n', '	HUDWidget->SetBanner(FText::GetEmpty(), false);\n	HUDWidget->SetCenterMessage(FText::GetEmpty());\n\n'),
('''		// on later attempts the new hint is already shown during the dream
		HUDWidget->ShowGameplay(false);
		HUDWidget->SetDreamHint((Card.IsEmpty() && GI && GI->AttemptsUsed > 0) ? GM->GetCurrentHint() : FText::GetEmpty());
''', '''		HUDWidget->ShowGameplay(false);
		HUDWidget->SetDreamHint(FText::GetEmpty());   // nothing but the story; the hint comes with the round
'''),
('''	HUDWidget->SetCinematic(false, FText::GetEmpty(), false);
	HUDWidget->ShowGameplay(Eye < 0.f || Eye >= 1.f);   // no clock over closed eyes
''', '''	// waking up, talking to Dad and everything after a save play as film: bars, no clock
	const ATSPlayerCharacter* Me = Cast<ATSPlayerCharacter>(GetOwningPawn());
	bool bFilm = Me && Me->IsWaking();
	for (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { bFilm |= It->HasSaved() || It->IsTalking(); break; }
	HUDWidget->SetCinematic(bFilm, FText::GetEmpty(), false);
	HUDWidget->ShowGameplay(!bFilm && (Eye < 0.f || Eye >= 1.f));   // no clock over closed eyes
'''),
('#include "TSAudio.h"\n', '#include "TSAudio.h"\n#include "Camera/PlayerCameraManager.h"\n'),
])

# ------------------------------------------------ player: wake up in the bed, or glide into his eyes
patch('TSPlayerCharacter.h', [
('	void BeginWake(bool bStartRoundAfter);\n', '''	void BeginWake(bool bStartRoundAfter);
	/** The film camera drifts from behind him into his eyes; then the player has control and the round starts. */
	void BeginGlide(float Seconds);
	bool IsWaking() const { return bWaking || GlideLeft > 0.f; }
'''),
('	float WakeT = 0.f;\n', '	float WakeT = 0.f;\n	float GlideLeft = 0.f;\n'),
])
patch('TSPlayerCharacter.cpp', [
('#include "Camera/CameraComponent.h"\n', '#include "Camera/CameraComponent.h"\n#include "Camera/CameraActor.h"\n'),
('	Camera->SetRelativeLocation(FVector(0, 0, -40.f));\n	TSAudio::TwoD(this, TEXT("SW_Breath"), 0.9f);\n}\n', '''	Camera->SetRelativeLocation(InBed);
	TSAudio::TwoD(this, TEXT("SW_Breath"), 0.9f);
}

void ATSPlayerCharacter::BeginGlide(float Seconds)
{
	APlayerController* PC = Cast<APlayerController>(GetController());
	const FRotator Look = PC ? PC->GetControlRotation() : FRotator::ZeroRotator;
	const FVector Eyes = GetActorLocation() + FVector(0, 0, 64.f);
	const FVector From = Eyes - Look.Vector() * 260.f + FRotationMatrix(Look).GetUnitAxis(EAxis::Y) * -70.f + FVector(0, 0, 55.f);
	ACameraActor* Cam = PC ? GetWorld()->SpawnActor<ACameraActor>(From, (Eyes + Look.Vector() * 500.f - From).Rotation()) : nullptr;
	if (!Cam)
	{
		bLocked = false;
		if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->StartRound();
		return;
	}
	Cam->GetCameraComponent()->bConstrainAspectRatio = false;
	Cam->SetLifeSpan(Seconds + 1.f);
	PC->SetViewTarget(Cam);
	PC->SetViewTargetWithBlend(this, Seconds, VTBlend_EaseInOut, 2.f);
	if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.1f, FLinearColor::Black);
	bLocked = true; GlideLeft = Seconds;
}
'''),
('''ATSPlayerCharacter::ATSPlayerCharacter()
''', '''namespace
{
	// lying on the pillow of the bed at his right side, then sitting up in it, seen from where he will stand
	const FVector InBed(-95.f, 140.f, -14.f), SatUp(-50.f, 135.f, 34.f), Standing(0.f, 0.f, 64.f);
}

ATSPlayerCharacter::ATSPlayerCharacter()
'''),
('''	if (bWaking)
	{
''', '''	if (GlideLeft > 0.f)
	{
		GlideLeft -= DT;
		if (GlideLeft <= 0.f)
		{
			bLocked = false;
			ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>();
			if (GM && GM->GetRoundState() != ETSRoundState::Running) GM->StartRound();
		}
		return;
	}
	if (bWaking)
	{
'''),
('''		const float A = FMath::Clamp((WakeT - 1.8f) / 1.3f, 0.f, 1.f); // open the eyes, then sit up
		const float S = FMath::SmoothStep(0.f, 1.f, A);
		Camera->SetRelativeLocation(FVector(0, 0, FMath::Lerp(-40.f, 64.f, S)));
		FRotator R = PC->GetControlRotation(); R.Pitch = FMath::Lerp(75.f, 0.f, S); PC->SetControlRotation(R);
''', '''		// open the eyes, sit up in the bed, then get out of it: one unbroken move into the player's own view
		const float Sit = FMath::SmoothStep(0.f, 1.f, FMath::Clamp((WakeT - 1.7f) / 1.3f, 0.f, 1.f));
		const float A = FMath::Clamp((WakeT - 2.7f) / 1.5f, 0.f, 1.f);
		const float S = FMath::SmoothStep(0.f, 1.f, A);
		Camera->SetRelativeLocation(FMath::Lerp(FMath::Lerp(InBed, SatUp, Sit), Standing, S));
		FRotator R = PC->GetControlRotation(); R.Pitch = FMath::Lerp(72.f, 0.f, Sit) - 9.f * FMath::Sin(PI * S); PC->SetControlRotation(R);
'''),
])

# ------------------------------------------------ dream
patch('TSDreamDirector.cpp', [
('''	P->SetInputLocked(false);
	if (PC->PlayerCameraManager) PC->PlayerCameraManager->StopCameraFade();
	TSAudio::EyesOpenAt = FPlatformTime::Seconds();
	if (ATSGameMode* GM = GetWorld()->GetAuthGameMode<ATSGameMode>()) GM->StartRound();
''', '''	P->BeginGlide(2.6f);
'''),
('''		if (APawn* P = PC->GetPawn()) PC->SetViewTargetWithBlend(P, 0.f);
		if (ATSPlayerCharacter* TP''', '''		if (PC->PlayerCameraManager) PC->PlayerCameraManager->StopCameraFade();
		if (APawn* P = PC->GetPawn()) PC->SetViewTargetWithBlend(P, 0.f);
		if (ATSPlayerCharacter* TP'''),
])

# ------------------------------------------------ round restart
patch('TSGameMode.cpp', [
('''			if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) { Fx->Fringe(6.f, 2.f); Fx->Flash(FLinearColor(0.6f, 0.7f, 1.3f), 2.f); }
''', '''			if (ATSScreenFx* Fx = ATSScreenFx::Get(this)) Fx->Fringe(6.f, 2.f);
			// fade to black here; the next morning opens on black too
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
				if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.9f, FLinearColor::Black, false, true);
'''),
('#include "TimerManager.h"\n', '#include "TimerManager.h"\n#include "Camera/PlayerCameraManager.h"\n#include "GameFramework/PlayerController.h"\n'),
])

# ------------------------------------------------ scenes in the street
patch('TSScenarioDirector.h', [('	void TickCut(float DT);\n', '	void TickCut(float DT);\n	/** Nobody else is in the road while a film camera is watching it. */\n	void ClearTheRoad();\n')])
patch('TSScenarioDirector.cpp', [
('PC->SetViewTargetWithBlend(PhoneCam, 0.3f); }', 'PC->SetViewTargetWithBlend(PhoneCam, 0.f); ClearTheRoad(); }'),
('PC->SetViewTargetWithBlend(HitCam, 0.8f, VTBlend_EaseInOut, 2.f); }', 'PC->SetViewTargetWithBlend(HitCam, 0.f); ClearTheRoad(); }'),
('PC->SetViewTargetWithBlend(CutCam, 0.35f); }', 'PC->SetViewTargetWithBlend(CutCam, 0.9f, VTBlend_EaseInOut, 2.f); }'),
('			bLightChanged = true;\n', '			bLightChanged = true;\n			ClearTheRoad();\n'),
('		if (!bLightChanged && CutT >= 0.6f)', '		if (!bLightChanged && CutT >= 1.f)'),
('PC->SetViewTargetWithBlend(P, 0.35f); }\n	if (CutCam) { CutCam->Destroy(); CutCam = nullptr; }', 'PC->SetViewTargetWithBlend(P, 1.3f, VTBlend_EaseInOut, 2.f); }\n	if (CutCam) { CutCam->SetLifeSpan(2.f); CutCam = nullptr; }   // it has to stay while the view glides back'),
('FText ATSScenarioDirector::GetCutCaption() const\n', '''void ATSScenarioDirector::ClearTheRoad()
{
	for (TActorIterator<ATSStoryCharacter> It(GetWorld()); It; ++It)
		if (*It != Father) It->FinishCrossing();
}

FText ATSScenarioDirector::GetCutCaption() const
'''),
])
patch('TSStoryCharacter.h', [
('	UFUNCTION(BlueprintCallable) void StopMoving();\n', '	UFUNCTION(BlueprintCallable) void StopMoving();\n	/** Already on the other side (used at a film cut). */\n	void FinishCrossing();\n'),
('	bool bCrossReverse = false;\n', '	bool bCrossReverse = false;\n	float SideStep = 0.f, SideSign = 1.f;\n'),
])
patch('TSStoryCharacter.cpp', [
('#include "TSAudio.h"\n', '#include "TSAudio.h"\n#include "Camera/CameraActor.h"\n#include "Camera/PlayerCameraManager.h"\n#include "GameFramework/PlayerController.h"\n#include "Kismet/GameplayStatics.h"\n'),
('	if (S == ETSLightState::CarRed && CrossingPath && State == ETSCharState::Idle)\n	{\n', '''	if (S == ETSLightState::CarRed && CrossingPath && State == ETSCharState::Idle)
	{
		// nobody starts to cross while a film camera is up: the path runs right past some of them
		const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
		if (PC && PC->GetViewTarget() && PC->GetViewTarget()->IsA<ACameraActor>()) return;
'''),
('void ATSStoryCharacter::WalkTo(FVector Point)\n', '''void ATSStoryCharacter::FinishCrossing()
{
	if (!CurPath || !CurPath->Spline || State != ETSCharState::Walking) return;
	SideStep = 0.f;
	SetActorLocation(CurPath->Spline->GetLocationAtDistanceAlongSpline(Dir > 0.f ? CurPath->Spline->GetSplineLength() : 0.f, ESplineCoordinateSpace::World) + FVector(0, 0, Capsule->GetScaledCapsuleHalfHeight()));
	StopMoving();
}

void ATSStoryCharacter::WalkTo(FVector Point)
'''),
('''		SetActorLocationAndRotation(Loc, FRotator(0, Fwd.Rotation().Yaw, 0));
		if (bEnd)
''', '''		float Yaw = Fwd.Rotation().Yaw;
		if (CurPath == CrossingPath)
		{
			// walk around the player instead of through the camera
			float Want = 0.f;
			const APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			const FVector Side = FVector(-Fwd.Y, Fwd.X, 0.f).GetSafeNormal();
			if (PC && PC->PlayerCameraManager)
			{
				constexpr float Room = 150.f, Notice = 330.f;
				const FVector Rel = Loc - PC->PlayerCameraManager->GetCameraLocation();
				const float Along = FMath::Abs(FVector::DotProduct(Rel, Fwd.GetSafeNormal2D())), Across = FVector::DotProduct(Rel, Side);
				if (FMath::Abs(SideStep) < 1.f) SideSign = Across >= 0.f ? 1.f : -1.f;
				const float Near = 1.f - FMath::SmoothStep(Room, Notice, Along);
				Want = SideSign * FMath::Max(0.f, Room - SideSign * Across) * Near;
			}
			const float Before = SideStep;
			SideStep = FMath::FInterpConstantTo(SideStep, Want, DT, 130.f);
			Loc += Side * SideStep;
			if (DT > KINDA_SMALL_NUMBER) Yaw += FMath::RadiansToDegrees(FMath::Atan2((SideStep - Before) / DT, WalkSpeed));
			Yaw = FMath::RInterpTo(GetActorRotation(), FRotator(0, Yaw, 0), DT, 7.f).Yaw;
		}
		SetActorLocationAndRotation(Loc, FRotator(0, Yaw, 0));
		if (bEnd)
'''),
])

# ------------------------------------------------ ending: every part fades out as well as in
patch('TSEndingDirector.h', [('	float Total = 0.f;\n', '	float Total = 0.f;\n	int32 FadedShot = -1;\n	/** Seconds of fade to black at the end of each part (and before the first one). */\n	static constexpr float FadeOut = 0.9f;\n')])
patch('TSEndingDirector.cpp', [
('''	PC->SetViewTargetWithBlend(Cam, 0.f);
	T = 0.f;
	bPlaying = true;
	EnterShot(0);
''', '''	// the street fades to black first; the first scene opens from there
	if (PC->PlayerCameraManager) PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeOut, FLinearColor::Black, false, true);
	T = -FadeOut;
	bPlaying = true;
'''),
('''FText ATSEndingDirector::GetCaption() const
{
''', '''FText ATSEndingDirector::GetCaption() const
{
	if (T < 0.f) return FText::GetEmpty();
'''),
('''	float Now = 0.f;
	const int32 Cur = CurrentShot(Now);
	if (!(Shots.IsValidIndex(Cur) && (1.f - Now) * Shots[Cur].Duration <= DT && TSAudio::Speaking())) T += DT;
''', '''	if (T < 0.f)
	{
		T += DT;
		if (T < 0.f) return;
		T = 0.f;
		if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0)) PC->SetViewTargetWithBlend(Cam, 0.f);
	}
	float Now = 0.f;
	const int32 Cur = CurrentShot(Now);
	const float Left = Shots.IsValidIndex(Cur) ? (1.f - Now) * Shots[Cur].Duration : 0.f;
	if (!(Left <= FadeOut + DT && FadedShot != Cur && TSAudio::Speaking()))
	{
		T += DT;
		if (Left <= FadeOut + DT && FadedShot != Cur)
		{
			FadedShot = Cur;
			APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
			if (PC && PC->PlayerCameraManager && Shots.IsValidIndex(Cur) && Shots[Cur].Scene != EScene::Card)
				PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, FadeOut, FLinearColor::Black, false, true);
		}
	}
'''),
('''		&& A * Shots[I].Duration > 4.f && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 3.4)
		T += (1.f - A) * Shots[I].Duration + 0.01f;
''', '''		&& A * Shots[I].Duration > 4.f && FPlatformTime::Seconds() - TSAudio::SpeakingUntil > 3.4)
		T += FMath::Max(0.f, (1.f - A) * Shots[I].Duration - FadeOut);   // straight to this part's fade
'''),
])
for p, d in out.items(): open(p, 'wb').write(d)
print('patched', len(out))
