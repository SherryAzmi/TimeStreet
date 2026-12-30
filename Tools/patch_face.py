# Dad blinks and speaks; the phone lies in the hand; nobody in the street moves in step
import pathlib
R = pathlib.Path(r'C:\ohq\unreal\Shahrat\Source\Shahrat')
files = {}
def rep(f, old, new):
    s = files.setdefault(f, (R / f).read_text(encoding='utf8')); assert s.count(old) == 1, (f, old, s.count(old)); files[f] = s.replace(old, new)
def cut(f, start, end, new):
    s = files.setdefault(f, (R / f).read_text(encoding='utf8')); a = s.index(start); b = s.index(end, a); files[f] = s[:a] + new + s[b:]
rep('Shahrat.Build.cs', '"SlateCore" });', '"SlateCore" });\n\t\tif (Target.bBuildEditor) PrivateDependencyModuleNames.AddRange(new string[] { "MeshDescription", "SkeletalMeshDescription" });')
rep('TSAnimTools.h', 'KeepBodyProportions(USkeleton* Skeleton);', '''KeepBodyProportions(USkeleton* Skeleton);
	/** Editor only: adds a face shape to a body. Points are in the mesh's own space; each vertex takes the move of the point it sits on. Returns how many moved. */
	UFUNCTION(BlueprintCallable) static int32 AddFaceShape(class USkeletalMesh* Body, FName Name, const TArray<FVector>& Points, const TArray<FVector>& Moves);''')
