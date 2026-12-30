#pragma once
#include "CoreMinimal.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundMix.h"
#include "Sound/SoundAttenuation.h"
#include "Components/AudioComponent.h"

/** Small helpers so every class can find the game's generated sounds by name. */
namespace TSAudio
{
	/** The story voice waits until this moment, so a crash is heard first. */
	inline double VoiceHoldUntil = 0.0;
	/** The HUD keeps this ahead of the clock while a line is being read, so scenes can wait for it. */
	inline double SpeakingUntil = 0.0;
	inline bool Speaking() { return FPlatformTime::Seconds() < SpeakingUntil; }
	/** Set when the player skips: drop whatever is being read. */
	inline bool bCutVoice = false;
	/** While Dad's own voice plays, and how loud it is this moment: his mouth follows it. */
	inline bool bDadSpeaks = false;
	inline float DadLoud = 0.f;
	/** When the player last woke up: the HUD draws the eyes opening from this moment. */
	inline double EyesOpenAt = -100.0;
	constexpr float EyesSeconds = 2.2f;
	/** Everything but the voices is turned down, so the story is always on top. */
	constexpr float SfxGain = 0.5f;
	inline USoundBase* Load(const TCHAR* Name)
	{
		return LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Audio/Sounds/%s.%s"), Name, Name));
	}
	inline USoundAttenuation* World()
	{
		return LoadObject<USoundAttenuation>(nullptr, TEXT("/Game/TimeGame/Audio/SA_World.SA_World"));
	}
	/** A sound in the world: gets quieter with distance. */
	inline void At(UObject* Ctx, USoundBase* S, FVector Loc, float Vol = 1.f, float Pitch = 1.f)
	{
		if (S && Ctx) UGameplayStatics::PlaySoundAtLocation(Ctx, S, Loc, FRotator::ZeroRotator, Vol * SfxGain, Pitch, 0.f, World());
	}
	inline void At(UObject* Ctx, const TCHAR* Name, FVector Loc, float Vol = 1.f, float Pitch = 1.f) { At(Ctx, Load(Name), Loc, Vol, Pitch); }
	/** A sound the player hears at the same volume everywhere (UI, music, own footsteps). */
	inline void TwoD(UObject* Ctx, const TCHAR* Name, float Vol = 1.f, float Pitch = 1.f)
	{
		if (USoundBase* S = Load(Name)) UGameplayStatics::PlaySound2D(Ctx, S, Vol * SfxGain, Pitch);
	}
	/** Turn whole groups of sounds up or down for a while; the mix fades itself in and out. */
	inline void Mix(UObject* Ctx, const TCHAR* Name)
	{
		if (USoundMix* M = LoadObject<USoundMix>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Audio/%s.%s"), Name, Name))) UGameplayStatics::PushSoundMixModifier(Ctx, M);
	}
	/** The crash: the hit itself, then the world goes far away and only the ears ring. */
	inline void Shock(UObject* Ctx)
	{
		TwoD(Ctx, TEXT("SW_Impact"), 0.75f);
		TwoD(Ctx, TEXT("SW_Ringing"), 0.45f);
		Mix(Ctx, TEXT("SM_Shock"));
	}
	inline UAudioComponent* Music(UObject* Ctx, const TCHAR* Name, float Vol = 1.f, float FadeIn = 1.5f)
	{
		USoundBase* S = Load(Name);
		return S ? UGameplayStatics::SpawnSound2D(Ctx, S, Vol * SfxGain, 1.f, 0.f, nullptr, false, false) : nullptr;
	}
}
