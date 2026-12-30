"""Film-like music arc: a warm, happy morning; a slow sad piece (piano + strings) from the moment the car comes;
a soft swell instead of the twist boom. Uses the helpers of synth.py / synth2.py. Standard library only."""
import math, random
src = open(r'C:\ohq\unreal\Shahrat\Tools\synth2.py', encoding='utf8').read()
exec(src[:src.index('\n# ---- street ambience without')])
rnd = random.Random(7)

def hz(semi): return 220.0 * 2 ** (semi / 12)       # 0 = A3

def strings(chords, bar, vol=1.0, attack=1.6, bright=0.35):
    """slow string section: detuned saw-like voices with vibrato, swelling in and out over each chord"""
    out = [0.0] * int(SR * bar * len(chords))
    for ci, notes in enumerate(chords):
        t0 = int(SR * ci * bar); ln = int(SR * (bar + 0.6))
        for ni, f in enumerate(notes):
            for d in (-0.6, 0.0, 0.7):
                ph = rnd.uniform(0, 6.28)
                for i in range(ln):
                    if t0 + i >= len(out): break
                    t = i / SR
                    a = min(1.0, t / attack) * min(1.0, max(0.0, (ln - i) / (SR * 1.2)))
                    vib = 1 + 0.004 * math.sin(TAU * 5.2 * t + ni + d)
                    x = TAU * (f + d) * vib * t + ph
                    s = math.sin(x) + bright * 0.5 * math.sin(2 * x) + bright * 0.3 * math.sin(3 * x)
                    out[t0 + i] += vol * 0.12 * a * s
    return lowpass(out, 1800)

# ---- morning: warm and happy (major, gentle bounce), 32 s loop
C4, D4, E4, F4, G4, A4, B4 = (hz(s) for s in (3, 5, 7, 8, 10, 12, 14))
C5, D5, E5, F5, G5, A5 = (hz(s) for s in (15, 17, 19, 20, 22, 24))
G3, A3, F3, E3 = hz(-2), hz(0), hz(-4), hz(-5)
bar = 2.0
ch = [(C4, E4, G4), (G3, hz(2), D4), (A3, C4, E4), (F3, A3, C4)] * 4
morning = pad(ch, bar, 1, 0.25, 0.06, arp=False, vol=0.4)
morning = lowpass(morning, 2200)
for k, c in enumerate(ch):                              # bouncy broken chords
    for j, f in enumerate((c[0], c[1], c[2], c[1])):
        put(morning, piano(f * 2, 1.2, 0.14, 0.7), k * bar + j * 0.5)
    put(morning, piano(c[0] / 2, 2.0, 0.22, 0.3), k * bar)
mel = [(E5, 0), (G5, 0.5), (A5, 1.0), (G5, 1.5), (E5, 2), (D5, 3), (C5, 3.5), (D5, 4), (E5, 5), (D5, 6), (C5, 6.5), (A4, 7),
       (C5, 8), (E5, 8.5), (G5, 9), (A5, 10), (G5, 11), (E5, 12), (F5, 12.5), (E5, 13), (D5, 14), (C5, 15)]
for rep in (0, 16):
    for f, t in mel:
        put(morning, piano(f, 1.6, 0.3, 0.8), rep + t + 0.02)
save('SW_MusicMorning', loopfade(morning, 1.0), 0.5)

# ---- sad: slow D minor, strings and a lonely piano (40 s loop)
D3, F3_, A3_, Bb2, C3, G2 = hz(-7), hz(-4), hz(0), hz(-11), hz(-9), hz(-14)
Dm = (hz(-7), hz(-4), hz(0)); Bb = (hz(-11), hz(-7), hz(-4)); F = (hz(-4), hz(0), hz(3)); C = (hz(-9), hz(-5), hz(-2))
Gm = (hz(-14), hz(-11), hz(-7)); A = (hz(-12), hz(-8), hz(-5))
sad_ch = [Dm, Bb, F, C, Dm, Gm, Bb, A]
sbar = 5.0
sad = strings(sad_ch, sbar, 1.0)
for k, c in enumerate(sad_ch):                           # cello: the root an octave down
    put(sad, [v * 0.9 for v in strings([(c[0] / 2,)], sbar, 1.0, 2.0, 0.5)], k * sbar)
smel = [(hz(17), 0.5), (hz(15), 2.0), (hz(12), 3.5), (hz(14), 5.5), (hz(12), 7.0), (hz(10), 8.5),
        (hz(8), 10.5), (hz(12), 12.0), (hz(15), 13.5), (hz(14), 16.0), (hz(10), 18.0),
        (hz(17), 20.5), (hz(19), 22.0), (hz(17), 23.5), (hz(15), 25.5), (hz(14), 27.0),
        (hz(10), 30.5), (hz(12), 32.0), (hz(13), 35.0), (hz(12), 37.0)]
for f, t in smel:
    put(sad, piano(f, 3.5, 0.32, 0.45), t)
save('SW_MusicSad', loopfade(sad, 1.5), 0.6)

# ---- twist: no boom, just a soft low swell that opens into the sad music
n = int(SR * 3.0)
sw = strings([(hz(-19), hz(-7))], 2.4, 1.0, 1.4, 0.2)
air = [v * min(1, i / (SR * 1.5)) * math.exp(-max(0, i - SR * 1.8) / (SR * 0.5)) for i, v in enumerate(lowpass(noise(n), 500))]
save('SW_StingTwist', mix(sw, [0.15 * v for v in air]), 0.6)
print('done')
