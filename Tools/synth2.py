"""More generated sounds: street without birds, background music, stings, heartbeat, UI and story effects.
Uses the helpers at the top of synth.py. Standard library only."""
import math, random
src = open(r'C:\ohq\unreal\Shahrat\Tools\synth.py', encoding='utf8').read()
exec(src[:src.index('# ---- street ambience')])
exec(src[src.index('def pad('):src.index('A2, C3, D3')])
rnd = random.Random(23)

def env(n, a, r):
    """attack a s, release r s (exponential)"""
    na = max(1, int(SR * a))
    return [min(1.0, i / na) * math.exp(-max(0, i - na) / (SR * r)) for i in range(n)]
def put(dst, src_, at, g=1.0):
    o = int(SR * at)
    for i, v in enumerate(src_):
        if 0 <= o + i < len(dst): dst[o + i] += g * v
def piano(f, sec, vol=1.0, bright=0.5):
    """a soft piano-like note: a few harmonics that fade at different speeds"""
    n = int(SR * sec); out = [0.0] * n
    for h, a, d in ((1, 1.0, 1.6), (2, 0.45 * bright + 0.1, 0.9), (3, 0.25 * bright, 0.5), (4, 0.12 * bright, 0.35)):
        for i in range(n):
            out[i] += vol * a * math.sin(TAU * f * h * i / SR * (1 + 0.0004 * h)) * math.exp(-i / (SR * d * sec / 2.5))
    for i in range(min(n, 200)): out[i] *= i / 200
    return out

# ---- street ambience without birds: soft traffic hush, now and then a car passing far away
n = int(SR * 14.5)
hush = [v * 0.5 for v in lowpass(noise(n), 240)]
swell = [0.55 + 0.45 * math.sin(TAU * 0.09 * i / SR) ** 2 for i in range(n)]
amb = [h * s for h, s in zip(hush, swell)]
for t0 in (1.5, 6.8, 11.0):
    ln = int(SR * 3.2); pas = lowpass(noise(ln), 420)
    for i in range(ln):
        p = i / ln
        idx = int(SR * t0) + i
        if idx < n: amb[idx] += 0.45 * pas[i] * math.sin(math.pi * p) ** 2
save('SW_AmbStreet', loopfade(amb, 0.5), 0.5)

# ---- notes
def hz(semi): return 220.0 * 2 ** (semi / 12)       # 0 = A3
A3, B3, C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, G5 = (hz(s) for s in (0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19, 22))
F3, G3, E3, D3, C3 = hz(-4), hz(-2), hz(-5), hz(-7), hz(-9)

# ---- morning: quiet, a little uneasy piano over a soft pad (32 s loop)
bar = 4.0
chords = [(A3, C4, E4), (F3, A3, C4), (C4, E4, G4), (G3, B3, D4), (A3, C4, E4), (F3, A3, C4), (D3, F3, A3), (E3, G3, B3)]
morning = pad(chords, bar, 1, 0.3, 0.12, arp=False, vol=0.55)
morning = lowpass(morning, 1400)
melody = [(E5, 0), (D5, 1), (C5, 1.5), (A4, 2), (G4, 4.5), (A4, 5), (C5, 6), (B4, 8), (G4, 9), (E4, 10.5),
          (A4, 12), (C5, 13), (E5, 14), (D5, 16), (C5, 17), (A4, 18), (F4, 20.5), (A4, 21), (G4, 24), (E4, 25), (D4, 26.5), (E4, 28)]
for f, t in melody: put(morning, piano(f, 3.0, 0.28), t + 0.05)
for k in range(8):                                   # low bass note each bar
    put(morning, piano(chords[k][0] / 2, 3.8, 0.22, 0.2), k * bar)
save('SW_MusicMorning', loopfade(morning, 1.0), 0.5)

# ---- memories (ending): warm major piano (24 s loop)
mem_ch = [(C4, E4, G4), (G3, B3, D4), (A3, C4, E4), (F3, A3, C4), (C4, E4, G4), (G3, B3, D4)]
mem = pad(mem_ch, 4.0, 1, 0.25, 0.08, arp=False, vol=0.45)
mem = lowpass(mem, 1600)
for k, ch in enumerate(mem_ch):
    for j, f in enumerate(ch * 2):                      # gentle broken chords
        put(mem, piano(f * (2 if j >= 3 else 1), 2.2, 0.17, 0.4), k * 4.0 + j * 0.5)
for f, t in ((G5, 1.0), (E5, 3.0), (D5, 5.0), (B4, 7.0), (C5, 9.0), (E5, 11.0), (F4 * 2, 13.0), (A4 * 2 / 2, 15.0), (G5, 17.0), (E5, 19.0), (D5, 21.0)):
    put(mem, piano(f, 2.8, 0.25, 0.6), t)
save('SW_MusicMemory', loopfade(mem, 1.0), 0.55)

# ---- stings
st = [0.0] * int(SR * 2.6)                              # saved: bright rising chime
for k, f in enumerate((C5, E5, G5, C5 * 2)):
    put(st, piano(f, 2.2, 0.6, 0.9), k * 0.11)
shim = [v * math.exp(-i / (SR * 0.7)) for i, v in enumerate(highpass(noise(len(st)), 5000))]
save('SW_StingSaved', mix(st, [0.05 * v for v in shim]), 0.75)

n = int(SR * 3.5); tw = [0.0] * n                       # twist: low boom + dissonant swell
for i in range(n):
    t = i / SR
    tw[i] += 1.2 * math.sin(TAU * (55 - 15 * min(1, t / 1.5)) * t) * math.exp(-t / 0.9)
    sw = min(1.0, t / 1.6) * math.exp(-max(0, t - 2.4) / 0.4)
    for f in (233.1, 246.9, 349.2):
        tw[i] += 0.18 * sw * math.sin(TAU * f * t + 0.3 * math.sin(TAU * 5 * t))
