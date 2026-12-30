# Fills the bedroom and the living room. Safe to rerun (rebuilds actors 'Furn_*'). Does not save.
import unreal, random
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
V, R = unreal.Vector, unreal.Rotator
MP = '/Game/TimeGame/Materials'; HP = MP + '/House'; LP = '/Game/Fab/Living_room_models/'
CUBE, CYL, SPH = (unreal.load_asset('/Engine/BasicShapes/' + n) for n in ('Cube', 'Cylinder', 'Sphere'))
CHAM = unreal.load_asset('/Game/LevelPrototyping/Meshes/SM_ChamferCube')
random.seed(4)
def mi(n, c, glow=None):
    p = HP + '/MI_H_' + n
    m = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset('MI_H_' + n, HP, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    m.set_editor_property('parent', unreal.load_asset(MP + ('/M_Flat' if glow is None else '/M_SignalLamp')))
    MEL.set_material_instance_vector_parameter_value(m, 'Color', unreal.LinearColor(*c, 1))
    if glow is not None: MEL.set_material_instance_scalar_parameter_value(m, 'Glow', glow)
    EAL.save_loaded_asset(m); return m
M = {n: mi(n, c) for n, c in dict(
    oak=(.36, .21, .11), dark=(.10, .055, .03), white=(.78, .77, .74), ceil=(.82, .81, .78), linen=(.74, .70, .62), blue=(.09, .17, .32), navy=(.03, .06, .14),
    grey=(.23, .24, .26), sofa=(.20, .25, .25), black=(.012, .012, .014), red=(.45, .06, .04), green=(.10, .22, .12), yellow=(.65, .42, .08), cream=(.62, .54, .40),
    curtain=(.40, .43, .46), metal=(.30, .30, .31), plankA=(.30, .175, .09), plankB=(.255, .145, .072), plankC=(.335, .20, .11), leaf=(.05, .17, .05), clay=(.42, .19, .10), orange=(.60, .20, .04)).items()}
M['shade'] = mi('LampShade', (1.0, .78, .48), .9); M['sky'] = mi('WindowSky', (.55, .74, 1.0), 1.0); M['screen'] = mi('Screen', (.10, .20, .34), .35)
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith('Furn_') or (str(a.get_folder_path()) == 'House/Furniture' and a.get_actor_label() in ('Bed', 'Sofa', 'Table')): EAS.destroy_actor(a)
cnt = [0]
def put(mesh, name, loc, rot=(0, 0, 0), scale=(1, 1, 1), mat=None, solid=False, shadow=True):
    a = EAS.spawn_actor_from_class(unreal.StaticMeshActor, V(*loc), R(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    c = a.static_mesh_component; c.set_static_mesh(mesh); a.set_actor_scale3d(V(*scale))
    if mat: 
        for i in range(max(1, c.get_num_materials())): c.set_material(i, M[mat])
    c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); c.set_cast_shadow(shadow)
    a.set_actor_label('Furn_%03d_%s' % (cnt[0], name)); cnt[0] += 1; a.set_folder_path('House/Furniture'); return a
FZ = 5.0
def fit(mesh, name, x, y, z, sx, sy, sz, mat, solid=False, yaw=0):
    """mesh stretched to a size; x, y = middle, z = underside above the floor"""
    b = mesh.get_bounding_box(); e = b.max - b.min; s = (sx / e.x, sy / e.y, sz / e.z)
    m = V((b.max.x + b.min.x) / 2 * s[0], (b.max.y + b.min.y) / 2 * s[1], b.min.z * s[2]); m = unreal.MathLibrary.greater_greater_vector_rotator(m, R(yaw=yaw, pitch=0, roll=0))
    return put(mesh, name, (x - m.x, y - m.y, FZ + z - m.z), (0, 0, yaw), s, mat, solid)
box = lambda *a, **k: fit(CUBE, *a, **k)
soft = lambda *a, **k: fit(CHAM, *a, **k)
cyl = lambda *a, **k: fit(CYL, *a, **k)
def pack(n, x, y, z, yaw=0, s=1.0, roll=0, pitch=0):
    m = unreal.load_asset(LP + n); b = m.get_bounding_box()
    return put(m, n, (x, y, FZ + z - b.min.z * s), (roll, pitch, yaw), (s, s, s))
def block(name, x, y, sx, sy, h):
    a = box(name + '_col', x, y, 0, sx, sy, h, 'white', True); a.set_actor_hidden_in_game(True); a.static_mesh_component.set_visibility(False); a.static_mesh_component.set_cast_shadow(False)
def light(name, x, y, z, i=260.0, r=420.0):
    a = EAS.spawn_actor_from_class(unreal.PointLight, V(x, y, FZ + z)); a.set_actor_label('Furn_%03d_%s' % (cnt[0], name)); cnt[0] += 1; a.set_folder_path('House/Furniture')
    c = a.get_component_by_class(unreal.PointLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity', i); c.set_editor_property('attenuation_radius', r); c.set_editor_property('light_color', unreal.Color(r=255, g=190, b=120, a=255)); c.set_cast_shadows(False)
def lamp(x, y, z):
    cyl('LampFoot', x, y, z, 13, 13, 2, 'dark'); cyl('LampStem', x, y, z + 2, 2.5, 2.5, 22, 'dark'); cyl('LampShade', x, y, z + 22, 24, 24, 19, 'shade'); light('LampLight', x, y, z + 50)
def books(x0, x1, y, z, depth, along='x', face=1):
    p = x0
    while p < x1 - 5:
        w = random.uniform(2.5, 5.5); h = random.uniform(17, 26); m = random.choice(['red', 'blue', 'green', 'cream', 'dark', 'yellow', 'navy', 'grey'])
        if random.random() < .9:
            (box('Book', p + w / 2, y, z, w - .3, depth, h, m) if along == 'x' else box('Book', y, p + w / 2, z, depth, w - .3, h, m))
        p += w
def window(x, y, z, w, h, axis):
    """a daylight window with curtains; axis = the way it faces: '-x' (on the east wall), '+y' (on the south wall), '+x' (west wall)"""
    d = {'-x': (-1, 0), '+x': (1, 0), '+y': (0, 1)}[axis]; ax = d[1] == 0
    def q(n, off, u, zz, t, ww, hh, m): return box(n, x + d[0] * off + (0 if ax else u), y + d[1] * off + (u if ax else 0), zz, t if ax else ww, ww if ax else t, hh, m)
    q('WinSky', 1, 0, z, 1, w, h, 'sky')
    for u in (-w / 2, 0, w / 2): q('WinBar', 2.5, u, z, 4, 5, h, 'white')
    for zz in (z - 3, z + h * .55, z + h - 2): q('WinBar', 2.5, 0, zz, 4, w + 5, 5, 'white')
    q('WinSill', 6, 0, z - 6, 13, w + 20, 4, 'white'); q('CurtainRod', 9, 0, z + h + 9, 3, w + 90, 3, 'dark')
    for s in (-1, 1):
        for k in range(5): q('Curtain', 8 + (k % 2) * 3, s * (w / 2 + 34 - k * 9), 6, 4, 10, z + h + 4, 'curtain')
def frame(x, y, z, w, h, d, mat, art=('cream',)):
    ax = d[1] == 0
    box('Frame', x + d[0] * 1.5, y + d[1] * 1.5, z, 3 if ax else w, w if ax else 3, h, 'dark')
    box('Mount', x + d[0] * 3.2, y + d[1] * 3.2, z + 3, 1 if ax else w - 6, w - 6 if ax else 1, h - 6, 'white')
    box('Art', x + d[0] * 3.8, y + d[1] * 3.8, z + 9, 1 if ax else w - 18, w - 18 if ax else 1, h - 18, mat)

# white ceilings under the old red slab
box('CeilBed', -8675, 2750, 293, 1130, 1080, 2, 'ceil'); box('CeilLiving', -9575, 3300, 293, 630, 2180, 2, 'ceil')
# skirting boards (left out at the doors)
for x, y, sx, sy in [(-8675, 2212, 1130, 3), (-8675, 3288, 1130, 3), (-8112, 2750, 3, 1080), (-9238, 2470, 3, 520), (-9238, 3065, 3, 440),
                     (-9575, 2212, 630, 3), (-9575, 4388, 630, 3), (-9888, 2675, 3, 930), (-9888, 3825, 3, 1130), (-9262, 2470, 3, 520), (-9262, 3195, 3, 690), (-9262, 4070, 3, 630)]:
    box('Skirting', x, y, 0, sx, sy, 9, 'white')

# ================= BEDROOM (x -9240..-8110, y 2210..3290) - the bed is at the player's right hand when he wakes
bx, by = -8223, 2510
box('BedFrame', bx, by, 12, 214, 150, 18, 'oak', True); box('Headboard', -8115, by, 0, 7, 160, 105, 'oak', True); box('Footboard', -8333, by, 0, 6, 154, 42, 'oak')
soft('Mattress', bx - 1, by, 30, 206, 144, 20, 'white', True); soft('Duvet', bx - 38, by, 43, 138, 154, 11, 'blue'); soft('DuvetFold', bx + 28, by, 46, 26, 154, 10, 'linen')
for s in (-1, 1): soft('Pillow', -8146, by + s * 36, 48, 44, 62, 14, 'white', yaw=s * 4)
pack('Cushion_Low', -8178, by - 6, 53, 80, 1.0)
for s in (-1, 1):
    y = by + s * 104
    if s > 0: continue                                  # he gets up on this side: keep it free
    box('Nightstand', -8136, y, 0, 40, 44, 46, 'oak', True); box('Drawer', -8157, y, 8, 2, 38, 15, 'cream'); box('Drawer', -8157, y, 26, 2, 38, 15, 'cream'); lamp(-8134, y, 46)
pack('Rug_Low', -8640, 2660, 0.6, 0, 1.0)
pack('WallSailboat_Low', -8118, by, 150, 90, 0.8)
window(-8110, 2950, 95, 170, 125, '-x')
# desk under the window side, on the north wall
box('DeskTop', -8420, 3250, 72, 160, 70, 4, 'oak', True)
for sx in (-1, 1): box('DeskSide', -8420 + sx * 77, 3250, 0, 4, 66, 72, 'white', True)
box('DeskDrawers', -8368, 3254, 30, 40, 56, 42, 'white')
box('ScreenBack', -8425, 3268, 88, 62, 4, 36, 'black'); box('Screen', -8425, 3265.5, 90, 58, 1, 32, 'screen'); box('ScreenFoot', -8425, 3268, 76, 6, 5, 13, 'black'); box('ScreenBase', -8425, 3264, 76, 24, 16, 1.5, 'black')
box('Keyboard', -8428, 3238, 76, 42, 14, 2, 'grey'); box('Mouse', -8396, 3238, 76, 6, 10, 3, 'grey'); lamp(-8480, 3262, 76); box('Notebook', -8370, 3240, 76, 22, 30, 2, 'red', yaw=14)
soft('ChairSeat', -8425, 3172, 42, 48, 46, 8, 'grey', True); soft('ChairBack', -8425, 3148, 56, 44, 7, 46, 'grey'); cyl('ChairStem', -8425, 3172, 6, 6, 6, 38, 'metal'); cyl('ChairFoot', -8425, 3172, 0, 46, 46, 5, 'black')
box('PinBoard', -8425, 3286, 140, 110, 3, 70, 'cream')
for i, (u, z, m) in enumerate([(-38, 176, 'yellow'), (-12, 180, 'white'), (16, 172, 'red'), (38, 182, 'blue'), (-28, 148, 'white'), (4, 146, 'green'), (32, 150, 'orange')]): box('Note', -8425 + u, 3283.5, z, 17, 1, 20, m)
# wardrobe and bookshelf on the south wall
box('Wardrobe', -8650, 2244, 0, 170, 62, 216, 'white', True)
for s in (-1, 1): box('WardrobeDoor', -8650 + s * 42, 2276.5, 8, 80, 3, 200, 'linen'); box('Handle', -8650 + s * 8, 2280, 95, 2.5, 4, 26, 'dark')
box('ShelfBack', -8900, 2213, 0, 120, 3, 190, 'dark'); block('Shelf', -8900, 2230, 120, 34, 190)
for s in (-1, 1): box('ShelfSide', -8900 + s * 59, 2230, 0, 4, 34, 190, 'oak')
for k in range(6): box('ShelfBoard', -8900, 2230, k * 37.2, 116, 34, 3.5, 'oak')
books(-8955, -8890, 2228, 40.7, 20); books(-8955, -8850, 2228, 77.9, 20); books(-8930, -8846, 2228, 115.1, 20); pack('Vase_Low', -8862, 2230, 40.7, 0, .7)
fit(SPH, 'Ball', -8940, 2230, 155.6, 22, 22, 22, 'orange'); box('ToyCar', -8890, 2232, 155.6, 26, 12, 6, 'red'); box('ToyCarTop', -8892, 2232, 161, 13, 11, 5, 'red')
box('ToyBox', -9040, 2246, 0, 90, 55, 42, 'blue', True); box('ToyBoxLid', -9040, 2246, 42, 94, 58, 4, 'white'); fit(SPH, 'Football', -9085, 2330, 0, 22, 22, 22, 'white')
# chest of drawers, picture and plant on the way to the door
box('Dresser', -8980, 3260, 0, 130, 50, 82, 'oak', True)
for r in range(3):
    for s in (-1, 1): box('DresserDrawer', -8980 + s * 31, 3234, 6 + r * 25, 58, 2, 22, 'cream'); box('Knob', -8980 + s * 31, 3231.5, 16 + r * 25, 6, 3, 3, 'dark')
box('PhotoFrame', -9010, 3258, 82, 22, 3, 28, 'dark'); box('Photo', -9010, 3256, 85, 17, 1, 22, 'cream'); pack('Candle_Low', -8945, 3258, 82)
frame(-8980, 3290, 130, 90, 65, (0, -1), 'blue')
def plant(x, y, h=1.0):
    cyl('Pot', x, y, 0, 38, 38, 34, 'clay', True); cyl('Soil', x, y, 33, 33, 33, 2, 'dark')
    for i in range(11):
        a = i * 137.5; put(SPH, 'Leaf', (x + 13 * unreal.MathLibrary.deg_cos(a), y + 13 * unreal.MathLibrary.deg_sin(a), FZ + (62 + (i % 4) * 14) * h), (0, 62, a), (.62 * h, .16, .03), 'leaf')
plant(-9195, 3245)

# ================= LIVING ROOM (x -9890..-9260, y 2210..4390) - the way from the bedroom door to the front door stays free
cx = -9600
pack('Rug_Low', cx, 4120, 0.6, 90, 1.15)
sy = 3905                                              # the sofa looks north, to the TV
soft('SofaBase', cx, sy, 8, 230, 92, 30, 'sofa', True); soft('SofaBack', cx, sy - 38, 30, 230, 22, 52, 'sofa', True)
for s in (-1, 1):
    soft('SofaArm', cx + s * 107, sy, 8, 24, 94, 52, 'sofa', True); soft('SofaSeat', cx + s * 48, sy + 10, 34, 94, 74, 15, 'sofa'); soft('SofaCushion', cx + s * 48, sy - 20, 48, 90, 18, 36, 'sofa')
    pack('Cushion_Low', cx + s * 74, sy + 2, 52, 180, 1.0, roll=-65)
    for t in (-1, 1): box('SofaLeg', cx + s * 104, sy + t * 38, 0, 6, 6, 9, 'dark')
box('Throw', cx - 107, sy + 6, 59.5, 27, 60, 2, 'yellow')
pack('CenterTable_Low', cx, 4105, 1); block('CenterTable', cx, 4105, 112, 112, 40); pack('OrganicBowl_Low', cx - 12, 4115, 41, 20, 1.2); pack('DecorativeGrape_Low', cx - 12, 4115, 45, 40, .9); pack('Candle_Low', cx + 28, 4092, 41); box('Magazine', cx + 5, 4075, 41, 22, 30, 1.2, 'red', yaw=20)
pack('ArmChair_Low', -9790, 4110, 0, 90); block('ArmChair', -9790, 4110, 75, 72, 85)
pack('SideTable_Low', cx + 142, sy - 8, 0); lamp(cx + 142, sy - 8, 50)
box('TvStand', cx, 4362, 10, 210, 44, 38, 'oak', True)
for s in (-1, 1): box('TvLeg', cx + s * 90, 4362, 0, 6, 34, 10, 'dark'); box('TvDoor', cx + s * 68, 4339, 14, 64, 2, 30, 'dark')
box('TvBack', cx, 4366, 56, 146, 6, 84, 'black'); box('TvScreen', cx, 4362.5, 59, 140, 1, 78, 'screen'); box('TvFoot', cx, 4364, 48, 50, 20, 9, 'black')
box('Console', cx + 60, 4358, 48, 28, 20, 5, 'black'); pack('Vase_Low', cx - 88, 4360, 48)
window(-9890, 3700, 95, 170, 125, '+x')
plant(-9835, 4330, 1.15); cyl('FloorLampFoot', -9330, 4335, 0, 30, 30, 3, 'dark'); cyl('FloorLampStem', -9330, 4335, 3, 3, 3, 145, 'dark'); cyl('FloorLampShade', -9330, 4335, 142, 42, 42, 28, 'shade'); light('FloorLampLight', -9330, 4335, 190, 420, 560)
frame(-9260, 4070, 125, 120, 80, (-1, 0), 'green'); frame(-9260, 4215, 135, 50, 65, (-1, 0), 'red')
# bookshelf on the inner wall
box('LShelfBack', -9262, 3060, 0, 3, 170, 200, 'dark'); block('LShelf', -9278, 3060, 34, 170, 200)
for s in (-1, 0, 1): box('LShelfSide', -9278, 3060 + s * 83, 0, 34, 4, 200, 'oak')
for k in range(6): box('LShelfBoard', -9278, 3060, k * 39.2, 34, 166, 3.5, 'oak')
for (a, b, k) in [(2980, 3040, 1), (2980, 3055, 2), (3064, 3135, 2), (3064, 3110, 3), (2980, 3030, 4), (3070, 3138, 4)]: books(a, b, -9277, k * 39.2 + 3.5, 20, 'y')
pack('Vase_Low', -9277, 3110, 42.7, 0, .8); pack('Bowl_Low', -9277, 3018, 121.1, 0, .9); box('PhotoFrame', -9280, 3128, 121.1, 3, 20, 26, 'dark'); box('Photo', -9282, 3128, 124, 1, 15, 20, 'cream')
# family table in the south end
tx, ty = -9610, 2420
box('DiningTop', tx, ty, 72, 170, 92, 5, 'oak', True)
for s in (-1, 1):
    for t in (-1, 1): box('DiningLeg', tx + s * 76, ty + t * 38, 0, 7, 7, 72, 'oak')
def chair(x, y, d):
    box('Seat', x, y, 43, 42, 42, 4, 'dark', True); box('Back', x, y - d * 19, 47, 42, 3.5, 46, 'dark')
    for s in (-1, 1):
        for t in (-1, 1): box('Leg', x + s * 18, y + t * 18, 0, 4, 4, 43, 'dark')
for s in (-1, 1): chair(tx + s * 42, ty - 66, 1); chair(tx + s * 42, ty + 66, -1)
box('Runner', tx, ty, 77, 120, 30, .6, 'linen'); pack('Bowl_Low', tx, ty, 77.6, 0, 1.2); fit(SPH, 'Apple', tx - 4, ty + 3, 80, 8, 8, 8, 'red'); fit(SPH, 'Apple', tx + 6, ty - 3, 80, 8, 8, 8, 'green'); fit(SPH, 'Apple', tx + 1, ty + 8, 80, 8, 8, 8, 'yellow')
for s in (-1, 1):
    for t in (-1, 1): cyl('Plate', tx + s * 42, ty + t * 30, 77, 22, 22, 1.2, 'white'); cyl('Cup', tx + s * 42 + 17, ty + t * 24, 77, 7, 7, 9, 'blue')
window(tx, 2210, 100, 170, 120, '+y')
# by the front door: shoe bench, coats, mat
box('ShoeBench', -9866, 3400, 0, 40, 120, 42, 'oak', True); soft('BenchPad', -9866, 3400, 42, 38, 116, 6, 'grey'); box('CoatRail', -9886, 3400, 165, 5, 120, 9, 'oak')
for u, m, h in ((-42, 'navy', 78), (-10, 'red', 62), (30, 'cream', 84)): soft('Coat', -9874, 3400 + u, 166 - h, 15, 26, h, m)
box('DoorMat', -9850, 3200, 0, 60, 90, 1.2, 'dark'); 
for u in (0, 14): soft('Shoe', -9835, 3318 + u, 0, 27, 10, 8, 'black')
frame(-9890, 3015, 130, 70, 50, (1, 0), 'yellow')
ps = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.PlayerStart)][0]
ps.set_actor_location(V(-8240, 2650, 100), False, False)
# wooden floor boards
for x0, x1, y0, y1 in ((-9240, -8110, 2210, 3290), (-9890, -9240, 2210, 4390)):
    y = y0
    while y < y1:
        w = min(24, y1 - y); x = x0; first = True
        while x < x1:
            l = min(x1 - x, random.uniform(120, 260) if first else 300); first = False
            a = box('Plank', x + l / 2, y + w / 2, 0, l - .5, w - .5, .4, random.choice(['plankA', 'plankB', 'plankC'])); a.static_mesh_component.set_cast_shadow(False); x += l
        y += 24
# lamp over the family table, beanbag by the window
cyl('PendantCord', tx, ty, 205, 1.5, 1.5, 88, 'black'); cyl('PendantShade', tx, ty, 182, 46, 46, 24, 'shade'); light('PendantLight', tx, ty, 168, 900, 700)
fit(SPH, 'Beanbag', -8330, 3010, -6, 95, 95, 62, 'red'); fit(SPH, 'BeanbagTop', -8305, 3010, 22, 62, 70, 52, 'red')
print('pieces', cnt[0])
