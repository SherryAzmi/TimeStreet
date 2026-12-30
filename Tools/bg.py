import unreal
o=unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.LevelEditorMiscSettings')); print('bg', o.get_editor_property('allow_background_audio'))
