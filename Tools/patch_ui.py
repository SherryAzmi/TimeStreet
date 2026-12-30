import os
os.chdir(r'C:\ohq\unreal\Shahrat\Source\Shahrat')

def sub(p, a, b, count=1):
    s = open(p, encoding='utf8').read()
    assert a in s, (p, a[:70])
    open(p, 'w', encoding='utf8').write(s.replace(a, b, count))

# ---- story character: lying position, static-people support, mirrored shoe for the Asian boy
sub('TSStoryCharacter.h', '	UPROPERTY(EditAnywhere, BlueprintReadWrite) float WalkSpeed = 140.f;',
'''	/** Height of the placeholder (relative to the capsule centre) while the character lies on the ground. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Look") float PlaceholderLyingZ = -60.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) float WalkSpeed = 140.f;''')
sub('TSStoryCharacter.h', '	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* Placeholder;',
'''	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) UStaticMeshComponent* Placeholder;
	UPROPERTY() USkeletalMeshComponent* MirroredShoe = nullptr;''')
sub('TSStoryCharacter.h', '	float Dist = 0.f, Dir = 1.f, FallLeft = 0.f;',
'''	float Dist = 0.f, Dir = 1.f, FallLeft = 0.f;
	FQuat PlaceholderBaseRot = FQuat::Identity;
	FVector PlaceholderBaseLoc = FVector::ZeroVector;
	void AddMirroredShoe();''')
sub('TSStoryCharacter.cpp', '#include "PhysicsEngine/PhysicsAsset.h"',
'''#include "PhysicsEngine/PhysicsAsset.h"
#include "Engine/SkinnedAssetCommon.h"
#include "Engine/SkeletalMesh.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "Rendering/SkeletalMeshLODRenderData.h"''')
sub('TSStoryCharacter.cpp', '''void ATSStoryCharacter::BeginPlay()
{
	Super::BeginPlay();
	UpdateVisibility();''', '''void ATSStoryCharacter::AddMirroredShoe()
{
	// The Asian boy model only ships with a LEFT shoe. Show it again, mirrored, on the other foot.
	USkeletalMesh* Asset = Mesh->GetSkeletalMeshAsset();
	if (!Asset || MirroredShoe || !Asset->GetName().Contains(TEXT("Asian_Boy"))) return;
	static const TCHAR* ShoeSlots[] = { TEXT("Sole"), TEXT("AnklePadding"), TEXT("Sidewalls"), TEXT("Ties"), TEXT("Socks"), TEXT("SideWallTrim"),
		TEXT("SideWallStripe"), TEXT("ToeCap"), TEXT("TieEdge"), TEXT("TongueEdge"), TEXT("AnklePaddingStripe"), TEXT("SockStripe1"), TEXT("SockStripe2"), TEXT("Tongue") };
	MirroredShoe = NewObject<USkeletalMeshComponent>(this, TEXT("MirroredShoe"));
	MirroredShoe->SetSkeletalMeshAsset(Asset);
	MirroredShoe->SetupAttachment(Mesh);
	MirroredShoe->SetRelativeScale3D(FVector(-1.f, 1.f, 1.f));
	MirroredShoe->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	MirroredShoe->SetLeaderPoseComponent(Mesh);
	MirroredShoe->RegisterComponent();
	if (const FSkeletalMeshRenderData* RD = Asset->GetResourceForRendering())
	{
		if (RD->LODRenderData.Num() > 0)
		{
			const FSkeletalMeshLODRenderData& LOD = RD->LODRenderData[0];
			for (int32 S = 0; S < LOD.RenderSections.Num(); ++S)
			{
				const int32 MatIdx = LOD.RenderSections[S].MaterialIndex;
				const FName Slot = Asset->GetMaterials().IsValidIndex(MatIdx) ? Asset->GetMaterials()[MatIdx].MaterialSlotName : NAME_None;
				bool bShoe = false;
				for (const TCHAR* N : ShoeSlots) { if (Slot == FName(N)) { bShoe = true; break; } }
				MirroredShoe->ShowMaterialSection(MatIdx, S, bShoe, 0);
			}
		}
	}
}

void ATSStoryCharacter::BeginPlay()
{
	Super::BeginPlay();
	UpdateVisibility();
	PlaceholderBaseRot = Placeholder->GetRelativeRotation().Quaternion();
	PlaceholderBaseLoc = Placeholder->GetRelativeLocation();
	AddMirroredShoe();''')
