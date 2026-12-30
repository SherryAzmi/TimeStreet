import unreal
ue = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector
L = V(-10200, 2500, 330); T = V(-11200, 300, 60)
ue.set_level_viewport_camera_info(L, unreal.MathLibrary.find_look_at_rotation(L, T))
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, 'C:/ohq/unreal/Shahrat/Tools/shots/viewport.png')
print('requested')
