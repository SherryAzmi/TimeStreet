import unreal
L = unreal.MaterialEditingLibrary; P = unreal.MaterialProperty.MP_OPACITY_MASK
m = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Ch01_hair')
n = L.get_material_property_input_node(m, P); st = [n]; tex = None
while st:
    x = st.pop()
    if isinstance(x, unreal.MaterialExpressionTextureSample): tex = x; break
    st += [i for i in L.get_inputs_for_material_expression(m, x) if i]
print('eyelashes cut out by the texture alpha', L.connect_material_property(tex, 'A', P) if tex else 'already')
L.recompile_material(m); print(unreal.EditorAssetLibrary.save_loaded_asset(m, False))
