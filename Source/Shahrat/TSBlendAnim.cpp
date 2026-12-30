#include "TSBlendAnim.h"
#include "Animation/AnimSequenceBase.h"
#include "AnimationRuntime.h"
#include "BoneContainer.h"
#include "BonePose.h"

void UTSBlendAnim::Play(UAnimationAsset* A, bool bLoop, float Rate, float Blend, float Start)
{
	UAnimSequenceBase* S = Cast<UAnimSequenceBase>(A);
	if (!S) return;
	// already doing this: keep the stride going
	if (bLoop && Current() == S && Layers.Last().bLoop) { Layers.Last().Rate = Rate; return; }
	FTSAnimLayer L;
	L.Anim = S; L.bLoop = bLoop; L.Rate = Rate; L.Time = FMath::Clamp(Start, 0.f, S->GetPlayLength()); L.FadeTime = Blend;
	if (Blend <= 0.f) Layers.Reset();
	if (Layers.Num() == 0) L.Fade = 1.f;
	else if (Layers.Num() >= 5) Layers.RemoveAt(1);
	Layers.Add(L);
}

void UTSBlendAnim::NativeUpdateAnimation(float DT)
{
	Super::NativeUpdateAnimation(DT);
	for (FTSAnimLayer& L : Layers)
	{
		if (!L.Anim) continue;
		const float Len = FMath::Max(L.Anim->GetPlayLength(), 0.01f);
		L.Time += DT * L.Rate;
		L.Time = L.bLoop ? FMath::Fmod(L.Time, Len) : FMath::Min(L.Time, Len);
		L.Fade = L.FadeTime > 0.f ? FMath::Min(1.f, L.Fade + DT / L.FadeTime) : 1.f;
	}
	// whatever is fully covered is no longer needed
	for (int32 i = Layers.Num() - 1; i > 0; --i) if (Layers[i].Fade >= 1.f) { Layers.RemoveAt(0, i); break; }
	Look.X = FMath::FInterpTo(Look.X, LookWanted.X, DT, 3.2f);
	Look.Y = FMath::FInterpTo(Look.Y, LookWanted.Y, DT, 3.2f);
}

void FTSBlendProxy::PreUpdate(UAnimInstance* I, float DT)
{
	FAnimInstanceProxy::PreUpdate(I, DT);
	const UTSBlendAnim* B = CastChecked<UTSBlendAnim>(I);
	Layers = B->Layers;
	Look = B->Look;
}

bool FTSBlendProxy::Evaluate(FPoseContext& Output)
{
	auto Sample = [](const FTSAnimLayer& L, FPoseContext& Out)
	{
		if (!L.Anim) { Out.ResetToRefPose(); return; }
		FAnimationPoseData D(Out);
		L.Anim->GetAnimationPose(D, FAnimExtractContext(double(L.Time), false, FDeltaTimeRecord(), L.bLoop));
	};
	if (Layers.Num() == 0) { Output.ResetToRefPose(); return true; }
	Sample(Layers[0], Output);
	for (int32 i = 1; i < Layers.Num(); ++i)
	{
		FPoseContext Next(Output), Mix(Output);
		Sample(Layers[i], Next);
		const float W = FMath::SmoothStep(0.f, 1.f, Layers[i].Fade);
		FAnimationPoseData One(Output), Two(Next), Out(Mix);
		FAnimationRuntime::BlendTwoPosesTogether(One, Two, 1.f - W, Out);
		Output = Mix;
	}
	if (Look.SizeSquared() > 0.25f)
	{
		const FBoneContainer& Req = Output.Pose.GetBoneContainer();
		FCSPose<FCompactPose> CS;
		CS.InitPose(Output.Pose);
		// the neck takes a part of the turn, the head the rest; every body here faces +Y with Z up
		static const FName Names[2][3] = { { TEXT("Neck"), TEXT("neck_01"), TEXT("mixamorig:Neck") }, { TEXT("Head"), TEXT("head"), TEXT("mixamorig:Head") } };
		const float Share[2] = { 0.4f, 0.6f };
		for (int32 b = 0; b < 2; ++b)
		{
			int32 Idx = INDEX_NONE;
			for (const FName& N : Names[b]) if ((Idx = Req.GetPoseBoneIndexForBoneName(N)) != INDEX_NONE) break;
			if (Idx == INDEX_NONE) continue;
			const FCompactPoseBoneIndex C = Req.MakeCompactPoseIndex(FMeshPoseBoneIndex(Idx));
			if (C == INDEX_NONE) continue;
			FTransform T = CS.GetComponentSpaceTransform(C);
			const FQuat Turn = FQuat(FVector::UpVector, FMath::DegreesToRadians(Look.X * Share[b]));
			const FQuat Nod = FQuat(Turn.RotateVector(FVector::ForwardVector), FMath::DegreesToRadians(Look.Y * Share[b]));
			T.SetRotation(Nod * Turn * T.GetRotation());
			TArray<FBoneTransform> Put; Put.Add(FBoneTransform(C, T));
			CS.LocalBlendCSBoneTransforms(Put, 1.f);
		}
		FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(CS, Output.Pose);
	}
	return true;
}
