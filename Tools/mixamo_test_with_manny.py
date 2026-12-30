"""Tests the swap-in code with the project's own mannequin and its pistol / death animations, then undoes it."""
import json
exec(open(r'C:\ohq\unreal\Shahrat\Tools\mixamo_lib.py', encoding='utf8').read())
MANNY = '/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple'
QUINN = '/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple'
A = '/Game/Characters/Mannequins/Anims/'
anims = {
    'Idle': load(A + 'Pistol/MF_Pistol_Idle_ADS'),
    'Walk': load(A + 'Pistol/Walk/MF_Pistol_Walk_Fwd'),
    'Run': load(A + 'Pistol/Jog/MF_Pistol_Jog_Fwd'),
    'Fall': load(A + 'Death/MM_Death_Front_01'),
}
print({k: (v.get_name() if v else None) for k, v in anims.items()})
actors = level_actors()
saved = {}
for role, path in (('Father', MANNY), ('Passerby', QUINN), ('Waiting_E2', MANNY)):
    a = actors[role]
    m = a.get_editor_property('mesh')
    saved[role] = (m.get_editor_property('skeletal_mesh_asset'), m.relative_location, m.relative_rotation)
    assign(a, load(path), anims)
    print('assigned', role)
json.dump(list(saved.keys()), open(r'C:\ohq\unreal\Shahrat\Tools\manny_test_roles.json', 'w'))
