import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
pp = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.PostProcessVolume)][0]
s = pp.get_editor_property('settings')
for k, v in [('override_auto_exposure_bias', True), ('auto_exposure_bias', 0.25), ('override_white_temp', True), ('white_temp', 7100.0)]:
    s.set_editor_property(k, v)
pp.set_editor_property('settings', s)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print('graded')
