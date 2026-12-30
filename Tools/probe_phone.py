import unreal
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father'))
A = '/Game/TimeGame/Characters/Mixamo/Anims/'
q = X.get_anim_pose_at_frame(unreal.load_asset(A + 'AS_PhoneStandTalk'), 0, O)
for b in ['Head', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'] + [str(x) for x in X.get_bone_names(q) if str(x).startswith('RightHand') and str(x) != 'RightHand']:
    r, p = X.get_ref_bone_pose(q, b, WS), X.get_bone_pose(q, b, WS)
    print(b, 'ref', [round(v, 1) for v in r.translation.to_tuple()], 'now', [round(v, 1) for v in p.translation.to_tuple()])
for n in ('AS_Idle', 'AS_Idle2', 'AS_PhoneStand', 'AS_Talk'):
    a = unreal.load_asset(A + n); L = unreal.AnimationLibrary.get_num_frames(a)
    for k in (0, L // 3, 2 * L // 3):
        q = X.get_anim_pose_at_frame(a, k, O); print(n, k, {b: [round(v) for v in X.get_bone_pose(q, b, WS).translation.to_tuple()] for b in ('LeftHand', 'RightHand', 'Head')})
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        print(a.get_actor_label(), {p: (a.get_editor_property(p).get_name() if a.get_editor_property(p) else None) for p in ('phone_anim', 'phone_walk_anim', 'crossing_path', 'cross_on_walk_of')})
