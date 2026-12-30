"""blender --background --python make_sfx.py -- <folder with the unpacked packs>
Doors: qubodup (CC0). Hits: Independent.nu (CC0), qubodup crash (CC0). Switch: 100 CC0 SFX.
Steps: 'footsteps on different surfaces' (CC BY 3.0). Crash/squeal: Stunt Rally sounds (CC BY-SA 3.0)."""
import aud, sys
S = sys.argv[sys.argv.index('--') + 1] + '/'
OUT = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/'
def snd(p): return aud.Sound(S + p).rechannel(1).resample(44100, False)
def write(s, name):
    s.write(OUT + name + '.wav', 44100, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM); print('MADE', name)
for i in range(6): write(snd('x_footsteps_0/footsteps/tile/%d.ogg' % i).volume(0.25), 'SW_Step%d' % (i + 1))
D = 'x_qubodup-DoorSet/qubodup-DoorSet/ogg/qubodup-'
write(snd(D + 'DoorOpen01.ogg').volume(0.35), 'SW_DoorOpen')
write(snd(D + 'DoorClose01.ogg').volume(0.35), 'SW_DoorClose')
H = 'x_independent_nu_ljudbank-hits_and_punches/hits/'
write(snd('x_stunt-rally-sounds/sounds/crash/03.wav').volume(0.7).mix(snd(H + 'hit01.mp3.flac').volume(0.8)).mix(snd('qubodup-crash.ogg').volume(0.5)), 'SW_Impact')
write(snd('x_stunt-rally-sounds/sounds/tire_squeal.wav').limit(0, 1.1).fadein(0, 0.05).fadeout(0.7, 0.4).volume(0.35), 'SW_TireScreech')
write(snd('x_100-CC0-SFX_0/switch_01.ogg').volume(0.5), 'SW_ButtonBeep')
