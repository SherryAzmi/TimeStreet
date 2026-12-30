import unreal
s = unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings'))
print('now', s.get_editor_property('throttle_cpu_when_not_foreground'))
