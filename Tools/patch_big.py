"""One-time source edit (2026-12-08): balloon chase, car hit, phones, phone drop, timing, fail screen, light close-up, talk,
neon arrow, play-area limits, tick-tock, kid voices and laughs."""
import shutil, os
S = r'C:\ohq\unreal\Shahrat\Source\Shahrat' + '\\'
BK = r'C:\ohq\unreal\Shahrat\Backup\src_before_big' + '\\'
os.makedirs(BK, exist_ok=True)
for f in os.listdir(S):
    if not os.path.exists(BK + f): shutil.copy(S + f, BK + f)
def sub(f, old, new, count=1):
    t = open(S + f, encoding='utf-8-sig').read()
    assert t.count(old) >= 1, (f, old[:80])
    open(S + f, 'w', encoding='utf-8').write(t.replace(old, new, count))

# ---------------- story character ----------------
sub('TSStoryCharacter.h', '\t/** While posing (reaching for the balloon), keep turning to face this. */',
    '''	/** Running after the balloon with a hand up. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Anim") UAnimationAsset* RunReachAnim = nullptr;
	/** While true, running uses RunReachAnim. */
	UPROPERTY(BlueprintReadWrite) bool bChaseReach = false;
	/** Someone in the crowd looking at a phone: the phone stays in the right hand. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Phone") bool bTextingPhone = false;
	/** The phone slips out of his pocket and falls to the ground (tumbles and bounces). */
	UFUNCTION(BlueprintCallable) void FallPhone();
	UFUNCTION(BlueprintPure) FVector GetPhoneLocation() const;
	UFUNCTION(BlueprintPure) bool IsPhoneFalling() const { return bPhoneFalling; }
	/** While posing (reaching for the balloon), keep turning to face this. */''')
sub('TSStoryCharacter.h', '\tvoid UpdateVisibility();\n};', '''	void UpdateVisibility();
	bool PhoneInHand() const;
	bool bPhoneFalling = false;
	FVector PhoneVel = FVector::ZeroVector;
	FRotator PhoneSpin = FRotator::ZeroRotator;
	float PhoneGroundZ = 0.f;
	int32 PhoneBounces = 0;
};''')
C = 'TSStoryCharacter.cpp'
sub(C, 'void ATSStoryCharacter::SetState(ETSCharState S)', '''bool ATSStoryCharacter::PhoneInHand() const { return Phone->IsVisible() && Phone->GetAttachParent() == Mesh; }

FVector ATSStoryCharacter::GetPhoneLocation() const { return Phone->GetComponentLocation(); }

void ATSStoryCharacter::FallPhone()
{
	const FVector Fwd = GetActorForwardVector(), Right = GetActorRightVector();
	Phone->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	// out of the right trouser pocket
	Phone->SetWorldLocationAndRotation(GetActorLocation() + Fwd * 10.f + Right * 19.f - FVector(0, 0, 4.f), FRotator(75.f, GetActorRotation().Yaw + 20.f, 0.f));
	Phone->SetWorldScale3D(PhoneScale);
	Phone->SetHiddenInGame(false);
	Phone->SetVisibility(true);
	PhoneVel = Fwd * 85.f - Right * 12.f + FVector(0, 0, 40.f);
	PhoneSpin = FRotator(-520.f, 70.f, 300.f);
	PhoneGroundZ = GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
	FHitResult G;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(TSPhoneGround), false, this);
	if (GetWorld()->LineTraceSingleByObjectType(G, GetActorLocation(), GetActorLocation() - FVector(0, 0, 300), FCollisionObjectQueryParams(ECC_WorldStatic), Q))
		PhoneGroundZ = G.ImpactPoint.Z;
	PhoneGroundZ += PhoneScale.Z * 50.f;
	PhoneBounces = 0;
	bPhoneFalling = true;
}

void ATSStoryCharacter::SetState(ETSCharState S)''')
sub(C, '\tcase ETSCharState::Idle: PlayAnim(IdleAnim, true); break;',
    '\tcase ETSCharState::Idle: PlayAnim(PhoneInHand() && PhoneAnim && !bTextingPhone ? PhoneAnim : IdleAnim, true); break;')
