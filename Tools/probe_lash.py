import unreal
L = unreal.MaterialEditingLibrary
m = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Ch01_hair')
def walk(n, d=0):
    if not n or d > 6: return
    x = ''
    if isinstance(n, unreal.MaterialExpressionTextureSample):
        t = n.get_editor_property('texture'); x = (t.get_name(), t.blueprint_get_size_x(), str(t.get_editor_property('compression_settings')), 'noalpha', t.get_editor_property('compression_no_alpha'))
    print('  ' * d, n.get_class().get_name(), x, L.get_material_expression_input_names(n))
    for i in L.get_inputs_for_material_expression(m, n): walk(i, d + 1)
walk(L.get_material_property_input_node(m, unreal.MaterialProperty.MP_OPACITY_MASK))
print('out', L.get_material_property_input_node_output_name(m, unreal.MaterialProperty.MP_OPACITY_MASK))
