import unreal
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
print('boy skel', m.skeleton.get_path_name(), m.get_bounds().box_extent)
f = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father'); print('father skel', f.skeleton.get_path_name())
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() in ('Boy', 'Father', 'Passerby', 'Balloon') or isinstance(a, unreal.TSBalloon):
        print(a.get_actor_label(), a.get_actor_scale3d())
        for c in a.get_components_by_class(unreal.SceneComponent): print('   ', c.get_name(), c.get_editor_property('relative_location'), c.get_editor_property('relative_rotation'), c.get_editor_property('relative_scale3d'), c.get_attach_socket_name())
        if isinstance(a, unreal.TSStoryCharacter):
            for p in ('idle_anim','walk_anim','run_anim','sit_anim'): 
                x = a.get_editor_property(p); print('   ', p, x.get_path_name() if x else None)
