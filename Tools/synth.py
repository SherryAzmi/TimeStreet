"""Generates the game's sounds as plain WAV files (standard library only)."""
import math, random, struct, wave, os
SR = 22050
OUT = r'C:\ohq\unreal\Shahrat\ImportFiles\Audio'
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(11)
TAU = 2 * math.pi

def buf(sec): return [0.0] * int(SR * sec)
def save(name, data, peak=0.85):
    m = max(1e-9, max(abs(x) for x in data))
    g = peak / m
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, x * g)) * 32767)) for x in data))
    print('wrote', name, round(len(data) / SR, 2), 's')
def noise(n): return [rnd.uniform(-1, 1) for _ in range(n)]
def lowpass(x, fc):
    a = min(1.0, TAU * fc / SR / (1 + TAU * fc / SR)); y = 0.0; out = []
    for v in x: y += a * (v - y); out.append(y)
    return out
def highpass(x, fc):
    lp = lowpass(x, fc); return [v - l for v, l in zip(x, lp)]
def env_ad(n, a, d):
    na, e = int(SR * a), []
    for i in range(n):
        e.append(i / max(1, na) if i < na else math.exp(-(i - na) / (SR * d)))
    return e
def mix(*tracks):
    n = max(len(t) for t in tracks); out = [0.0] * n
    for t in tracks:
        for i, v in enumerate(t): out[i] += v
    return out
def loopfade(x, sec=0.25):
    n = int(SR * sec)
    for i in range(n):
        k = i / n
        x[i] = x[i] * k + x[len(x) - n + i] * (1 - k)
    return x[:len(x) - n]
def tone(freq, sec, harm=(1.0,), phase=0.0):
    n = int(SR * sec)
    return [sum(h * math.sin(TAU * freq * (k + 1) * i / SR + phase) for k, h in enumerate(harm)) for i in range(n)]

# ---- street ambience (12 s loop): traffic hush, a distant engine now and then, birds
n = int(SR * 12.5)
hush = [v * 0.5 for v in lowpass(noise(n), 260)]
swell = [0.55 + 0.45 * math.sin(TAU * 0.11 * i / SR) ** 2 for i in range(n)]
hush = [h * s for h, s in zip(hush, swell)]
birds = buf(12.5)
for _ in range(16):
    t0 = rnd.uniform(0.2, 11.8); f0 = rnd.uniform(2400, 4200); dur = rnd.uniform(0.07, 0.16)
    for k in range(rnd.randint(2, 5)):
        for i in range(int(SR * dur)):
            idx = int(SR * (t0 + k * (dur + 0.05))) + i
            if idx < n:
                p = i / (SR * dur)
                birds[idx] += 0.09 * math.sin(TAU * (f0 + 900 * math.sin(p * 3.1)) * i / SR) * math.sin(math.pi * p) ** 1.5
amb = loopfade(mix(hush, birds))
save('SW_AmbStreet', amb, 0.55)

# ---- car engine loop (exact cycles so it loops cleanly)
sec = 2.0
eng = [0.0] * int(SR * sec)
for k, (mult, amp) in enumerate(((1, 1.0), (2, 0.8), (3, 0.5), (4, 0.4), (6, 0.22), (8, 0.12))):
    f = 46.0 * mult
    for i in range(len(eng)):
        eng[i] += amp * math.sin(TAU * f * i / SR + k)
rumble = lowpass(noise(len(eng)), 140)
eng = [(e + 3.5 * r) * (0.75 + 0.25 * math.sin(TAU * 23 * i / SR)) for i, (e, r) in enumerate(zip(eng, rumble))]
save('SW_CarEngine', eng, 0.7)

# ---- horn
horn = [0.0] * int(SR * 0.9)
for f, a in ((420, 1.0), (533, 0.9)):
    for i in range(len(horn)):
        t = i / SR
        horn[i] += a * sum(math.sin(TAU * f * h * t) / h for h in (1, 2, 3, 4, 5)) * min(1.0, t / 0.03) * min(1.0, (0.9 - t) / 0.08)
save('SW_CarHorn', horn)

# ---- tyre screech
n = int(SR * 1.3)
sn = highpass(noise(n), 1600)
sweep = [math.sin(TAU * (950 + 520 * (i / n) + 70 * math.sin(i / SR * 40)) * i / SR) for i in range(n)]
sc = [(0.6 * a + 0.45 * b) * (min(1, i / (SR * 0.06))) * (1 - (i / n) ** 3) for i, (a, b) in enumerate(zip(sn, sweep))]
save('SW_TireScreech', sc)

# ---- impact: body thud
n = int(SR * 1.1)
thud = [math.sin(TAU * (78 - 38 * min(1, i / (SR * 0.25))) * i / SR) * math.exp(-i / (SR * 0.22)) for i in range(n)]
crack = [v * math.exp(-i / (SR * 0.05)) for i, v in enumerate(lowpass(noise(n), 3200))]
imp = mix([1.2 * v for v in thud], [0.9 * v for v in crack])
save('SW_Impact', imp)

# ---- balloon pop
n = int(SR * 0.35)
pop = [v * math.exp(-i / (SR * 0.035)) for i, v in enumerate(highpass(noise(n), 500))]
save('SW_BalloonPop', pop)

