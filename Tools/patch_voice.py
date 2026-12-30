"""One-time source edit: storyteller voice in the HUD, and no more sounds restarting every frame."""
S = r'C:\ohq\unreal\Shahrat\Source\Shahrat' + '\\'
def sub(f, old, new):
    t = open(S + f, encoding='utf-8-sig').read()
    assert old in t, (f, old[:60])
    open(S + f, 'w', encoding='utf-8').write(t.replace(old, new, 1))

sub('TSWidgets.h', 'protected:\n\tvirtual TSharedRef<SWidget> RebuildWidget() override;\n\nprivate:\n\tvoid Build();\n\tUPROPERTY() UCanvasPanel* Root',
    'protected:\n\tvirtual TSharedRef<SWidget> RebuildWidget() override;\n\tvirtual void NativeTick(const FGeometry& Geometry, float DT) override;\n\n'
    'private:\n\tvoid Build();\n\t/** Queues a voice clip for every line that has just appeared in one of the text areas. */\n'
    '\tvoid Narrate(int32 Channel, const FString& Text);\n\tstruct FVoiceLine { int32 Channel; class USoundBase* Sound; };\n'
    '\tTArray<FVoiceLine> VoiceQueue;\n\tTArray<FString> Heard[4];\n\tint32 VoiceChannel = -1;\n\tUPROPERTY() class UAudioComponent* Voice = nullptr;\n'
    '\tFString NowCard, NowTalk, NowCaption;\n\tUPROPERTY() UCanvasPanel* Root')

sub('TSWidgets.cpp', '#include "Styling/SlateBrush.h"\n', '#include "Styling/SlateBrush.h"\n#include "Misc/SecureHash.h"\n')
sub('TSWidgets.cpp', '\tif (!T.IsEmpty() && LastTalk.IsEmpty()) TSAudio::TwoD(this, TEXT("SW_UiOpen"), 0.35f);\n\tLastTalk = T;\n', '\tNowTalk = T;\n')
sub('TSWidgets.cpp', '\tif (!S.IsEmpty() && S != LastCard) TSAudio::TwoD(this, TEXT("SW_CardWhoosh"), 0.45f);\n\tLastCard = S;\n', '\tNowCard = S;\n')
sub('TSWidgets.cpp', '\tCaption->SetText(InCaption);\n', '\tCaption->SetText(InCaption);\n\tNowCaption = InCaption.ToString();\n')
sub('TSWidgets.h', '\tFString LastCard;\n', '\tFString LastCard;\n')
sub('TSWidgets.cpp', 'void UTSHUDWidget::ShowGameplay(bool bShow)', r'''void UTSHUDWidget::Narrate(int32 Channel, const FString& Text)
{
	// one clip per line on screen; Dad has his own voice, the player's answer choices are not read
	TArray<FString> Lines, Now;
	Text.ParseIntoArray(Lines, TEXT("\n"), true);
	bool bKeptOld = false;
	TArray<USoundBase*> Fresh;
	for (FString L : Lines)
	{
		L.TrimStartAndEndInline();
		if (L.IsEmpty() || L.StartsWith(TEXT("["))) continue;
		Now.Add(L);
		if (Heard[Channel].Contains(L)) { bKeptOld = true; continue; }
		FString Say = L, Who = TEXT("N");
		if (Say.RemoveFromStart(TEXT("Dad: "))) Who = TEXT("D");
		else Say.RemoveFromStart(TEXT("You: "));
		Say.RemoveFromStart(TEXT("(on the phone) "));
		const int32 Left = Say.Find(TEXT(" ("));
		if (Left != INDEX_NONE && Say.EndsWith(TEXT("left)"))) Say.LeftInline(Left);
		const FString Name = TEXT("V_") + FMD5::HashAnsiString(*(Who + TEXT("|") + Say)).Left(12);
		if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/TimeGame/Audio/Voice/%s.%s"), *Name, *Name), nullptr, LOAD_Quiet | LOAD_NoWarn))
			Fresh.Add(S);
	}
	// the old words are gone from the screen: stop saying them
	if (!bKeptOld && Heard[Channel].Num() > 0)
	{
		VoiceQueue.RemoveAll([Channel](const FVoiceLine& V) { return V.Channel == Channel; });
		if (Voice && VoiceChannel == Channel) { Voice->FadeOut(0.5f, 0.f); Voice = nullptr; }
	}
	for (USoundBase* S : Fresh) VoiceQueue.Add({ Channel, S });
	Heard[Channel] = Now;
}

void UTSHUDWidget::NativeTick(const FGeometry& Geometry, float DT)
{
	Super::NativeTick(Geometry, DT);
	// read here, after the HUD has finished writing this frame's texts
	Narrate(0, NowCard);
	Narrate(1, NowCaption);
	Narrate(2, NowTalk);
	Narrate(3, Center && Center->IsVisible() ? LastMessage : FString());
	if (VoiceQueue.Num() > 0 && (!Voice || !Voice->IsPlaying()))
	{
		Voice = UGameplayStatics::SpawnSound2D(this, VoiceQueue[0].Sound, 1.5f);
		VoiceChannel = VoiceQueue[0].Channel;
		VoiceQueue.RemoveAt(0);
	}
}

void UTSHUDWidget::ShowGameplay(bool bShow)''')
print('patched')