sub(C, '\tcase ETSCharState::Running: PlayAnim(RunAnim, true,', '\tcase ETSCharState::Running: PlayAnim(bChaseReach && RunReachAnim ? RunReachAnim : RunAnim, true,')
sub(C, '''	State = ETSCharState::Posing;
	PlayAnim(Anim ? Anim : IdleAnim, true, Rate);''', '''	State = ETSCharState::Posing;
	// standing still with the phone in hand means he is on a call
	if ((!Anim || Anim == IdleAnim) && PhoneInHand() && PhoneAnim && !bTextingPhone) Anim = PhoneAnim;
	PlayAnim(Anim ? Anim : IdleAnim, true, Rate);''')
sub(C, '\tPlayAnim(IdleAnim, true);\n}', '\tif (bTextingPhone) SetPhone(true);\n\tPlayAnim(IdleAnim, true);\n}')
sub(C, '''		bLyingStarted = true; KnockAnimLeft = 0.f;   // stays as the animation ends''', '''		bLyingStarted = true; KnockAnimLeft = 0.f;   // stays as the animation ends
		// carried by the bumper, then thrown ahead of the car (never inside it)
		KnockVel = Impulse; KnockSpin = 0.f; KnockGroundZ = GetActorLocation().Z; bKnockActive = true;''')
sub(C, '\tif (bKnockActive) TickKnock(DT);', '''	if (bKnockActive) TickKnock(DT);
	if (bPhoneFalling)
	{
		PhoneVel.Z -= 980.f * DT;
		FVector L = Phone->GetComponentLocation() + PhoneVel * DT;
		FRotator R = Phone->GetComponentRotation() + PhoneSpin * DT;
		if (PhoneBounces > 0) R = FMath::RInterpTo(R, FRotator(0.f, R.Yaw, 0.f), DT, 9.f);
		if (L.Z <= PhoneGroundZ)
		{
			L.Z = PhoneGroundZ;
			TSAudio::At(this, TEXT("SW_PhoneDrop"), L, PhoneBounces == 0 ? 1.1f : 0.5f, PhoneBounces == 0 ? 1.f : 1.15f);
			++PhoneBounces;
			if (PhoneVel.Z < -90.f && PhoneBounces < 3)
			{
				PhoneVel.Z = -PhoneVel.Z * 0.3f; PhoneVel.X *= 0.45f; PhoneVel.Y *= 0.45f; PhoneSpin *= 0.35f;
			}
			else { bPhoneFalling = false; R = FRotator(0.f, R.Yaw, 0.f); }
		}
		Phone->SetWorldLocationAndRotation(L, R);
	}''')
sub(C, '''	SetPhone(false);
	bKnockActive = false;''', '''	SetPhone(bTextingPhone);
	bChaseReach = false; bPhoneFalling = false;
	bKnockActive = false;''')

# ---------------- balloon: guided in front of the father ----------------
sub('TSBalloon.h', 'public:', '''public:
	/** Float in a straight line to this point (arriving after Seconds), then hover there just out of reach. */
	UFUNCTION(BlueprintCallable) void GuideTo(FVector Point, float Seconds);
	/** Let go: rise up and away. */
	UFUNCTION(BlueprintCallable) void EndGuide();''', 1)
