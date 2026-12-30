import unreal
E = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
n = 0
for a in E.get_all_level_actors():
    if isinstance(a, (unreal.SkeletalMeshActor,)) or a.get_actor_label().startswith('TMP'):
        E.destroy_actor(a); n += 1
print('removed temp actors', n)
