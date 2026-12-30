import unreal
EAL = unreal.EditorAssetLibrary
for d in ['/Game/Fab/Cartoon_Asian_Boy', '/Game/Fab/Collection_of_office_workers_x_10']:
    print(d, EAL.save_directory(d, only_if_is_dirty=False, recursive=True))
dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('still dirty', len(dirty))
