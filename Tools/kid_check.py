"""Measures rendered skin colour of the kid and of Dad (unlit base colour), side by side in the air. Only averages are printed."""
import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); RL = unreal.RenderingLibrary
unreal.SystemLibrary.execute_console_command(W, 'r.ShaderCompiler.FinishAllCompilation')
V, R = unreal.Vector, unreal.Rotator; made = []
def person(mesh, x, anim, scale, mat=None):
    a = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, V(x, 0, 5000), R(0, 0, 0)); c = a.skeletal_mesh_component; c.set_skeletal_mesh_asset(unreal.load_asset(mesh)); a.set_actor_scale3d(V(scale, scale, scale))
    if mat: c.set_material(0, unreal.load_asset(mat))
    made.append(a); return c
kid = person('/Game/Cartoonyoungboy/Mesh/SM_cartoon_young_boy', 0, None, 1.0); dad = person('/Game/TimeGame/Characters/Mixamo/Father/Father', 400, None, 1.0, '/Game/TimeGame/Characters/Mixamo/Father/M_Father_Body')
rt = RL.create_render_target2d(W, 64, 64, unreal.TextureRenderTargetFormat.RTF_RGBA16F)
def measure(name, at, half=3.0):
    # in front (+Y) of the face, a small orthographic window
    a = EAS.spawn_actor_from_class(unreal.SceneCapture2D, V(at.x, at.y + 60, at.z), R(roll=0, pitch=0, yaw=-90)); c = a.capture_component2d
    c.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC); c.set_editor_property('ortho_width', half * 2); c.set_editor_property('texture_target', rt)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_BASE_COLOR); c.set_editor_property('capture_every_frame', False)
    for i in range(3): c.capture_scene()
    px = [RL.read_render_target_raw_pixel(W, rt, x, y) for x in range(8, 64, 12) for y in range(8, 64, 12)]; n = len(px)
    s = lambda v: 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055
    print(name, 'srgb', [round(s(sorted(getattr(p, k) for p in px)[n // 2]), 3) for k in 'rgb']); EAS.destroy_actor(a)
kh, dh = kid.get_socket_location('head'), dad.get_socket_location('Head'); print('heads', kh, dh)
for dx, dz, t in ((6, 8, 'cheek'), (-6, 8, 'cheek2'), (0, 24, 'forehead')): measure('kid ' + t, V(kh.x + dx, kh.y, kh.z + dz))
for dx, dz, t in ((4, 5, 'cheek'), (-4, 5, 'cheek2'), (0, 14, 'forehead')): measure('dad ' + t, V(dh.x + dx, dh.y, dh.z + dz), 1.2)
hk = kid.get_socket_location('hand_l'); 
for a in made: EAS.destroy_actor(a)
import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import cap
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]; L = sd.father.get_actor_location()
for i, (x, y) in enumerate(((150, -60), (-130, -90), (60, -150), (-60, 150))): cap.capture('dad_%d' % i, (L.x + x, L.y + y, L.z + 75), (L.x, L.y, L.z + 45), 60, 640, 360, 3.0)
