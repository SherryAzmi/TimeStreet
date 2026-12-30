# one grab for the phone with the car arriving during it; no "Ending:" line; designed marker; cleaner UI
import pathlib
T = pathlib.Path(__file__).resolve().parent; R = T.parent / 'Source' / 'Shahrat'
def rep(p, old, new, count=1):
    s = p.read_text(encoding='utf8'); assert s.count(old) == count, (p.name, old, s.count(old)); p.write_text(s.replace(old, new), encoding='utf8')
def cut(p, start, end, new):
    s = p.read_text(encoding='utf8'); a = s.index(start); b = s.index(end, a); p.write_text(s[:a] + new + s[b:], encoding='utf8')
D = R / 'TSScenarioDirector.cpp'; DH = R / 'TSScenarioDirector.h'; C = R / 'TSStoryCar.cpp'; CH = R / 'TSStoryCar.h'; W = R / 'TSWidgets.cpp'; WH = R / 'TSWidgets.h'; H = R / 'TSHUD.cpp'
# ---- the phone: he drops, grabs once, and the car is already there
rep(D, 'if (Seq == SeqPhoneFall && SeqT >= 1.4f && !Father->IsPhoneFalling())', 'if (Seq == SeqPhoneFall && SeqT >= 1.f && !Father->IsPhoneFalling())')
rep(D, 'else if (Seq == SeqBending && SeqT >= 2.6f)', 'else if (Seq == SeqBending && SeqT >= 0.35f)')
rep(D, 'SendCar(TEXT("His phone fell on the crossing. He bent down to pick it up\\nand did not see the light turn green."));',
       'SendCar(TEXT("His phone fell on the crossing. He bent down to pick it up\\nand did not see the light turn green."), 0.95f);   // it lands as his fingers reach the phone')
rep(D, 'void ATSScenarioDirector::SendCar(const TCHAR* Reason)', 'void ATSScenarioDirector::SendCar(const TCHAR* Reason, float HitIn)')
rep(D, 'Car->DriveFate(Father->GetActorLocation());', 'Car->DriveFate(Father->GetActorLocation(), HitIn);')
rep(DH, 'void SendCar(const TCHAR* Reason);', 'void SendCar(const TCHAR* Reason, float HitIn = -1.f);')
rep(CH, 'void DriveFate(const FVector& Target);', '/** HitIn > 0: already close and fast, arriving in that many seconds. */\n\tvoid DriveFate(const FVector& Target, float HitIn = -1.f);')
rep(C, 'void ATSStoryCar::DriveFate(const FVector& Target)', 'void ATSStoryCar::DriveFate(const FVector& Target, float HitIn)')
rep(C, '\tTSAudio::At(this, HornSound, F0, 1.4f);\n', '''	if (HitIn > 0.f)
	{
		Speed = MaxSpeed * 1.6f;
		FateT = FMath::Clamp(1.f - Speed * HitIn / FateLen, 0.f, 0.9f);
		StepFate(0.f);
	}
	TSAudio::At(this, HornSound, GetActorLocation(), 1.4f);
''')
# ---- end screen: no "Ending:" line
rep(W, '\t\tAddText(EndName, 22, Warm, 14);\n', '')
# ---- buttons: flat dark glass, a thin gold edge, warm when pointed at
rep(W, 'B->SetBackgroundColor(FLinearColor(0.16f, 0.09f, 0.04f, 1.f));', '''auto Face = [](FLinearColor Fill, FLinearColor Edge, float Width)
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
	B->SetBackgroundColor(FLinearColor::White);''')
rep(W, 'UTextBlock* L = MakeText(WidgetTree, Text, 20,', 'UTextBlock* L = MakeText(WidgetTree, Text.ToUpper(), 16,')
rep(W, '\tB->AddChild(L);\n', '\tFilmFont(L, TEXT("Regular"), 220);\n\tB->AddChild(L);\n')
rep(W, 'Brush.OutlineSettings.Color = FSlateColor(FLinearColor(0.75f, 0.42f, 0.1f, 0.75f));', 'Brush.OutlineSettings.Color = FSlateColor(FLinearColor(0.75f, 0.42f, 0.1f, 0.35f));')
rep(W, 'Brush.OutlineSettings.Width = 1.5f;', 'Brush.OutlineSettings.Width = 1.f;')
# ---- clock: bare thin digits over a line that runs out with the time
rep(W, 'MakePanel(T, PanelColor, 4.f, FMargin(30, 4))', 'MakePanel(T, FLinearColor(0.f, 0.f, 0.f, 0.f), 0.f, FMargin(30, 4))')
rep(W, 'Place(Gameplay, ClockPanel, FVector2D(0.5f, 0), FVector2D(0.5f, 0), FVector2D(0, 18));', '''Place(Gameplay, ClockPanel, FVector2D(0.5f, 0), FVector2D(0.5f, 0), FVector2D(0, 14));
	USizeBox* LineBox = T->ConstructWidget<USizeBox>();
	LineBox->SetWidthOverride(180.f);
	LineBox->SetHeightOverride(2.f);
	TimeLine = T->ConstructWidget<UBorder>();
	LineBox->SetContent(TimeLine);
	Place(Gameplay, LineBox, FVector2D(0.5f, 0), FVector2D(0.5f, 0), FVector2D(0, 78));''')
