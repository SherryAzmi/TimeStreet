import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert W.get_name() == 'Street_Main'
actors = EAS.get_all_level_actors()

# ---------------- the dream: shots that follow the real accident
dd = [a for a in actors if isinstance(a, unreal.TSDreamDirector)][0]
F = unreal.TSDreamFollow
def shot(frm, to, look, dur, caption, follow=None, off=(0, 0, 0)):
    s = unreal.TSDreamShot()
    s.set_editor_property('from', V(*frm)); s.set_editor_property('to', V(*to)); s.set_editor_property('look_at', V(*look))
    s.set_editor_property('follow', follow if follow is not None else F.NONE)
    s.set_editor_property('follow_offset', V(*off))
    s.set_editor_property('duration', float(dur)); s.set_editor_property('caption', caption)
    return s
shots = [
    shot((-12600, 1250, 300), (-12380, 1000, 270), (-10650, 620, 110), 5.5, 'A calm morning on the corner in front of your house.'),
    shot((-10900, 950, 175), (-10800, 820, 165), (0, 0, 0), 1.9, "A little boy's balloon slips out of his hand...", F.BOY, (0, 0, 140)),
    shot((-10150, 100, 190), (-10250, -120, 180), (0, 0, 0), 2.6, 'Your father runs after it, straight into the street.', F.FATHER, (0, 0, 60)),
    shot((-11000, -150, 190), (-11050, -50, 180), (-11185, 2600, 80), 1.0, 'He reaches for it... and a black sedan is coming.'),
    shot((-10650, 150, 170), (-10720, 220, 160), (-11185, 650, 100), 2.2, 'The driver never sees him.'),
    shot((-10700, 800, 130), (-10780, 700, 130), (-11185, 480, 50), 3.0, ''),
]
dd.set_editor_property('shots', shots)
dd.set_editor_property('always_skippable', True)

# ---------------- street ambience: loud at the crossing, quieter further away (and inside the house)
for a in actors:
    if isinstance(a, unreal.AmbientSound) and a.get_actor_label().startswith('Ambience_'):
        EAS.destroy_actor(a)
snd = unreal.load_asset('/Game/TimeGame/Audio/Sounds/SW_AmbStreet')
for label, loc in (('Ambience_Crossing', (-11300, 600, 250)), ('Ambience_South', (-11300, -3500, 250)), ('Ambience_North', (-11300, 4800, 250))):
    a = EAS.spawn_actor_from_class(unreal.AmbientSound, V(*loc))
    a.set_actor_label(label); a.set_folder_path('Audio')
    c = a.get_component_by_class(unreal.AudioComponent)
    c.set_sound(snd)
    c.set_editor_property('auto_activate', True)
    c.set_editor_property('volume_multiplier', 0.9)

LES.save_current_level()
print('wired: shots', len(shots), 'ambience 3')
