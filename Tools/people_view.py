import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import unreal, importlib, cap; importlib.reload(cap)
E = cap.EAS
made = []
for i in range(1, 11):
    a = E.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(50000, -540 + 120 * (i - 1), 90))
    a.static_mesh_component.set_static_mesh(unreal.load_asset('/Game/Street/People/Workers/StaticMeshes/SM_Worker_%02d' % i))
    a.set_actor_label('TMP_W%d' % i); made.append(a)
unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
cap.capture('ppl_from_plusX', (51300, 0, 110), (50000, 0, 90), 60, 1600, 500, 3.0)
cap.capture('ppl_from_minusX', (48700, 0, 110), (50000, 0, 90), 60, 1600, 500, 3.0)
for a in made: E.destroy_actor(a)
