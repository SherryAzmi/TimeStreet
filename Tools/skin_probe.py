import unreal
MEL = unreal.MaterialEditingLibrary
def dump(p):
    m = unreal.load_asset(p); print('==', m.get_name(), type(m).__name__)
    if isinstance(m, unreal.MaterialInstanceConstant):
        print('  parent', m.get_editor_property('parent').get_path_name())
        for t in m.get_editor_property('texture_parameter_values'): print('  T', t.parameter_info.name, t.parameter_value.get_path_name() if t.parameter_value else None)
        for t in m.get_editor_property('vector_parameter_values'): print('  V', t.parameter_info.name, t.parameter_value.to_tuple())
        for t in m.get_editor_property('scalar_parameter_values'): print('  S', t.parameter_info.name, round(t.parameter_value, 3))
    else:
        print('  tex', [x.get_path_name() for x in MEL.get_used_textures(m)])
for n in ('Std_Skin_Head', 'Std_Skin_Arm'): dump('/Game/Cartoonyoungboy/Materials/MI_%s_Inst' % n)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
for x in sd.father.get_editor_property('mesh').get_materials(): dump(x.get_path_name().split('.')[0])
