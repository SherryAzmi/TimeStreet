import unreal
V = unreal.Vector
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
MP = '/Game/TimeGame/Materials'

def mi(name, parent, params):
    p = MP + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(p):
        m = unreal.load_asset(p)
    else:
        m = AT.create_asset(name, MP, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    m.set_editor_property('parent', unreal.load_asset(MP + '/' + parent))
    for k, v in params.items():
        if isinstance(v, tuple):
            MEL.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v))
        else:
            MEL.set_material_instance_scalar_parameter_value(m, k, v)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m

flat = lambda n, c: mi(n, 'M_Flat', {'Color': c + (1,)})
M = {
    'grass': flat('MI_Grass', (0.18, 0.32, 0.1)),
    'road': flat('MI_Road', (0.06, 0.06, 0.065)),
    'side': flat('MI_Sidewalk', (0.5, 0.5, 0.47)),
    'wall': flat('MI_Wall', (0.85, 0.8, 0.68)),
    'floor': flat('MI_Floor', (0.45, 0.3, 0.18)),
    'roof': flat('MI_Roof', (0.35, 0.12, 0.1)),
    'white': flat('MI_White', (0.9, 0.9, 0.9)),
    'bed': flat('MI_Bed', (0.3, 0.4, 0.7)),
    'wood': flat('MI_Wood', (0.35, 0.22, 0.12)),
    'bld1': flat('MI_Bld1', (0.55, 0.35, 0.28)),
    'bld2': flat('MI_Bld2', (0.6, 0.6, 0.65)),
    'bld3': flat('MI_Bld3', (0.7, 0.62, 0.45)),
    'trunk': flat('MI_Trunk', (0.2, 0.12, 0.06)),
    'leaf': flat('MI_Leaf', (0.1, 0.4, 0.12)),
    'father': flat('MI_PersonFather', (0.15, 0.2, 0.45)),
    'boy': flat('MI_PersonBoy', (0.95, 0.8, 0.2)),
    'mother': flat('MI_PersonMother', (0.8, 0.35, 0.5)),
    'person': flat('MI_PersonGrey', (0.45, 0.45, 0.48)),
    'door': flat('MI_Door', (0.3, 0.18, 0.1)),
}
mi('MI_Lamp_Red_On', 'M_SignalLamp', {'Color': (1, 0.05, 0.02, 1), 'Glow': 3.0})
M['balloon'] = mi('MI_Balloon_Red', 'M_SignalLamp', {'Color': (1, 0.04, 0.04, 1), 'Glow': 0.6})

LES.new_level('/Game/Street/Street_Main')
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')
CYL = unreal.load_asset('/Engine/BasicShapes/Cylinder')
SPH = unreal.load_asset('/Engine/BasicShapes/Sphere')

def box(name, c, size, mat, folder, mesh=None):
    a = EAS.spawn_actor_from_class(unreal.StaticMeshActor, V(*c))
    a.set_actor_label(name)
    a.static_mesh_component.set_static_mesh(mesh or CUBE)
    a.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a.static_mesh_component.set_material(0, M[mat])
    a.set_folder_path(folder)
    return a

# ---- lighting
sun = EAS.spawn_actor_from_class(unreal.DirectionalLight, V(0, 0, 1000), unreal.Rotator(pitch=-28, yaw=200, roll=0))
sun.set_actor_label('Sun'); sun.set_folder_path('Lighting')
sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('intensity', 8.0)
sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property('light_color', unreal.Color(255, 226, 190, 255))
for cls, n in [(unreal.SkyAtmosphere, 'SkyAtmosphere'), (unreal.SkyLight, 'SkyLight'), (unreal.ExponentialHeightFog, 'Fog'), (unreal.VolumetricCloud, 'Clouds')]:
    a = EAS.spawn_actor_from_class(cls, V(0, 0, 500)); a.set_actor_label(n); a.set_folder_path('Lighting')
sl = EAS.get_all_level_actors()
for a in sl:
    if isinstance(a, unreal.SkyLight):
        a.get_component_by_class(unreal.SkyLightComponent).set_editor_property('real_time_capture', True)
pp = EAS.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0)); pp.set_actor_label('PostProcess'); pp.set_editor_property('unbound', True)

# ---- ground, roads, sidewalks (road top z=0, sidewalks top z=12)
box('Ground', (-8000, 500, -12), (16000, 16000, 20), 'grass', 'Street')
box('Road_NS', (-11700, 0, -2), (2000, 14000, 4), 'road', 'Street')
box('Road_EW', (-7600, 6100, -2), (10200, 1000, 4), 'road', 'Street')
box('Road_Corner', (-10850, 5400, -2), (3700, 2400, 4), 'road', 'Street')
box('Sidewalk_E', (-10300, -1400, 0), (800, 11200, 24), 'side', 'Street')
box('Sidewalk_W', (-13350, 0, 0), (1300, 14000, 24), 'side', 'Street')
for i in range(6):
    box('Crosswalk_%d' % i, (-11700, 360 + 80 * i, 1), (1900, 40, 3), 'white', 'Street')
