"""Close photos of Dad on the phone: standing, then walking."""
import time, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
begin(1); wait(2.5)
V = """f = one(unreal.TSScenarioDirector).father; l = f.get_actor_location()
p = pc.get_controlled_pawn(); at = l + f.get_actor_forward_vector() * 80 + f.get_actor_right_vector() * 110
p.set_actor_location(unreal.Vector(at.x, at.y, 100), False, True)
pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(at.x, at.y, 164), l + unreal.Vector(0, 0, 40)))"""
ev(V); wait(0.6); shot('phone_stand')
ev("one(unreal.TSScenarioDirector).father.walk_to(unreal.Vector(-10450, 200, 102))"); wait(0.8); ev(V); shot('phone_walk')
end()
