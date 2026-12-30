import unreal
MEL = unreal.MaterialEditingLibrary; O = 'C:/ohq/unreal/Shahrat/Tools/skin/'
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sd = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSScenarioDirector)][0]
def export(p, n):
    t = unreal.AssetExportTask(); t.object = unreal.load_asset(p); t.filename = O + n; t.automated = True; t.replace_identical = True; t.prompt = False
    t.exporter = unreal.TextureExporterPNG(); print(n, unreal.Exporter.run_asset_export_task(t), t.object.blueprint_get_size_x(), 'srgb', t.object.get_editor_property('srgb'))
for m in sd.father.get_editor_property('mesh').get_materials():
    b = m.get_base_material(); print('FATHER', m.get_path_name(), type(m).__name__, 'base', b.get_path_name(), [x.get_path_name() for x in MEL.get_used_textures(b)])
    for x in MEL.get_used_textures(b):
        if 'iffuse' in x.get_name(): export(x.get_path_name(), 'dad_%s.png' % x.get_name())
T = '/Game/Cartoonyoungboy/Textures/cartoon_young_boy_fbm/T_Std_Skin_%s_Diffuse'
for k in ('Head', 'Arm'): export(T % k, 'kid_%s.png' % k)
bl = [a for a in EAS.get_all_level_actors() if isinstance(a, unreal.TSBalloon)][0]; r = bl.root_component
print('balloon', bl.get_actor_location(), bl.get_attach_parent_socket_name(), r.relative_location, r.relative_rotation, r.relative_scale3d, r.get_attach_parent().get_name())
m = sd.boy.get_editor_property('mesh'); print('hand', m.get_socket_transform(bl.get_attach_parent_socket_name()), 'halfheight box', m.get_editor_property('skeletal_mesh_asset').get_bounds())
for k in ('idle_anim','walk_anim','run_anim','sit_anim','walk_anim_speed','run_anim_speed'): print(k, sd.boy.get_editor_property(k))
