import unreal
MEL = unreal.MaterialEditingLibrary
for i in (1, 2, 3, 4, 5, 6, 10):
    m = unreal.load_asset('/Game/Street/People/Workers/StaticMeshes/SM_Worker_%02d' % i)
    for s in m.static_materials:
        mi = s.material_interface
        print('SM_Worker_%02d' % i, mi.get_name(), type(mi).__name__, 'parent', mi.get_editor_property('parent').get_name() if hasattr(mi, 'parent') and mi.get_editor_property('parent') else None)
        try:
            tex = MEL.get_used_textures(mi) if hasattr(MEL, 'get_used_textures') else []
            print('   textures', [t.get_name() + ' %dx%d' % (t.blueprint_get_size_x(), t.blueprint_get_size_y()) for t in tex][:6])
        except Exception as e: print('   tex err', e)
        try:
            print('   vectors', [(str(p.parameter_info.name), (round(p.parameter_value.r, 2), round(p.parameter_value.g, 2), round(p.parameter_value.b, 2))) for p in mi.get_editor_property('vector_parameter_values')][:5])
            print('   textureParams', [str(p.parameter_info.name) + '=' + (p.parameter_value.get_name() if p.parameter_value else 'None') for p in mi.get_editor_property('texture_parameter_values')][:8])
        except Exception as e: print('   param err', e)
