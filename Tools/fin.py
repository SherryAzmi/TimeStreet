import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ws = w.get_world_settings()
ws.set_editor_property('default_game_mode', unreal.TSGameMode.static_class())
print(len(EAS.get_all_level_actors()))
LES.save_current_level()
sd=[a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
for k in ['father','boy','balloon','car','controller','father_chase_path']:
    print(k, sd.get_editor_property(k))
car=[a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSStoryCar)][0]
print(car.get_editor_property('path_actor'), car.get_editor_property('controller'))
