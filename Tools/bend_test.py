"""Try 3: talk, then screenshots while Dad reaches for his phone (shots/dr_bend*.png)."""
import time, glob, os, shutil, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv[1]")].replace('import sys, time, glob, os, shutil, drv', 'import sys'))
begin(2); wait(1)
ev("""sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True)
sd.father.interact(p)""")
t0 = time.time()
while time.time() - t0 < 90:
    r = drv.run(H + "sd = one(unreal.TSScenarioDirector); sd.choose_talk(0); print('step', sd.get_walk_step())")
    if 'step 6' in r or 'step 7' in r: break
    time.sleep(0.4)
for k in range(6): shot('bend%d' % k)
end()
