import unreal
l=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); print('playing', l.is_in_play_in_editor())
for n in ('SW_MusicMorning','SW_MusicMemory','SW_Impact','SW_AmbStreet'):
    w=unreal.load_asset('/Game/TimeGame/Audio/Sounds/'+n); print(n, w.get_editor_property('loading_behavior'), w.get_editor_property('sound_asset_compression_type'))
