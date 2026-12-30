import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
for a in EAS.get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        sk = a.get_editor_property('mesh').get_editor_property('skeletal_mesh_asset')
        ph = a.get_editor_property('placeholder')
        print(a.get_actor_label().ljust(11), 'skinned:', sk.get_name() if sk else '-', '| scan:', ph.static_mesh.get_name() if ph.static_mesh else '-')
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
print('accident_green_at', sd.get_editor_property('accident_green_at'))
