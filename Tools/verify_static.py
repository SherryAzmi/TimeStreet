import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
bad = []
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        m = a.get_editor_property('mesh')
        ph = a.get_editor_property('placeholder')
        sk = m.get_editor_property('skeletal_mesh_asset')
        print(a.get_actor_label().ljust(12), 'skeletal:', sk.get_name() if sk else None, '| static:', ph.static_mesh.get_name() if ph.static_mesh else None)
