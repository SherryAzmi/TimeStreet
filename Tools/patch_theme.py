# warm, old-film look: cream letters, amber accents, brown-black panels; a gold marker instead of the blue arrow
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent / 'Source' / 'Shahrat'
def rep(f, old, new, count=1):
    p = R / f; s = p.read_text(encoding='utf8')
    assert s.count(old) == count, (f, old, s.count(old))
    p.write_text(s.replace(old, new), encoding='utf8')
W = 'TSWidgets.cpp'
rep(W, 'const FLinearColor PanelColor(0.015f, 0.015f, 0.025f, 0.82f);', 'const FLinearColor PanelColor(0.022f, 0.013f, 0.007f, 0.84f);\n\tconst FLinearColor Cream(0.93f, 0.86f, 0.72f, 1.f);')
rep(W, 'FLinearColor Color = FLinearColor::White)\n\t{', 'FLinearColor Color = FLinearColor(0.93f, 0.86f, 0.72f, 1.f))\n\t{')
rep(W, '\t\tFont.Size = Size;\n', '\t\tFont.Size = Size;\n\t\tFont.TypefaceFontName = FName(TEXT("Light"));\n\t\tFont.LetterSpacing = 40;\n')
rep(W, 'FLinearColor(0.01f, 0.01f, 0.02f, 0.6f), 14.f, FMargin(28, 4)', 'PanelColor, 4.f, FMargin(30, 4)')
rep(W, 'FLinearColor(0.92f, 0.92f, 0.92f, 0.95f), 6.f, FMargin(11, 1)', 'Cream, 4.f, FMargin(11, 1)')
rep(W, 'FLinearColor(0.93f, 0.93f, 0.93f, 0.96f), 7.f', 'Cream, 4.f')
rep(W, 'FLinearColor(0.f, 0.f, 0.f, 0.35f), 4.f, FMargin(28, 18)', 'PanelColor, 4.f, FMargin(28, 18)')
rep(W, 'bLow ? FLinearColor(1.f, 0.08f + 0.2f * Wave, 0.06f + 0.15f * Wave) : FLinearColor::White', 'bLow ? FLinearColor(0.9f, 0.16f + 0.2f * Wave, 0.05f) : Cream')
rep(W, 'B->SetBackgroundColor(FLinearColor(0.12f, 0.12f, 0.16f, 1.f));', 'B->SetBackgroundColor(FLinearColor(0.16f, 0.09f, 0.04f, 1.f));')
rep(W, 'bEnabled ? FLinearColor::White : FLinearColor(1, 1, 1, 0.3f)', 'bEnabled ? Cream : FLinearColor(0.93f, 0.86f, 0.72f, 0.3f)')
rep(W, 'Slider->SetSliderBarColor(FLinearColor(0.35f, 0.35f, 0.4f));', 'Slider->SetSliderBarColor(FLinearColor(0.28f, 0.19f, 0.1f));')
rep(W, 'FLinearColor(0.008f, 0.008f, 0.018f, 1.f) : FLinearColor(0, 0, 0, 0.72f)', 'FLinearColor(0.012f, 0.007f, 0.004f, 1.f) : FLinearColor(0.012f, 0.007f, 0.004f, 0.78f)')
p = R / 'TSHUD.cpp'; s = p.read_text(encoding='utf8')
a = s.index('\t\t\t// a glowing neon arrow'); b = s.index('\t\t};\n\t\tif (!It->IsTalking()')
s = s[:a] + '''			// a small gold diamond with a soft halo, breathing over the thing
			const double Now = FPlatformTime::Seconds();
			const float Bob = 4.f * FMath::Sin(Now * 2.0), Pulse = 0.75f + 0.25f * FMath::Sin(Now * 2.6);
			const FVector2D P(S.X, S.Y - 30.f + Bob);
			auto Diamond = [this, P](float W, float H, FLinearColor Col)
			{
				const FVector2D V[4] = { { 0.f, -H }, { W, 0.f }, { 0.f, H }, { -W, 0.f } };
				TArray<FCanvasUVTri> T;
				for (const int32 i : { 0, 2 })
				{
					FCanvasUVTri X; X.V0_Pos = P + V[i]; X.V1_Pos = P + V[i + 1]; X.V2_Pos = P + V[(i + 2) % 4];
					X.V0_Color = X.V1_Color = X.V2_Color = Col; T.Add(X);
				}
				Canvas->K2_DrawTriangle(nullptr, T);
			};
			Diamond(19.f, 25.f, FLinearColor(1.f, 0.55f, 0.15f, 0.10f * Pulse));
			Diamond(13.f, 18.f, FLinearColor(1.f, 0.6f, 0.18f, 0.22f * Pulse));
			Diamond(8.f, 12.f, FLinearColor(1.f, 0.72f, 0.28f, 0.95f));
			Diamond(3.f, 5.f, FLinearColor(1.f, 0.93f, 0.75f, 1.f));
''' + s[b:]
p.write_text(s, encoding='utf8')
