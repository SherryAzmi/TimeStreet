import unreal
X = unreal.AnimPoseExtensions; O = unreal.AnimPoseEvaluationOptions()
for p in ('/Game/Cartoonyoungboy/Demo/Animations/AS_MM_Run_Fwd', '/Game/TimeGame/Characters/Kid/AS_Kid_Run', '/Game/TimeGame/Characters/Kid/AS_Kid_Walk'):
    a = unreal.load_asset(p); print(p.split('/')[-1], 'lock', a.get_editor_property('force_root_lock'), a.get_editor_property('enable_root_motion'))
    for t in (0, .9, 1.89):
        q = X.get_anim_pose_at_time(a, t, O)
        for s in ('WORLD', 'LOCAL'): print('  ', t, s, {b: [round(v) for v in X.get_bone_pose(q, b, getattr(unreal.AnimPoseSpaces, s)).translation.to_tuple()] for b in ('root', 'pelvis')})
MEL = unreal.MaterialEditingLibrary
for n in ('Std_Skin_Head', 'Toon_Hoodie', 'mat_hair_short_straight_Transparency'):
    m = unreal.load_asset('/Game/Cartoonyoungboy/Materials/MI_%s_Inst' % n); s = MEL.get_statistics(m); print(n, m.get_base_material().get_name(), 'pixel instr', s.num_pixel_shader_instructions, 'samplers', s.num_samplers)
f = unreal.load_asset('/Game/Cartoonyoungboy/Materials/CC_Shaders/StandardShader/MaterialFunctions/MapParameter/MF_BaseColorGlowBlend')
print('fn', f); b = unreal.load_asset('/Game/Cartoonyoungboy/Materials/CC_Shaders/StandardShader/M_RL_Standard')
todo = [MEL.get_material_property_input_node(b, unreal.MaterialProperty.MP_BASE_COLOR)]; k = 0
while todo and k < 40:
    n = todo.pop(); k += 1
    if not n: continue
    fn = n.get_editor_property('material_function').get_name() if isinstance(n, unreal.MaterialExpressionMaterialFunctionCall) and n.get_editor_property('material_function') else ''
    print('  node', n.get_class().get_name(), fn); todo += list(MEL.get_inputs_for_material_expression(b, n))
