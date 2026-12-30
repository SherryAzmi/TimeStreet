import json, time, os, drv
vp = open('vshot2.py').read()
ue = "import unreal\nue=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)\n"
cam = drv.run(ue + "l,r=ue.get_level_viewport_camera_info(); print(l.x,l.y,l.z,r.pitch,r.yaw,r.roll)").split()
for n, f, t in [('g_house', (-11700,2500,300), (-9900,3250,330)), ('g_door', (-10400,3000,170), (-9900,3220,150)),
                ('g_out', (-10150,3200,170), (-13500,1500,350)), ('g_east', (-12600,-2500,300), (-9700,-1700,350)), ('g_side', (-10300,1200,170), (-9700,2600,300))]:
    p = 'shots/%s.png' % n
    if os.path.exists(p): os.remove(p)
    json.dump({'from': f, 'to': t, 'name': n}, open('shots/view.json', 'w'))
    drv.run(vp)
    for i in range(16):
        time.sleep(0.5)
        if os.path.exists(p): break
    time.sleep(1); print(n, os.path.exists(p))
if len(cam) == 6:
    drv.run(ue + "ue.set_level_viewport_camera_info(unreal.Vector(%s,%s,%s), unreal.Rotator(pitch=%s,yaw=%s,roll=%s))" % tuple(cam))