box('StopLine', (-11200, 1400, 1), (1000, 40, 3), 'white', 'Street')

# ---- backdrop buildings and trees
for i, (y, h, m) in enumerate([(-5500, 1300, 'bld1'), (-3500, 900, 'bld2'), (-1000, 1500, 'bld3'), (2000, 1100, 'bld1'), (4500, 1400, 'bld2')]):
    box('BuildingW_%d' % i, (-15200, y, h / 2), (1600, 1800, h), m, 'Street/Buildings')
for i, (y, h, m) in enumerate([(-5500, 1200, 'bld3'), (-3000, 1000, 'bld1'), (-800, 1300, 'bld2')]):
    box('BuildingE_%d' % i, (-9000, y, h / 2), (1600, 1800, h), m, 'Street/Buildings')
for i, (x, y) in enumerate([(-10500, -2500), (-10500, -4500), (-10500, 1900), (-13000, -2000), (-13000, 3000), (-13000, -5000)]):
    box('TreeTrunk_%d' % i, (x, y, 150), (30, 30, 300), 'trunk', 'Street/Trees', CYL)
    box('TreeLeaves_%d' % i, (x, y, 380), (260, 260, 240), 'leaf', 'Street/Trees', SPH)

# ---- the house (x -9900..-8100, y 2200..4400), front door faces the road (-X)
X0, X1, Y0, Y1 = -9900, -8100, 2200, 4400
H = 300
def wall(name, x0, x1, y0, y1, z0=5, z1=H):
    box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (max(x1 - x0, 1), max(y1 - y0, 1), z1 - z0), 'wall', 'House')
box('House_Floor', ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), (X1 - X0, Y1 - Y0, 10), 'floor', 'House')
wall('Wall_Front_A', X0 - 10, X0 + 10, Y0, 3150)
wall('Wall_Front_B', X0 - 10, X0 + 10, 3250, Y1)
wall('Wall_Front_Header', X0 - 10, X0 + 10, 3150, 3250, 225, H)
wall('Wall_Back', X1 - 10, X1 + 10, Y0, Y1)
wall('Wall_South', X0, X1, Y0 - 10, Y0 + 10)
wall('Wall_North', X0, X1, Y1 - 10, Y1 + 10)
PX = -9250
wall('Part_A', PX - 10, PX + 10, Y0, 2740)
wall('Part_Header', PX - 10, PX + 10, 2740, 2840, 225, H)
wall('Part_B', PX - 10, PX + 10, 2840, 3550)
wall('Part_C', PX - 10, PX + 10, 3750, Y1)
wall('Part_Header2', PX - 10, PX + 10, 3550, 3750, 225, H)
wall('Wall_Bedroom_Kitchen', PX, X1, 3290, 3310)
box('Roof', ((X0 + X1) / 2, (Y0 + Y1) / 2, H + 10), (X1 - X0 + 60, Y1 - Y0 + 60, 20), 'roof', 'House')
box('Bed', (-8500, 2450, 30), (200, 100, 50), 'bed', 'House/Furniture')
box('Sofa', (-9650, 3800, 30), (200, 90, 60), 'bed', 'House/Furniture')
box('Table', (-9600, 3000, 40), (120, 80, 80), 'wood', 'House/Furniture')
box('Counter', (-8300, 4340, 45), (400, 60, 90), 'wood', 'House/Furniture')
for i, (x, y) in enumerate([(-8700, 2700), (-9600, 3400), (-8650, 3850)]):
    L = EAS.spawn_actor_from_class(unreal.PointLight, V(x, y, 240))
    L.set_actor_label('HouseLight_%d' % i); L.set_folder_path('House/Lights')
    c = L.get_component_by_class(unreal.PointLightComponent)
    c.set_editor_property('intensity', 3000.0); c.set_editor_property('attenuation_radius', 800.0)
    c.set_editor_property('light_color', unreal.Color(255, 230, 190, 255))

# ---- player start in the bedroom
ps = EAS.spawn_actor_from_class(unreal.PlayerStart, V(-8700, 2650, 100), unreal.Rotator(pitch=0, yaw=180, roll=0))
ps.set_actor_label('PlayerStart')
print('level built, actors:', len(EAS.get_all_level_actors()))
LES.save_current_level()
