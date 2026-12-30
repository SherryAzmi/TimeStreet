import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LES.new_level('/Game/TimeGame/Maps/MainMenu')
V = unreal.Vector
sun = EAS.spawn_actor_from_class(unreal.DirectionalLight, V(0,0,500), unreal.Rotator(pitch=-30, yaw=200, roll=0))
for c in (unreal.SkyAtmosphere, unreal.SkyLight):
    EAS.spawn_actor_from_class(c, V(0,0,500))
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
w.get_world_settings().set_editor_property('default_game_mode', unreal.TSMenuGameMode.static_class())
print('saved', LES.save_current_level())
LES.load_level('/Game/Street/Street_Main')
print(w.get_name())
