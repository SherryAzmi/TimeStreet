import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
A = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
for label, walk, run in (('Father', 140.0, 360.0), ('Passerby', 165.0, 360.0)):
    a = A[label]
    a.set_editor_property('walk_speed', walk); a.set_editor_property('run_speed', run)
    a.set_editor_property('walk_anim_speed', 150.0); a.set_editor_property('run_anim_speed', 400.0)
    print(label, 'walk', a.get_editor_property('walk_speed'), 'run', a.get_editor_property('run_speed'), '-> play rates walk %.2f run %.2f' % (walk / 150.0, run / 400.0))
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
