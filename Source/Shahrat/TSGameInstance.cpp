#include "TSGameInstance.h"
#include "TSSaveGame.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundClass.h"
#include "Sound/SoundMix.h"

static const TCHAR* GSlot = TEXT("TimeStreetProgress");

void UTSGameInstance::Init()
{
	Super::Init();
	LoadProgress();
	// pressing Play in the editor always starts the story from the first dream (the finished game keeps Continue)
	if (GIsEditor) { AttemptsUsed = 0; HintsUnlocked = 0; bToldLove = false; SaveProgress(); }
}

void UTSGameInstance::ResetProgress() { AttemptsUsed = 0; HintsUnlocked = 0; bToldLove = false; SaveProgress(); }

void UTSGameInstance::SaveProgress()
{
	UTSSaveGame* S = Cast<UTSSaveGame>(UGameplayStatics::CreateSaveGameObject(UTSSaveGame::StaticClass()));
	if (!S) return;
	S->AttemptsUsed = AttemptsUsed; S->HintsUnlocked = HintsUnlocked; S->BestEnding = BestEnding;
	S->MouseSensitivity = MouseSensitivity; S->bSubtitles = bSubtitles;
	S->MasterVolume = MasterVolume; S->MusicVolume = MusicVolume; S->EffectsVolume = EffectsVolume;
	UGameplayStatics::SaveGameToSlot(S, GSlot, 0);
}

void UTSGameInstance::LoadProgress()
{
	if (!UGameplayStatics::DoesSaveGameExist(GSlot, 0)) return;
	if (UTSSaveGame* S = Cast<UTSSaveGame>(UGameplayStatics::LoadGameFromSlot(GSlot, 0)))
	{
		AttemptsUsed = S->AttemptsUsed; HintsUnlocked = S->HintsUnlocked; BestEnding = S->BestEnding;
		MouseSensitivity = S->MouseSensitivity; bSubtitles = S->bSubtitles;
		MasterVolume = S->MasterVolume; MusicVolume = S->MusicVolume; EffectsVolume = S->EffectsVolume;
	}
}

void UTSGameInstance::ApplyAudio(UObject* AudioContext)
{
	USoundMix* Mix = LoadObject<USoundMix>(nullptr, TEXT("/Game/TimeGame/Audio/SM_Settings.SM_Settings"));
	if (!Mix || !AudioContext) return;
	auto Set = [&](const TCHAR* Path, float Volume)
	{
		if (USoundClass* C = LoadObject<USoundClass>(nullptr, Path))
			UGameplayStatics::SetSoundMixClassOverride(AudioContext, Mix, C, FMath::Max(Volume, 0.001f), 1.f, 0.f, false);
	};
	Set(TEXT("/Game/TimeGame/Audio/SC_Master.SC_Master"), MasterVolume);
	Set(TEXT("/Game/TimeGame/Audio/SC_Music.SC_Music"), MasterVolume * MusicVolume);
	for (const TCHAR* C : { TEXT("SC_Effects"), TEXT("SC_Ambient"), TEXT("SC_Voice") })
		Set(*FString::Printf(TEXT("/Game/TimeGame/Audio/%s.%s"), C, C), MasterVolume * EffectsVolume);
	UGameplayStatics::PushSoundMixModifier(AudioContext, Mix);
}
