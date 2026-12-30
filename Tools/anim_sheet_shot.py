import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(w, 2400, 480, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(560, -1200, 20000), unreal.Rotator(roll=0, pitch=0, yaw=90))
cap.set_actor_label('TMP_sheet_cam')
c = cap.capture_component2d
c.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
c.set_editor_property('ortho_width', 1300.0)
c.set_editor_property('texture_target', rt)
c.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
c.set_editor_property('capture_every_frame', False)
L = EAS.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, -900, 20300), unreal.Rotator(roll=0, pitch=-15, yaw=75)); L.set_actor_label('TMP_sheet_light'); L.light_component.set_mobility(unreal.ComponentMobility.MOVABLE); L.light_component.set_intensity(12.0)
for r in (0, 1):
    cap.set_actor_location(unreal.Vector(560, -1200, 20095 - r * 250), False, False)
    c.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, 'C:/ohq/unreal/Shahrat/Tools/shots', 'anim_sheet_%d.png' % r)
for a in EAS.get_all_level_actors():
    if a.get_actor_label().startswith('TMP_sheet'): EAS.destroy_actor(a)
print('shot')
