import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() in ('Bin_1','Bin_2'):
        p = a.get_actor_location(); a.set_actor_location(unreal.Vector(-10060, p.y, p.z), False, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
