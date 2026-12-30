import unreal
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() in ('Sun', 'HouseLight_0', 'Furn_029_LampLight'):
        c = a.get_component_by_class(unreal.LightComponent).light_color; print(a.get_actor_label(), 'r', c.r, 'g', c.g, 'b', c.b)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print('rhi', unreal.SystemLibrary.get_rendering_detail_mode() if hasattr(unreal.SystemLibrary, 'get_rendering_detail_mode') else '', [(n, unreal.SystemLibrary.get_console_variable_int_value(n)) for n in ('sg.GlobalIlluminationQuality', 'sg.ShadowQuality', 'sg.PostProcessQuality', 'r.Shadow.Virtual.Enable', 'r.Lumen.HardwareRayTracing', 'r.ScreenPercentage')])
