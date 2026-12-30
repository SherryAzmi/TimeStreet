import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.TSCrosswalkButton):
        l = a.get_actor_location(); a.set_actor_location(unreal.Vector(l.x, l.y, 130), False, False); print(a.get_actor_label(), '-> z 130')
    elif a.get_actor_label().startswith('TMP_'): EAS.destroy_actor(a)
