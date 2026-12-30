import unreal, os
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
OUT = r'C:\ohq\unreal\Shahrat\Tools\shots'
def capture(name, loc, look, fov=70, w=1280, h=720, bias=2.0):
    rt = unreal.RenderingLibrary.create_render_target2d(W, w, h, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    L = unreal.Vector(*loc); rot = unreal.MathLibrary.find_look_at_rotation(L, unreal.Vector(*look))
    a = EAS.spawn_actor_from_class(unreal.SceneCapture2D, L, rot)
    c = a.capture_component2d
    c.set_editor_property('texture_target', rt)
    c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    c.set_editor_property('fov_angle', fov)
    c.set_editor_property('capture_every_frame', False)
    c.set_editor_property('always_persist_rendering_state', True)
    pp = c.get_editor_property('post_process_settings')
    pp.set_editor_property('override_auto_exposure_bias', True)
    pp.set_editor_property('auto_exposure_bias', bias)
    c.set_editor_property('post_process_settings', pp)
    c.set_editor_property('post_process_blend_weight', 1.0)
    for i in range(6): c.capture_scene()
    unreal.RenderingLibrary.export_render_target(W, rt, OUT, name + '.png')
    EAS.destroy_actor(a)
