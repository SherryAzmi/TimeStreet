import unreal
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
sk = m.get_editor_property('skeleton')
f = unreal.AnimSequenceFactory(); f.set_editor_property('target_skeleton', sk)
at = unreal.AssetToolsHelpers.get_asset_tools()
a = at.create_asset('AS_Probe', '/Game/TimeGame/Characters', unreal.AnimSequence, f)
print([x for x in dir(a) if 'control' in x.lower() or 'model' in x.lower() or 'bone' in x.lower() or 'track' in x.lower()][:30])
print([x for x in dir(unreal) if 'AnimationLibrary' in x or 'AnimDataController' in x or 'AnimationDataController' in x or 'AnimPose' in x or 'SkeletalMeshLibrary' in x or 'AnimationBlueprintLibrary' in x])
ctrl = a.get_controller() if hasattr(a, 'get_controller') else None
print('controller', ctrl)
print('refpose bones', [str(b) for b in unreal.AnimPoseExtensions.get_bone_names(unreal.AnimationLibrary.get_pose_at_time(a, 0.0, unreal.AnimPoseEvaluationOptions()))][:5] if hasattr(unreal, 'AnimPoseExtensions') else 'no AnimPoseExtensions')
