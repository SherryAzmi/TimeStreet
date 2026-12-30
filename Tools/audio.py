import unreal
AT = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
D = '/Game/TimeGame/Audio'
def make(name, cls, factory):
    p = D + '/' + name
    if EAL.does_asset_exist(p):
        return unreal.load_asset(p)
    return AT.create_asset(name, D, cls, factory)
master = make('SC_Master', unreal.SoundClass, unreal.SoundClassFactory())
music = make('SC_Music', unreal.SoundClass, unreal.SoundClassFactory())
fx = make('SC_Effects', unreal.SoundClass, unreal.SoundClassFactory())
mix = make('SM_Settings', unreal.SoundMix, unreal.SoundMixFactory())
master.set_editor_property('child_classes', [music, fx])
for a in (master, music, fx, mix):
    EAL.save_loaded_asset(a)
print('audio assets ok', [a.get_name() for a in (master, music, fx, mix)])
