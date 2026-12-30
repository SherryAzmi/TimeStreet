import unreal
X = unreal.AnimPoseExtensions; WS = unreal.AnimPoseSpaces.WORLD; O = unreal.AnimPoseEvaluationOptions()
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter) and 'ather' in a.get_actor_label():
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        print(a.get_actor_label(), m.get_skeletal_mesh_asset().get_path_name(), m.get_editor_property('relative_scale3d'))
        for p in ('idle_anim', 'walk_anim', 'phone_anim'):
            try: an = a.get_editor_property(p)
            except Exception as e: print(p, e); continue
            if not an: continue
            O.set_editor_property('optional_skeletal_mesh', m.get_skeletal_mesh_asset())
            q = X.get_anim_pose_at_time(an, 0.5, O)
            names = [str(b) for b in X.get_bone_names(q)]
            print(p, an.get_path_name())
            for b in names:
                if any(k in b for k in ('Shoulder', 'Arm', 'Hand', 'Spine2')) and not any(f in b for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')):
                    v = X.get_bone_pose(q, b, WS).translation; r = X.get_ref_bone_pose(q, b, WS).translation
                    print('  ', b, 'anim', [round(c, 1) for c in v.to_tuple()], 'ref', [round(c, 1) for c in r.to_tuple()])
