from cine_lib import *
play(); time.sleep(2)
ev("""GS.get_game_instance(w).reset_progress(); gm.start_round(); p = pc.get_controlled_pawn()
p.set_actor_location(unreal.Vector(-11700, 870, 100), False, True); pc.set_control_rotation(unreal.Rotator(pitch=0, yaw=0, roll=0))""")
e = time.time() + 40; near = 1e9; far = 0
while time.time() < e:
    r = drv.run(H + "a = [a for a in GS.get_all_actors_of_class(w, unreal.TSStoryCharacter) if a.get_actor_label().startswith('Passerby')][0]; c = GS.get_player_camera_manager(w,0).get_camera_location(); L = a.get_actor_location(); print(round(((L.x-c.x)**2+(L.y-c.y)**2)**.5), round(L.x), round(L.y), str(a.get_char_state()))").split()
    try: d = int(r[0])
    except Exception: continue
    if d < near: near = d; print('closest so far', r[:3])
    if int(r[1]) < -12300: print('passed', r); break
    time.sleep(.1)
print('NEAREST cm', near); stop()
