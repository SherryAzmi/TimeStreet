import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
B = 2.0
cap.capture('f_bed', (-9180, 2900, 190), (-8250, 2560, 70), 85, bias=B)
cap.capture('f_bed2', (-8160, 2780, 180), (-8900, 2700, 90), 95, bias=B)
cap.capture('f_live', (-9330, 3330, 190), (-9680, 4200, 70), 90, bias=B)
cap.capture('f_dine', (-9330, 3320, 190), (-9680, 2350, 70), 90, bias=B)
cap.capture('f_door', (-9350, 2795, 160), (-9800, 3350, 100), 90, bias=B)
cap.capture('f_tv', (-9820, 4330, 170), (-9500, 3600, 70), 95, bias=B)
