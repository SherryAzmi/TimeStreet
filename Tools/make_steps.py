"""blender --background --python make_steps.py -- <unpacked Fantozzi-footsteps/ogg> <Volatile.mp3>
Footsteps: Fantozzi (opengameart.org), CC0. Music: "Volatile Reaction" by Kevin MacLeod (incompetech.com), CC BY 4.0."""
import aud, sys, shutil
steps, music = sys.argv[sys.argv.index('--') + 1:]
out = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/'
def write(snd, name, channels):
    snd.write(out + name + '.wav', 44100, channels, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM)
    print('MADE', name)
for i, n in enumerate(('L1', 'R1', 'L2', 'R2', 'L3', 'R3')):
    write(aud.Sound(steps + '/Fantozzi-Stone' + n + '.ogg'), 'SW_Step%d' % (i + 1), 1)
write(aud.Sound(music).volume(0.5), 'SW_MusicMorning', 2)
shutil.copy(out + 'SW_MusicMorning.wav', out + 'SW_MusicClean.wav')