t = open(S + 'TSBalloon.h', encoding='utf-8-sig').read()
i = t.rindex('};')
open(S + 'TSBalloon.h', 'w', encoding='utf-8').write(t[:i] + 'private:\n\tbool bGuided = false;\n\tFVector GuideFrom = FVector::ZeroVector, GuidePoint = FVector::ZeroVector;\n\tfloat GuideT = 0.f, GuideDur = 1.f;\n' + t[i:])
B = 'TSBalloon.cpp'
sub(B, 'void ATSBalloon::SetState(ETSBalloonState S)', '''void ATSBalloon::GuideTo(FVector Point, float Seconds)
{
	bGuided = true; GuideFrom = GetActorLocation(); GuidePoint = Point; GuideT = 0.f; GuideDur = FMath::Max(Seconds, 0.5f);
}

void ATSBalloon::EndGuide()
{
	if (!bGuided) return;
	bGuided = false;
	if (FloatPath && FloatPath->Spline) Dist = FloatPath->Spline->GetSplineLength();   // straight up from here
}

void ATSBalloon::SetState(ETSBalloonState S)''')
sub(B, '\tHolder = nullptr; Dist = 0.f;', '\tHolder = nullptr; Dist = 0.f; bGuided = false;')
sub(B, '''	if (State == ETSBalloonState::Floating && FloatPath && FloatPath->Spline)''', '''	if (State == ETSBalloonState::Floating && bGuided)
	{
		// drifts ahead of the father, just above his fingers, swaying so he almost gets it
		GuideT += DT;
		const float A = FMath::Clamp(GuideT / GuideDur, 0.f, 1.f);
		const FVector Flat = FMath::Lerp(GuideFrom, GuidePoint, FMath::InterpEaseOut(0.f, 1.f, A, 1.6f));
		const float Hover = FMath::Clamp(GuideT - GuideDur, 0.f, 2.f) / 2.f;
		const FVector Sway(12.f * FMath::Sin(Time * 1.7f) * Hover, 9.f * FMath::Sin(Time * 1.1f + 1.f) * Hover, 6.f * FMath::Sin(Time * 2.3f));
		SetActorLocation(Flat + Sway);
	}
	else if (State == ETSBalloonState::Floating && FloatPath && FloatPath->Spline)''')
sub(B, '\t\tDetachFromActor(FDetachmentTransformRules::KeepWorldTransform);\n\t\tHolder =', '\t\tDetachFromActor(FDetachmentTransformRules::KeepWorldTransform);\n\t\tbGuided = false;\n\t\tHolder =')

# ---------------- scenario director ----------------
H = 'TSScenarioDirector.h'
sub(H, 'float AccidentGreenAt = 45.f;', 'float AccidentGreenAt = 59.f;')
sub(H, 'enum ESeq : int32 { SeqToButton = 1, SeqPressing, SeqWaitRed, SeqToCurb, SeqToLane, SeqCar };',
    'enum ESeq : int32 { SeqToButton = 1, SeqPressing, SeqWaitRed, SeqToCurb, SeqToLane, SeqCar, SeqPhoneFall, SeqBending };')
sub(H, '\tUPROPERTY() class ACameraActor* CutCam = nullptr;', '\tUPROPERTY() class ACameraActor* CutCam = nullptr;\n\tUPROPERTY() class ACameraActor* PhoneCam = nullptr;\n\tFString Ask;\n\tbool bLightChanged = false;\n\tvoid GuideBalloon(float ArriveIn);')
D = 'TSScenarioDirector.cpp'
sub(D, 'TEXT("%sAS_PickUp.AS_PickUp")', 'TEXT("%sAS_BendPick.AS_BendPick")')
sub(D, '\t\tFather->Tags.AddUnique(TEXT("Father"));', '''		if (!Father->RunReachAnim) Father->RunReachAnim = LoadObject<UAnimationAsset>(nullptr, *FString::Printf(TEXT("%sAS_RunReach.AS_RunReach"), Anims));
		Father->Tags.AddUnique(TEXT("Father"));''')
sub(D, '''	if (HitCam)
	{''', '''	if (PhoneCam) { PhoneCam->Destroy(); PhoneCam = nullptr; }
	if (HitCam)
	{''')
# chase: hand up while running; the balloon flies ahead of him
sub(D, '''		Phase = ETSScenarioPhase::FatherChasing;
		Father->MoveAlong(FatherChasePath, true, false);
	}''', '''		Phase = ETSScenarioPhase::FatherChasing;
		Father->bChaseReach = true;
		Father->MoveAlong(FatherChasePath, true, false);
	}''')
