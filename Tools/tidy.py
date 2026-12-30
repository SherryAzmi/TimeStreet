import unreal
EAL = unreal.EditorAssetLibrary
for p in ('/Game/TimeGame/Characters/AS_Probe',):
    if EAL.does_asset_exist(p): EAL.delete_asset(p); print('deleted', p)
