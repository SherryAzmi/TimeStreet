"""Frame time in the street and the house, with the editor's background slowdown off for the test (put back after). Compares with the new extras off."""
src = open('face_shot.py', encoding='utf8').read()
exec(src[:src.index("begin(2); wait(2)")])
TH = "s = unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings')); "
old = 'True' in ed(TH + "print(s.get_editor_property('throttle_cpu_when_not_foreground'))")
ed(TH + "s.set_editor_property('throttle_cpu_when_not_foreground', False)")
def measure(label):
    time.sleep(2.0); d = []
    for i in range(40):
        r = drv.run(H + "print('DT', GS.get_world_delta_seconds(w))")
        if 'DT' in r: d.append(float(r.split()[1]))
        time.sleep(.03)
    d.sort(); m = d[len(d) // 2]; print('%-22s %.1f ms = %d fps' % (label, m * 1000, round(1 / m)))
CV = "[unreal.SystemLibrary.execute_console_command(w, c) for c in %r]"
try:
    begin(0); wait(1)
    for place, c in (('street', "look(V(-10900,700,150), V(-10050,1500,210), 80)"), ('house', "look(V(-8900,2400,110), V(-8240,2850,170), 90)")):
        ev(CAM + "V = unreal.Vector\n" + c); measure(place + ' new')
        ev(CV % ['r.VolumetricFog 0']); measure(place + ' without haze'); ev(CV % ['r.VolumetricFog 1'])
finally:
    end(); ed(TH + "s.set_editor_property('throttle_cpu_when_not_foreground', %s)" % old); print('background setting back to', old)
