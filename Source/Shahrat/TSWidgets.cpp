#include "TSWidgets.h"
#include "TSAudio.h"
#include "Components/BackgroundBlur.h"
#include "TSHUD.h"
#include "TSGameInstance.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/Slider.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Engine.h"
#include "GameFramework/GameUserSettings.h"
#include "Styling/SlateBrush.h"
#include "Misc/SecureHash.h"

#define LOCTEXT_NAMESPACE "TimeStreet"

namespace
{
	const FLinearColor Warm(1.f, 0.72f, 0.28f, 1.f);
	const FLinearColor PanelColor(0.022f, 0.013f, 0.007f, 0.84f);
	const FLinearColor Cream(0.93f, 0.76f, 0.48f, 1.f);

	UTextBlock* MakeText(UWidgetTree* Tree, const FText& T, int32 Size, FLinearColor Color = FLinearColor(0.93f, 0.76f, 0.48f, 1.f))
	{
		UTextBlock* W = Tree->ConstructWidget<UTextBlock>();
		FSlateFontInfo Font = W->GetFont();
		Font.Size = Size;
		Font.TypefaceFontName = FName(TEXT("Light"));
		Font.LetterSpacing = 40;
		Font.OutlineSettings.OutlineSize = 1;
		Font.OutlineSettings.OutlineColor = FLinearColor(0.f, 0.f, 0.f, 0.55f);
		W->SetFont(Font);
		W->SetText(T);
		W->SetColorAndOpacity(FSlateColor(Color));
		W->SetShadowOffset(FVector2D(1.5f, 1.5f));
		W->SetShadowColorAndOpacity(FLinearColor(0, 0, 0, 0.75f));
		W->SetJustification(ETextJustify::Center);
		return W;
	}

	/** Thin, widely spaced letters, like film titles. */
	void FilmFont(UTextBlock* W, const TCHAR* Face, int32 Spacing)
	{
		FSlateFontInfo Font = W->GetFont();
		Font.TypefaceFontName = Face;
		Font.LetterSpacing = Spacing;
		W->SetFont(Font);
	}

	UBorder* MakePanel(UWidgetTree* Tree, FLinearColor Color, float Radius, FMargin Padding)
	{
		UBorder* B = Tree->ConstructWidget<UBorder>();
		FSlateBrush Brush;
		Brush.DrawAs = ESlateBrushDrawType::RoundedBox;
		Brush.TintColor = FSlateColor(FLinearColor::White);
		Brush.OutlineSettings.CornerRadii = FVector4(Radius, Radius, Radius, Radius);
		Brush.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		Brush.OutlineSettings.Width = 1.f;
		Brush.OutlineSettings.Color = FSlateColor(FLinearColor(0.75f, 0.42f, 0.1f, 0.35f));
		B->SetBrush(Brush);
		B->SetBrushColor(Color);
		B->SetPadding(Padding);
		return B;
	}

	/** Anchor a child at a point of the screen. Anchor and Align are 0..1. */
	UCanvasPanelSlot* Place(UCanvasPanel* P, UWidget* W, FVector2D Anchor, FVector2D Align, FVector2D Pos)
	{
		UCanvasPanelSlot* S = P->AddChildToCanvas(W);
		S->SetAnchors(FAnchors(Anchor.X, Anchor.Y));
		S->SetAlignment(Align);
		S->SetPosition(Pos);
		S->SetAutoSize(true);
		return S;
	}

	UCanvasPanelSlot* Fill(UCanvasPanel* P, UWidget* W, FAnchors Anchors = FAnchors(0, 0, 1, 1))
	{
		UCanvasPanelSlot* S = P->AddChildToCanvas(W);
		S->SetAnchors(Anchors);
		S->SetOffsets(FMargin(0));
		return S;
	}

