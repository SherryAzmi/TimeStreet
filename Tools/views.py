import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
B = 3.0
cap.capture('a_cross', (-10300, 2600, 450), (-11300, 300, 50), 75, bias=B)
cap.capture('a_top', (-11400, 500, 6500), (-11399, 500, 0), 75, 1280, 960, bias=B)
cap.capture('a_house_exit', (-10000, 3200, 175), (-10800, 1700, 90), 90, bias=B)
cap.capture('a_south', (-10950, -300, 260), (-11600, -3500, 60), 80, bias=B)
cap.capture('a_west', (-11100, -700, 300), (-13400, -2200, 100), 80, bias=B)
print('ok')
