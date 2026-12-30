import unreal
print(unreal.TSGameMode, unreal.TSPath, unreal.TSStoryCar)
for p in ['/Game/Fab/Generic_Sedan_Car/generic_sedan_car','/Game/Fab/Retro_Traffic_Light/retro_traffic_light','/Game/TrafficSignPackVOL1/Meshes/SM_Cone_01','/Game/TrafficSignPackVOL1/Meshes/SM_Drum_01']:
    mm=unreal.load_asset(p); bb=mm.get_bounds(); print(p, bb.box_extent, bb.origin)
