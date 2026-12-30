import unreal
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD
M = unreal.load_asset('/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy')
b = M.get_bounds(); print('bounds', b.origin, b.box_extent)
for m in []:
    mi = m.material_interface; print('MAT', m.material_slot_name, mi.get_path_name() if mi else None)
A = '/Game/Cartoonyoungboy/Demo/Animations/AS_MM_'
for n in ('Idle', 'Walk_InPlace', 'Walk_Fwd', 'Run_Fwd'):
    a = unreal.load_asset(A + n); print(n, a.get_play_length(), 'root motion', a.get_editor_property('enable_root_motion'), a.get_editor_property('skeleton').get_name(), 'frames', unreal.AnimationLibrary.get_num_frames(a))
p = X.get_anim_pose_at_time(unreal.load_asset(A + 'Idle'), 0.0, unreal.AnimPoseEvaluationOptions())
names = [str(n) for n in X.get_bone_names(p)]
for n in ('root','pelvis','head','upperarm_r','lowerarm_r','hand_r','upperarm_l','hand_l','thigh_l','calf_l','foot_l','ball_l','middle_01_r','index_01_r'):
    if n in names: t = X.get_bone_pose(p, n, WS); print(n, [round(v,1) for v in t.translation.to_tuple()], 'scale', t.scale3d.x)
r = X.get_reference_pose(M.skeleton)
for n in ('pelvis','head','hand_r','foot_l'): 
    t = X.get_ref_bone_pose(r, n, WS) if n in names else None; print('ref', n, t and [round(v,1) for v in t.translation.to_tuple()])
AR = unreal.AssetRegistryHelpers.get_asset_registry()
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); acts = EAS.get_all_level_actors()
sd = [a for a in acts if isinstance(a, unreal.TSScenarioDirector)][0]
for c in (sd.boy, sd.father):
    m = c.get_editor_property('mesh'); print(c.get_actor_label(), c.get_actor_location(), c.get_actor_rotation().yaw, 'rel', m.relative_location, m.relative_rotation, m.relative_scale3d, m.get_editor_property('skeletal_mesh_asset').get_path_name(), [x.get_path_name() if x else None for x in m.get_materials()])
    for k in ('idle_anim','walk_anim','run_anim','sit_anim','walk_anim_speed','run_anim_speed','walk_speed','run_speed'):
        try: print('   ', k, c.get_editor_property(k))
        except Exception as e: print('   ', k, 'n/a')
bl = [a for a in acts if isinstance(a, unreal.TSBalloon)][0]
print('balloon', bl.get_actor_location(), bl.get_attach_parent_actor(), bl.get_attach_parent_socket_name(), bl.root_component.relative_location, bl.root_component.relative_rotation, bl.root_component.relative_scale3d)
oh = sd.boy.get_editor_property('mesh').get_socket_location(bl.get_attach_parent_socket_name()); print('old hand', oh)
print('old boy bounds', sd.boy.get_editor_property('mesh').get_editor_property('skeletal_mesh_asset').get_bounds().box_extent, sd.boy.get_actor_bounds(False))
print('CHILDREN'); 
for n in names:
    if n.endswith(('_r', '_l')) and any(k in n for k in ('arm','hand','index','middle','thumb','ring','pinky','thigh','calf','foot','ball')) and 'MCH' not in n and 'corrective' not in n.lower(): print(n, end=' ')