sub(D, '''void ATSScenarioDirector::GoBack()
{''', '''void ATSScenarioDirector::GuideBalloon(float ArriveIn)
{
	if (!Balloon || !FatherChasePath || !FatherChasePath->Spline) return;
	USplineComponent* Sp = FatherChasePath->Spline;
	const float Len = Sp->GetSplineLength();
	const FVector End = Sp->GetLocationAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World);
	const FVector Dir = Sp->GetDirectionAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World).GetSafeNormal2D();
	// a little ahead of where he stops, the balloon just above his outstretched fingers
	Balloon->GuideTo(FVector(End.X, End.Y, End.Z + 150.f) + Dir * 105.f, ArriveIn);
}

void ATSScenarioDirector::GoBack()
{
	if (Balloon) Balloon->EndGuide();
	Father->bChaseReach = false;''')
sub(D, '''		Phase = ETSScenarioPhase::BalloonLoose;
		bChasePending = true; ChaseAt = Clock + FatherReaction;''', '''		Phase = ETSScenarioPhase::BalloonLoose;
		bChasePending = true; ChaseAt = Clock + FatherReaction;
		const float Run = (FatherChasePath && FatherChasePath->Spline && Father) ? FatherChasePath->Spline->GetSplineLength() / FMath::Max(Father->RunSpeed, 1.f) : 2.f;
		GuideBalloon(FatherReaction + Run + 0.15f);''')
sub(D, '''		Phase = ETSScenarioPhase::FatherDown;   // standing in the road, reaching for the balloon''', '''		Phase = ETSScenarioPhase::FatherDown;   // standing in the road, reaching for the balloon
		Father->bChaseReach = false;''')
# the hit: thrown along with the car's speed so the bumper never goes through him
sub(D, '\tif (Father && By) Father->Knockdown(By->GetActorForwardVector() * 600.f + FVector(0, 0, 250.f));',
    '''	if (Balloon) Balloon->EndGuide();
	if (Father && By) Father->Knockdown(By->GetActorForwardVector() * FMath::Clamp(By->GetSpeed() * 0.95f, 650.f, 950.f) + FVector(0, 0, 230.f));''')
sub(D, '''	TSAudio::TwoD(this, TEXT("SW_Impact"), 1.2f);''', '''	TSAudio::TwoD(this, TEXT("SW_Impact"), 1.0f);''')
# phone drop: falls, a camera low on the road shows it, then he bends down for it
sub(D, '''			// the phone slips out of his pocket; he bends down for it as the light changes
			Father->PoseOnce(Father->PickUpAnim);
			const FVector Drop = Father->GetActorLocation() + Father->GetActorForwardVector() * 45.f - FVector(0, 0, 88.f);
			Father->DropPhone(Drop);
			TSAudio::At(this, TEXT("SW_PhoneDrop"), Drop, 1.2f);
			ATSBurst::Spawn(this, Drop + FVector(0, 0, 5), 6, FLinearColor(0.35f, 0.35f, 0.38f), 120.f, 0.02f, 0.6f, 600.f);
			Speak(TEXT("Oh no, my phone!"), 3.f);
			if (Controller) Controller->ForceState(ETSLightState::CarGreen, 60.f);
			SendCar(TEXT("His phone fell on the crossing. He bent down to pick it up\\nand did not see the light turn green."));''', '''			// the phone slips out of his pocket; a camera low on the road watches it fall
			Seq = SeqPhoneFall;
			Father->SetPhone(false);
			Father->Pose(Father->IdleAnim);
			Father->FallPhone();
			if (APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0))
			{
				const FVector F = Father->GetActorForwardVector(), R = Father->GetActorRightVector();
				const FVector From = Father->GetActorLocation() + F * 150.f - R * 130.f - FVector(0, 0, 62.f);
				PhoneCam = GetWorld()->SpawnActor<ACameraActor>(From, (Father->GetActorLocation() - FVector(0, 0, 30) - From).Rotation());
				if (PhoneCam) { PhoneCam->GetCameraComponent()->bConstrainAspectRatio = false; PhoneCam->GetCameraComponent()->SetFieldOfView(70.f); PC->SetViewTargetWithBlend(PhoneCam, 0.3f); }
			}''')
