import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
print('accident_green_at', sd.get_editor_property('accident_green_at'), '| saved', unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name())
