"""Dad from the side on try 3 (shots/dr_back.png)."""
import time, glob, os, shutil, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv[1]")].replace('import sys, time, glob, os, shutil, drv', 'import sys'))
begin(2); wait(3)
ev("""f = one(unreal.TSScenarioDirector).father; p = pc.get_controlled_pawn()
to = f.get_actor_location() + f.get_actor_right_vector() * 110
p.set_actor_location(to, False, True)
d = f.get_actor_location() - to
pc.set_control_rotation(unreal.Rotator(pitch=-4, yaw=unreal.MathLibrary.atan2(d.y, d.x) * 57.2958, roll=0))""")
wait(1.5); shot('back_close')
end()
