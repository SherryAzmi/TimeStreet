import unreal
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == 'Waiting_W2': a.set_editor_property('idle_anim', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Anims/AS_Crowd_Back'))
print('level', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