	void Visible(UWidget* W, bool b)
	{
		if (W) W->SetVisibility(b ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
}

// ---------------------------------------------------------------- HUD

TSharedRef<SWidget> UTSHUDWidget::RebuildWidget()
{
	if (!Root) Build();
	return Super::RebuildWidget();
}

void UTSHUDWidget::Build()
{
	UWidgetTree* T = WidgetTree;
	Root = T->ConstructWidget<UCanvasPanel>();
	T->RootWidget = Root;
	Gameplay = T->ConstructWidget<UCanvasPanel>();
	Fill(Root, Gameplay);

	// clock
	UBorder* ClockPanel = MakePanel(T, FLinearColor(0.f, 0.f, 0.f, 0.f), 0.f, FMargin(30, 4));
	Clock = MakeText(T, FText::FromString(TEXT("1:00")), 40);
	ClockPanel->SetContent(Clock);
	Place(Gameplay, ClockPanel, FVector2D(0.5f, 0), FVector2D(0.5f, 0), FVector2D(0, 14));
	USizeBox* LineBox = T->ConstructWidget<USizeBox>();
	LineBox->SetWidthOverride(180.f);
	LineBox->SetHeightOverride(2.f);
	TimeLine = T->ConstructWidget<UBorder>();
	LineBox->SetContent(TimeLine);
	Place(Gameplay, LineBox, FVector2D(0.5f, 0), FVector2D(0.5f, 0), FVector2D(0, 78));

	Attempt = MakeText(T, FText::GetEmpty(), 18);
	Place(Gameplay, Attempt, FVector2D(0, 0), FVector2D(0, 0), FVector2D(28, 24));
	HintSmall = MakeText(T, FText::GetEmpty(), 13, Warm);
	HintSmall->SetJustification(ETextJustify::Left);
	Place(Gameplay, HintSmall, FVector2D(0, 0), FVector2D(0, 0), FVector2D(28, 96));

	// hint panel that slides in from the left
	HintPanel = MakePanel(T, PanelColor, 12.f, FMargin(22, 16));
	USizeBox* HintWidth = T->ConstructWidget<USizeBox>();
	HintWidth->SetWidthOverride(470.f);
	HintBig = MakeText(T, FText::GetEmpty(), 18, Warm);
	HintBig->SetJustification(ETextJustify::Left);
	HintBig->SetAutoWrapText(true);
	HintWidth->SetContent(HintBig);
	HintPanel->SetContent(HintWidth);
	Place(Gameplay, HintPanel, FVector2D(0, 0.2f), FVector2D(0, 0), FVector2D(-600, 0));

	// crosshair and prompt with a key icon
	Crosshair = MakePanel(T, FLinearColor(1, 1, 1, 0.6f), 3.f, FMargin(3));
	Place(Gameplay, Crosshair, FVector2D(0.5f, 0.5f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	UHorizontalBox* Row = T->ConstructWidget<UHorizontalBox>();
	KeyIcon = MakePanel(T, Cream, 4.f, FMargin(11, 1));
	UTextBlock* KeyText = MakeText(T, FText::FromString(TEXT("E")), 16, FLinearColor(0.03f, 0.03f, 0.03f));
	KeyText->SetShadowColorAndOpacity(FLinearColor::Transparent);
	KeyIcon->SetContent(KeyText);
	Row->AddChildToHorizontalBox(KeyIcon)->SetVerticalAlignment(VAlign_Center);
	PromptText = MakeText(T, FText::GetEmpty(), 17);
	UHorizontalBoxSlot* PS = Row->AddChildToHorizontalBox(PromptText);
	PS->SetPadding(FMargin(10, 0, 0, 0));
	PS->SetVerticalAlignment(VAlign_Center);
	PromptRow = Row;
	Place(Gameplay, Row, FVector2D(0.5f, 0.5f), FVector2D(0.5f, 0), FVector2D(0, 24));

	Center = MakeText(T, FText::GetEmpty(), 27);
	FilmFont(Center, TEXT("Light"), 40);
	Place(Root, Center, FVector2D(0.5f, 0.42f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	BigClock = MakeText(T, FText::FromString(TEXT("1:00")), 84);
	Place(Gameplay, BigClock, FVector2D(0.5f, 0.32f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);
	Tutorial = MakeText(T, LOCTEXT("Tutorial", "WASD to move, Shift to run, E to talk and use, 1 / 2 to answer"), 22);
	Place(Gameplay, Tutorial, FVector2D(0.5f, 0.85f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);

	// full-screen black story cards ("you fall asleep...", "you wake up...")
	CardPanel = T->ConstructWidget<UBorder>();
	CardPanel->SetBrushColor(FLinearColor::Black);
	CardPanel->SetHorizontalAlignment(HAlign_Center);
	CardPanel->SetVerticalAlignment(VAlign_Center);
	USizeBox* CardWidth = T->ConstructWidget<USizeBox>();
	CardWidth->SetWidthOverride(1100.f);
	CardText = MakeText(T, FText::GetEmpty(), 30, FLinearColor(0.88f, 0.87f, 0.84f));
	FilmFont(CardText, TEXT("Light"), 60);
	CardText->SetAutoWrapText(true);
	CardWidth->SetContent(CardText);
	CardPanel->SetContent(CardWidth);
	Fill(Root, CardPanel);

	WakeBlur = T->ConstructWidget<UBackgroundBlur>();
	Fill(Root, WakeBlur);
	Visible(WakeBlur, false);

	// cinematic bars and captions (dream and endings)
	Cinematic = T->ConstructWidget<UCanvasPanel>();
	Fill(Root, Cinematic);
	UBorder* Top = BarTop = T->ConstructWidget<UBorder>();
	Top->SetRenderTransformPivot(FVector2D(0.5f, 0.f));
	Top->SetBrushColor(FLinearColor::Black);
	Fill(Cinematic, Top, FAnchors(0, 0, 1, 0.1f));
	UBorder* Bottom = BarBottom = T->ConstructWidget<UBorder>();
	Bottom->SetRenderTransformPivot(FVector2D(0.5f, 1.f));
	Bottom->SetBrushColor(FLinearColor::Black);
	Fill(Cinematic, Bottom, FAnchors(0, 0.9f, 1, 1));
	// subtitles: small, low, no box; the speaker's name in a soft colour
	UHorizontalBox* Sub = T->ConstructWidget<UHorizontalBox>();
	SubName = MakeText(T, FText::GetEmpty(), 19, FLinearColor(0.95f, 0.68f, 0.32f));
	FilmFont(SubName, TEXT("Bold"), 60);
	UHorizontalBoxSlot* SN = Sub->AddChildToHorizontalBox(SubName);
	SN->SetPadding(FMargin(0, 1, 14, 0));
	SN->SetVerticalAlignment(VAlign_Top);
	Caption = MakeText(T, FText::GetEmpty(), 20, FLinearColor(0.95f, 0.86f, 0.66f));
	Caption->SetWrapTextAt(900.f);
	Sub->AddChildToHorizontalBox(Caption)->SetVerticalAlignment(VAlign_Top);
	SubRow = Sub;
	Place(Root, Sub, FVector2D(0.5f, 0.88f), FVector2D(0.5f, 1.f), FVector2D::ZeroVector);
	// the skip prompt: two key caps and a label, bottom right
	UHorizontalBox* SkipBox = T->ConstructWidget<UHorizontalBox>();
	auto KeyCap = [&](const TCHAR* Label) -> UBorder*
	{
		UBorder* Cap = MakePanel(T, Cream, 4.f, FMargin(14, 5, 14, 7));
		UTextBlock* KT = MakeText(T, FText::FromString(Label), 15, FLinearColor(0.04f, 0.04f, 0.05f));
		KT->SetShadowColorAndOpacity(FLinearColor::Transparent);
		Cap->SetContent(KT);
		return Cap;
	};
	SkipKeyA = KeyCap(TEXT("SPACE"));
	SkipKeyB = KeyCap(TEXT("ENTER"));
	UHorizontalBoxSlot* SA = SkipBox->AddChildToHorizontalBox(SkipKeyA);
	SA->SetVerticalAlignment(VAlign_Center);
	UTextBlock* Or = MakeText(T, LOCTEXT("SkipOr", "or"), 13, FLinearColor(1, 1, 1, 0.6f));
	UHorizontalBoxSlot* SO = SkipBox->AddChildToHorizontalBox(Or);
	SO->SetPadding(FMargin(8, 0));
	SO->SetVerticalAlignment(VAlign_Center);
	UHorizontalBoxSlot* SB = SkipBox->AddChildToHorizontalBox(SkipKeyB);
	SB->SetVerticalAlignment(VAlign_Center);
	UTextBlock* SkipLabel = MakeText(T, LOCTEXT("SkipLabel", "Skip"), 18);
	UHorizontalBoxSlot* SL = SkipBox->AddChildToHorizontalBox(SkipLabel);
	SL->SetPadding(FMargin(14, 0, 0, 0));
	SL->SetVerticalAlignment(VAlign_Center);
	SkipRow = SkipBox;
	SkipBox->SetRenderOpacity(0.4f);
	SkipBox->SetRenderTransformPivot(FVector2D(1.f, 0.5f));
	SkipBox->SetRenderScale(FVector2D(0.75f));
	Place(Cinematic, SkipBox, FVector2D(1, 0.95f), FVector2D(1, 0.5f), FVector2D(-34, 0));

	DreamCard = MakePanel(T, PanelColor, 12.f, FMargin(22, 14));
	DreamText = MakeText(T, FText::GetEmpty(), 17, Warm);
	DreamCard->SetContent(DreamText);
	Place(Root, DreamCard, FVector2D(0.5f, 0.14f), FVector2D(0.5f, 0), FVector2D::ZeroVector);

	TalkPanel = MakePanel(T, PanelColor, 4.f, FMargin(28, 18));
	USizeBox* TalkWidth = T->ConstructWidget<USizeBox>();
	TalkWidth->SetWidthOverride(560.f);
	TalkLabel = MakeText(T, FText::GetEmpty(), 19);
	TalkLabel->SetJustification(ETextJustify::Left);
	TalkLabel->SetAutoWrapText(true);
	TalkWidth->SetContent(TalkLabel);
	TalkPanel->SetContent(TalkWidth);
	Place(Root, TalkPanel, FVector2D(0.5f, 0.8f), FVector2D(0.5f, 1.f), FVector2D::ZeroVector);
	Banner = MakeText(T, FText::GetEmpty(), 34);
	FilmFont(Banner, TEXT("Light"), 80);
	Place(Root, Banner, FVector2D(0.5f, 0.28f), FVector2D(0.5f, 0.5f), FVector2D::ZeroVector);

	SetVisibility(ESlateVisibility::HitTestInvisible);
	Visible(TalkPanel, false);
	Visible(Banner, false);
	Visible(DreamCard, false);
	Visible(CardPanel, false);
	Visible(Cinematic, false);
	Visible(HintPanel, false);
	Visible(PromptRow, false);
	Visible(Center, false);
	Visible(BigClock, false);
	Visible(Tutorial, false);
}

bool UTSHUDWidget::StepFade(FFade& F, const FString& Want, float DT, float In, float Out)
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

bool UTSHUDWidget::VoiceBusy() const { return VoiceQueue.Num() > 0 || (Voice && Voice->IsPlaying()); }

bool UTSHUDWidget::SyncFade(FFade& F, FString Want, float DT, float In, float Out)
{
	if (Want != F.Shown)
	{
		// the words on screen stay until they have been said
		if (VoiceBusy() && !F.Shown.IsEmpty() && F.Shown == VoiceOwner) Want = F.Shown;
		// new words wait until the voice is free to say them (and after a crash, a moment more)
		else if (!Want.IsEmpty() && (VoiceBusy() || FPlatformTime::Seconds() < TSAudio::VoiceHoldUntil)) Want.Empty();
	}
	if (!StepFade(F, Want, DT, In, Out)) return false;
	Narrate(F.Shown);
	return true;
}

void UTSHUDWidget::TickText(float DT)
{
	DT = FMath::Min(DT, 0.05f);   // a loading hitch must not eat a fade
	const double Now = FPlatformTime::Seconds();
	auto Ease = [](float A) { return FMath::SmoothStep(0.f, 1.f, A); };

	// ---- story cards: black, one quiet line at a time
	TArray<FString> Lines;
	NowCard.ParseIntoArray(Lines, TEXT("\n"), true);
	if (Lines.Num() == 0) { CardKey.Empty(); CardIdx = 0; }
	else
	{
		if (!NowCard.StartsWith(CardKey)) { CardIdx = 0; CardSince = Now; }
		CardKey = NowCard;
		if (CardIdx + 1 < Lines.Num() && CardFade.Shown == Lines[CardIdx] && Now - CardSince > 2.4 && !LineBusy(Lines[CardIdx])) ++CardIdx;
	}
	if (SyncFade(CardFade, Lines.IsValidIndex(CardIdx) ? Lines[CardIdx] : FString(), DT, 0.9f, 0.45f))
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
	const int32 Cut = NowTalk.Find(TEXT("\n\n["));
	if (Cut != INDEX_NONE)
	{
		Said = NowTalk.Left(Cut);
		Choices = NowTalk.Mid(Cut + 2).Replace(TEXT("[1]"), TEXT("1 ")).Replace(TEXT("[2]"), TEXT("2 ")).Replace(TEXT("\n"), TEXT("\n\n"));
	}
	if (!NowCaption.IsEmpty()) Said = NowCaption;
	if (SyncFade(SubFade, Said, DT, 0.3f, 0.18f))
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
	if (SyncFade(CenterFade, LastMessage, DT, 0.9f, 0.4f)) Center->SetText(FText::FromString(CenterFade.Shown));
	Center->SetRenderOpacity(Ease(CenterFade.A));
	Visible(Center, CenterFade.A > 0.f);
	if (SyncFade(BannerFade, NowBanner, DT, 0.7f, 0.5f)) Banner->SetText(FText::FromString(BannerFade.Shown));
	Banner->SetRenderOpacity(Ease(BannerFade.A));
	Visible(Banner, BannerFade.A > 0.f);
}

USoundBase* UTSHUDWidget::VoiceFor(const FString& Line) const
{
	// Dad has his own voice; the player's answer choices are not read
	if (Line.IsEmpty() || Line.StartsWith(TEXT("["))) return nullptr;
	FString Say = Line, Who = TEXT("N");
	if (Say.RemoveFromStart(TEXT("Dad: "))) Who = TEXT("D");
	// in quotes = a memory of the child; without = the grown son talking to Dad
	else if (Say.RemoveFromStart(TEXT("You: "))) Who = Say.StartsWith(TEXT("\"")) ? TEXT("K") : TEXT("Y");
	Say.RemoveFromStart(TEXT("(on the phone) "));
	const int32 Left = Say.Find(TEXT(" ("));
	if (Left != INDEX_NONE && Say.EndsWith(TEXT("left)"))) Say.LeftInline(Left);
	const FString Name = TEXT("V_") + FMD5::HashAnsiString(*(Who + TEXT("|") + Say)).Left(12);
	return LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Audio/Voice/%s.%s"), *Name, *Name), nullptr, LOAD_Quiet | LOAD_NoWarn);
}

void UTSHUDWidget::Narrate(const FString& Text)
{
	TArray<FString> Lines;
	Text.ParseIntoArray(Lines, TEXT("\n"), true);
	for (FString L : Lines)
	{
		L.TrimStartAndEndInline();
		if (USoundBase* S = VoiceFor(L)) { VoiceQueue.Add({ S, L }); VoiceOwner = Text; }
	}
}

void UTSHUDWidget::NativeTick(const FGeometry& Geometry, float DT)
{
	Super::NativeTick(Geometry, DT);
	// read here, after the HUD has finished writing this frame's texts
	// a line is always read to the end; only skipping cuts it
	if (TSAudio::bCutVoice)
	{
		TSAudio::bCutVoice = false;
		VoiceQueue.Empty();
		if (Voice) { Voice->FadeOut(0.3f, 0.f); Voice = nullptr; }
	}
	// still sleepy: the world comes into focus as the eyes open
	if (WakeBlur)
	{
		const float Left = 1.f - float(FPlatformTime::Seconds() - TSAudio::EyesOpenAt) / (TSAudio::EyesSeconds + 0.6f);
		Visible(WakeBlur, Left > 0.f && Left <= 1.f);
		WakeBlur->SetBlurStrength(18.f * FMath::Clamp(Left, 0.f, 1.f));
	}
	TickText(DT);
	TSAudio::bDadSpeaks = Voice && Voice->IsPlaying() && VoiceText.StartsWith(TEXT("Dad: "));
	if (VoiceQueue.Num() > 0 || (Voice && Voice->IsPlaying())) TSAudio::SpeakingUntil = FPlatformTime::Seconds() + 0.6;   // + a breath after each line
	if (FPlatformTime::Seconds() < TSAudio::VoiceHoldUntil) return;   // no new line right on top of a crash
	if (VoiceQueue.Num() > 0 && (!Voice || !Voice->IsPlaying()))
	{
		Voice = UGameplayStatics::CreateSound2D(this, VoiceQueue[0].Sound, 1.2f);
		if (Voice)
		{
			Voice->OnAudioSingleEnvelopeValueNative.AddLambda([](const UAudioComponent*, const USoundWave*, const float Loud) { TSAudio::DadLoud = Loud; });
			Voice->Play();
		}
		VoiceText = VoiceQueue[0].Text;
		VoiceQueue.RemoveAt(0);
	}
}

void UTSHUDWidget::ShowGameplay(bool bShow) { bGameWanted = bShow; }

void UTSHUDWidget::SetClock(float SecondsLeft, bool bRunning)
{
	if (!Clock) return;
	const int32 S = FMath::CeilToInt(SecondsLeft);
	Clock->SetText(FText::FromString(FString::Printf(TEXT("%d:%02d"), S / 60, S % 60)));
	const bool bLow = bRunning && SecondsLeft <= 15.f;
	const float Wave = bLow ? 0.5f + 0.5f * FMath::Sin(FPlatformTime::Seconds() * 8.0) : 0.f;
	Clock->SetColorAndOpacity(FSlateColor(bLow ? FLinearColor(0.9f, 0.16f + 0.2f * Wave, 0.05f) : Cream));
	Clock->SetRenderScale(FVector2D(1.f + 0.12f * Wave));
	if (TimeLine)
	{
		TimeLine->SetBrushColor(bLow ? FLinearColor(0.9f, 0.16f, 0.05f) : FLinearColor(0.93f, 0.6f, 0.2f, 0.85f));
		TimeLine->SetRenderScale(FVector2D(FMath::Clamp(SecondsLeft / 60.f, 0.f, 1.f), 1.f));
	}
}

void UTSHUDWidget::SetAttempt(int32 InAttempt, int32 Max)
{
	static const TCHAR* Goals[3] = { TEXT("Goal: take the balloon"), TEXT("Goal: press the crosswalk button"), TEXT("Goal: talk to Dad") };
	if (Attempt) Attempt->SetText(FText::Format(LOCTEXT("Attempt", "Attempt {0} / {1}\n{2}"), FText::AsNumber(FMath::Min(InAttempt, Max)), FText::AsNumber(Max),
		FText::FromString(Goals[FMath::Clamp(InAttempt - 1, 0, 2)])));
}

void UTSHUDWidget::SetHint(const FText& Hint, bool bPanel)
{
	if (!HintPanel) return;
	const bool bHas = !Hint.IsEmpty();
	const double Now = FPlatformTime::Seconds();
	if (bHas && bPanel)
	{
		if (PanelSince < 0) { PanelSince = Now; TSAudio::TwoD(this, TEXT("SW_Hint"), 0.5f); }
		const float In = FMath::Clamp(float(Now - PanelSince) / 0.5f, 0.f, 1.f);
		HintBig->SetText(Hint);
		HintPanel->SetRenderTranslation(FVector2D(628.f * FMath::InterpEaseOut(0.f, 1.f, In, 3.f), 0));
	}
	else PanelSince = -1.0;
	HintSmall->SetText(Hint);
	Visible(HintPanel, bHas && bPanel);
	Visible(HintSmall, bHas && !bPanel);
}

void UTSHUDWidget::SetTalk(const FText& InText)
{
	if (!TalkPanel) return;
	NowTalk = InText.ToString();
}

void UTSHUDWidget::SetBanner(const FText& InText, bool bDanger)
{
	if (!Banner) return;
	NowBanner = InText.ToString();
	if (!InText.IsEmpty()) Banner->SetColorAndOpacity(FSlateColor(bDanger ? FLinearColor(0.85f, 0.12f, 0.09f) : FLinearColor(0.95f, 0.9f, 0.8f)));
}

void UTSHUDWidget::SetStoryCard(const FText& InText)
{
	if (!CardPanel) return;
	NowCard = InText.ToString();
}

void UTSHUDWidget::SetDreamHint(const FText& Hint)
{
	if (!DreamCard) return;
	DreamText->SetText(Hint);
	Visible(DreamCard, !Hint.IsEmpty());
}

void UTSHUDWidget::SetPrompt(const FText& Prompt, bool bFocus)
{
	if (!Crosshair) return;
	if (bFocus && !bLastFocus) TSAudio::TwoD(this, TEXT("SW_UiHover"), 0.3f);
	bLastFocus = bFocus;
	Crosshair->SetBrushColor(bFocus ? FLinearColor(1.f, 0.8f, 0.15f, 1.f) : FLinearColor(1, 1, 1, 0.6f));
	FString S = Prompt.ToString();
	S.RemoveFromStart(TEXT("[E] "));
	PromptText->SetText(FText::FromString(S));
	Visible(PromptRow, !S.IsEmpty());
}

void UTSHUDWidget::SetCenterMessage(const FText& Message, bool bFail)
{
	if (!Center) return;
	LastMessage = Message.ToString();
	if (!LastMessage.IsEmpty()) Center->SetColorAndOpacity(FSlateColor(bFail ? FLinearColor(0.85f, 0.12f, 0.09f) : FLinearColor(0.92f, 0.92f, 0.9f)));
}

void UTSHUDWidget::SetRoundIntro(float Elapsed, bool bRunning, bool bTutorial)
{
	if (!BigClock) return;
	Visible(BigClock, bRunning && Elapsed < 2.f);
	BigClock->SetRenderOpacity(FMath::Clamp(2.f * (2.f - Elapsed), 0.f, 1.f));
	Visible(Tutorial, bRunning && bTutorial && Elapsed < 6.f);
}

void UTSHUDWidget::SetCinematic(bool bOn, const FText& InCaption, bool bShowSkip)
{
	if (!Cinematic) return;
	bBarsWanted = bOn;
	NowCaption = InCaption.ToString();
	Visible(SkipRow, bOn && bShowSkip);
}

// ---------------------------------------------------------------- menus

TSharedRef<SWidget> UTSMenuWidget::RebuildWidget()
{
	if (!Backdrop)
	{
		UWidgetTree* T = WidgetTree;
		UCanvasPanel* Canvas = T->ConstructWidget<UCanvasPanel>();
		T->RootWidget = Canvas;
		Backdrop = T->ConstructWidget<UBorder>();
		Backdrop->SetBrushColor(FLinearColor(0, 0, 0, 0.7f));
		Backdrop->SetHorizontalAlignment(HAlign_Center);
		Backdrop->SetVerticalAlignment(VAlign_Center);
		Fill(Canvas, Backdrop);
		List = T->ConstructWidget<UVerticalBox>();
		Backdrop->SetContent(List);
	}
	return Super::RebuildWidget();
}

UTextBlock* UTSMenuWidget::AddText(const FText& Text, int32 Size, FLinearColor Color, float Pad)
{
	UTextBlock* W = MakeText(WidgetTree, Text, Size, Color);
	UVerticalBoxSlot* S = List->AddChildToVerticalBox(W);
	S->SetPadding(FMargin(0, Pad));
	S->SetHorizontalAlignment(HAlign_Center);
	return W;
}

UTSButton* UTSMenuWidget::AddButton(const FText& Text, bool bEnabled, UTextBlock** OutLabel)
{
	UTSButton* B = WidgetTree->ConstructWidget<UTSButton>();
	auto Face = [](FLinearColor Fill, FLinearColor Edge, float Width)
	{
		FSlateBrush Br;
		Br.DrawAs = ESlateBrushDrawType::RoundedBox;
		Br.TintColor = FSlateColor(Fill);
		Br.OutlineSettings.CornerRadii = FVector4(2.f, 2.f, 2.f, 2.f);
		Br.OutlineSettings.RoundingType = ESlateBrushRoundingType::FixedRadius;
		Br.OutlineSettings.Color = FSlateColor(Edge);
		Br.OutlineSettings.Width = Width;
		return Br;
	};
	FButtonStyle Look = B->GetStyle();
	Look.SetNormal(Face(FLinearColor(0.02f, 0.012f, 0.006f, 0.72f), FLinearColor(0.75f, 0.45f, 0.12f, 0.35f), 1.f));
	Look.SetHovered(Face(FLinearColor(0.16f, 0.085f, 0.022f, 0.92f), FLinearColor(1.f, 0.68f, 0.25f, 1.f), 1.5f));
	Look.SetPressed(Face(FLinearColor(0.3f, 0.17f, 0.04f, 1.f), FLinearColor(1.f, 0.78f, 0.4f, 1.f), 1.5f));
	Look.SetDisabled(Face(FLinearColor(0.012f, 0.008f, 0.004f, 0.5f), FLinearColor(0.75f, 0.45f, 0.12f, 0.12f), 1.f));
	B->SetStyle(Look);
	B->SetBackgroundColor(FLinearColor::White);
	B->SetIsEnabled(bEnabled);
	UTextBlock* L = MakeText(WidgetTree, Text.ToUpper(), 16, bEnabled ? Cream : FLinearColor(0.93f, 0.76f, 0.48f, 0.3f));
	FilmFont(L, TEXT("Regular"), 220);
	B->AddChild(L);
	if (OutLabel) *OutLabel = L;
	B->OnHovered.AddDynamic(this, &UTSMenuWidget::OnUiHover);
	B->OnClicked.AddDynamic(this, &UTSMenuWidget::OnUiClick);
	USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>();
	Box->SetWidthOverride(420.f);
	Box->SetHeightOverride(52.f);
	Box->SetContent(B);
	UVerticalBoxSlot* S = List->AddChildToVerticalBox(Box);
	S->SetPadding(FMargin(0, 6));
	S->SetHorizontalAlignment(HAlign_Center);
	return B;
}

USlider* UTSMenuWidget::AddSlider(const FText& Label, float Value01, UTextBlock*& OutValue)
{
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
	auto Boxed = [&](UWidget* W, float Width)
	{
		USizeBox* Box = WidgetTree->ConstructWidget<USizeBox>();
		Box->SetWidthOverride(Width);
		Box->SetContent(W);
		Row->AddChildToHorizontalBox(Box)->SetVerticalAlignment(VAlign_Center);
	};
	UTextBlock* Name = MakeText(WidgetTree, Label, 17);
	Name->SetJustification(ETextJustify::Left);
	Boxed(Name, 230.f);
	USlider* Slider = WidgetTree->ConstructWidget<USlider>();
	Slider->IsFocusable = false;
	Slider->SetValue(FMath::Clamp(Value01, 0.f, 1.f));
	Slider->SetSliderBarColor(FLinearColor(0.28f, 0.19f, 0.1f));
	Slider->SetSliderHandleColor(Warm);
	Slider->OnMouseCaptureEnd.AddDynamic(this, &UTSMenuWidget::OnUiSlide);
	Boxed(Slider, 260.f);
	OutValue = MakeText(WidgetTree, FText::GetEmpty(), 17);
	Boxed(OutValue, 80.f);
	UVerticalBoxSlot* S = List->AddChildToVerticalBox(Row);
	S->SetPadding(FMargin(0, 9));
	S->SetHorizontalAlignment(HAlign_Center);
	return Slider;
}

void UTSMenuWidget::OnUiHover() { TSAudio::TwoD(this, TEXT("SW_UiHover"), 0.45f); }
void UTSMenuWidget::OnUiClick() { TSAudio::TwoD(this, TEXT("SW_UiClick"), 0.7f); }
void UTSMenuWidget::OnUiSlide() { TSAudio::TwoD(this, TEXT("SW_UiClick"), 0.5f, 1.3f); }

void UTSMenuWidget::ShowPage(ETSMenuPage NewPage)
{
	if (!List) return;
	if (NewPage != Page && NewPage != ETSMenuPage::None) TSAudio::TwoD(this, TEXT("SW_UiOpen"), 0.55f);
	Page = NewPage;
	List->ClearChildren();
	GraphicsLabel = SubtitlesLabel = MasterValue = MusicValue = EffectsValue = SensValue = nullptr;
	SetVisibility(Page == ETSMenuPage::None ? ESlateVisibility::Collapsed : ESlateVisibility::Visible);
	UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	Backdrop->SetBrushColor(Page == ETSMenuPage::Main || (Page == ETSMenuPage::Settings && ReturnPage == ETSMenuPage::Main)
		? FLinearColor(0.012f, 0.007f, 0.004f, 1.f) : FLinearColor(0.012f, 0.007f, 0.004f, 0.78f));

	if (Page == ETSMenuPage::Main)
	{
		AddText(LOCTEXT("Title", "TimeStreet"), 76, Warm, 4);
		AddText(LOCTEXT("Tagline", "Three tries. One minute each. Spend them with him."), 18, FLinearColor(1, 1, 1, 0.75f), 2);
		AddText(FText::GetEmpty(), 18, FLinearColor::White, 8);
		AddButton(LOCTEXT("NewGame", "New Game"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnNewGame);
		AddButton(LOCTEXT("Continue", "Continue"), GI && GI->AttemptsUsed > 0 && GI->AttemptsUsed < 3)->OnClicked.AddDynamic(this, &UTSMenuWidget::OnContinue);
		AddButton(LOCTEXT("Settings", "Settings"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnSettings);
		AddButton(LOCTEXT("Quit", "Quit"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnQuit);
		if (GI && GI->BestEnding > 0)
		{
			const FText Best = GI->BestEnding == 3 ? LOCTEXT("BestClean", "You have finished the story")
				: (GI->BestEnding == 2 ? LOCTEXT("BestCost", "You have finished the story") : LOCTEXT("BestHit", "You have finished the story"));
			AddText(Best, 14, FLinearColor(1, 1, 1, 0.55f), 18);
		}
	}
	else if (Page == ETSMenuPage::Pause)
	{
		AddText(LOCTEXT("Paused", "Paused"), 46, FLinearColor::White, 18);
		AddButton(LOCTEXT("Resume", "Resume"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnResume);
		AddButton(LOCTEXT("Restart", "Restart attempt (uses 1 attempt)"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnRestartAttempt);
		AddButton(LOCTEXT("Settings", "Settings"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnSettings);
		AddButton(LOCTEXT("MainMenu", "Main menu"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnMainMenu);
	}
	else if (Page == ETSMenuPage::Settings && GI)
	{
		AddText(LOCTEXT("Settings", "Settings"), 40, FLinearColor::White, 14);
		AddSlider(LOCTEXT("Master", "Master volume"), GI->MasterVolume, MasterValue)->OnValueChanged.AddDynamic(this, &UTSMenuWidget::OnMasterVolume);
		AddSlider(LOCTEXT("Music", "Music volume"), GI->MusicVolume, MusicValue)->OnValueChanged.AddDynamic(this, &UTSMenuWidget::OnMusicVolume);
		AddSlider(LOCTEXT("Effects", "Effects volume"), GI->EffectsVolume, EffectsValue)->OnValueChanged.AddDynamic(this, &UTSMenuWidget::OnEffectsVolume);
		AddSlider(LOCTEXT("Sensitivity", "Mouse sensitivity"), (GI->MouseSensitivity - 0.2f) / 2.8f, SensValue)->OnValueChanged.AddDynamic(this, &UTSMenuWidget::OnSensitivity);
		AddButton(FText::GetEmpty(), true, &GraphicsLabel)->OnClicked.AddDynamic(this, &UTSMenuWidget::OnGraphics);
		AddButton(FText::GetEmpty(), true, &SubtitlesLabel)->OnClicked.AddDynamic(this, &UTSMenuWidget::OnSubtitles);
		AddButton(LOCTEXT("Back", "Back"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnBack);
		RefreshSettingsLabels();
	}
	else if (Page == ETSMenuPage::Ending)
	{
		AddText(EndMessage, 30, FLinearColor::White, 8);
		AddText(FText::Format(LOCTEXT("Used", "Attempts used: {0}"), FText::AsNumber(EndAttempts)), 16, FLinearColor::White, 6);
		AddText(FText::GetEmpty(), 16, FLinearColor::White, 6);
		AddButton(LOCTEXT("PlayAgain", "Play again  [R]"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnPlayAgain);
		AddButton(LOCTEXT("MainMenuKey", "Main menu  [M]"))->OnClicked.AddDynamic(this, &UTSMenuWidget::OnMainMenu);
	}
}

void UTSMenuWidget::RefreshSettingsLabels()
{
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	if (!GI) return;
	auto Percent = [](UTextBlock* W, float V) { if (W) W->SetText(FText::FromString(FString::Printf(TEXT("%d%%"), FMath::RoundToInt(V * 100.f)))); };
	Percent(MasterValue, GI->MasterVolume);
	Percent(MusicValue, GI->MusicVolume);
	Percent(EffectsValue, GI->EffectsVolume);
	if (SensValue) SensValue->SetText(FText::FromString(FString::Printf(TEXT("%.1f"), GI->MouseSensitivity)));
	if (GraphicsLabel && GEngine)
	{
		const int32 Q = GEngine->GetGameUserSettings()->GetOverallScalabilityLevel();
		const FText Names[] = { LOCTEXT("Low", "Low"), LOCTEXT("Medium", "Medium"), LOCTEXT("High", "High"), LOCTEXT("Epic", "Epic") };
		const FText Name = (Q >= 0 && Q <= 3) ? Names[Q] : LOCTEXT("Custom", "Custom");
		GraphicsLabel->SetText(FText::Format(LOCTEXT("Graphics", "Graphics quality: {0}"), Name));
	}
	if (SubtitlesLabel) SubtitlesLabel->SetText(GI->bSubtitles ? LOCTEXT("SubsOn", "Subtitles: On") : LOCTEXT("SubsOff", "Subtitles: Off"));
}

void UTSMenuWidget::ChangeVolume(float V, float& Target)
{
	Target = FMath::Clamp(V, 0.f, 1.f);
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) { GI->ApplyAudio(this); GI->SaveProgress(); }
	RefreshSettingsLabels();
}

void UTSMenuWidget::OnMasterVolume(float V) { if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) ChangeVolume(V, GI->MasterVolume); }
void UTSMenuWidget::OnMusicVolume(float V) { if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) ChangeVolume(V, GI->MusicVolume); }
void UTSMenuWidget::OnEffectsVolume(float V) { if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance())) ChangeVolume(V, GI->EffectsVolume); }

void UTSMenuWidget::OnSensitivity(float V)
{
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance()))
	{
		GI->MouseSensitivity = 0.2f + 2.8f * FMath::Clamp(V, 0.f, 1.f);
		GI->SaveProgress();
		RefreshSettingsLabels();
	}
}

void UTSMenuWidget::OnGraphics()
{
	if (!GEngine) return;
	UGameUserSettings* S = GEngine->GetGameUserSettings();
	const int32 Current = S->GetOverallScalabilityLevel();
	S->SetOverallScalabilityLevel(Current < 0 ? 2 : (Current + 1) % 4);
	S->ApplyNonResolutionSettings();
	S->SaveSettings();
	RefreshSettingsLabels();
}

void UTSMenuWidget::OnSubtitles()
{
	if (UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance()))
	{
		GI->bSubtitles = !GI->bSubtitles;
		GI->SaveProgress();
		RefreshSettingsLabels();
	}
}

void UTSMenuWidget::OnSettings() { ReturnPage = Page; ShowPage(ETSMenuPage::Settings); }
void UTSMenuWidget::OnBack() { ShowPage(ReturnPage); }
void UTSMenuWidget::OnNewGame() { if (OwnerHUD) OwnerHUD->StartNewGame(); }
void UTSMenuWidget::OnContinue() { if (OwnerHUD) OwnerHUD->ContinueGame(); }
void UTSMenuWidget::OnQuit() { if (OwnerHUD) OwnerHUD->QuitGame(); }
void UTSMenuWidget::OnResume() { if (OwnerHUD) OwnerHUD->SetPaused(false); }
void UTSMenuWidget::OnRestartAttempt() { if (OwnerHUD) OwnerHUD->RestartAttempt(); }
void UTSMenuWidget::OnMainMenu() { if (OwnerHUD) OwnerHUD->GoToMainMenu(); }
void UTSMenuWidget::OnPlayAgain() { if (OwnerHUD) OwnerHUD->PlayAgain(); }

#undef LOCTEXT_NAMESPACE
