"""Tries 2 and 3 still end the way they should; one look at Dad walking on the phone (shots/dr_pw.png)."""
src = open('face_shot.py', encoding='utf8').read()
exec(src[:src.index("begin(2); wait(2)")])
S = "sd = one(unreal.TSScenarioDirector); print('step', sd.get_walk_step(), 'hit', sd.was_father_hit(), str(gm.get_round_state()).split('.')[-1])"
def until(text, sec, act=''):
    t = time.time(); r = ''
    while time.time() - t < sec:
        r = drv.run(H + act + S)
        if text in r: return r
        time.sleep(.2)
    return 'TIMEOUT ' + r[-200:]
begin(1); wait(1)
ev("GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton)[0].interact(pc.get_controlled_pawn())")
print('try2', until('step 4', 20)); time.sleep(1.2)
ev(CAM + "look(f.get_actor_location() + F * 60 + unreal.Vector(0,0,20), f.get_actor_location() + F * 160 + R * 190 + unreal.Vector(0,0,40), 60)"); shot('pw')
print('try2', until('hit True', 20)); end()
begin(2); wait(1)
ev("one(unreal.TSScenarioDirector).father.interact(pc.get_controlled_pawn())")
print('try3', until('hit True', 60, "one(unreal.TSScenarioDirector).choose_talk(0)\n")); end()
