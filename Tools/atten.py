import unreal
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
def make(name, inner, falloff):
    p = '/Game/TimeGame/Audio/' + name
    a = unreal.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name, '/Game/TimeGame/Audio', unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    s = a.get_editor_property('attenuation')
    s.set_editor_property('attenuate', True)
    s.set_editor_property('spatialize', True)
    s.set_editor_property('attenuation_shape', unreal.AttenuationShape.SPHERE)
    s.set_editor_property('attenuation_shape_extents', unreal.Vector(inner, 0, 0))
    s.set_editor_property('falloff_distance', falloff)
    a.set_editor_property('attenuation', s)
    EAL.save_loaded_asset(a)
    print(name, inner, falloff)
make('SA_World', 600.0, 5000.0)
make('SA_Ambient', 1500.0, 9000.0)
w = unreal.load_asset('/Game/TimeGame/Audio/Sounds/SW_AmbStreet')
w.set_editor_property('attenuation_settings', unreal.load_asset('/Game/TimeGame/Audio/SA_Ambient'))
EAL.save_loaded_asset(w)
print('ambient sound uses SA_Ambient')
