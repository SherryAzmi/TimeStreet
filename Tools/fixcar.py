import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
car=[a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSStoryCar)][0]
car.set_editor_property('start_delay', 1000000.0)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print('ok')
