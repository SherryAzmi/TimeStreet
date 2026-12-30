#include "TSAnimTools.h"
#include "Animation/Skeleton.h"
#include "Engine/SkeletalMesh.h"
#if WITH_EDITOR
#include "MeshDescription.h"
#include "SkeletalMeshAttributes.h"
#endif

void UTSAnimTools::KeepBodyProportions(USkeleton* Skeleton)
{
	if (!Skeleton) return;
	const FReferenceSkeleton& Ref = Skeleton->GetReferenceSkeleton();
	Skeleton->Modify();
	for (int32 I = 0; I < Ref.GetNum(); ++I)
		Skeleton->SetBoneTranslationRetargetingMode(I, EBoneTranslationRetargetingMode::Skeleton);
	const int32 Hips = Ref.FindBoneIndex(TEXT("Hips"));
	if (Hips != INDEX_NONE) Skeleton->SetBoneTranslationRetargetingMode(Hips, EBoneTranslationRetargetingMode::AnimationScaled);
	Skeleton->MarkPackageDirty();
}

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
