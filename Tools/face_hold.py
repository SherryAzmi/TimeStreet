"""Dad's face held at chosen shapes, the ear, and the watch / text idles at the right moment (shots/dr_fd_*.png)."""
src = open('face_shot.py', encoding='utf8').read()
exec(src[:src.index("begin(2); wait(2)")])
begin(2); wait(1.5)
ev(CAM + "look(head(f) - unreal.Vector(0,0,10), head(f) + R * 95 + F * 95, 34)"); wait(.3); shot('fd_ear')
ev("sd = one(unreal.TSScenarioDirector); sd.father.set_actor_tick_enabled(False)")
for n, j, b in (('rest', 0, 0), ('talk', .45, 0), ('blink', 0, 1)):
    ev(CAM + "f.mesh.set_morph_target('Jaw', %g); f.mesh.set_morph_target('Blink', %g); look(head(f) + unreal.Vector(0,0,1), head(f) + F * 62 - R * 22, 34)" % (j, b)); wait(.2); shot('fd_' + n)
for n, k in (('Crowd_1', 'watch'), ('Passerby', 'text')):
    ev(CAM + "a = who('%s'); look(a.get_actor_location() + unreal.Vector(0,0,35), a.get_actor_location() + a.get_actor_forward_vector() * 150 - a.get_actor_right_vector() * 90 + unreal.Vector(0,0,60), 60)" % n)
    if k == 'watch':
        for i in range(60):
            if 'NOW' in (drv.run(H + CAM + "a = who('Crowd_1'); print('NOW' if a.mesh.get_socket_location('LeftHand').z > a.get_actor_location().z + 25 else 'no')") or ''): break
            time.sleep(.15)
    wait(.2); shot('fd_' + k)
end()