# ---- doors
n = int(SR * 0.9)
creak = [0.0] * n
for i in range(int(SR * 0.7)):
    f = 150 + 110 * math.sin(math.pi * i / (SR * 0.7)) + 12 * math.sin(i / SR * 70)
    creak[i] = 0.28 * (math.sin(TAU * f * i / SR) + 0.6 * math.sin(TAU * 2.02 * f * i / SR)) * math.sin(math.pi * i / (SR * 0.7)) ** 0.8
click = [v * math.exp(-i / (SR * 0.02)) for i, v in enumerate(noise(n))]
latch = [0.0] * n
off = int(SR * 0.72)
for i in range(n - off): latch[off + i] = 0.6 * click[i]
save('SW_DoorOpen', mix(creak, latch), 0.7)
n = int(SR * 0.5)
dthud = [math.sin(TAU * 95 * i / SR) * math.exp(-i / (SR * 0.09)) for i in range(n)]
dclick = [0.0] * n
for i in range(int(SR * 0.3)): dclick[int(SR * 0.12) + i] = 0.5 * rnd.uniform(-1, 1) * math.exp(-i / (SR * 0.012)) if int(SR * 0.12) + i < n else 0
save('SW_DoorClose', mix(dthud, dclick), 0.8)

# ---- crosswalk button beep, clock tick, footstep, breath
n = int(SR * 0.4); b = [0.0] * n
for start in (0.0, 0.2):
    for i in range(int(SR * 0.12)):
        idx = int(SR * start) + i
        b[idx] = 0.7 * math.sin(TAU * 1040 * i / SR) * min(1, i / 80) * min(1, (SR * 0.12 - i) / 120)
save('SW_ButtonBeep', b)
n = int(SR * 0.14)
tk = [(0.8 * math.sin(TAU * 1700 * i / SR) + 0.5 * v) * math.exp(-i / (SR * 0.012)) for i, v in enumerate(highpass(noise(n), 900))]
save('SW_ClockTick', tk, 0.8)
n = int(SR * 0.22)
fs = [v * math.exp(-i / (SR * 0.045)) * min(1, i / 60) for i, v in enumerate(lowpass(noise(n), 520))]
save('SW_Footstep', fs, 0.6)
n = int(SR * 1.8)
br = [v * math.sin(math.pi * i / n) ** 2 for i, v in enumerate(highpass(lowpass(noise(n), 1400), 250))]
save('SW_Breath', br, 0.5)

# ---- music: slow pads
def pad(chords, beat_sec, loops=1, detune=0.35, tremolo=0.2, arp=False, vol=1.0):
    total = beat_sec * len(chords) * loops
    out = [0.0] * int(SR * total)
    for ci in range(len(chords) * loops):
        notes = chords[ci % len(chords)]
        t0 = int(SR * ci * beat_sec); ln = int(SR * beat_sec)
        for ni, f in enumerate(notes):
            for d in (-detune, detune):
                for i in range(ln):
                    a = min(1.0, i / (SR * 1.2)) * min(1.0, (ln - i) / (SR * 1.5))
                    out[t0 + i] += vol * 0.22 * a * (math.sin(TAU * (f + d) * i / SR) + 0.3 * math.sin(TAU * 2 * (f + d) * i / SR)) * (1 - tremolo + tremolo * math.sin(TAU * 0.25 * i / SR + ni))
        if arp:
            for k, f in enumerate(notes * 2):
                st = t0 + int(SR * k * beat_sec / 6)
                for i in range(int(SR * 0.9)):
                    if st + i < len(out):
                        out[st + i] += 0.07 * math.sin(TAU * f * 2 * i / SR) * math.exp(-i / (SR * 0.28))
    return out
A2, C3, D3, E3, F3, G3, A3, B3 = 110.0, 130.8, 146.8, 164.8, 174.6, 196.0, 220.0, 246.9
C4, D4, E4, F4, G4, A4 = 261.6, 293.7, 329.6, 349.2, 392.0, 440.0
dream = pad([(A3, C4, E4), (F3, A3, C4), (C4, E4, G4), (G3, B3, D4)], 6.0, 1, 0.45, 0.35, arp=False)
dream = lowpass(dream, 1800)
# a lonely music-box tune over the top
tune = [(E4 * 2, 0.0), (D4 * 2, 1.0), (C4 * 2, 2.0), (D4 * 2, 3.0), (E4 * 2, 4.0), (E4 * 2, 5.0), (E4 * 2, 6.0), (D4 * 2, 8.0), (D4 * 2, 9.0), (E4 * 2, 10.0), (D4 * 2, 11.0), (C4 * 2, 12.0)]
for f, t in tune:
    st = int(SR * (t * 1.9 + 0.5))
    for i in range(int(SR * 1.6)):
        if st + i < len(dream):
            dream[st + i] += 0.1 * math.sin(TAU * f * i / SR) * math.exp(-i / (SR * 0.4))
save('SW_MusicDream', loopfade(dream[:], 1.0), 0.6)
clean = pad([(C4, E4, G4), (G3, B3, D4), (A3, C4, E4), (F3, A3, C4)], 4.0, 1, 0.25, 0.1, arp=True, vol=1.1)
save('SW_MusicClean', loopfade(clean[:], 0.8), 0.6)
cost = pad([(A3, C4, F4), (F3, A3, D4), (G3, C4, D4), (E3, G3, B3)], 4.5, 1, 0.3, 0.2, arp=False)
cost = lowpass(cost, 1500)
save('SW_MusicCost', loopfade(cost[:], 0.8), 0.55)
print('done')