sub(D, '''	if (Seq == SeqPressing && SeqT >= 2.3f)''', '''	if (Seq == SeqPhoneFall || Seq == SeqBending)
	{
		if (PhoneCam)
		{
			const FVector Look = FMath::Lerp(Father->GetPhoneLocation(), Father->GetActorLocation() - FVector(0, 0, 20), Seq == SeqBending ? 0.5f : 0.25f);
			PhoneCam->SetActorRotation(FMath::RInterpTo(PhoneCam->GetActorRotation(), (Look - PhoneCam->GetActorLocation()).Rotation(), DT, 5.f));
		}
		if (Seq == SeqPhoneFall && SeqT >= 0.5f && SayLeft <= 0.f) Speak(TEXT("Oh no, my phone!"), 3.f);
		if (Seq == SeqPhoneFall && SeqT >= 1.4f && !Father->IsPhoneFalling())
		{
			Seq = SeqBending; SeqT = 0.f;
			Father->FaceTowards(Father->GetPhoneLocation());
			Father->PoseOnce(Father->PickUpAnim);
		}
		else if (Seq == SeqBending && SeqT >= 1.1f)
		{
			Seq = SeqCar;
			if (Controller) Controller->ForceState(ETSLightState::CarGreen, 60.f);
			SendCar(TEXT("His phone fell on the crossing. He bent down to pick it up\\nand did not see the light turn green."));
		}
		return;
	}
	if (Seq == SeqPressing && SeqT >= 2.3f)''')
sub(D, '''		if (HitCam) { HitCam->GetCameraComponent()->bConstrainAspectRatio = false; HitCam->GetCameraComponent()->SetFieldOfView(80.f); PC->SetViewTargetWithBlend(HitCam, 0.8f, VTBlend_EaseInOut, 2.f); }''',
    '''		if (HitCam) { HitCam->GetCameraComponent()->bConstrainAspectRatio = false; HitCam->GetCameraComponent()->SetFieldOfView(80.f); PC->SetViewTargetWithBlend(HitCam, 0.8f, VTBlend_EaseInOut, 2.f); }
		if (PhoneCam) { PhoneCam->SetLifeSpan(1.5f); PhoneCam = nullptr; }''')
# the button cut: a close look at the light the player changed
sub(D, '''	if (Controller) Controller->ForceState(ETSLightState::CarYellow, 60.f);
	CutT = 0.f;''', '''	CutT = 0.f; bLightChanged = false;''')
sub(D, '''		if (CutT < 2.f)
		{
			// close on the traffic light as it turns red
			const FVector Light(-10650.f, 1380.f, 330.f);
			const FVector From = FMath::Lerp(FVector(-10930.f, 1820.f, 360.f), FVector(-10850.f, 1680.f, 345.f), FMath::SmoothStep(0.f, 2.f, CutT));''', '''		if (!bLightChanged && CutT >= 0.9f)
		{
			bLightChanged = true;
			if (Controller) Controller->ForceState(ETSLightState::CarYellow, 60.f);
		}
		if (CutT < 3.2f)
		{
			// close on the lamps of the light by the button the player pressed, as green goes to yellow
			const FVector Light(-10650.f, 1400.f, 430.f);
			const FVector From = FMath::Lerp(FVector(-10560.f, 1690.f, 470.f), FVector(-10615.f, 1545.f, 445.f), FMath::SmoothStep(0.f, 3.2f, CutT));''')
