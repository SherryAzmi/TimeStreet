import unreal
for d in ['/Game/Fab/Generic_Sedan_Car','/Game/Fab/Retro_Traffic_Light','/Game/Fab/Red_Car']:
    for a in unreal.EditorAssetLibrary.list_assets(d):
        if 'texture' not in a: print(a)
