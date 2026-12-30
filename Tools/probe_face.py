import unreal
print('playing', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
m = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father')
print('morphs', [str(x) for x in m.get_all_morph_target_names()] if hasattr(m, 'get_all_morph_target_names') else 'n/a')
print('mats', [(str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for s in m.materials])
X = unreal.AnimPoseExtensions
q = X.get_anim_pose_at_frame(unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Anims/AS_Idle'), 0, unreal.AnimPoseEvaluationOptions())
print('bones', [str(b) for b in X.get_bone_names(q) if not any(k in str(b) for k in ('Hand', 'Leg', 'Foot', 'Toe'))])
print('verts', unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).get_num_verts(m, 0))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        c = a.get_component_by_class(unreal.SkeletalMeshComponent); k = c.get_skeletal_mesh_asset()
        g = lambda p: (a.get_editor_property(p).get_name() if a.get_editor_property(p) else None)
        print(a.get_actor_label(), k.get_name() if k else None, k.skeleton.get_name() if k else None, 'idle', g('idle_anim'), 'walk', g('walk_anim'), 'text', a.get_editor_property('texting_phone'), [round(v) for v in a.get_actor_location().to_tuple()], round(a.get_actor_rotation().yaw))
