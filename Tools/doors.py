import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
actors = EAS.get_all_level_actors()
for a in actors:
    if isinstance(a, unreal.TSDoor): EAS.destroy_actor(a)
for name, loc in [('Door_Front', (-9900, 3150, 5)), ('Door_Bedroom', (-9250, 2740, 5))]:
    d = EAS.spawn_actor_from_class(unreal.TSDoor, V(*loc))
    d.set_actor_label(name); d.set_folder_path('House')
    d.set_editor_property('open_angle', -95.0)
    d.get_editor_property('door_mesh').set_material(0, unreal.load_asset('/Game/TimeGame/Materials/MI_Door'))
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == 'Table': a.set_actor_location(V(-9600, 2450, 40), False, False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print('doors placed')
