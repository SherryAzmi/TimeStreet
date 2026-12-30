"""Imports only the new story animations (phone talk, drop and pick up, press button) onto the father's skeleton.
Does not touch the level actors."""
exec(open(r'C:\ohq\unreal\Shahrat\Tools\mixamo_lib.py', encoding='utf8').read())
skeleton = load(DST + '/Father/Father').get_editor_property('skeleton')
for name in ('PhoneTalk', 'PickUp', 'PressButton', 'HitByCar', 'PhoneWalk', 'PhoneStand'):
    p = DST + '/Anims/AS_' + name
    if load(p) is None:
        import_fbx(SRC + '/Anim_' + name + '.fbx', DST + '/Anims', 'AS_' + name, fbx_options(skeleton=skeleton, animation=True))
    a = load(p)
    print(name, '->', a.get_path_name() if a else 'FAILED', round(a.get_play_length(), 2) if a else '')
