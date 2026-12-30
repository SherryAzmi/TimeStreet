import unreal
V = unreal.Vector
R = lambda y=0, p=0, r=0: unreal.Rotator(pitch=p, yaw=y, roll=r)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MP = '/Game/TimeGame/Materials/'
mat = lambda n: unreal.load_asset(MP + n)

def spawn(cls, loc, rot=None, label=None, folder=None):
    a = EAS.spawn_actor_from_class(cls, V(*loc), rot or R())
    if label: a.set_actor_label(label)
    if folder: a.set_folder_path(folder)
    return a

def path(name, pts):
    a = spawn(unreal.TSPath, pts[0], None, name, 'Scenario/Paths')
    a.set_editor_property('points', [V(*p) for p in pts])
    a.rebuild_spline()
    return a

# ---- traffic
tlE = spawn(unreal.TSTrafficLight, (-10650, 1380, 12), R(90), 'TrafficLight_South_E', 'Traffic')
tlW = spawn(unreal.TSTrafficLight, (-12750, 1380, 12), R(90), 'TrafficLight_South_W', 'Traffic')
ctrl = spawn(unreal.TSTrafficController, (-11200, 1380, 300), None, 'Traffic_South', 'Traffic')
ctrl.set_editor_property('lights', [tlE, tlW])
bE = spawn(unreal.TSCrosswalkButton, (-10636, 1380, 122), R(0), 'CrosswalkButton_E', 'Traffic')
bW = spawn(unreal.TSCrosswalkButton, (-12764, 1380, 122), R(180), 'CrosswalkButton_W', 'Traffic')
bE.set_editor_property('controller', ctrl); bW.set_editor_property('controller', ctrl)

# ---- paths
carp = path('CarPath_Story', [(-3000, 6120, 0), (-9700, 6120, 0), (-11185, 4700, 0), (-11185, 1700, 0), (-11185, -5300, 0)])
fchase = path('Path_FatherChase', [(-10450, 760, 12), (-10700, 700, 2), (-11000, 620, 0), (-11185, 560, 0)])
bpath = path('Path_Balloon', [(-10430, 430, 70), (-10700, 520, 110), (-11100, 600, 150), (-11600, 700, 260), (-12200, 800, 420)])
ppath = path('Path_PasserbyCrossing', [(-10380, -150, 12), (-11000, -150, 0), (-12300, -150, 0), (-12880, -150, 12)])

# ---- car
car = spawn(unreal.TSStoryCar, (-3000, 6120, 0), R(180), 'StoryCar', 'Traffic')
sedan = unreal.load_asset('/Game/Fab/Generic_Sedan_Car/generic_sedan_car/StaticMeshes/generic_sedan_car')
body = car.get_editor_property('body')
body.set_static_mesh(sedan)
body.set_relative_location(V(0, 0, 0), False, False)
body.set_relative_rotation(R(-90), False, False)
body.set_relative_scale3d(V(1, 1, 1))
car.set_editor_property('path_actor', carp)
car.set_editor_property('controller', ctrl)
car.set_editor_property('stop_point_index', 3)

# ---- people (placeholders until real characters are imported)
def person(name, loc, yaw, m, folder='Scenario', capsule=None):
    a = spawn(unreal.TSStoryCharacter, loc, R(yaw), name, folder)
    a.set_editor_property('placeholder_material', mat(m))
    return a
