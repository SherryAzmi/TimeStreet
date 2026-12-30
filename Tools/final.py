import unreal
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd=[a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
print('green_at', sd.get_editor_property('accident_green_at'))
LES.save_current_level(); unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name())
