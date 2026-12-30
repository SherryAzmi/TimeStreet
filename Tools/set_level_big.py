import unreal
D = '/Game/TimeGame/Characters/Mixamo/Anims/'
for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(x, unreal.TSScenarioDirector):
        f = x.get_editor_property('father')
        f.set_editor_property('reach_anim', unreal.load_asset(D + 'AS_Reach'))
        f.set_editor_property('run_reach_anim', unreal.load_asset(D + 'AS_RunReach'))
        x.set_editor_property('accident_green_at', 59.0); print('father set')
    elif isinstance(x, unreal.TSStoryCharacter) and x.get_actor_label() not in ('Father', 'Boy'):
        ia = x.get_editor_property('idle_anim')
        if ia and ia.get_name() == 'AS_Idle':
            x.set_editor_property('texting_phone', True); print('texting', x.get_actor_label())
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
