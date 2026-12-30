"""blender --background --python make_tick.py -- <sfx_dl folder>
Clock tick/tock from a real recorded switch click (100 CC0 SFX), and the fail sting (Stunt Rally hud/fail, CC BY-SA 3.0)
over the real crash's low end."""
import aud, sys
S = sys.argv[sys.argv.index('--') + 1] + '/'
OUT = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/'
def w(s, n): s.rechannel(1).resample(44100, False).write(OUT + n + '.wav', 44100, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM); print('MADE', n)
click = aud.Sound(S + 'x_100-CC0-SFX_0/switch_01.ogg').limit(0, 0.09).fadeout(0.05, 0.04)
w(click.pitch(1.35).volume(0.45), 'SW_ClockTick')
w(click.pitch(1.05).volume(0.4), 'SW_ClockTock')
fail = aud.Sound(S + 'x_stunt-rally-sounds/sounds/hud/fail.wav').volume(0.6)
low = aud.Sound(S + 'x_100-CC0-SFX_0/gong_01.ogg').pitch(0.6).volume(0.35)
w(fail.mix(low), 'SW_Fail')
