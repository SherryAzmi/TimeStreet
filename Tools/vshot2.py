import unreal, json, sys
ue = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector
args = json.load(open(r'C:\ohq\unreal\Shahrat\Tools\shots\view.json'))
L = V(*args['from']); T = V(*args['to'])
ue.set_level_viewport_camera_info(L, unreal.MathLibrary.find_look_at_rotation(L, T))
unreal.AutomationLibrary.take_high_res_screenshot(960, 540, 'C:/ohq/unreal/Shahrat/Tools/shots/' + args['name'] + '.png')
