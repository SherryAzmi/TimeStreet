import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import importlib, cap; importlib.reload(cap)
import unreal
EAS = cap.EAS; acts = []; seen = {}
try:
    for i in range(1, 11):
        c = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Buildings04/Buildings/Bp_Building%02d' % i)
        a = EAS.spawn_actor_from_class(c, unreal.Vector(100000, 2600 * i, 20000), unreal.Rotator(pitch=0, yaw=180, roll=0))
        acts.append(a)
        for x in a.get_components_by_class(unreal.StaticMeshComponent):
            m = x.static_mesh
            if m and m.get_name() not in seen:
                seen[m.get_name()] = 1
                b = m.get_bounding_box(); bs = m.get_editor_property('body_setup')
                ag = bs.get_editor_property('agg_geom') if bs else None
                n = sum(len(ag.get_editor_property(k)) for k in ('box_elems', 'convex_elems')) if ag else 0
                print(m.get_name(), [round(v) for v in b.min.to_tuple()], [round(v) for v in b.max.to_tuple()], 'prims', n, bs.get_editor_property('collision_trace_flag') if bs else '')
    for i in (2, 3, 4):
        a = acts[i - 1]; L = a.get_actor_location()
        print('== building', i)
        for x in a.get_components_by_class(unreal.StaticMeshComponent):
            p = x.get_relative_transform(); m = x.static_mesh
            print(m.get_name() if m else '-', [round(v) for v in p.translation.to_tuple()], round(p.rotation.rotator().yaw), [round(v, 2) for v in p.scale3d.to_tuple()])
    unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
    for k in range(5):
        y = 2600 * (2 * k + 1.5)
        cap.capture('hb_%d' % k, (103200, y, 20500), (100000, y, 20400), 80, 1200, 560)
    cap.capture('hb_top', (97500, 7800, 22500), (99500, 7800, 20400), 95, 1200, 560)
finally:
    for a in acts: EAS.destroy_actor(a)
