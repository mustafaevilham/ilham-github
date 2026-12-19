"""Mix the soundtrack: dialogue at the animatic's subtitle times, character sounds, synthesized
Foley (ball, egg cracks, rolling, footsteps, flour poof, robot vacuum, big footsteps, kiss),
location ambience (garden birds, forest, waterfall) and the score, ducked under speech."""
import numpy as np, wave, subprocess, os, re
S = '/tmp/claude-0/s/320426019505/scratchpad/imran'
SR = 48000
T = 540.0
N = int(T * SR)
rng = np.random.default_rng(11)
mix = np.zeros((N, 2), np.float32)
speech = np.zeros(N, np.float32)          # for ducking the music

def load(path, pitch=1.0, gain=1.0):
    af = f'aresample={SR}'
    if pitch != 1.0:
        af = f'asetrate=24000*{pitch},aresample={SR},atempo={1/pitch:.4f}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', af + ',silenceremove=start_periods=1:start_threshold=-50dB',
                          '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768 * gain

def put(sig, t, gain=1.0, pan=0.0, is_speech=False):
    i = int(t * SR)
    if i >= N or len(sig) == 0: return
    s = sig[:N - i] * gain
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(s), 0] += s * l * 1.414
    mix[i:i + len(s), 1] += s * r * 1.414
    if is_speech:
        speech[i:i + len(s)] = np.maximum(speech[i:i + len(s)], np.abs(s))

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def lp(x, a):          # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def noise(n): return rng.normal(0, 1, n).astype(np.float32)

def thump(freq=90, dur=0.25, amp=0.8):
    n = int(dur * SR); t = np.arange(n) / SR
    f = freq * (1 + 1.5 * np.exp(-t / 0.02))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, dur / 4) * amp).astype(np.float32)

def bounce(): return thump(140, 0.2, 0.6) + 0.15 * noise(int(0.2 * SR)) * env(int(0.2 * SR), 0.001, 0.01)

def crack(amp=0.6):
    n = int(0.12 * SR); x = noise(n) * env(n, 0.0005, 0.012)
    x = x - lp(x, 0.2)                      # bright snap
    return x * amp

def rustle(dur=1.2, amp=0.25):
    n = int(dur * SR); x = noise(n)
    x = x - lp(x, 0.1)
    m = np.abs(np.sin(np.linspace(0, 14, n))) * np.minimum(1, np.linspace(0, 4, n)) * np.minimum(1, np.linspace(4, 0, n))
    return x * m * amp

def roll(dur=3.0, amp=0.25):
    n = int(dur * SR); x = lp(noise(n), 0.02) * 6
    x *= (0.6 + 0.4 * np.sin(np.linspace(0, 40, n))) * np.minimum(1, np.linspace(3, 0, n))
    return x * amp

def pop(): return thump(300, 0.15, 0.5)

def poof(dur=1.0, amp=0.35):
    n = int(dur * SR); return lp(noise(n), 0.08) * 3 * env(n, 0.01, 0.25) * amp

def kiss():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (1200 + 4000 * t) * t) * env(n, 0.001, 0.02) * 0.3).astype(np.float32)

def hum(dur, amp=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 110 * t) * 0.5 + np.sin(2 * np.pi * 220 * t) * 0.25 + lp(noise(n), 0.05) * 1.5
    return x * np.minimum(1, np.minimum(t / 0.5, (dur - t) / 0.5)) * amp

def step(amp=0.25):
    n = int(0.09 * SR); return lp(noise(n), 0.15) * 4 * env(n, 0.002, 0.02) * amp

def birds(dur, density=0.6, amp=0.10):
    n = int(dur * SR); out = np.zeros(n, np.float32)
    bed = lp(noise(n), 0.01) * 0.6                       # soft air / leaves
    out += bed * 0.25
    t = 0.0
    while t < dur - 1:
        t += rng.exponential(1.0 / density)
        f0 = rng.uniform(2500, 5000); k = rng.integers(2, 6)
        for c in range(k):
            m = int(rng.uniform(0.05, 0.12) * SR); tt = np.arange(m) / SR
            f = f0 * (1 + rng.uniform(-0.3, 0.3) * np.sin(2 * np.pi * rng.uniform(15, 40) * tt))
            ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.arange(m) / m) ** 2
            i = int((t + c * rng.uniform(0.08, 0.16)) * SR)
            if i + m < n: out[i:i + m] += ch * rng.uniform(0.4, 1.0)
    return out * amp

def water(dur, amp=0.22):
    n = int(dur * SR); x = noise(n)
    x = lp(x, 0.35) - lp(x, 0.02)
    a = np.minimum(1, np.minimum(np.arange(n) / (2 * SR), (n - np.arange(n)) / (2 * SR)))
    return x * a * amp

def bed(sig, t0, t1, gain=1.0):
    put(sig[:int((t1 - t0) * SR)], t0, gain, 0.0)

