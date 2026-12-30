import sys; sys.path.insert(0, r'C:\ohq\unreal\Shahrat\Tools')
import unreal, importlib, cap; importlib.reload(cap)
E = cap.EAS
m = unreal.load_asset('/Game/Fab/Cartoon_Asian_Boy/Asian_Boy/SkeletalMeshes/Asian_Boy')
anim = unreal.load_asset('/Game/TimeGame/Characters/Boy/AS_Boy_HoldBalloon')
a = E.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(60000, 0, 0), unreal.Rotator(pitch=0, yaw=0, roll=0))
c = a.skeletal_mesh_component
c.set_skeletal_mesh_asset(m)
c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
c.play_animation(anim, True)
c.set_position(0.2, False)
c.set_editor_property('update_animation_in_editor', True)
c.refresh_bone_transforms()
try:
    unreal.SystemLibrary.execute_console_command(cap.W, 'r.ShaderCompiler.FinishAllCompilation')
    cap.capture('bp_front', (60000, 520, 130), (60000, 0, 120), 45, 640, 720, 3.0)
    cap.capture('bp_side', (60520, 0, 130), (60000, 0, 120), 45, 640, 720, 3.0)
    cap.capture('bp_back', (60000, -520, 130), (60000, 0, 120), 45, 640, 720, 3.0)
    cap.capture('bp_hand', (60120, 140, 150), (60040, 30, 140), 45, 640, 720, 3.0)
finally:
    E.destroy_actor(a)
