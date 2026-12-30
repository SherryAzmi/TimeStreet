import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd=[a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
sd.set_editor_property('accident_green_at', 270.0)
print(sd.get_editor_property('accident_green_at'))
