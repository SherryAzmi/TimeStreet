#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "TSWidgets.generated.h"

class UBorder;
class UTextBlock;
class UCanvasPanel;
class UVerticalBox;
class USlider;
class ATSHUD;

/** A button that never takes keyboard focus, so Esc / R / M keep working after a click. */
UCLASS()
class SHAHRAT_API UTSButton : public UButton
{
	GENERATED_BODY()
public:
	UTSButton() { InitIsFocusable(false); }
};

/** Everything shown while playing: clock, attempts, hint, prompt, messages and cinematic captions. */
UCLASS()
class SHAHRAT_API UTSHUDWidget : public UUserWidget
{
	GENERATED_BODY()
public:
	void ShowGameplay(bool bShow);
	void SetClock(float SecondsLeft, bool bRunning);
	void SetAttempt(int32 Attempt, int32 Max);
	/** SlideIn: show the big hint panel; otherwise only the small line. */
	void SetHint(const FText& Hint, bool bPanel);
	void SetDreamHint(const FText& Hint);
	void SetStoryCard(const FText& Text);
	void SetPrompt(const FText& Prompt, bool bFocus);
	void SetCenterMessage(const FText& Message, bool bFail = false);
	void SetRoundIntro(float Elapsed, bool bRunning, bool bTutorial);
	void SetCinematic(bool bOn, const FText& Caption, bool bShowSkip);
	void SetTalk(const FText& Text);
	void SetBanner(const FText& Text, bool bDanger);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& Geometry, float DT) override;

private:
	void Build();
	/** Queues a voice clip for every line that has just appeared in one of the text areas. */
	/** Read a block of text aloud, one clip per line; called the moment the text appears. */
	void Narrate(const FString& Text);
	class USoundBase* VoiceFor(const FString& Line) const;
	bool VoiceBusy() const;
	/** Film text: the old line fades out, then the new one fades in. */
	struct FFade { FString Shown; float A = 0.f; };
	static bool StepFade(FFade& F, const FString& Want, float DT, float In = 0.45f, float Out = 0.25f);
	bool SyncFade(FFade& F, FString Want, float DT, float In = 0.45f, float Out = 0.25f);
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
	UPROPERTY() UBorder* TimeLine = nullptr;
	UPROPERTY() UBorder* BarBottom = nullptr;
	UPROPERTY() class UBackgroundBlur* WakeBlur = nullptr;
	struct FVoiceLine { class USoundBase* Sound; FString Text; };
	FString VoiceText, VoiceOwner;
	TArray<FVoiceLine> VoiceQueue;
	UPROPERTY() class UAudioComponent* Voice = nullptr;
	FString NowCard, NowTalk, NowCaption, NowBanner;
	UPROPERTY() UCanvasPanel* Root = nullptr;
	UPROPERTY() UCanvasPanel* Gameplay = nullptr;
	UPROPERTY() UTextBlock* Clock = nullptr;
	UPROPERTY() UTextBlock* Attempt = nullptr;
	UPROPERTY() UTextBlock* HintSmall = nullptr;
	UPROPERTY() UBorder* HintPanel = nullptr;
	UPROPERTY() UTextBlock* HintBig = nullptr;
	UPROPERTY() UBorder* Crosshair = nullptr;
	UPROPERTY() UWidget* PromptRow = nullptr;
	UPROPERTY() UBorder* KeyIcon = nullptr;
	UPROPERTY() UTextBlock* PromptText = nullptr;
	UPROPERTY() UTextBlock* Center = nullptr;
	UPROPERTY() UTextBlock* BigClock = nullptr;
	UPROPERTY() UTextBlock* Tutorial = nullptr;
	UPROPERTY() UBorder* CardPanel = nullptr;
	UPROPERTY() UTextBlock* CardText = nullptr;
	UPROPERTY() UCanvasPanel* Cinematic = nullptr;
	UPROPERTY() UTextBlock* Caption = nullptr;
	UPROPERTY() UWidget* SkipRow = nullptr;
	UPROPERTY() UBorder* SkipKeyA = nullptr;
	UPROPERTY() UBorder* SkipKeyB = nullptr;
	UPROPERTY() UBorder* DreamCard = nullptr;
	UPROPERTY() UTextBlock* DreamText = nullptr;
	UPROPERTY() UBorder* TalkPanel = nullptr;
	UPROPERTY() UTextBlock* TalkLabel = nullptr;
	UPROPERTY() UTextBlock* Banner = nullptr;
	FString LastMessage;
	double PanelSince = -1.0;
	FString LastCard;
	bool bLastFocus = false;
	FString LastTalk;
};

UENUM(BlueprintType)
enum class ETSMenuPage : uint8 { None, Main, Pause, Settings, Ending };

/** Main menu, pause menu, settings and the ending screen. */
UCLASS()
class SHAHRAT_API UTSMenuWidget : public UUserWidget
{
	GENERATED_BODY()
public:
	UFUNCTION(BlueprintCallable) void ShowPage(ETSMenuPage NewPage);
	UFUNCTION(BlueprintPure) ETSMenuPage GetPage() const { return Page; }
	UPROPERTY() ATSHUD* OwnerHUD = nullptr;

	// ending screen content
	FText EndMessage, EndName;
	int32 EndAttempts = 0;

	UFUNCTION(BlueprintCallable) void OnNewGame();
	UFUNCTION(BlueprintCallable) void OnContinue();
	UFUNCTION(BlueprintCallable) void OnQuit();
	UFUNCTION(BlueprintCallable) void OnResume();
	UFUNCTION(BlueprintCallable) void OnRestartAttempt();
	UFUNCTION(BlueprintCallable) void OnSettings();
	UFUNCTION(BlueprintCallable) void OnMainMenu();
	UFUNCTION(BlueprintCallable) void OnPlayAgain();
	UFUNCTION(BlueprintCallable) void OnBack();
	UFUNCTION(BlueprintCallable) void OnGraphics();
	UFUNCTION(BlueprintCallable) void OnSubtitles();
	UFUNCTION(BlueprintCallable) void OnMasterVolume(float V);
	UFUNCTION(BlueprintCallable) void OnMusicVolume(float V);
	UFUNCTION(BlueprintCallable) void OnEffectsVolume(float V);
	UFUNCTION(BlueprintCallable) void OnSensitivity(float V);
	UFUNCTION() void OnUiHover();
	UFUNCTION() void OnUiClick();
	UFUNCTION() void OnUiSlide();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	UPROPERTY() UBorder* Backdrop = nullptr;
	UPROPERTY() UVerticalBox* List = nullptr;
	UPROPERTY() UTextBlock* GraphicsLabel = nullptr;
	UPROPERTY() UTextBlock* SubtitlesLabel = nullptr;
	UPROPERTY() UTextBlock* MasterValue = nullptr;
	UPROPERTY() UTextBlock* MusicValue = nullptr;
	UPROPERTY() UTextBlock* EffectsValue = nullptr;
	UPROPERTY() UTextBlock* SensValue = nullptr;
	ETSMenuPage Page = ETSMenuPage::None;
	ETSMenuPage ReturnPage = ETSMenuPage::Main;

	UTextBlock* AddText(const FText& T, int32 Size, FLinearColor Color, float Pad = 6.f);
	UTSButton* AddButton(const FText& T, bool bEnabled = true, UTextBlock** OutLabel = nullptr);
	USlider* AddSlider(const FText& Label, float Value01, UTextBlock*& OutValue);
	void RefreshSettingsLabels();
	void ChangeVolume(float V, float& Target);
};