sub(D, 'CutT < 2.1f ? 1000.f : 6.f', 'CutT < 3.3f ? 1000.f : 6.f')
sub(D, '\tif (CutT < 4.5f) return;', '\tif (CutT < 5.6f) return;')
# talk: the boy's line is heard first; Dad puts the phone away after the first exchange
sub(D, '''			ReplyLeft -= DT;
			if (ReplyLeft <= 0.f && ++TalkStep >= 3) EndTalk();''', '''			const float Before = ReplyLeft;
			ReplyLeft -= DT;
			if (TalkStep == 0 && Before > 2.6f && ReplyLeft <= 2.6f && Father)
			{
				Father->SetPhone(false);            // "I'll call you back. There. It's in my pocket."
				Father->Pose(Father->IdleAnim);
			}
			if (ReplyLeft <= 0.f && ++TalkStep >= 3) EndTalk();''')
sub(D, '''	Reply = TalkReply[TalkStep][Choice];
	TSAudio::TwoD(this, TEXT("SW_TalkChoice"), 0.7f);
	ReplyLeft = 2.6f;''', '''	Reply = TalkReply[TalkStep][Choice];
	Ask = TalkAsk[TalkStep][Choice];
	TSAudio::TwoD(this, TEXT("SW_TalkChoice"), 0.7f);
	ReplyLeft = 2.6f + 2.4f;   // first the boy's words, then Dad's answer''')
sub(D, '''	if (ReplyLeft > 0.f) return FText::FromString(FString::Printf(TEXT("Dad: %s"), *Reply));''',
    '''	if (ReplyLeft > 2.6f) return FText::FromString(FString::Printf(TEXT("You: %s"), *Ask));
	if (ReplyLeft > 0.f) return FText::FromString(FString::Printf(TEXT("Dad: %s"), *Reply));''')
sub(D, 'else { Father->SetActorRotation(HomeRot); Father->Pose(TryNumber() >= 2 ? Father->PhoneAnim : Father->IdleAnim); }',
    'else { Father->SetActorRotation(HomeRot); Father->Pose(Father->IdleAnim); }')

# ---------------- dream: same chase ----------------
DD = 'TSDreamDirector.cpp'
sub(DD, '''		if (!bBalloon && D >= BalloonReleaseAt) { bBalloon = true; if (Balloon) Balloon->Release(); }
		if (!bRun && D >= FatherRunAt) { bRun = true; if (Father && ChasePath) Father->MoveAlong(ChasePath, true, false); }''', '''		if (!bBalloon && D >= BalloonReleaseAt)
		{
			bBalloon = true;
			if (Balloon && Father && ChasePath && ChasePath->Spline)
			{
				Balloon->Release();
				USplineComponent* Sp = ChasePath->Spline;
				const float Len = Sp->GetSplineLength();
				const FVector End = Sp->GetLocationAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World);
				const FVector Dir = Sp->GetDirectionAtDistanceAlongSpline(Len, ESplineCoordinateSpace::World).GetSafeNormal2D();
				Balloon->GuideTo(FVector(End.X, End.Y, End.Z + 150.f) + Dir * 105.f, FatherRunAt - BalloonReleaseAt + Len / FMath::Max(Father->RunSpeed, 1.f) + 0.15f);
			}
		}
		if (!bRun && D >= FatherRunAt) { bRun = true; if (Father && ChasePath) { Father->bChaseReach = true; Father->MoveAlong(ChasePath, true, false); } }''')
sub(DD, '''	if (Phase == ETSDreamPhase::Dream && C == Father) { Father->Pose(Father->ReachAnim); Father->PoseLookAt = Balloon; }''',
    '''	if (Phase == ETSDreamPhase::Dream && C == Father) { Father->bChaseReach = false; Father->Pose(Father->ReachAnim); Father->PoseLookAt = Balloon; }''')
sub(DD, '''	TSAudio::At(this, TEXT("SW_Impact"), Father ? Father->GetActorLocation() : GetActorLocation(), 1.3f);''',
    '''	TSAudio::TwoD(this, TEXT("SW_Impact"), 1.0f);''')

# ---------------- game mode: tick-tock, fail ----------------
G = 'TSGameMode.cpp'
sub(G, '''		TSAudio::TwoD(this, TEXT("SW_ClockTick"), 0.45f * (1.f + Urgency), 1.f + 0.15f * Urgency);''',
    '''		bTock = !bTock;
		TSAudio::TwoD(this, bTock ? TEXT("SW_ClockTock") : TEXT("SW_ClockTick"), 0.5f * (1.f + 0.6f * Urgency));''')
