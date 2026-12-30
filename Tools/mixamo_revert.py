"""Puts the static scanned people back (undoes any Mixamo / test swap-in)."""
exec(open(r'C:\ohq\unreal\Shahrat\Tools\mixamo_lib.py', encoding='utf8').read())
actors = level_actors()
for role in ROLES:
    a = actors.get(role)
    if a:
        revert_to_static(a)
print('reverted', len(ROLES), 'people to the static scans')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
