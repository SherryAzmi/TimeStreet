import unreal
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
print([ (i, str(s.material_slot_name), s.material_interface.get_name() if s.material_interface else None) for i, s in enumerate(m.materials)])
sk = m.get_editor_property('skeleton')
pose = sk.get_reference_pose()
names = [str(n) for n in unreal.AnimPoseExtensions.get_bone_names(pose)]
print([n for n in names if n.endswith('_l') and any(k in n for k in ('thumb','index','middle','ring','pinky','palm','hand'))])
print('shoe check: foot/toe bones', [n for n in names if 'foot' in n or 'toe' in n])
