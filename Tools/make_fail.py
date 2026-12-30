"""blender --background --python make_fail.py : a short sad 'fail' sting (three falling soft brass notes, then a low hit)"""
import aud
OUT = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/SW_Fail.wav'
def note(f, d):
    s = aud.Sound.sawtooth(f, 44100).mix(aud.Sound.sine(f * 0.5, 44100).volume(0.6)).lowpass(900).limit(0, d)
    return s.fadein(0, 0.03).fadeout(d - 0.25, 0.25).volume(0.22)
seq = note(392, 0.38).join(note(370, 0.38)).join(note(349, 0.38)).join(note(330, 1.3))
low = aud.Sound.sine(55, 44100).limit(0, 1.4).fadeout(0.2, 1.2).volume(0.5).delay(1.14)
seq.mix(low).rechannel(1).write(OUT, 44100, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM); print('MADE fail')
