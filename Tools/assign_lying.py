import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
f = [a for a in EAS.get_all_level_actors() if a.get_actor_label() == 'Father'][0]
f.set_editor_property('lying_anim', unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Anims/AS_LyingIdle'))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('father lying_anim =', f.get_editor_property('lying_anim').get_name())
