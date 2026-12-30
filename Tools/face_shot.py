"""Close looks at Dad's phone hand, his face while talking, and the street people (shots/dr_fc_*.png)."""
import time, glob, os, shutil, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv[1]")].replace('import sys, time, glob, os, shutil, drv', 'import sys'))
CAM = """import math
def look(at, frm, fov=40):
    p = pc.get_controlled_pawn(); p.set_actor_enable_collision(False); p.character_movement.disable_movement()
    cam = p.get_component_by_class(unreal.CameraComponent); cam.set_field_of_view(fov)
    p.set_actor_location(frm - (cam.get_world_location() - p.get_actor_location()), False, True); pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(frm, at))
def who(n): return [a for a in GS.get_all_actors_of_class(w, unreal.TSStoryCharacter) if a.mesh.get_skeletal_mesh_asset().get_name() == n][0]
def head(a): return a.mesh.get_socket_location('Head') + unreal.Vector(0, 0, 6)
f = who('Father'); F, R = f.get_actor_forward_vector(), f.get_actor_right_vector()
"""
begin(2); wait(2)
ev(CAM + "look(head(f) - unreal.Vector(0,0,12), head(f) + R * 130 + F * 40)"); wait(.4); shot('fc_ear_side')
ev(CAM + "look(head(f) - unreal.Vector(0,0,12), head(f) + R * 60 + F * 120)"); wait(.4); shot('fc_ear_front')
ev(CAM + "look(head(f) - unreal.Vector(0,0,12), head(f) + R * 70 - F * 110)"); wait(.4); shot('fc_ear_back')
for n, k in (('Crowd_2', 'call'), ('Passerby', 'text'), ('Crowd_3', 'back'), ('Crowd_1', 'watch')):
    ev(CAM + "a = who('%s'); look(a.get_actor_location() + unreal.Vector(0,0,15), a.get_actor_location() + a.get_actor_forward_vector() * %d + a.get_actor_right_vector() * 110 + unreal.Vector(0,0,40), 50)" % (n, -170 if k == 'back' else 190)); wait(.4); shot('fc_' + k)
ev("sd = one(unreal.TSScenarioDirector); sd.father.interact(pc.get_controlled_pawn())"); wait(.7)
ev(CAM + "look(head(f), head(f) + F * 95 + R * 12, 28)")
M = "f = one(unreal.TSScenarioDirector).father; print('jaw %.2f blink %.2f' % (f.mesh.get_morph_target('Jaw'), f.mesh.get_morph_target('Blink')))"
shot('fc_face0')
ev("one(unreal.TSScenarioDirector).choose_talk(0)")
for i in range(5): shot('fc_say%d' % i); ev(M)
end()
