"""The game's lighting: a warm, low morning sun from the side, haze in the distance, soft warm rooms, a film grade. Rerunnable."""
import unreal
V4 = unreal.Vector4; LC = unreal.LinearColor
WHITE = unreal.Color(); WHITE.r = WHITE.g = WHITE.b = WHITE.a = 255
A = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
def put(c, **k):
    for n, v in k.items():
        try: c.set_editor_property(n, v)
        except Exception as e: print('skip', c.get_name(), n, str(e)[:80])
comp = lambda label, cls: A[label].get_component_by_class(cls)
# ---- sun: from the front left of Dad, so his face and the front of the houses are lit and shadows run long
A['Sun'].set_actor_rotation(unreal.Rotator(pitch=-24, yaw=-38, roll=0), False)
put(comp('Sun', unreal.DirectionalLightComponent), mobility=unreal.ComponentMobility.MOVABLE, intensity=12.0, light_color=WHITE, use_temperature=True, temperature=5450.0,
    light_source_angle=1.1, indirect_lighting_intensity=1.5, volumetric_scattering_intensity=0.8, enable_light_shaft_bloom=True, bloom_scale=0.06, bloom_threshold=0.5)
put(comp('SkyLight', unreal.SkyLightComponent), mobility=unreal.ComponentMobility.MOVABLE, intensity=1.7, lower_hemisphere_is_black=False)
# ---- air: the far end of the street melts into warm haze instead of a dark blue line
put(comp('Fog', unreal.ExponentialHeightFogComponent), fog_density=0.018, fog_height_falloff=0.12, fog_max_opacity=0.9, start_distance=600.0,
    enable_volumetric_fog=True, volumetric_fog_scattering_distribution=0.55, volumetric_fog_extinction_scale=0.55, volumetric_fog_distance=7000.0,
    fog_inscattering_luminance=LC(0.07, 0.11, 0.17, 1), directional_inscattering_exponent=6.0, directional_inscattering_start_distance=1500.0, directional_inscattering_luminance=LC(0.45, 0.28, 0.14, 1))
# ---- rooms: ceiling lamps down and soft, bedside lamps warm
for i in (0, 1, 2):
    put(comp('HouseLight_%d' % i, unreal.PointLightComponent), mobility=unreal.ComponentMobility.MOVABLE, intensity=1300.0, light_color=WHITE, use_temperature=True, temperature=5200.0, source_radius=14.0, soft_source_radius=30.0)
for n, a in A.items():
    if n.endswith(('LampLight', 'PendantLight')):
        put(a.get_component_by_class(unreal.PointLightComponent), light_color=WHITE, use_temperature=True, temperature=3700.0, source_radius=6.0, soft_source_radius=12.0)
# ---- the grade
pp = A['PostProcess']; s = pp.get_editor_property('settings')
def grade(**k):
    for n, v in k.items():
        try: s.set_editor_property('override_' + n, True); s.set_editor_property(n, v)
        except Exception as e: print('skip pp', n, str(e)[:80])
grade(auto_exposure_bias=0.75, auto_exposure_min_brightness=-1.0, auto_exposure_max_brightness=4.0, auto_exposure_speed_up=2.2, auto_exposure_speed_down=1.4,
      auto_exposure_low_percent=20.0, auto_exposure_high_percent=88.0,
      local_exposure_highlight_contrast_scale=0.72, local_exposure_shadow_contrast_scale=0.78, local_exposure_detail_strength=1.05,
      white_temp=6500.0, color_saturation=V4(1.06, 1.06, 1.06, 1), color_contrast=V4(1.06, 1.06, 1.06, 1),
      color_gain_shadows=V4(0.96, 1.0, 1.06, 1), color_gain_highlights=V4(1.025, 1.0, 0.97, 1),
      film_slope=0.86, film_toe=0.52, film_shoulder=0.28, film_white_clip=0.04,
      bloom_intensity=0.55, bloom_threshold=-1.0, vignette_intensity=0.38, film_grain_intensity=0.08, scene_fringe_intensity=0.12,
      lumen_scene_lighting_quality=1.5, lumen_final_gather_quality=1.5, lumen_reflection_quality=1.0, motion_blur_amount=0.3)
pp.set_editor_property('settings', s)
# the kitchen had no white ceiling: the red underside of the roof coloured the whole room
if 'Furn_CeilKitchen' not in A:
    src = A['Furn_000_CeilBed']; c = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).duplicate_actor(src)
    c.set_actor_label('Furn_CeilKitchen'); c.set_actor_location(src.get_actor_location() + unreal.Vector(0, 1100, 0), False, False)
print('lighting set, saved', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
