src=open('C:/ohq/unreal/Shahrat/Tools/patch_move.py').read().split("patch('TSStoryCharacter.h'")[0]; exec(src)
patch('TSAudio.h',[('TEXT("SW_Impact"), 1.5f)','TEXT("SW_Impact"), 1.1f)')])
names=[l.strip() for l in open('C:/ohq/unreal/Shahrat/Tools/film_names.txt') if l.strip()]
patch('TSGameMode.h',[('	virtual void BeginPlay() override;','	virtual void BeginPlay() override;\n	/** Every film sound, loaded before anything happens: the crash must not make the picture stop. */\n	UPROPERTY() TArray<class USoundBase*> FilmSounds;')])
patch('TSGameMode.cpp',[('	Super::BeginPlay();\n','	Super::BeginPlay();\n	for (const TCHAR* N : { '+', '.join('TEXT("%s")'%n for n in names)+' })\n		if (USoundBase* S = TSAudio::Load(N)) FilmSounds.Add(S);\n')])
patch('TSScenarioDirector.cpp',[('TEXT("SW_MusicMorning"), 0.5f)','TEXT("SW_MusicMorning"), 1.f)'),('TEXT("SW_MusicClean"), 0.6f)','TEXT("SW_MusicClean"), 1.f)'),('TEXT("SW_MusicSad"), 1.f)','TEXT("SW_MusicSad"), 1.2f)')])
patch('TSEndingDirector.h',[('	void BuildScenery();\n','	/** Runs on without a stop inside a scene, whatever the words do. */\n	float SceneT = 0.f;\n	void BuildScenery();\n')])
patch('TSEndingDirector.cpp',[
('	ShownShot = Index;\n','	ShownShot = Index; SceneT = 0.f;\n'),
('Animate(Shots[I], A * Shots[I].Duration, A);','{ SceneT += DT; Animate(Shots[I], SceneT, FMath::Min(SceneT / Shots[I].Duration, 1.f)); }'),
])
