"""New light in the dream, the kitchen, and the memories (the ending boy is kept out of the pictures), plus frame time."""
src = open('face_shot.py', encoding='utf8').read()
exec(src[:src.index("begin(2); wait(2)")])
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(.5)
    if now() >= 0: break
ev("GS.get_game_instance(w).reset_progress()"); t0 = now()
at(t0 + 8.4, 'L3_dream_wide'); at(t0 + 14.6, 'L3_dream_run'); at(t0 + 20.3, 'L3_dream_hit')
end(); begin(0); wait(1)
ev(CAM + "V = unreal.Vector\nlook(V(-8900,4000,90), V(-8250,3450,170), 90)"); wait(1.5); shot('L3_kitchen')
ev(CAM + "V = unreal.Vector\nlook(V(-10900,700,150), V(-10050,1500,210), 80)"); wait(1.5)
d = []
for i in range(25):
    r = drv.run(H + "print('DT', GS.get_world_delta_seconds(w))")
    if 'DT' in r: d.append(float(r.split()[1])); time.sleep(.05)
d.sort(); print('frame ms, middle', round(1000 * d[len(d) // 2], 1), 'worst', round(1000 * d[-1], 1))
# the ending on its own, with the boy shrunk away
HIDE = "one(unreal.TSScenarioDirector).boy.set_actor_scale3d(unreal.Vector(.001,.001,.001))"
ev(HIDE)
ev("""gi = GS.get_game_instance(w); sd = one(unreal.TSScenarioDirector); sd.set_editor_property('accident_green_at', 8.0); sd.set_editor_property('fate_delay', 6.0); gm.set_editor_property('max_attempts', 1)""")
t0 = now()
for i in range(120):
    if 'GAME_OVER' in drv.run(H + "print(str(gm.get_round_state()))") or now() < 0: break
    time.sleep(.5)
print('ending started after %.0f s' % (now() - t0))
t0 = now()
for k, dt in ((0, 5), (1, 15), (2, 27)):
    ev(HIDE); at(t0 + dt, 'L3_end%d' % k, HIDE)
end()
t = open('sheet_clean.ps1').read().splitlines()
N = ['L3_dream_wide', 'L3_dream_run', 'L3_dream_hit', 'L3_kitchen', 'L3_end0', 'L3_end1', 'L3_end2']
N = [n for n in N if os.path.exists('shots/dr_%s.png' % n)]
t = ["$names = " + ','.join("'%s'" % n for n in N) if l.startswith('$names') else l.replace('clean_sheet', 'L3_sheet') for l in t]
open('sheet_L.ps1', 'w').write('\n'.join(t))
import subprocess; subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', 'sheet_L.ps1'])