rep(W, '\tClock->SetRenderScale(FVector2D(1.f + 0.12f * Wave));\n', '''	Clock->SetRenderScale(FVector2D(1.f + 0.12f * Wave));
	if (TimeLine)
	{
		TimeLine->SetBrushColor(bLow ? FLinearColor(0.9f, 0.16f, 0.05f) : FLinearColor(0.93f, 0.6f, 0.2f, 0.85f));
		TimeLine->SetRenderScale(FVector2D(FMath::Clamp(SecondsLeft / 60.f, 0.f, 1.f), 1.f));
	}
''')
rep(WH, '\tUPROPERTY() UBorder* BarTop = nullptr;\n', '\tUPROPERTY() UBorder* BarTop = nullptr;\n\tUPROPERTY() UBorder* TimeLine = nullptr;\n')
# ---- the marker: ringed diamond, what to do inside, how far below, held on the screen edge when out of view
cut(H, '\t\t// small gold marks over the things', '\t\tif (!It->IsTalking()', '''		// objective marker over the one thing this try is about
		auto Mark = [this, Pawn](const AActor* A, float Up, int32 Icon)
		{
			if (!A || A->IsHidden() || !Pawn || !Canvas || !PlayerOwner) return;
			const float Dist = FVector::Dist(A->GetActorLocation(), Pawn->GetActorLocation());
			const FVector World = A->GetActorLocation() + FVector(0, 0, Up);
			FVector CamLoc; FRotator CamRot;
			PlayerOwner->GetPlayerViewPoint(CamLoc, CamRot);
			const FVector Rel = CamRot.UnrotateVector(World - CamLoc);
			const float K = FMath::Max(0.6f, Canvas->ClipY / 900.f);
			const FVector S = Project(World, false);
			FVector2D P(S.X, S.Y - 26.f * K);
			const float Edge = 70.f * K;
			const bool bOff = Rel.X <= 0.f || P.X < Edge || P.X > Canvas->ClipX - Edge || P.Y < Edge || P.Y > Canvas->ClipY - Edge;
			if (bOff)
			{
				// slide it round the edge towards where the thing is
				const FVector2D Half(Canvas->ClipX * 0.5f - Edge, Canvas->ClipY * 0.5f - Edge);
				FVector2D Dir(Rel.Y, -Rel.Z);
				if (Rel.X <= 0.f) Dir.Y = FMath::Max(Dir.Y, FMath::Abs(Dir.X) * 0.6f + 1.f);
				Dir.Normalize();
				const float Reach = FMath::Min(Half.X / FMath::Max(FMath::Abs(Dir.X), 0.001f), Half.Y / FMath::Max(FMath::Abs(Dir.Y), 0.001f));
				P = FVector2D(Canvas->ClipX * 0.5f, Canvas->ClipY * 0.5f) + Dir * Reach;
			}
			const FLinearColor Gold(1.f, 0.66f, 0.2f, 1.f), Pale(1.f, 0.92f, 0.72f, 1.f), Dark(0.015f, 0.01f, 0.006f, 0.72f);
			const double Now = FPlatformTime::Seconds();
			auto Fill = [this](const TArray<FVector2D>& V, FVector2D C, FLinearColor Col)
			{
				TArray<FCanvasUVTri> Tris;
				for (int32 i = 0; i < V.Num(); ++i)
				{
					FCanvasUVTri X; X.V0_Pos = C; X.V1_Pos = V[i]; X.V2_Pos = V[(i + 1) % V.Num()];
					X.V0_Color = X.V1_Color = X.V2_Color = Col; Tris.Add(X);
				}
				Canvas->K2_DrawTriangle(nullptr, Tris);
			};
			auto Diamond = [](FVector2D C, float R) { return TArray<FVector2D>{ C + FVector2D(0, -R), C + FVector2D(R, 0), C + FVector2D(0, R), C + FVector2D(-R, 0) }; };
			auto Loop = [this](const TArray<FVector2D>& V, float Width, FLinearColor Col)
			{
				for (int32 i = 0; i < V.Num(); ++i) Canvas->K2_DrawLine(V[i], V[(i + 1) % V.Num()], Width, Col);
			};
			auto Ring = [](FVector2D C, float R) { TArray<FVector2D> V; for (int32 i = 0; i < 16; ++i) V.Add(C + FVector2D(FMath::Cos(i * PI / 8), FMath::Sin(i * PI / 8)) * R); return V; };
			// one slow wave going out, like a ping
			const float Wave = FMath::Frac(float(Now) / 1.8f);
			Loop(Diamond(P, (22.f + 16.f * Wave) * K), 1.2f * K, FLinearColor(Gold.R, Gold.G, Gold.B, 0.55f * (1.f - Wave)));
			Fill(Diamond(P, 22.f * K), P, Dark);
			Loop(Diamond(P, 22.f * K), 2.f * K, Gold);
			Loop(Diamond(P, 17.f * K), 1.f * K, FLinearColor(Gold.R, Gold.G, Gold.B, 0.35f));
			if (Icon == 0)        // balloon and its string
			{
				const FVector2D B = P + FVector2D(0, -3) * K;
				Fill(Ring(B, 6.f * K), B, Pale);
				Canvas->K2_DrawLine(B + FVector2D(0, 6) * K, B + FVector2D(2, 12) * K, 1.4f * K, Pale);
			}
			else if (Icon == 1)   // push button
			{
				Loop(Ring(P, 8.f * K), 1.6f * K, Pale);
				Fill(Ring(P, 3.5f * K), P, Pale);
			}
			else                  // speech
			{
				const TArray<FVector2D> Box = { P + FVector2D(-9, -7) * K, P + FVector2D(9, -7) * K, P + FVector2D(9, 4) * K, P + FVector2D(-9, 4) * K };
				Fill(Box, P + FVector2D(0, -1.5f) * K, Pale);
				Fill({ P + FVector2D(-5, 4) * K, P + FVector2D(1, 4) * K, P + FVector2D(-6, 10) * K }, P + FVector2D(-3, 6) * K, Pale);
			}
			const FString Far = FString::Printf(TEXT("%d m"), FMath::Max(1, FMath::RoundToInt(Dist / 100.f)));
			Canvas->K2_DrawText(GEngine->GetSmallFont(), Far, P + FVector2D(0, 31) * K, FVector2D(1.15f * K), Pale, 0.f, FLinearColor(0, 0, 0, 0.8f), FVector2D(1, 1), true);
		};
''')
rep(H, 'if (Try <= 1) Mark(It->Balloon, 130.f);', 'if (Try <= 1) Mark(It->Balloon, 130.f, 0);')
rep(H, 'Mark(*B, 30.f); }', 'Mark(*B, 30.f, 1); }')
rep(H, 'else Mark(It->Father, 125.f);', 'else Mark(It->Father, 125.f, 2);')
rep(H, '#include "Engine/Canvas.h"\n', '#include "Engine/Canvas.h"\n#include "Engine/Engine.h"\n')
# ---- the grab: down fast, one reach, fingers close, hold
p = T / 'make_bend_reach.py'; s = p.read_text(encoding='utf8')
a = s.index('FR = 240'); b = s.index('def bend_pos')
s = s[:a] + '''FR = 90
def ease(f): return 0.5 - 0.5 * math.cos(math.pi * min(1.0, f / 14.0))
# one single grab: the arm stretches out to the phone and the hand closes on it, and stays
GRAB = {'RightArm': 8.0, 'RightForeArm': 16.0, 'RightHand': 28.0}
def bend_rot(b, f):
    q = slerp(quat(base[b]), bend[b], ease(f))
    if b in GRAB and f > 12:
        u = min(1.0, (f - 12) / 14.0)
        q = qmul(q, axis_angle((1, 0, 0), GRAB[b] * u * u * (3 - 2 * u)))
    return q
''' + s[b:]
s = s.replace('for t in (1.1, 1.46):', 'for t in (0.5, 0.9):')
p.write_text(s, encoding='utf8')