father = person('Father', (-10450, 760, 102), 180, 'MI_PersonFather')
father.tags = ['Father']
boy = person('Boy', (-10430, 430, 72), 180, 'MI_PersonBoy')
bc = boy.get_editor_property('capsule'); bc.set_capsule_size(25, 60, True)
boy.get_editor_property('placeholder').set_relative_scale3d(V(0.45, 0.45, 1.2))
boy.get_editor_property('placeholder').set_relative_location(V(0, 0, 0), False, False)
mother = person('Mother', (-10360, 330, 102), 150, 'MI_PersonMother')
passer = person('Passerby', (-10380, -150, 102), 180, 'MI_PersonGrey')
passer.set_editor_property('crossing_path', ppath)
passer.set_editor_property('cross_on_walk_of', ctrl)
passer.set_editor_property('walk_speed', 230.0)
for n, x, y, yw in [('E1', -10520, 980, 185), ('E2', -10420, 1100, 175), ('E3', -10560, 230, 180), ('W1', -12820, 650, 0), ('W2', -12760, 900, 10), ('W3', -12850, -500, 355)]:
    person('Waiting_' + n, (x, y, 102), yw, 'MI_PersonGrey', 'Scenario/Waiting')

# ---- balloon
bal = spawn(unreal.TSBalloon, (-10430, 430, 70), None, 'Balloon', 'Scenario')
bal.set_editor_property('float_path', bpath)
bal.set_editor_property('ball_material', mat('MI_Balloon_Red'))
bal.attach_to_actor(boy, '', unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD, False)

# ---- directors
sd = spawn(unreal.TSScenarioDirector, (-11000, 900, 500), None, 'ScenarioDirector', 'Scenario')
for k, v in [('father', father), ('boy', boy), ('balloon', bal), ('car', car), ('controller', ctrl), ('father_chase_path', fchase)]:
    sd.set_editor_property(k, v)

dd = spawn(unreal.TSDreamDirector, (-11000, 900, 520), None, 'DreamDirector', 'Scenario')
def shot(f, t, l, d, c):
    s = unreal.TSDreamShot(); s.from_ = V(*f) if hasattr(s, 'from_') else None
    return s
shots = []
for f, t, l, d, c in [
    ((-10100, 1900, 260), (-10200, 1500, 230), (-10450, 600, 100), 5, 'A calm morning on the corner in front of your house.'),
    ((-10250, 900, 170), (-10300, 700, 170), (-10430, 430, 150), 5, 'A little boy\'s balloon slips out of his hand...'),
    ((-9900, 600, 180), (-10300, 700, 180), (-10900, 600, 100), 4, 'Your father runs after it.'),
    ((-10400, 2100, 150), (-10900, 1500, 150), (-11185, 900, 100), 4, 'The light turns green. A black sedan drives off.'),
    ((-10900, 1000, 120), (-11100, 800, 110), (-11185, 560, 60), 3, '...'),
]:
    s = unreal.TSDreamShot()
    s.set_editor_property('from', V(*f)); s.set_editor_property('to', V(*t)); s.set_editor_property('look_at', V(*l))
    s.set_editor_property('duration', float(d)); s.set_editor_property('caption', c)
    shots.append(s)
dd.set_editor_property('shots', shots)

# ---- pushable blockers (cones and drums from the sign pack)
def blocker(name, meshpath, loc, mass):
    a = spawn(unreal.StaticMeshActor, loc, R(), name, 'Scenario/Blockers')
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(unreal.load_asset(meshpath))
    c.set_collision_profile_name('PhysicsActor')
    c.set_simulate_physics(True)
    c.set_mass_override_in_kg('None', mass, True)
    a.tags = ['Blocker']
    return a
D = '/Game/TrafficSignPackVOL1/Meshes/SM_Drum_01'
C = '/Game/TrafficSignPackVOL1/Meshes/SM_Cone_01'
blocker('Bin_1', D, (-10250, 1250, 60), 20)
blocker('Bin_2', D, (-10250, 1400, 60), 20)
for i in range(4):
    blocker('Cone_%d' % i, C, (-10150, 1100 + 80 * i, 40), 5)

# world settings game mode
ws = LES.get_editor_world().get_world_settings() if hasattr(LES.get_editor_world(), 'get_world_settings') else None
if ws: ws.set_editor_property('default_game_mode', unreal.TSGameMode.static_class())
print('actors:', len(EAS.get_all_level_actors()))
LES.save_current_level()
