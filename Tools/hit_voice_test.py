"""When Dad is hit: which of the crash sound and the story voice plays first."""
import time, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
P = """sd = one(unreal.TSScenarioDirector)
n = [c.get_editor_property('sound').get_name() for c in unreal.ObjectIterator(unreal.AudioComponent) if c.get_world() == w and c.is_playing() and c.get_editor_property('sound')]
print('S', int(sd.was_father_hit()), ' '.join(x for x in n if x.startswith('V_') or x == 'SW_Impact') or '-')"""
begin(0); wait(2); ev("one(unreal.TSBalloon).interact(pc.get_controlled_pawn())")
t0 = None
for i in range(200):
    r = drv.run(H + P).split()
    if len(r) > 2 and r[1] == '1':
        t0 = t0 or time.time()
        print('HIT +%.1f s: %s' % (time.time() - t0, ' '.join(r[2:])))
        if time.time() - t0 > 4.5: break
    time.sleep(0.35)
end()
