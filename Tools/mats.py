import unreal
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
MP = '/Game/TimeGame/Materials'
S = '/Game/Fab/Megascans/Surfaces/'
GR = S + 'Grass_Cut_pjxmz0/High/pjxmz0_tier_1/Textures/T_pjxmz0_4K_'
AS = S + 'Asphalt_Road_tiggcjdo/Medium/tiggcjdo_tier_2/Textures/T_tiggcjdo_2K_'

# keep the 4K grass textures light enough for a laptop GPU
for k in 'BNHO':
    p = GR + ('ORM' if k == 'O' else k)
    if EAL.does_asset_exist(p):
        t = unreal.load_asset(p); t.set_editor_property('max_texture_size', 2048); EAL.save_loaded_asset(t)

def new_mat(name):
    p = MP + '/' + name
    if EAL.does_asset_exist(p):
        m = unreal.load_asset(p); MEL.delete_all_material_expressions(m); return m
    return AT.create_asset(name, MP, unreal.Material, unreal.MaterialFactoryNew())

def node(m, cls, x, y):
    return MEL.create_material_expression(m, cls, x, y)

def world_mat(name, prefix, tile, tint):
    m = new_mat(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -1100, 0)
    mask = node(m, unreal.MaterialExpressionComponentMask, -900, 0)
    mask.set_editor_property('r', True); mask.set_editor_property('g', True)
    MEL.connect_material_expressions(wp, '', mask, '')
    div = node(m, unreal.MaterialExpressionDivide, -700, 0)
    div.set_editor_property('const_b', tile)
    MEL.connect_material_expressions(mask, '', div, 'A')
    def sample(suffix, y):
        tex = unreal.load_asset(prefix + suffix)
        s = node(m, unreal.MaterialExpressionTextureSample, -450, y)
        s.set_editor_property('texture', tex)
        vt = tex.get_editor_property('virtual_texture_streaming')
        if suffix == 'N':
            st = unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_NORMAL if vt else unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL
        elif tex.get_editor_property('srgb'):
            st = unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_COLOR if vt else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR
        elif tex.get_editor_property('compression_settings') == unreal.TextureCompressionSettings.TC_MASKS:
            st = unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_MASKS if vt else unreal.MaterialSamplerType.SAMPLERTYPE_MASKS
        else:
            st = unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_LINEAR_COLOR if vt else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR
        s.set_editor_property('sampler_type', st)
        MEL.connect_material_expressions(div, '', s, 'UVs')
        return s
    b = sample('B', -300)
    t = node(m, unreal.MaterialExpressionConstant3Vector, -450, -450)
    t.set_editor_property('constant', unreal.LinearColor(tint[0], tint[1], tint[2], 1))
    mul = node(m, unreal.MaterialExpressionMultiply, -150, -350)
    MEL.connect_material_expressions(b, 'RGB', mul, 'A')
    MEL.connect_material_expressions(t, '', mul, 'B')
    MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_BASE_COLOR)
    n = sample('N', 0)
    MEL.connect_material_property(n, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    o = sample('ORM', 300)
    MEL.connect_material_property(o, 'G', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_loaded_asset(m)

world_mat('M_WorldGrass', GR, 400.0, (1.0, 1.0, 1.0))
world_mat('M_WorldAsphalt', AS, 600.0, (1.0, 1.0, 1.0))

# concrete paving slabs for the sidewalks
m = new_mat('M_Paving')
wp = node(m, unreal.MaterialExpressionWorldPosition, -700, 0)
c = node(m, unreal.MaterialExpressionCustom, -400, 0)
inp = unreal.CustomInput(); inp.set_editor_property('input_name', 'WP')
c.set_editor_property('inputs', [inp])
c.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
c.set_editor_property('code', '''float2 p = WP.xy / 150.0;
float2 f = abs(frac(p) - 0.5);
float joint = step(0.493, max(f.x, f.y));
float n = frac(sin(dot(floor(p), float2(12.9898, 78.233))) * 43758.5453);
float2 g = floor(WP.xy / 4.0);
float grain = frac(sin(dot(g, float2(39.346, 11.135))) * 24634.6345);
float fade = saturate(1.0 - length(fwidth(WP.xy)) / 6.0);
float3 col = float3(0.36, 0.345, 0.31) * (0.9 + 0.16 * n) * (1.0 + (grain - 0.5) * 0.18 * fade);
return lerp(col, col * 0.5, joint);''')
MEL.connect_material_expressions(wp, '', c, 'WP')
MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR)
r = node(m, unreal.MaterialExpressionConstant, -400, 250); r.set_editor_property('r', 0.85)
MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
MEL.recompile_material(m); EAL.save_loaded_asset(m)
unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), 'r.ShaderCompiler.FinishAllCompilation')
print('materials ok')