save('SW_StingTwist', [v for v in lowpass(tw, 2500)], 0.85)

# ---- heartbeat loop (about 92 bpm), lub-dub
beat = 60 / 92; n = int(SR * beat * 2); hb = [0.0] * n
def thump(f, d, g):
    return [g * math.sin(TAU * (f - 20 * min(1, i / (SR * 0.06))) * i / SR) * math.exp(-i / (SR * d)) for i in range(int(SR * 0.35))]
for b in range(2):
    put(hb, thump(62, 0.07, 1.0), b * beat)
    put(hb, thump(52, 0.06, 0.7), b * beat + 0.17)
save('SW_Heartbeat', lowpass(hb, 300), 0.9)

# ---- slow motion hit: deep whoomp that falls
n = int(SR * 1.6)
sm = [math.sin(TAU * (90 * math.exp(-i / (SR * 0.5)) + 25) * i / SR) * math.exp(-i / (SR * 0.6)) for i in range(n)]
air = [v * math.exp(-i / (SR * 0.4)) for i, v in enumerate(lowpass(noise(n), 900))]
save('SW_Slowmo', mix(sm, [0.5 * v for v in air]), 0.9)

# ---- whooshes
def whoosh(sec, f0, f1, rev=False):
    n = int(SR * sec); x = noise(n); out = []; y = 0.0
    for i in range(n):
        p = i / n; fc = f0 + (f1 - f0) * p
        a = min(1.0, TAU * fc / SR); y += a * (x[i] - y)
        e = math.sin(math.pi * p) ** 2 if not rev else (p ** 3) * (1 - max(0, p - 0.93) / 0.07)
        out.append(y * e)
    return out
save('SW_Whoosh', whoosh(0.9, 300, 2500), 0.6)
save('SW_CardWhoosh', whoosh(0.8, 200, 900), 0.35)
rw = whoosh(1.6, 4000, 200, rev=True)                    # rewind: reversed rush with a tape warble
rw = [v + 0.15 * math.sin(TAU * (900 - 500 * i / len(rw)) * i / SR) * (i / len(rw)) ** 2 for i, v in enumerate(rw)]
save('SW_Rewind', rw, 0.7)

# ---- UI
def blip(f, sec, vol=1.0, f2=None):
    n = int(SR * sec)
    return [vol * math.sin(TAU * (f + ((f2 or f) - f) * i / n) * i / SR) * min(1, i / 60) * math.exp(-i / (SR * sec * 0.35)) for i in range(n)]
save('SW_UiHover', blip(1800, 0.05, 0.6), 0.35)
save('SW_UiClick', mix(blip(1200, 0.08), [0.4 * v * math.exp(-i / (SR * 0.006)) for i, v in enumerate(noise(int(SR * 0.08)))]), 0.6)
save('SW_UiOpen', whoosh(0.35, 500, 2200), 0.35)
save('SW_TalkOpen', mix(piano(E5, 0.8, 0.6), [0.0] * int(SR * 0.12) + piano(A4 * 2, 0.8, 0.6)), 0.5)
save('SW_TalkChoice', blip(900, 0.12, 1.0, 1300), 0.45)
save('SW_Subtitle', blip(660, 0.1, 1.0, 740), 0.3)
save('SW_Hint', mix(piano(G5, 1.0, 0.5, 0.8), [0.0] * int(SR * 0.09) + piano(C5 * 2, 1.0, 0.5, 0.8)), 0.45)
save('SW_RoundStart', mix(*[[0.0] * int(SR * k * 0.16) + piano(f, 1.6, 0.6, 0.7) for k, f in enumerate((A4, C5, E5))]), 0.5)

# ---- world
n = int(SR * 0.18)                                       # traffic light relay
save('SW_LightChange', [(0.7 * v + 0.5 * math.sin(TAU * 180 * i / SR)) * math.exp(-i / (SR * 0.025)) for i, v in enumerate(lowpass(noise(n), 2500))], 0.6)
n = int(SR * 0.16); ch = [0.0] * n                       # walk signal chirp
for i in range(int(SR * 0.09)):
    p = i / (SR * 0.09)
    ch[i] = math.sin(TAU * (2600 + 900 * p) * i / SR) * math.sin(math.pi * p)
save('SW_WalkChirp', ch, 0.4)
n = int(SR * 0.7); pd = [0.0] * n                        # phone hits the road: two plastic clacks and a slide
for at, g in ((0.0, 1.0), (0.13, 0.55), (0.24, 0.3)):
    put(pd, [g * v * math.exp(-i / (SR * 0.012)) for i, v in enumerate(highpass(noise(int(SR * 0.08)), 1500))], at)
    put(pd, [g * 0.6 * math.sin(TAU * 2100 * i / SR) * math.exp(-i / (SR * 0.02)) for i in range(int(SR * 0.08))], at)
put(pd, [0.15 * v * (1 - i / (SR * 0.3)) for i, v in enumerate(highpass(noise(int(SR * 0.3)), 3000))], 0.3)
save('SW_PhoneDrop', pd, 0.7)
n = int(SR * 0.45)                                       # grabbing the balloon string: rubber squeak + swish
sq = [0.5 * math.sin(TAU * (700 + 500 * math.sin(math.pi * i / n)) * i / SR) * math.sin(math.pi * i / n) ** 2 for i in range(n)]
save('SW_Grab', mix(sq, [0.6 * v for v in whoosh(0.45, 400, 1800)]), 0.5)
print('done')