sub('TSGameMode.h', 'public:', 'private:\n\tbool bTock = false;\npublic:', 1)
sub(G, '''		CenterMessage = FText::FromString(FString::Printf(TEXT("%s\\nYou wake up again... (%d attempts left)"), *Reason.ToString(), MaxAttempts - Used));''',
    '''		static const TCHAR* Num[] = { TEXT("one"), TEXT("two"), TEXT("three") };
		CenterMessage = FText::FromString(FString::Printf(TEXT("You failed level %s\\n%s\\nYou wake up again... (%d attempts left)"), Num[FMath::Clamp(Used - 1, 0, 2)], *Reason.ToString(), MaxAttempts - Used));
		TSAudio::TwoD(this, TEXT("SW_Fail"), 0.9f);''')

# ---------------- HUD: red fail text, neon arrow, edge message ----------------
W = 'TSWidgets.h'
sub(W, '\tvoid SetCenterMessage(const FText& Message);', '\tvoid SetCenterMessage(const FText& Message, bool bFail = false);')
sub('TSWidgets.cpp', 'void UTSHUDWidget::SetCenterMessage(const FText& Message)\n{\n\tif (!Center) return;',
    'void UTSHUDWidget::SetCenterMessage(const FText& Message, bool bFail)\n{\n\tif (!Center) return;\n\tCenter->SetColorAndOpacity(FSlateColor(bFail ? FLinearColor(1.f, 0.06f, 0.04f) : FLinearColor::White));')
HU = 'TSHUD.cpp'
sub(HU, '#include "Kismet/KismetSystemLibrary.h"', '#include "Kismet/KismetSystemLibrary.h"\n#include "Engine/Canvas.h"\n#include "TSPlayerCharacter.h"')
sub(HU, '\tHUDWidget->SetCenterMessage(GM->GetCenterMessage());', '\tHUDWidget->SetCenterMessage(GM->GetCenterMessage(), RS == ETSRoundState::Failed);')
sub(HU, '''			const FVector S = Project(A->GetActorLocation() + FVector(0, 0, Up), false);
			if (S.Z > 0.f) DrawRect(FLinearColor(1.f, 0.72f, 0.15f, 0.9f), S.X - 5.f, S.Y - 5.f, 10.f, 10.f);''', '''			const FVector S = Project(A->GetActorLocation() + FVector(0, 0, Up), false);
			if (S.Z <= 0.f || !Canvas) return;
			// a glowing neon arrow pointing down at it, bobbing gently
			const double Now = FPlatformTime::Seconds();
			const float Bob = 7.f * FMath::Sin(Now * 3.2), Pulse = 0.8f + 0.2f * FMath::Sin(Now * 5.0);
			const FVector2D P(S.X, S.Y - 28.f + Bob);
			auto Arrow = [this, P](float Scale, FLinearColor Col)
			{
				const FVector2D V[7] = { {-7, -34}, {7, -34}, {7, -10}, {19, -10}, {0, 12}, {-19, -10}, {-7, -10} };
				TArray<FCanvasUVTri> T;
				auto Tri = [&](int32 a, int32 b, int32 c)
				{
					FCanvasUVTri X; X.V0_Pos = P + V[a] * Scale; X.V1_Pos = P + V[b] * Scale; X.V2_Pos = P + V[c] * Scale;
					X.V0_Color = X.V1_Color = X.V2_Color = Col; T.Add(X);
				};
				Tri(0, 1, 2); Tri(0, 2, 6); Tri(3, 4, 5);
				Canvas->K2_DrawTriangle(nullptr, T);
			};
			Arrow(1.9f, FLinearColor(0.1f, 0.9f, 1.f, 0.10f * Pulse));
			Arrow(1.45f, FLinearColor(0.1f, 0.9f, 1.f, 0.22f * Pulse));
			Arrow(1.15f, FLinearColor(0.2f, 1.f, 1.f, 0.55f));
			Arrow(1.f, FLinearColor(0.75f, 1.f, 1.f, 1.f));''')
