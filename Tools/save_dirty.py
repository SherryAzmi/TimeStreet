import unreal
E = unreal.EditorLoadingAndSavingUtils
print('playing', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print('dirty', [p.get_name() for p in list(E.get_dirty_content_packages()) + list(E.get_dirty_map_packages())])
print('saved', E.save_dirty_packages(True, True), 'left', len(E.get_dirty_content_packages()) + len(E.get_dirty_map_packages()))
