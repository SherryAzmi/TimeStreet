import unreal
s = unreal.get_default_object(unreal.EditorPerformanceSettings)
s.set_editor_property('throttle_cpu_when_not_foreground', False)
print(s.get_editor_property('throttle_cpu_when_not_foreground'))