sub('TSStoryCharacter.cpp', '''	Placeholder->SetRelativeRotation(bDown ? FRotator(90, 0, 0) : FRotator::ZeroRotator);
	Placeholder->SetRelativeLocation(bDown ? FVector(0, 0, -60) : FVector::ZeroVector);''',
'''	// falls forward (face down) about the character's own side-to-side axis, keeping the model's own turn
	Placeholder->SetRelativeRotation(bDown ? FQuat(FRotator(-90.f, 0.f, 0.f)) * PlaceholderBaseRot : PlaceholderBaseRot);
	Placeholder->SetRelativeLocation(bDown ? FVector(PlaceholderBaseLoc.X, PlaceholderBaseLoc.Y, PlaceholderLyingZ) : PlaceholderBaseLoc);''')

# ---- skip key on screen (both cutscenes, every attempt)
sub('TSDreamDirector.cpp', '''bool ATSDreamDirector::CanSkip() const
{
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	return GI && GI->AttemptsUsed > 0;
}''', '''bool ATSDreamDirector::CanSkip() const
{
	const UTSGameInstance* GI = Cast<UTSGameInstance>(GetGameInstance());
	return bAlwaysSkippable || (GI && GI->AttemptsUsed > 0);
}''')
sub('TSDreamDirector.h', '	UPROPERTY(EditAnywhere, BlueprintReadWrite) USoundBase* BrakeSound = nullptr;',
'''	/** When false the dream can only be skipped after the first attempt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite) bool bAlwaysSkippable = true;
	UPROPERTY(EditAnywhere, BlueprintReadWrite) USoundBase* BrakeSound = nullptr;''')
sub('TSEndingDirector.cpp', 'if (PC && T > 1.f && PC->WasInputKeyJustPressed(EKeys::Enter)) T = Total;',
    'if (PC && T > 0.6f && (PC->WasInputKeyJustPressed(EKeys::Enter) || PC->WasInputKeyJustPressed(EKeys::SpaceBar))) T = Total;')

sub('TSWidgets.h', '	void SetCinematic(bool bOn, const FText& Caption, const FText& SkipText);',
    '	void SetCinematic(bool bOn, const FText& Caption, bool bShowSkip);')
sub('TSWidgets.h', '	UPROPERTY() UTextBlock* Skip = nullptr;',
'''	UPROPERTY() UWidget* SkipRow = nullptr;
	UPROPERTY() UBorder* SkipKeyA = nullptr;
	UPROPERTY() UBorder* SkipKeyB = nullptr;''')
sub('TSWidgets.cpp', '''	Skip = MakeText(T, FText::GetEmpty(), 13, FLinearColor(1, 1, 1, 0.55f));
	Place(Cinematic, Skip, FVector2D(1, 0.95f), FVector2D(1, 0.5f), FVector2D(-30, 0));''', '''	// the skip prompt: two key caps and a label, bottom right
	UHorizontalBox* SkipBox = T->ConstructWidget<UHorizontalBox>();
	auto KeyCap = [&](const TCHAR* Label) -> UBorder*
	{
		UBorder* Cap = MakePanel(T, FLinearColor(0.93f, 0.93f, 0.93f, 0.96f), 7.f, FMargin(14, 5, 14, 7));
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
	Place(Cinematic, SkipBox, FVector2D(1, 0.95f), FVector2D(1, 0.5f), FVector2D(-34, 0));''')
sub('TSWidgets.cpp', '''void UTSHUDWidget::SetCinematic(bool bOn, const FText& InCaption, const FText& SkipText)
{
	if (!Cinematic) return;
	Visible(Cinematic, bOn);
	Caption->SetText(InCaption);
	Skip->SetText(SkipText);
}''', '''void UTSHUDWidget::SetCinematic(bool bOn, const FText& InCaption, bool bShowSkip)
{
	if (!Cinematic) return;
	Visible(Cinematic, bOn);
	Caption->SetText(InCaption);
	Visible(SkipRow, bOn && bShowSkip);
	// gentle pulse so the prompt is noticed
	const float Pulse = 0.78f + 0.22f * FMath::Sin(FPlatformTime::Seconds() * 4.0);
	if (SkipKeyA) SkipKeyA->SetRenderOpacity(Pulse);
	if (SkipKeyB) SkipKeyB->SetRenderOpacity(Pulse);
}''')
s = open('TSHUD.cpp', encoding='utf8').read()
s = s.replace('HUDWidget->SetCinematic(false, FText::GetEmpty(), FText::GetEmpty());', 'HUDWidget->SetCinematic(false, FText::GetEmpty(), false);')
s = s.replace('''HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(),
			It->CanSkip() ? LOCTEXT("SkipSpace", "[Space] skip") : FText::GetEmpty());''',
              'HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), It->CanSkip());')
s = s.replace('HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), LOCTEXT("SkipEnter", "[Enter] skip"));',
              'HUDWidget->SetCinematic(true, bSubtitles ? It->GetCaption() : FText::GetEmpty(), true);')
open('TSHUD.cpp', 'w', encoding='utf8').write(s)
print('patched OK')
