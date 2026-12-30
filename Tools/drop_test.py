import sys, time
sys.argv = ['x', '0']
exec(open('story_test.py', encoding='utf8').read())
begin(2); wait(1)
ev("""sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True)
sd.father.interact(p)""")
wait(1.5)
for i in range(3):
    wait(5.5); print(ev(STATE)); ev("one(unreal.TSScenarioDirector).choose_talk(0)")
wait(3)
ev("p = pc.get_controlled_pawn(); p.set_actor_location(unreal.Vector(-10900, 1150, 100), False, True); pc.set_control_rotation(unreal.Rotator(pitch=-12, yaw=-125, roll=0))")
for i in range(150):
    r = ev(STATE) or ''
    if i % 5 == 0: print(r[:200])
    if ' step 7 ' in r:
        for k in range(6): shot('s5_drop%d' % k); time.sleep(0.35)
        break
    time.sleep(0.4)
for i in range(30):
    r = ev(STATE) or ''
    if 'hit True' in r: time.sleep(0.3); shot('s5_hit'); print(r[:200]); break
    time.sleep(0.5)
end()
