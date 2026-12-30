"""blender --background --python make_sfx2.py -- <folder with the unpacked packs>
Real pop and clicks (100 CC0 SFX), and the remaining computer-made effects turned down below the music (once)."""
import aud, sys, os, shutil
S = sys.argv[sys.argv.index('--') + 1] + '/x_100-CC0-SFX_0/'
OUT = 'C:/ohq/unreal/Shahrat/ImportFiles/Audio/'
BK = 'C:/ohq/unreal/Shahrat/Backup/audio/before_quiet/'
os.makedirs(BK, exist_ok=True)
def write(s, name):
    s.rechannel(1).resample(44100, False).write(OUT + name + '.wav', 44100, 1, aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM); print('MADE', name)
for src, name, g in (('shot_01.ogg', 'SW_BalloonPop', 0.45), ('switch_02.ogg', 'SW_UiClick', 0.35)):
    write(aud.Sound(S + src).volume(g), name)
for name, g in (('SW_CarHorn', 0.5), ('SW_CarEngine', 0.6), ('SW_PhoneDrop', 0.5), ('SW_Grab', 0.5), ('SW_Whoosh', 0.5), ('SW_ClockTick', 0.6),
                ('SW_LightChange', 0.5), ('SW_Breath', 0.5), ('SW_Slowmo', 0.4), ('SW_StingSaved', 0.5), ('SW_StingTwist', 0.5), ('SW_Heartbeat', 0.6),
                ('SW_Rewind', 0.5), ('SW_RoundStart', 0.5), ('SW_Hint', 0.5), ('SW_TalkOpen', 0.5), ('SW_TalkChoice', 0.5), ('SW_UiHover', 0.5), ('SW_UiOpen', 0.5)):
    if not os.path.exists(BK + name + '.wav'): shutil.copy(OUT + name + '.wav', BK + name + '.wav')
    s = aud.Sound(BK + name + '.wav').volume(g)
    s.write(OUT + name + '.wav', int(s.specs[0]), int(s.specs[1]), aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM); print('MADE', name)
