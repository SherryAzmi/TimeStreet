"""Side-view photo of every father animation (editor world, temporary actors). Run this, then anim_sheet_shot.py."""
import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
D = '/Game/TimeGame/Characters/Mixamo/'
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith('TMP_sheet'): EAS.destroy_actor(a)
mesh = unreal.load_asset(D + 'Father/Father')
rows = [[('Idle', .3), ('Idle2', .3), ('Talk', .3), ('Walk', .25), ('Walk', .7), ('Run', .3), ('Reach', .2), ('PhoneStand', .4)],
        [('PhoneWalk', .3), ('PhoneTalk', .5), ('PressButton', .35), ('PressButton', .5), ('PickUp', .45), ('Sit', .2), ('GetUp', .8), ('HitByCar', .1)]]
for r, row in enumerate(rows):
    for i, (n, frac) in enumerate(row):
        anim = unreal.load_asset(D + 'Anims/AS_' + n)
        a = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(i * 160.0, 0, 20000 - r * 250))
        a.set_actor_label('TMP_sheet_%d_%d' % (r, i))
        c = a.skeletal_mesh_component
        c.set_skinned_asset_and_update(mesh)
        c.set_update_animation_in_editor(True)
        c.override_animation_data(anim, False, False, anim.get_play_length() * frac, 0.0)
        # mesh faces +Y; turned so the camera (looking along +Y) sees him from the side, facing right
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-90), False)
print('placed')