sub(HU, '''	const UTSInteractionComponent* IC = Pawn ? Pawn->FindComponentByClass<UTSInteractionComponent>() : nullptr;''', '''	if (const ATSPlayerCharacter* PCh = Cast<ATSPlayerCharacter>(Pawn))
		if (PCh->IsAtEdge()) HUDWidget->SetBanner(FText::FromString(TEXT("You can't go that way.")), true);
	const UTSInteractionComponent* IC = Pawn ? Pawn->FindComponentByClass<UTSInteractionComponent>() : nullptr;''')

# ---------------- player: the town's limits ----------------
PH = 'TSPlayerCharacter.h'
t = open(S + PH, encoding='utf-8-sig').read()
i = t.index('public:') + len('public:')
t = t[:i] + '''
	/** The player can walk only inside this box (the street, the crossing and the house). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Limits") FVector2D PlayMin = FVector2D(-13300.f, -2200.f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Limits") FVector2D PlayMax = FVector2D(-8000.f, 4650.f);
	/** True for a moment after walking into the edge of the play area. */
	bool IsAtEdge() const { return GetWorld() && GetWorld()->GetTimeSeconds() < EdgeUntil; }''' + t[i:]
i = t.rindex('};')
t = t[:i] + 'private:\n\tfloat EdgeUntil = -10.f;\n' + t[i:]
open(S + PH, 'w', encoding='utf-8').write(t)
sub('TSPlayerCharacter.cpp', '''	AddMovementInput(Fwd, F);
	AddMovementInput(Right, Rt);''', '''	// an invisible wall at the edge of town: the push outwards is taken away, and the player is told
	FVector Move = Fwd * F + Right * Rt;
	const FVector Here = GetActorLocation();
	const float Pad = 30.f;
	auto Wall = [&](float Pos, float Lo, float Hi, float& Comp)
	{
		if ((Pos <= Lo + Pad && Comp < 0.f) || (Pos >= Hi - Pad && Comp > 0.f)) { Comp = 0.f; EdgeUntil = GetWorld()->GetTimeSeconds() + 1.5f; }
	};
	Wall(Here.X, PlayMin.X, PlayMax.X, Move.X);
	Wall(Here.Y, PlayMin.Y, PlayMax.Y, Move.Y);
	AddMovementInput(Move.GetClampedToMaxSize(1.f), 1.f);
	if (Here.X < PlayMin.X || Here.X > PlayMax.X || Here.Y < PlayMin.Y || Here.Y > PlayMax.Y)
		SetActorLocation(FVector(FMath::Clamp(Here.X, PlayMin.X, PlayMax.X), FMath::Clamp(Here.Y, PlayMin.Y, PlayMax.Y), Here.Z), true);''')

# ---------------- voices: the boy is a child; laughing in the ending ----------------
sub('TSWidgets.cpp', '\t\telse Say.RemoveFromStart(TEXT("You: "));', '\t\telse if (Say.RemoveFromStart(TEXT("You: "))) Who = TEXT("K");')
E = 'TSEndingDirector.cpp'
sub(E, '''	else if (Scene == EScene::Play)
	{''', '''	else if (Scene == EScene::Play)
	{
		// the boy laughing as his dad chases him
		for (const TPair<float, const TCHAR*>& L : { TPair<float, const TCHAR*>(2.4f, TEXT("SW_KidLaugh1")), TPair<float, const TCHAR*>(3.7f, TEXT("SW_DadCatch")), TPair<float, const TCHAR*>(5.0f, TEXT("SW_KidLaugh2")) })
		{
			FTimerHandle H;
			const TCHAR* Name = L.Value;
			GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateWeakLambda(this, [this, Name]() { TSAudio::TwoD(this, Name, 0.9f); }), L.Key, false);
		}''')
print('patched')
