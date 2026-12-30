import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
sd = [a for a in cap.EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]; L = sd.father.get_actor_location(); f = sd.father.get_actor_forward_vector()
cap.capture('dad_new', (L.x + f.x*130 , L.y + f.y*130, L.z + 75), (L.x, L.y, L.z + 45), 60, 800, 600, 2.5)