# --- ambience by location -----------------------------------------------------------------
for t0, t1 in ((0, 60), (291, 330), (487, 496)):
    b = birds(t1 - t0 + 2); put(b * np.minimum(1, np.minimum(np.arange(len(b)) / SR, (len(b) / SR - np.arange(len(b)) / SR))), t0, 1.0, 0.25)
b = birds(98, 0.9, 0.12); put(b, 330, 1.0, -0.2)                     # forest
put(water(62), 427, 0.4, 0.1)                                         # waterfall
put(birds(60, 0.4, 0.07), 427, 1.0, -0.3)

# --- Foley --------------------------------------------------------------------------------
for t in (1.2, 2.0, 2.6, 3.0, 12.5, 13.4, 14.0): put(bounce(), t, 0.8, 0.2)
put(rustle(1.6), 31.5, 1.0, -0.2); put(rustle(1.2), 37.5, 0.8)
for t in (45.0, 46.0): put(step(), t, 0.6)
put(roll(4.0), 75.0, 1.0, -0.3); put(roll(3.0), 83.0, 0.8, 0.2)
for t in (90.5, 91.6, 92.4, 93.1, 93.6, 94.0): put(crack(0.7), t, 1.0, 0.1)
put(thump(260, 0.2, 0.5), 95.6, 1.0); put(crack(0.9), 95.6, 1.0)
for t in np.arange(126, 133, 0.45): put(step(0.18), t, 1.0, 0.3)
put(poof(1.2), 185.8, 1.0, 0.2); put(poof(0.8), 187.0, 0.7, -0.2)
for t in np.arange(200.5, 206, 0.55): put(step(0.15), t, 1.0)
put(hum(21.5), 269.8, 1.0, 0.2)
for t in (386.5, 389.0, 391.5, 394.0, 396.5, 399.0): put(thump(45, 0.6, 1.0), t, 0.35)
put(kiss(), 413.0, 1.0)
for t in (525.0, 526.2, 527.4, 528.3, 531.5, 532.3, 533.0): put(crack(0.8), t, 1.0, 0.1)

# --- character sounds ---------------------------------------------------------------------
FXT = [('dino_rawr', 96.6, 1.35, 0.9), ('dino_giggle', 112.0, 1.35, 0.8), ('imran_giggle', 113.0, 1.22, 0.8),
       ('dino_play', 127.0, 1.35, 0.8), ('dino_giggle', 145.0, 1.35, 0.7), ('dino_play', 150.5, 1.35, 0.8),
       ('dino_yum', 166.5, 1.35, 0.8), ('imran_giggle', 193.0, 1.22, 0.8), ('dino_giggle', 194.0, 1.35, 0.8),
       ('dino_sneeze', 235.5, 1.35, 0.9), ('dino_sneeze', 244.5, 1.35, 0.9), ('mommy_laugh', 248.5, 1.0, 0.6),
       ('dino_play', 272.0, 1.35, 0.8), ('dino_sad', 308.0, 1.35, 0.7), ('imran_wow', 391.0, 1.22, 0.8),
       ('big_dino', 404.5, 0.75, 1.0), ('dino_rawr', 405.5, 1.35, 0.7), ('dino_play', 437.0, 1.35, 0.8),
       ('dino_giggle', 466.5, 1.35, 0.8), ('dino_rawr', 474.0, 1.35, 0.7), ('imran_wow', 528.8, 1.22, 0.7)]
for name, t, pitch, g in FXT:
    p = f'{S}/fx/{name}.wav'
    if os.path.exists(p):
        put(load(p, pitch), t, g, 0.15, is_speech=True)

# --- dialogue -----------------------------------------------------------------------------
srt = open(f'{S}/subs.srt').read()
items = re.findall(r'(\d+)\n(\d\d):(\d\d):(\d\d),(\d+) -->', srt)
MOMMY = {5, 10, 12, 14, 15, 16, 22, 24}
for n, h, m, s, ms in items:
    n = int(n); t = int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000 + 0.2
    p = f'{S}/vok/{n:02d}.wav'
    if not os.path.exists(p): print('missing line', n); continue
    v = load(p, 1.0 if n in MOMMY else 1.22)
    v = v / (np.max(np.abs(v)) + 1e-6) * (0.9 if n in MOMMY else 0.95)
    put(v, t, 1.0, -0.05 if n in MOMMY else 0.05, is_speech=True)

# --- score, ducked under speech -----------------------------------------------------------
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{S}/music.wav', '-ar', str(SR), '-ac', '2', '-f', 's16le', '-'],
                     capture_output=True).stdout
mus = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768
mus = mus[:N] if len(mus) >= N else np.pad(mus, ((0, N - len(mus)), (0, 0)))
k = int(0.3 * SR)
dk = np.convolve(speech, np.ones(k) / k, mode='same')
duck = 1.0 - 0.55 * np.clip(dk / 0.05, 0, 1)
fade = np.minimum(1, np.minimum(np.arange(N) / (2 * SR), (N - np.arange(N)) / (4 * SR)))
mix += mus * (0.22 * duck * fade)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix / np.max(np.abs(mix)) * 0.95
with wave.open(f'{S}/soundtrack.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('soundtrack ok')
