"""The same views every time, to compare the lighting: light_shot.py <tag> -> shots/dr_L<tag>_*.png and a sheet"""
import sys as _s
TAG = _s.argv[1]
src = open('face_shot.py', encoding='utf8').read()
exec(src[:src.index("begin(2); wait(2)")])
V = "unreal.Vector"
VIEWS = [('dad', "look(head(f) - V(0,0,14), head(f) + F * 190 - R * 60, 50)"),
         ('talk', "look(head(f) - V(0,0,4), head(f) + F * 85 + R * 25, 45)"),
         ('corner', "look(V(-10900,700,150), V(-10050,1500,210), 80)"),
         ('road', "look(V(-11400,-1500,160), V(-11350,2100,260), 75)"),
         ('door', "look(V(-10800,900,120), V(-9900,2300,190), 85)"),
         ('across', "look(V(-10500,900,170), V(-12700,300,260), 60)"),
         ('bed', "look(V(-8900,2400,110), V(-8240,2850,170), 90)"),
         ('living', "look(V(-9500,4100,90), V(-8950,3350,170), 90)")]
begin(0); wait(1.5)
for n, c in VIEWS:
    ev(CAM + "V = unreal.Vector\n" + c); wait(1.6); shot('L%s_%s' % (TAG, n))
ev("GS.get_player_camera_manager(w, 0)")
end()
t = open('sheet_clean.ps1').read().splitlines()
t = ["$names = " + ','.join("'L%s_%s'" % (TAG, n) for n, _ in VIEWS) if l.startswith('$names') else l.replace('clean_sheet', 'L%s_sheet' % TAG) for l in t]
open('sheet_L.ps1', 'w').write('\n'.join(t))
import subprocess; subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', 'sheet_L.ps1'])
