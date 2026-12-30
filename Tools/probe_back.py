import unreal, math
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD
print('playing', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('optional_skeletal_mesh', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father'))
CH = ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')
for n in ('AS_Idle', 'AS_Walk', 'AS_PhoneStandTalk', 'AS_PhoneWalkTalk', 'AS_PhoneTalk'):
    a = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Anims/' + n)
    q = X.get_anim_pose_at_frame(a, 0, O)
    for label, get in (('anim', X.get_bone_pose), ('ref', X.get_ref_bone_pose)):
        p = [get(q, b, WS).translation for b in CH]
        # lean of each segment, degrees forward (+Y) from straight up
        print(n, label, ' '.join('%s>%d' % (CH[i], round(math.degrees(math.atan2(p[i+1].y - p[i].y, p[i+1].z - p[i].z)))) for i in range(5)))
