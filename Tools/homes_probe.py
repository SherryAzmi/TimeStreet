import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
EAS = cap.EAS
cap.capture('h_before_w', (-11100, 500, 400), (-15200, 500, 400), 100)
cap.capture('h_before_e', (-12900, 1800, 500), (-9000, 1800, 200), 100)
acts = []
try:
    for i in range(1, 11):
        c = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Buildings04/Buildings/Bp_Building%02d' % i)
        a = EAS.spawn_actor_from_class(c, unreal.Vector(100000 + 4000 * i, 0, 20000))
        acts.append(a)
        o, e = a.get_actor_bounds(False)
        L = a.get_actor_location()
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        print(i, 'min', [round(v) for v in (o - e - L).to_tuple()], 'max', [round(v) for v in (o + e - L).to_tuple()], 'n', len(comps), 'inst', sum(isinstance(x, unreal.InstancedStaticMeshComponent) for x in comps))
        for x in comps:
            m = x.static_mesh
            if m and ('Door' in m.get_name() or 'Steps' in m.get_name()):
                print('   ', m.get_name(), [round(v) for v in (x.get_world_location() - L).to_tuple()], round(x.get_world_rotation().yaw))
    unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
    for n, s in (('front', -1), ('back', 1)):
        for k, xc in ((0, 112000), (1, 132000)):
            cap.capture('h_%s%d' % (n, k), (xc, s * 11000, 23000), (xc, 0, 20500), 85, 1600, 700)
finally:
    for a in acts: EAS.destroy_actor(a)
