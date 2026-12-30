import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
B = 3.0
cap.capture('n_west', (-10800, 600, 350), (-14400, 600, 350), 100, bias=B)
cap.capture('n_house', (-11700, 2700, 330), (-9900, 3250, 330), 90, bias=B)
cap.capture('n_door', (-10350, 3050, 170), (-9900, 3200, 140), 80, bias=B)
cap.capture('n_inside', (-9400, 3350, 170), (-9900, 3150, 130), 95, bias=B)
cap.capture('n_bed', (-8250, 3150, 200), (-9000, 2400, 100), 95, bias=B)
cap.capture('n_top', (-13500, 500, 6000), (-11200, 400, 0), 85, 1280, 960, bias=B)
cap.capture('n_east', (-12900, -2600, 400), (-9700, -2000, 300), 95, bias=B)
cap.capture('n_back', (-6200, 5600, 900), (-9000, 3300, 300), 75, bias=B)
print('ok')
