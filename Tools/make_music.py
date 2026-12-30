"""blender --background --python make_music.py -- <folder with Carefree.mp3 and Heartbreaking.mp3>
Music: "Carefree" and "Heartbreaking" by Kevin MacLeod (incompetech.com), CC BY 4.0."""
import aud, sys
src = sys.argv[sys.argv.index('--') + 1]
out = r'C:\ohq\unreal\Shahrat\ImportFiles\Audio'
for name, track, gain in (('SW_MusicMorning', 'Carefree', 0.55), ('SW_MusicClean', 'Carefree', 0.65),
                          ('SW_MusicSad', 'Heartbreaking', 0.9)):
    s = aud.Sound(src + '/' + track + '.mp3').volume(gain)
    s.write(out + '/' + name + '.wav', 44100, 2, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM)
    print('MADE', name, track)
import shutil; shutil.copy(out + '/SW_MusicSad.wav', out + '/SW_MusicMemory.wav')
