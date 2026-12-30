"""Child voice for the boy's lines, laughs for the ending, Dad's playful line, and the new narrator lines.
Usage: make_kid_voice.py <PiperVoice folder>. The child = a young speaker, pitched up."""
import sys, os, subprocess, hashlib, wave
BASE = sys.argv[1]
PIPER = os.path.join(BASE, 'bin', 'piper', 'piper.exe'); MODEL = os.path.join(BASE, 'voice.onnx')
V = r'C:\ohq\unreal\Shahrat\ImportFiles\Voice'; A = r'C:\ohq\unreal\Shahrat\ImportFiles\Audio'
KID_SPEAKER, DAD_SPEAKER, NARR, SON = 60, 52, 0, 35   # SON: young man for the talk with Dad
def speak(text, path, speaker, slow, pitch=1.0):
    subprocess.run([PIPER, '-m', MODEL, '-s', str(speaker), '--length_scale', str(slow), '-f', path], input=text.encode('utf-8'), check=True, capture_output=True)
    if pitch != 1.0:   # play the samples faster: higher, younger voice
        with wave.open(path) as w: p = w.getparams(); d = w.readframes(w.getnframes())
        with wave.open(path, 'wb') as w: w.setparams(p); w.setframerate(int(p.framerate * pitch)); w.writeframes(d)
def name(who, t): return 'V_' + hashlib.md5((who + '|' + t).encode('utf-8')).hexdigest()[:12]
KID = ['Dad, can you put the phone away? Talk to me.', 'Is that work again?', 'Tell me about when you were little.',
       'Do you really have to go today?', "Promise you'll look at the road, not your phone.", 'Dad... I love you.',
       ]
MEMORY = ['"Dad, why is the sky blue?"', '"Will you always sit here with me?"', '"You can\'t catch me, Dad!"']
for t in KID: speak(t, os.path.join(V, name('Y', t) + '.wav'), SON, 1.25)
for t in MEMORY: speak(t.replace('"', ''), os.path.join(V, name('K', t) + '.wav'), KID_SPEAKER, 1.5, 1.25)
for t in ('You failed level one', 'You failed level two', 'You failed level three'):
    speak(t + '.', os.path.join(V, name('N', t) + '.wav'), NARR, 1.35)
speak('Ha ha ha ha! Ha ha!', os.path.join(A, 'SW_KidLaugh1.wav'), KID_SPEAKER, 0.9, 1.3)
speak('Ha ha ha! Oh ho ho, ha ha!', os.path.join(A, 'SW_DadLaugh.wav'), DAD_SPEAKER, 0.95)
# make every voice loud and even: raise to a common level, soften the peaks
import array, math, glob
for f in glob.glob(os.path.join(V, '*.wav')) + [os.path.join(A, n) for n in ('SW_KidLaugh1.wav', 'SW_DadLaugh.wav')]:
    with wave.open(f) as w: p = w.getparams(); d = array.array('h', w.readframes(w.getnframes()))
    loud = [v for v in d if abs(v) > 500]
    g = 0.27 * 32767 / math.sqrt(sum(v * v for v in loud) / len(loud))
    out = array.array('h', (int(32000 * math.tanh(v * g / 32000)) for v in d))
    with wave.open(f, 'wb') as w: w.setparams(p); w.writeframes(out.tobytes())
print('voices made')
