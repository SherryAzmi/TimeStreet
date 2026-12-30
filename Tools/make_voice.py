"""Makes the storyteller voice clips with Piper (offline). Usage: make_voice.py <folder with bin/piper and voice.onnx> [sample]
Voice model: en_US-libritts_r-medium (LibriTTS-R, CC BY 4.0). Add a new line of game text here when you change it.
Run again, then import with imp_voice.py."""
import sys, os, subprocess, hashlib, wave, struct, math
BASE = sys.argv[1]
OUT = r'C:\ohq\unreal\Shahrat\ImportFiles\Voice'
os.makedirs(OUT, exist_ok=True)
NARRATOR = [
    'You fall asleep...', 'and you dream about your father.', 'You fall asleep again...', 'and the same dream comes back.',
    'You wake up.', 'It was only a dream... but it felt real.', 'In one minute, a car will hit your father.', 'You have three tries. Save him.',
    'You wake up again.', 'Save him.',
    'A calm morning on the corner in front of your house.', "A little boy's balloon slips out of his hand...",
    'Your father runs after it, straight into the street.', 'He reaches for it... and a black sedan is coming.', 'The driver never sees him.',
    'But the light was still green for the cars.', 'You dream it again. He presses the button...', '...and walks out, sure the cars have red.',
    'He never looks up.', 'You dream it again. He is on the phone...', '...and walks out without waiting for the light.',
    'The light starts to change...',
    'The balloon, the button, the phone... every time, the road found him.', 'However you tried, the morning ended the same way.',
    'He is gone,', 'but every walk beside him is still yours.',
    'He always walked on the side of the road, so you would not have to.', 'He let you win. Every time.',
    'Sometimes you only talked, and that was enough.',
    '"Dad, why is the sky blue?"', '"Will you always sit here with me?"',
    'Time is up.', 'The car hit your father.', 'You gave up on this morning.',
    'He pressed the button and walked out right away.', 'The light was still green for the cars.',
    'He was busy on the phone and never looked up.', 'He walked out before the light changed.',
    'His phone fell on the crossing. He bent down to pick it up', 'and did not see the light turn green.',
    'You wake up again...', 'Your father is gone.', 'But you were there with him.',
]
DAD = [
    'Thanks, kiddo. Now I really have to go to work.', "Yes, yes, I'm on my way... I'm crossing now.",
    "Okay, off to work. I'll cross the right way, I promise.", 'Oh no, my phone!', "There. Now it's red for the cars.",
    'Now we wait for the green man... there it is.', "...I'll call you back. There. It's in my pocket.", "It's always work, kiddo. Sorry.",
    'Me? I once chased a kite for a whole afternoon.', "I do. But I'll be home for dinner.", 'I promise. Eyes on the road.',
    'I love you too, kiddo. Always.', 'Hold on... What is it, kiddo?', 'Anything else?', 'I have to go to work soon...',
    '"So the balloons have somewhere nice to go."', '"As long as I can, kiddo. As long as I can."', '"I\'m gonna get you!"',
]
PIPER = os.path.join(BASE, 'bin', 'piper', 'piper.exe')
MODEL = os.path.join(BASE, 'voice.onnx')
def speak(text, path, speaker, slow):
    subprocess.run([PIPER, '-m', MODEL, '-s', str(speaker), '--length_scale', str(slow), '--sentence_silence', '0.6', '-f', path],
                   input=text.replace('"', '').encode('utf-8'), check=True, capture_output=True)
def pitch(path):
    """median voice pitch in Hz, to tell a deep voice from a high one"""
    with wave.open(path) as w:
        sr = w.getframerate(); d = struct.unpack('<%dh' % w.getnframes(), w.readframes(w.getnframes()))
    d = d[::4]; sr /= 4; found = []; n = int(sr * 0.05)
    for s in range(0, len(d) - n * 2, n):
        a = d[s:s + n]; e = sum(v * v for v in a)
        if e / n < 4e5: continue
        best, lag = 0, 0
        for L in range(int(sr / 300), int(sr / 70)):
            c = sum(x * y for x, y in zip(a, d[s + L:s + L + n])) / e
            if c > best: best, lag = c, L
        if best > 0.55: found.append(sr / lag)
    found.sort()
    return found[len(found) // 2] if found else 0
if len(sys.argv) > 2:
    for sp in (0, 4, 9, 14, 20, 28, 35, 41, 52, 60, 77, 90):
        p = os.path.join(BASE, 'try_%d.wav' % sp); speak('It was only a dream, but it felt real.', p, sp, 1.1)
        print(sp, round(pitch(p)))
else:
    NARR_ID, DAD_ID = [int(x) for x in open(os.path.join(BASE, 'speakers.txt')).read().split()]
    for who, lines, sp, slow in (('N', NARRATOR, NARR_ID, 1.35), ('D', DAD, DAD_ID, 1.25)):
        for t in lines:
            name = 'V_' + hashlib.md5((who + '|' + t).encode('utf-8')).hexdigest()[:12]
            speak(t, os.path.join(OUT, name + '.wav'), sp, slow)
    print('made', len(NARRATOR) + len(DAD), 'clips')
