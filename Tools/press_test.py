"""Try 1: how close does Dad's fingertip get to the crosswalk button (no screenshots)."""
import time
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
begin(0); wait(2)
ev("one(unreal.TSBalloon).interact(pc.get_controlled_pawn())")
M = """f = one(unreal.TSScenarioDirector).father; v = f.mesh.get_socket_location('RightHandIndex4')
k = unreal.Vector(-10629.2, 1380, 132)
print('MEASURE step %d tip %.1f %.1f %.1f gap %.1f' % (one(unreal.TSScenarioDirector).get_walk_step(), v.x, v.y, v.z, (v - k).length()))"""
best = 999.0
for i in range(300):
    r = drv.run(H + M).split()
    if len(r) > 8 and r[0] == 'MEASURE':
        if r[2] == '2': best = min(best, float(r[8])); print(' '.join(r))
        elif best < 999: break
    time.sleep(0.12)
print('closest gap between fingertip and button: %.1f cm' % best)
end()
