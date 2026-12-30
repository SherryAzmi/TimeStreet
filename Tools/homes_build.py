# Replaces the block buildings and dresses the playable house with the Buildings04 pack. Safe to rerun. Does not save.
import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V, R = unreal.Vector, unreal.Rotator
P = '/Game/Buildings04/'
def bp(n, loc, yaw):
    return EAS.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(P + 'Buildings/Bp_Building%02d' % n), loc, R(pitch=0, yaw=yaw, roll=0))
def mesh(n): return unreal.load_asset(P + 'Meshes/' + n)

for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith(('Home_', 'HomeShell_')): EAS.destroy_actor(a)

# ---- street homes: (old block, building, centre y)
SITES = [('BuildingW_0', 6, -5500), ('BuildingW_1', 3, -3500), ('BuildingW_2', 5, -1000), ('BuildingW_3', 10, 2000), ('BuildingW_4', 7, 4500),
         ('BuildingE_0', 9, -5500), ('BuildingE_1', 1, -3000), ('BuildingE_2', 4, -800)]
with unreal.ScopedEditorTransaction('Replace homes'):
    old = {a.get_actor_label(): a for a in EAS.get_all_level_actors()}
    for name, n, y in SITES:
        west = 'W_' in name
        a = bp(n, V(-14400 if west else -9700, y, -2), 180 if west else 0)
        o, e = a.get_actor_bounds(False)
        a.set_actor_location(a.get_actor_location() + V(0, y - o.y, 0), False, False)
        a.set_actor_label('Home_' + name[-3:]); a.set_folder_path('Street/Homes')
        if name in old: EAS.destroy_actor(old[name])

    # ---- playable house shell
    FX, CY, SX, SY = -9945.0, 3345.0, 1.87, 1.16
    white = unreal.load_asset('/Game/TimeGame/Materials/MI_White'); cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    count = [0]
    def piece(m, loc, rot, sc, mats=None):
        a = EAS.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
        c = a.static_mesh_component; c.set_static_mesh(m); a.set_actor_scale3d(sc)
        for i, x in enumerate(mats or []): c.set_material(i, x)
        a.set_actor_label('HomeShell_%03d' % count[0]); count[0] += 1
        a.set_folder_path('House/Shell'); return a
    src = bp(2, V(0, 0, 0), 0)
    for c in src.get_components_by_class(unreal.StaticMeshComponent):
        m = c.static_mesh
        if not m: continue
        t = c.get_world_transform(); L, q, s = t.translation, t.rotation, t.scale3d
        if abs(L.x) < 2 and L.z < 10: continue       # front ground row is laid below
        f = []
        for ax in (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)):
            d = q.rotate_vector(ax); f.append(SX if abs(d.x) > .7 else SY if abs(d.y) > .7 else 1.0)
        n = m.get_name()
        if n.startswith(('Sm_Window', 'Sm_Wall0', 'Sm_Door')) and n != 'Sm_Wall03':
            f[1] = 1.0 if abs(q.rotate_vector(V(0, 1, 0)).x) > .7 else 0.55
        piece(m, V(FX + L.x * SX, CY + L.y * SY, L.z), q.rotator(), V(s.x * f[0], s.y * f[1], s.z * f[2]), c.get_materials())
    EAS.destroy_actor(src)
    yaw = R(pitch=0, yaw=90, roll=0); W = 250 * SY; Y0 = CY - 1000 * SY
    for n, k in [('Sm_Window02', 0), ('Sm_Window04', 2), ('Sm_Window04', 4), ('Sm_Window01', 5), ('Sm_Window04', 7)]:
        piece(mesh(n), V(FX, Y0 + W * k, 0), yaw, V(SY, 1, 1))
    wall = mesh('Sm_Wall02b'); a0 = Y0 + 3 * W; d0, d1, top = 3145.0, 3255.0, 230.0
    piece(wall, V(FX, a0, 0), yaw, V((d0 - a0) / 250, 1, 1))
    piece(wall, V(FX, d1, 0), yaw, V((a0 + W - d1) / 250, 1, 1))
    piece(wall, V(FX, d0, top), yaw, V((d1 - d0) / 250, 1, (300 - top) / 300))
    for (x, y, z), s in [((-9929, d0 - 1, top / 2), (.4, .1, top / 100)), ((-9929, d1 + 1, top / 2), (.4, .1, top / 100)), ((-9929, 3200, top + 3), (.4, 1.22, .1))]:
        piece(cube, V(x, y, z), R(), V(*s), [white])
    old['Roof'].set_actor_scale3d(V(17.9, 21.9, .2))   # keep the old ceiling inside the new walls
    old['Door_Front'].get_component_by_class(unreal.StaticMeshComponent).set_material(0, unreal.load_asset(P + 'Mats/MI_Wood01'))
print('shell pieces', count[0])

# ---- overlaps with the rest of the scene
allA = EAS.get_all_level_actors(); homes = [a for a in allA if a.get_actor_label().startswith('Home_')]
hb = [(h.get_actor_label(),) + h.get_actor_bounds(False) for h in homes] + [('SHELL', V(-9010, 3345, 380), V(935, 1160, 380))]
for n, o, e in hb: print(n, 'x', round(o.x - e.x), round(o.x + e.x), 'y', round(o.y - e.y), round(o.y + e.y), 'top', round(o.z + e.z))
for a in allA:
    l = a.get_actor_label(); f = str(a.get_folder_path())
    if l.startswith('Home') or f.startswith('House') or not a.get_components_by_class(unreal.MeshComponent): continue
    ao, ae = a.get_actor_bounds(False)
    if max(ae.x, ae.y) > 3000: continue
    for n, o, e in hb:
        if abs(ao.x - o.x) < ae.x + e.x and abs(ao.y - o.y) < ae.y + e.y and ao.z + ae.z > 15: print('OVERLAP', l, n)
