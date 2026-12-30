import pathlib
R = pathlib.Path(__file__).resolve().parent.parent / 'Source' / 'Shahrat'
def rep(f, old, new, count=1):
    p = R / f; s = p.read_text(encoding='utf8')
    assert s.count(old) == count, (f, old, s.count(old))
    p.write_text(s.replace(old, new), encoding='utf8')
D = 'TSScenarioDirector.cpp'
# bystanders leave the picture while father and son talk, and stay out of the film that follows
rep(D, '\tif (CutT >= 0.f) { TickCut(DT); return; }\n', '''	if (CutT >= 0.f) { TickCut(DT); return; }
	if (IsTalking() || SaveT >= 0.f) HideBystanders();
''')
rep(D, 'void ATSScenarioDirector::ClearTheRoad()', '''void ATSScenarioDirector::HideBystanders()
{
	for (TActorIterator<ATSStoryCharacter> It(GetWorld()); It; ++It)
		if (*It != Father && *It != Boy) It->SetActorHiddenInGame(true);
}

void ATSScenarioDirector::ClearTheRoad()''')
rep('TSScenarioDirector.h', '\tvoid ClearTheRoad();\n', '\tvoid ClearTheRoad();\n\tvoid HideBystanders();\n')
# no celebration after a save: no words, flash, confetti or music; the morning simply goes on
p = R / D; s = p.read_text(encoding='utf8')
a = s.index('\tif (MorningMusic) { MorningMusic->FadeOut(4.f, 0.f);'); b = s.index('void ATSScenarioDirector::OnCarHit')
s = s[:a] + '}\n\n' + s[b:]
p.write_text(s, encoding='utf8')
rep(D, 'if (Before < 4.f && SaveT >= 4.f) StartWalkToWork();', 'if (Before < 1.5f && SaveT >= 1.5f) StartWalkToWork();')
rep(D, '// a moment to enjoy it, then he sets off for work', '// he simply sets off for work')
rep(D, '\tif (SaveMusic) { SaveMusic->FadeOut(2.8f, 0.f); SaveMusic = nullptr; }\n', '\tif (MorningMusic) { MorningMusic->FadeOut(2.8f, 0.f); MorningMusic = nullptr; }\n')
rep(D, '\tTSAudio::TwoD(this, TEXT("SW_StingTwist"), 1.1f);\n', '\tTSAudio::TwoD(this, TEXT("SW_StingTwist"), 1.1f);\n') 
s = p.read_text(encoding='utf8')
import re
s = '\n'.join(l for l in s.split('\n') if 'SaveMusic' not in l)
p.write_text(s, encoding='utf8')
h = R / 'TSScenarioDirector.h'; s = h.read_text(encoding='utf8')
s = '\n'.join(l for l in s.split('\n') if not any(k in l for k in ('SaveMusic', 'GetBanner', 'IsBannerDanger', 'The big "You saved him!"', 'bTwist = false;')))
s = s.replace('bool bTalked = false, bStaying = false, bWasChasing = false;', 'bool bTalked = false, bStaying = false, bWasChasing = false;')
h.write_text(s, encoding='utf8')
rep('TSHUD.cpp', '!It->GetBanner().IsEmpty()', 'It->HasSaved()')
rep('TSHUD.cpp', 'It->GetBanner().IsEmpty() && It->GetWalkStep() < 0', '!It->HasSaved() && It->GetWalkStep() < 0')
rep('TSHUD.cpp', '\t\tHUDWidget->SetBanner(It->GetBanner(), It->IsBannerDanger());\n', '')
# a save is not a film: no black bars, so it never feels like the end
rep('TSHUD.cpp', 'bFilm |= It->HasSaved() || It->IsTalking();', 'bFilm |= It->IsTalking();')
rep('TSHUD.cpp', 'HUDWidget->ShowGameplay(!bFilm && (', 'bool bAfterSave = false;\n\tfor (TActorIterator<ATSScenarioDirector> It(GetWorld()); It; ++It) { bAfterSave = It->HasSaved(); break; }\n\tHUDWidget->ShowGameplay(!bFilm && !bAfterSave && (')
# one quote to end on; the extra text screens are gone
E = 'TSEndingDirector.cpp'
p = R / E; s = p.read_text(encoding='utf8')
a = s.index('\tAdd(EScene::Card, 10.f, TEXT("Some people'); b = s.index('\tAdd(EScene::Walk')
s = s[:a] + s[b:]
a = s.index('\tAdd(EScene::Card, 9.f, TEXT("You cannot change time.'); b = s.index('\tWhere = Father->GetActorLocation();')
s = s[:a] + '\tAdd(EScene::Card, 9.f, TEXT("He is gone,\\nbut every walk beside him is still yours."));\n\n' + s[b:]
p.write_text(s, encoding='utf8')
