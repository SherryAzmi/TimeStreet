import unreal
def dump(o, names):
    r = {}
    for n in names:
        try: v = o.get_editor_property(n); r[n] = round(v, 4) if isinstance(v, float) else (str(v.to_tuple()) if hasattr(v, 'to_tuple') else str(v))
        except Exception: pass
    return r
kinds = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for c in a.get_components_by_class(unreal.SceneComponent):
        if isinstance(c, (unreal.LightComponentBase, unreal.SkyAtmosphereComponent, unreal.ExponentialHeightFogComponent, unreal.VolumetricCloudComponent)):
            print(a.get_actor_label(), type(c).__name__, [round(v) for v in c.get_world_location().to_tuple()], [round(v) for v in (c.get_world_rotation().pitch, c.get_world_rotation().yaw)], dump(c, ['mobility', 'intensity', 'intensity_units', 'light_color', 'use_temperature', 'temperature', 'indirect_lighting_intensity', 'volumetric_scattering_intensity', 'light_source_angle', 'cast_shadows', 'attenuation_radius', 'real_time_capture', 'atmosphere_sun_light', 'enable_light_shaft_bloom', 'dynamic_shadow_distance_movable_light', 'fog_density', 'fog_height_falloff', 'volumetric_fog', 'fog_inscattering_luminance', 'start_distance', 'mie_scattering_scale', 'lower_hemisphere_is_black']))
    if isinstance(a, unreal.PostProcessVolume):
        s = a.settings; print('PP', a.get_actor_label(), 'unbound', a.unbound, 'prio', a.priority, 'w', a.blend_weight, a.get_actor_bounds(False)[1].to_tuple())
        for n in dir(s):
            if n.startswith('override_'):
                try:
                    if s.get_editor_property(n): v = s.get_editor_property(n[9:]); print('   ', n[9:], v.to_tuple() if hasattr(v, 'to_tuple') else v)
                except Exception: pass
