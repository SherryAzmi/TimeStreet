import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
EAL = unreal.EditorAssetLibrary
V = unreal.Vector
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert W.get_name() == 'Street_Main'
P = '/Game/Street/People/Workers/StaticMeshes/SM_Worker_%02d'
BOY = '/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy'
GRIP = (4.0, 0.0, 0.0)
ANIM = '/Game/TimeGame/Characters/Boy/AS_Boy_HoldBalloon'

# the 100k-triangle people are drawn with Nanite
for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10):
    m = unreal.load_asset(P % n)
    ns = m.get_editor_property('nanite_settings')
    if not ns.get_editor_property('enabled'):
        ns.set_editor_property('enabled', True)
        SMS.set_nanite_settings(m, ns, True)
    EAL.save_loaded_asset(m)

cast = {  # who is who (workers 02/07 are a couple, 03/08 and 05/09 are copies)
    'Father': 4, 'Mother': 1, 'Passerby': 6,
    'Waiting_E1': 2, 'Waiting_E2': 5, 'Waiting_E3': 10,
    'Waiting_W1': 3, 'Waiting_W2': 7, 'Waiting_W3': 9,
}
actors = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
for label, idx in cast.items():
    a = actors[label]
    ph = a.get_editor_property('placeholder')
    ph.set_static_mesh(unreal.load_asset(P % idx))
    ph.set_relative_scale3d(V(1, 1, 1))
    ph.set_relative_location(V(0, 0, 0), False, False)
    ph.set_relative_rotation(unreal.Rotator(pitch=0, yaw=-90, roll=0), False, False)   # the models face +Y, the actor faces +X
    a.set_editor_property('placeholder_material', None)
    a.set_editor_property('placeholder_lying_z', -75.0)
    cap = a.get_editor_property('capsule')
    cap.set_capsule_size(34, 90, True)
    print('person', label, '-> SM_Worker_%02d' % idx)

# ---- the boy: Asian boy model, 55 % size, holding the balloon
boy = actors['Boy']
mesh = unreal.load_asset(BOY)
bm = boy.get_editor_property('mesh')
bm.set_skeletal_mesh_asset(mesh)
bm.set_relative_scale3d(V(0.55, 0.55, 0.55))
bm.set_relative_location(V(0, 0, -60), False, False)
bm.set_relative_rotation(unreal.Rotator(pitch=0, yaw=-90, roll=0), False, False)
boy.set_editor_property('idle_anim', unreal.load_asset(ANIM))
cap = boy.get_editor_property('capsule'); cap.set_capsule_size(25, 60, True)
boy.set_actor_location(V(-10430, 430, 72), False, False)

bal = actors['Balloon']
bal.attach_to_component(bm, 'hand_l', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
rc = bal.root_component
rc.set_absolute(False, True, True)                     # always upright and full size, whatever the hand does
rc.set_relative_rotation(unreal.Rotator(pitch=0, yaw=0, roll=0), False, False)
rc.set_world_scale3d(V(1, 1, 1))
rc.set_relative_location(V(*GRIP), False, False)
LES.save_current_level()
print('boy + balloon done')
