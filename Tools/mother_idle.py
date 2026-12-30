import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
m = [a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Mother'][0]
m.set_editor_property('idle_anim', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Anims/AS_Idle'))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('mother idle ->', m.get_editor_property('idle_anim').get_name())
