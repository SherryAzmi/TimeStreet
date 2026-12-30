import unreal
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EAS.get_all_level_actors():
    if isinstance(a,(unreal.AmbientSound,unreal.AudioVolume)):
        c=a.get_component_by_class(unreal.AudioComponent); print(a.get_actor_label(),a.get_actor_location().to_tuple(),c and c.sound and c.sound.get_name(),c and c.volume_multiplier)
s=unreal.load_asset('/Game/TimeGame/Audio/SA_World').get_editor_property('attenuation')
for p in ('attenuation_shape_extents','falloff_distance','enable_reverb_send','enable_occlusion','attenuate_with_lpf','spatialize','distance_algorithm'): print(p,s.get_editor_property(p))
D='/Game/TimeGame/Characters/Mixamo/Anims/'
for n in ('Idle','Idle2','Walk','Run','RunReach','Reach','PressButton','PhoneStandTalk','PhoneWalkTalk','BendPick','HitByCar','Talk','Sit','Fall','GetUp','LyingIdle'):
    a=unreal.load_asset(D+'AS_'+n); print(n,type(a).__name__,round(a.get_play_length(),2),a.get_editor_property('force_root_lock'))
for a in EAS.get_all_level_actors():
    if isinstance(a,unreal.TSStoryCharacter): print(a.get_actor_label(),a.walk_speed,a.walk_anim_speed,a.run_speed,a.run_anim_speed,[getattr(a,k) and getattr(a,k).get_name() for k in('idle_anim','walk_anim','run_anim')])
