import unreal
X = unreal.AnimPoseExtensions
print('playing', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
for d in ('/Game/TimeGame/Characters/Mixamo/Anims', '/Game/TimeGame/Characters/Kid'):
    for p in unreal.EditorAssetLibrary.list_assets(d, False):
        a = unreal.load_asset(p)
        if isinstance(a, unreal.AnimSequence):
            q = X.get_anim_pose_at_frame(a, 0, unreal.AnimPoseEvaluationOptions())
            print(a.get_name(), round(a.get_play_length(), 2), unreal.AnimationLibrary.get_num_frames(a), len(X.get_bone_names(q)), 'spine_05' in [str(b) for b in X.get_bone_names(q)])
