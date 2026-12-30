import unreal
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary; D = '/Game/TimeGame/Characters/Mixamo/Father'
t = unreal.AssetImportTask(); t.filename = 'C:/ohq/unreal/Shahrat/Tools/skin/T_Father_Skin.png'; t.destination_path = D; t.destination_name = 'T_Father_Skin'; t.automated = True; t.replace_existing = True; t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); tex = unreal.load_asset(D + '/T_Father_Skin'); print(tex, tex.get_editor_property('srgb'))
p = D + '/M_Father_Body'
m = unreal.load_asset(p) if EAL.does_asset_exist(p) else EAL.duplicate_asset(D + '/Ch01_body', p)
todo = [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)]; seen = 0; hit = 0
while todo and seen < 50:
    n = todo.pop(); seen += 1
    if not n: continue
    if isinstance(n, unreal.MaterialExpressionTextureBase):
        o = n.get_editor_property('texture'); print('texture node', o.get_name())
        if o.get_name() in ('Ch01_1001_Diffuse', 'T_Father_Skin'): n.set_editor_property('texture', tex); hit += 1
    todo += list(MEL.get_inputs_for_material_expression(m, n))
print('swapped', hit); assert hit
MEL.recompile_material(m); EAL.save_loaded_asset(m)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); acts = EAS.get_all_level_actors()
sd = [a for a in acts if isinstance(a, unreal.TSScenarioDirector)][0]; f = sd.father; f.modify(); f.get_editor_property('mesh').set_material(0, m)
print([x.get_name() for x in f.get_editor_property('mesh').get_materials()], [x.get_name() for x in MEL.get_used_textures(m)])
print('ending actor in level', [a.get_actor_label() for a in acts if isinstance(a, unreal.TSEndingDirector)])
print('saved', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