rep('TSAnimTools.cpp', '#include "Animation/Skeleton.h"\n', '#include "Animation/Skeleton.h"\n#include "Engine/SkeletalMesh.h"\n#if WITH_EDITOR\n#include "MeshDescription.h"\n#include "SkeletalMeshAttributes.h"\n#endif\n')
files['TSAnimTools.cpp'] += '''
int32 UTSAnimTools::AddFaceShape(USkeletalMesh* Body, FName Name, const TArray<FVector>& Points, const TArray<FVector>& Moves)
{
	int32 Moved = 0;
#if WITH_EDITOR
	if (!Body || Points.Num() != Moves.Num()) return 0;
	FMeshDescription* MD = Body->GetMeshDescription(0);
	if (!MD) return -1;
	Body->Modify();
	Body->ModifyMeshDescription(0);
	FSkeletalMeshAttributes Attr(*MD);
	Attr.Register(true);
	if (!Attr.GetMorphTargetNames().Contains(Name)) Attr.RegisterMorphTargetAttribute(Name, false);
	TVertexAttributesRef<FVector3f> Delta = Attr.GetVertexMorphPositionDelta(Name);
	TVertexAttributesConstRef<FVector3f> Pos = Attr.GetVertexPositions();
	for (const FVertexID V : MD->Vertices().GetElementIDs())
	{
		Delta[V] = FVector3f::ZeroVector;
		float Best = 0.03f * 0.03f;
		for (int32 i = 0; i < Points.Num(); ++i)
		{
			const float D = FVector3f::DistSquared(Pos[V], FVector3f(Points[i]));
			if (D < Best) { Best = D; Delta[V] = FVector3f(Moves[i]); }
		}
		if (!Delta[V].IsZero()) ++Moved;
	}
	Body->CommitMeshDescription(0);
	Body->PostEditChange();
	Body->MarkPackageDirty();
#endif
	return Moved;
}
'''
C, H = 'TSStoryCharacter.cpp', 'TSStoryCharacter.h'
rep(H, 'FVector PhoneOffset = FVector(0.f, -6.f, -2.f);', 'FVector PhoneOffset = FVector(-0.48f, -9.66f, 1.7f);   // both from Tools/phone_grip.py')
rep(H, 'FRotator PhoneRotation = FRotator::ZeroRotator;', 'FRotator PhoneRotation = FRotator(4.308f, -163.972f, 6.605f);')
rep(H, '\tvoid TickSteps();\n', '''	void TickSteps();
	/** Blinking, and a mouth that moves with the voice (only bodies that have the shapes: Dad). */
	void TickFace(float DT);
	bool bHasFace = false;
	float BlinkIn = 2.f, BlinkT = -1.f, Jaw = 0.f;
''')
cut(C, '\t// Mixamo hand: the fingers point down -Y', '\tPhone->SetRelativeScale3D(PhoneScale);\n\tPhone->SetCollisionEnabled', '\tPhone->SetRelativeLocationAndRotation(PhoneOffset, PhoneRotation);\n')
cut(C, '\t// on a call: the phone sits against', '\tif (State == ETSCharState::Posing && PoseLookAt)', '')
rep(C, '\tTickSteps();\n\tif (bTurning)', '\tTickSteps();\n\tTickFace(DT);\n\tif (bTurning)')
rep(C, '\tif (bTextingPhone) SetPhone(true);\n\tPlayAnim(IdleAnim, true);\n', '''	if (bTextingPhone) SetPhone(true);
	// everybody starts somewhere else in the loop, so the street never moves in step
	PlayAnim(IdleAnim, true, 1.f, 0.f, IdleAnim && !ActorHasTag(TEXT("Father")) ? FMath::FRand() * IdleAnim->GetPlayLength() : 0.f);
	bHasFace = Mesh->GetSkeletalMeshAsset() && Mesh->GetSkeletalMeshAsset()->FindMorphTarget(TEXT("Blink"));
''')
rep(C, 'bool ATSStoryCharacter::PhoneInHand() const', '''void ATSStoryCharacter::TickFace(float DT)
{
	if (!bHasFace) return;
	// a blink: shut fast, open slower, now and then two in a row
	float Lid = 0.f;
	if (BlinkT >= 0.f)
	{
		BlinkT += DT;
		Lid = BlinkT < 0.07f ? BlinkT / 0.07f : 1.f - (BlinkT - 0.09f) / 0.14f;
		if (BlinkT > 0.23f) { BlinkT = -1.f; BlinkIn = FMath::FRand() < 0.18f ? 0.12f : FMath::FRandRange(1.8f, 5.2f); }
	}
	else if ((BlinkIn -= DT) <= 0.f && State != ETSCharState::KnockedDown) BlinkT = 0.f;
	Mesh->SetMorphTarget(TEXT("Blink"), FMath::SmoothStep(0.f, 1.f, FMath::Clamp(Lid, 0.f, 1.f)));
	// the mouth follows how loud his voice is right now
	float Want = 0.f;
	const float T = GetWorld()->GetTimeSeconds();
	if (State == ETSCharState::KnockedDown) Want = 0.f;
	else if (TSAudio::bDadSpeaks) Want = FMath::Clamp((TSAudio::DadLoud - 0.015f) * 4.5f, 0.f, 0.55f) * (0.8f + 0.2f * FMath::Sin(T * 21.f));
	else if (PhoneInHand() && !bTextingPhone && !TSAudio::Speaking() && FMath::Sin(T * 0.9f) > -0.1f)
		Want = 0.2f * FMath::Max(0.f, FMath::Sin(T * 13.f) * FMath::Sin(T * 5.3f + 1.f) + 0.25f);   // quietly, to whoever is on the line
	Jaw = FMath::FInterpTo(Jaw, Want, DT, Want > Jaw ? 28.f : 16.f);
	Mesh->SetMorphTarget(TEXT("Jaw"), Jaw);
}

bool ATSStoryCharacter::PhoneInHand() const''')
rep('TSAudio.h', '\tinline bool bCutVoice = false;\n', '\tinline bool bCutVoice = false;\n\t/** While Dad\'s own voice plays, and how loud it is this moment: his mouth follows it. */\n\tinline bool bDadSpeaks = false;\n\tinline float DadLoud = 0.f;\n')
W = 'TSWidgets.cpp'
rep(W, '\t\tVoice = UGameplayStatics::SpawnSound2D(this, VoiceQueue[0].Sound, 1.2f);\n', '''		Voice = UGameplayStatics::CreateSound2D(this, VoiceQueue[0].Sound, 1.2f);
		if (Voice)
		{
			Voice->OnAudioSingleEnvelopeValueNative.AddLambda([](const UAudioComponent*, const USoundWave*, const float Loud) { TSAudio::DadLoud = Loud; });
			Voice->Play();
		}
''')
rep(W, '\tTickText(DT);\n\tif (VoiceQueue', '\tTickText(DT);\n\tTSAudio::bDadSpeaks = Voice && Voice->IsPlaying() && VoiceText.StartsWith(TEXT("Dad: "));\n\tif (VoiceQueue')
for f, s in files.items(): (R / f).write_text(s, encoding='utf8')
print('ok', list(files))
