"""Dress Street_Main with the road pieces, grass strips, beech trees and street props.
Safe to run again: it deletes what it made last time first."""
import unreal, random
random.seed(7)
V = unreal.Vector
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert W.get_name() == 'Street_Main', 'open Street_Main first'
EAL = unreal.EditorAssetLibrary
MP = '/Game/TimeGame/Materials/'
RP = '/Game/Street/RoadPack/RoadPieces/StaticMeshes/'
BEECH = '/Game/Street/Trees/SM_Beech/StaticMeshes/SM_Beech'
STRIP = '/Game/Fab/Grass_Strip_along_road_with_rolled_curb/grass_strip_along_road_with_rolled_curb/StaticMeshes/grass_strip_along_road_with_rolled_curb'
MADE = ('Dressing',)

actors = EAS.get_all_level_actors()
by_label = {a.get_actor_label(): a for a in actors}
for a in actors:
    lab = a.get_actor_label()
    if str(a.get_folder_path()).startswith('Dressing') or lab.startswith(('TreeTrunk_', 'TreeLeaves_', 'Crosswalk_')):
        EAS.destroy_actor(a)

def spawn(path, label, folder, loc, yaw=0.0, scale=(1, 1, 1), collide=False, shadow=True):
    a = EAS.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), unreal.Rotator(pitch=0, yaw=yaw, roll=0))
    a.set_actor_label(label); a.set_folder_path('Dressing/' + folder)
    c = a.static_mesh_component
    c.set_static_mesh(unreal.load_asset(path))
    a.set_actor_scale3d(V(*scale))
    if not collide:
        c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(shadow)
    return a

# ---- surfaces: real asphalt, grass and paving on the base slabs
def paint(label, mat):
    a = by_label.get(label)
    if a:
        a.static_mesh_component.set_material(0, unreal.load_asset(MP + mat))
    else:
        print('missing', label)
paint('Ground', 'M_WorldGrass')
for n in ('Road_NS', 'Road_EW', 'Road_Corner'):
    paint(n, 'M_WorldAsphalt')
for n in ('Sidewalk_E', 'Sidewalk_W'):
    paint(n, 'M_Paving')

# ---- road pieces. Asphalt between the pack's curbs is made exactly as wide as the road;
#      the cobbled curbs sit under the sidewalks.
INNER = 215.5
def road_z(path):
    return 0.6
def straight_ns(label, y0, y1, n):
    L = (y1 - y0) / n
    for i in range(n):
        spawn(RP + 'SM_RoadStraight', '%s_%d' % (label, i), 'Road', (-11700, y0 + L * (i + 0.5), 0.4), 90,
              (L / 562.6, 2000 / INNER, 1.0), shadow=False)
straight_ns('RoadPiece_South', -7000, 104, 2)
straight_ns('RoadPiece_North', 1560, 4200, 1)
sx = 620.0 / 92.0
spawn(RP + 'SM_RoadCrossing', 'RoadPiece_Crossing', 'Road', (-11700, 610 + 33 * sx, 0.4), 90, (sx, 2000 / INNER, 1.0), shadow=False)
for i in range(3):
    L = 6500 / 3.0
    spawn(RP + 'SM_RoadStraight', 'RoadPiece_East_%d' % i, 'Road', (-9000 + L * (i + 0.5), 6100, 0.4), 0,
          (L / 562.6, 1000 / INNER, 1.0), shadow=False)
# dashed centre line
CUBE = '/Engine/BasicShapes/Cube'
y = -6800
k = 0
while y < 4100:
    if not (0 < y < 1750):
        a = spawn(CUBE, 'CentreDash_%d' % k, 'Road/Lines', (-11700, y, 3.0), 0, (0.14, 2.4, 0.02), shadow=False)
        a.static_mesh_component.set_material(0, unreal.load_asset(MP + 'MI_White'))
        k += 1
    y += 600

# ---- grass strips (curb towards the road)
strip = unreal.load_asset(STRIP)
nanite = strip.get_editor_property('nanite_settings')
if not nanite.get_editor_property('enabled'):
    nanite.set_editor_property('enabled', True)
    SMS.set_nanite_settings(strip, nanite, True)
    EAL.save_loaded_asset(strip)
L0, L1 = -2402.0, 2066.0
def verge(label, y0, y1, side):
    k = (y1 - y0) / (L1 - L0)
    if side == 'E':
        x, yaw, ay = -10490, 180, y0 + k * L1
    else:
        x, yaw, ay = -12915, 0, y0 - k * L0
    spawn(STRIP, label, 'Grass', (x, ay, 11.5), yaw, (0.01, 0.01 * k, 0.01), shadow=False)
verge('Verge_E_South', -6000, -750, 'E')
verge('Verge_E_North', 1850, 4150, 'E')
verge('Verge_W_South', -6000, -900, 'W')
verge('Verge_W_North', 1850, 4600, 'W')

# ---- beech trees (collision on the trunk only)
tree = unreal.load_asset(BEECH)
bs = tree.get_editor_property('body_setup')
bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
for i, slot in enumerate(tree.static_materials):
    leaves = 'Lea' in str(slot.material_interface.get_name())
    SMS.enable_section_collision(tree, not leaves, 0, i)
EAL.save_loaded_asset(tree)
trees = [
    # on the verges, clear of the crossing, lights and dream cameras
    (-10520, -1700, 12), (-10520, -3400, 12), (-10520, -5100, 12), (-10520, 4000, 12),
    (-12900, -2900, 12), (-12900, -4700, 12), (-12900, 2750, 12), (-12900, 4450, 12),
    # gardens and the horizon
    (-9350, 1500, -2), (-7500, 1500, -2), (-7300, 3200, -2), (-7500, 4600, -2),
    (-14600, -4500, -2), (-14600, -2250, -2), (-14600, 500, -2), (-14600, 3300, -2), (-14500, 6200, -2),
    (-13400, 7300, -2), (-11200, 7500, -2), (-8800, 7300, -2), (-6400, 7200, -2), (-4200, 7300, -2),
    (-8200, 4900, -2), (-6000, 4800, -2), (-7000, -3000, -2), (-7000, -5000, -2), (-11700, -7900, -2),
]
for i, (x, y, z) in enumerate(trees):
    s = random.uniform(0.52, 0.66)
    spawn(BEECH, 'Beech_%02d' % i, 'Trees', (x, y, z), random.uniform(0, 360), (s, s, s), collide=True)

# ---- street lamps and a bus shelter from the road pack
for i, y in enumerate((-4300, -2500, 2700)):
    spawn(RP + 'SM_StreetLampB', 'Lamp_E_%d' % i, 'Props', (-10640 - 0, y, 12), 180, (2.3, 2.3, 2.3), collide=True)
for i, y in enumerate((-3700, -1500, 3500)):
    spawn(RP + 'SM_StreetLampB', 'Lamp_W_%d' % i, 'Props', (-12780, y, 12), 0, (2.3, 2.3, 2.3), collide=True)
spawn(RP + 'SM_BusShelter', 'BusShelter', 'Props', (-13500, -2000, 12), 90, (2.6, 2.6, 2.6), collide=True)

# ---- move the passer-by onto the new zebra crossing
pp = by_label.get('Path_PasserbyCrossing')
pb = by_label.get('Passerby')
if pp and pb:
    pp.set_editor_property('points', [V(-10380, 870, 12), V(-11000, 870, 0), V(-12300, 870, 0), V(-12880, 870, 12)])
    pp.rebuild_spline()
    pb.set_actor_location(V(-10380, 870, 102), False, False)

LES.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('dressed, actors:', len(EAS.get_all_level_actors()))
