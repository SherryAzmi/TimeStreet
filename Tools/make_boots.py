"""blender --background --python make_boots.py -- <unpacked footsteps/boots> <100 CC0 SFX folder>
Steps: boots on concrete from 'footsteps on different surfaces' (swuing, CC BY 3.0). Key clicks: 100 CC0 SFX."""
import aud, sys
boots, sfx = sys.argv[sys.argv.index('--') + 1:]
OUT = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/'
def load(p): return aud.Sound(p).rechannel(1).resample(44100, False)
def write(s, name, peak):
    top = max(abs(float(v)) for v in s.data().flatten())
    s.volume(peak / top).write(OUT + name + '.wav', 44100, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM); print('MADE', name)
for i in range(1, 7): write(load(boots + '/%d.ogg' % i), 'SW_Step%d' % i, 0.6)
for i, (n, pitch) in enumerate((('switch_02', 1.5), ('switch_01', 1.8), ('switch_02', 1.8))):
    write(load(sfx + '/%s.ogg' % n).limit(0, 0.09).pitch(pitch).resample(44100, False).fadeout(0.05, 0.03), 'SW_Key%d' % (i + 1), 0.35)
