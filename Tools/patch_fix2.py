src=open('C:/ohq/unreal/Shahrat/Tools/patch_move.py').read().split("patch('TSStoryCharacter.h'")[0]; exec(src)
patch('TSWidgets.cpp',[('SpawnSound2D(this, VoiceQueue[0].Sound, 2.0f)','SpawnSound2D(this, VoiceQueue[0].Sound, 1.2f)')])
patch('TSGameMode.h',[('	UPROPERTY() TArray<class USoundBase*> FilmSounds;','	UPROPERTY() TArray<class USoundBase*> FilmSounds;\n	UPROPERTY() TArray<UObject*> FilmCast;')])
patch('TSGameMode.cpp',[('FilmSounds.Add(S);\n','FilmSounds.Add(S);\n	for (const TCHAR* N : { TEXT("/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy.SM_cartoon_young_boy"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Hold.AS_Kid_Hold"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Walk.AS_Kid_Walk"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Run.AS_Kid_Run"), TEXT("/Game/TimeGame/Characters/Kid/AS_Kid_Sit.AS_Kid_Sit") })\n		if (UObject* O = LoadObject<UObject>(nullptr, N)) FilmCast.Add(O);\n')])
t=open('film_check.py').read(); import re
t='\n'.join(l for l in t.split('\n') if not l.startswith('ed(r"')); t=re.sub(r'stop\(\); ed\(.*','stop()',t)
t=t.replace("START = {","START = {'dream': 'pass', 'move': \"\"\"gi.reset_progress(); gm.start_round(); p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10250, 2900, 100), False, True); pc.set_control_rotation(unreal.Rotator(0, 0, -90))\"\"\",\n ")
t=t.replace("    try:\n        ti","    try:\n        pc_ = GS.get_player_controller(TSW, 0); P_ = pc_.get_controlled_pawn(); K_ = GS.get_player_camera_manager(TSW, 0); t_ = GS.get_time_seconds(TSW)\n        if %s and (2.5 < t_ < 6 or 8 < t_ < 10): P_.add_movement_input(P_.get_actor_forward_vector(), 1.0)\n        builtins.TSCAM.append((t_, K_.get_camera_location().to_tuple(), K_.get_camera_rotation().roll, P_.get_velocity().length(), P_.get_actor_location().to_tuple()))\n        ti")
t=t.replace("builtins.TSLOG = [];","builtins.TSLOG = []; builtins.TSCAM = [];").replace('slate_post_tick_callback(tick)""")','slate_post_tick_callback(tick)""" % (mode == \'move\'))')
t=t.replace("json.dump(builtins.TSLOG,","json.dump(builtins.TSCAM, open('C:/ohq/unreal/Shahrat/Tools/shots/cam.json', 'w')); json.dump(builtins.TSLOG,")
t+="""
C = json.load(open('shots/cam.json'))
if mode in ('move', 'dream'):
    nxt = 0; big = []
    for a, b in zip(C, C[1:]):
        dt = b[0] - a[0]
        if b[0] >= nxt: print('%.1f speed %d eye %.1f roll %.2f' % (b[0], b[3], b[1][2] - b[4][2], b[2])); nxt = b[0] + (.4 if mode == 'move' else 2)
        if 0 < dt < .06 and (math.dist(a[1], b[1]) / dt > 1100 or abs(a[2] - b[2]) > 1.5): big.append((round(b[0], 2), round(math.dist(a[1], b[1])), round(b[2] - a[2], 1)))
    print('CAMERA JUMPS', len(big), big[:12])
"""
open('film_check.py','w').write(t)
