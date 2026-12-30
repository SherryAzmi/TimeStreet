"""Side shots of Dad standing and walking, and a check nothing broke (shots/dr_pol_*.png)."""
import time, glob, os, shutil, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv[1]")].replace('import sys, time, glob, os, shutil, drv', 'import sys'))
SIDE = """f = one(unreal.TSScenarioDirector).father; p = pc.get_controlled_pawn()
to = f.get_actor_location() + f.get_actor_right_vector() * 260
p.set_actor_location(to, False, True)
d = f.get_actor_location() - to
pc.set_control_rotation(unreal.Rotator(pitch=-12, yaw=unreal.MathLibrary.atan2(d.y, d.x) * 57.2958, roll=0))"""
begin(0); wait(3); ev(SIDE); wait(1.5); shot('pol_stand')
ev("one(unreal.TSBalloon).interact(pc.get_controlled_pawn())"); wait(3.4)
for i in range(4):
    ev(SIDE); wait(0.3); shot('pol_walk%d' % i)
end()
