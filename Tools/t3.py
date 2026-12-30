import unreal
for p in ['/Game/Fab/Generic_Sedan_Car/generic_sedan_car/StaticMeshes/generic_sedan_car','/Game/Fab/Red_Car/red_car/StaticMeshes/red_car','/Game/Fab/Retro_Traffic_Light/retro_traffic_light/StaticMeshes/retro_traffic_light','/Game/TrafficSignPackVOL1/Meshes/SM_Cone_01','/Game/TrafficSignPackVOL1/Meshes/SM_Drum_01','/Game/TrafficSignPackVOL1/Meshes/SM_Hydrant']:
    mm=unreal.load_asset(p); bb=mm.get_bounds(); print(p.split('/')[-1], bb.box_extent, bb.origin)
