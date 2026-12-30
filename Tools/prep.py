import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
sd = GS.get_all_actors_of_class(w, unreal.TSScenarioDirector)[0]
sd.set_editor_property('accident_green_at', 40.0)
GS.get_game_mode(w).start_round()
print('started')
