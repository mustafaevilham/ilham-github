"""An original, gentle children's-film score, synthesized: music box / glockenspiel melody,
soft plucked bass, warm pad and a light shaker, in sections that follow the story's moods
(playful garden, curious, cosy home, tender, adventure, wonder, happy ending)."""
import numpy as np, sys, wave
SR = 44100
rng = np.random.default_rng(3)
def note_hz(n): return 440.0 * 2 ** ((n - 69) / 12)
def env(n, a=0.005, d=0.4):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / d)
    return e
def bell(f, dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t/0.25) + 0.18*np.sin(2*np.pi*3.01*f*t)*np.exp(-t/0.12)
         + 0.1*np.sin(2*np.pi*4.2*f*t)*np.exp(-t/0.06))
    return amp * s * env(n, 0.002, 0.55)
def pluck(f, dur, amp):
    n = int(dur * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return amp * out
def pad(freqs, dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            s += np.sin(2*np.pi*(f*(1+det/100))*t + rng.uniform(0, 6))
    a = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.8)
    return amp * s / (3 * len(freqs)) * a
CH = {'C': [60, 64, 67], 'G': [55, 59, 62], 'Am': [57, 60, 64], 'F': [53, 57, 60], 'Dm': [50, 53, 57], 'Em': [52, 55, 59]}
SCALE = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]
def section(dur, bpm, prog, mood_amp, mel_density, seed, octave=72):
    r = np.random.default_rng(seed)
    beat = 60 / bpm; bar = 4 * beat
    n = int(dur * SR); out = np.zeros(n + SR * 2)
    t = 0.0; bi = 0
    phrase = [r.integers(0, 8) for _ in range(8)]
    while t < dur:
        ch = CH[prog[bi % len(prog)]]
        i0 = int(t * SR)
        p = pad([note_hz(x) for x in ch], bar + 0.5, 0.10 * mood_amp)
        out[i0:i0 + len(p)] += p[:len(out) - i0]
        for b in range(4):                  # bass on beats 1 and 3
            if b % 2 == 0:
                s = pluck(note_hz(ch[0] - 12), beat * 1.8, 0.22 * mood_amp)
                j = int((t + b * beat) * SR); out[j:j + len(s)] += s[:len(out) - j]
        for e in range(8):                  # melody on eighths
            if r.random() < mel_density:
                deg = phrase[(bi * 8 + e) % 8] if r.random() < 0.6 else r.integers(0, 9)
                root = ch[0] % 12
                nn = octave + (root + SCALE[deg % len(SCALE)]) % 12 + (12 if SCALE[deg % len(SCALE)] >= 12 else 0)
                s = bell(note_hz(nn), beat * 2, 0.16 * mood_amp)
                j = int((t + e * beat / 2) * SR); out[j:j + len(s)] += s[:len(out) - j]
        for e in range(8):                  # soft shaker
            s = rng.normal(0, 1, int(0.05 * SR)) * env(int(0.05 * SR), 0.002, 0.015) * 0.025 * mood_amp * (1.0 if e % 2 else 0.6)
            j = int((t + e * beat / 2) * SR); out[j:j + len(s)] += s[:len(out) - j]
        t += bar; bi += 1
    return out[:n]
# (seconds, bpm, progression, loudness, melody density) following the film
PLAN = [(60, 104, ['C', 'G', 'Am', 'F'], 1.0, 0.55), (30, 92, ['Am', 'F', 'C', 'G'], 0.8, 0.35),
        (60, 108, ['C', 'F', 'G', 'C'], 1.0, 0.6), (50, 104, ['F', 'C', 'G', 'Am'], 1.0, 0.55),
        (90, 100, ['C', 'Am', 'F', 'G'], 0.9, 0.5), (40, 96, ['F', 'G', 'C', 'Am'], 0.85, 0.45),
        (50, 84, ['Am', 'Em', 'F', 'G'], 0.75, 0.3), (40, 80, ['Dm', 'Am', 'F', 'G'], 0.8, 0.3),
        (60, 76, ['F', 'C', 'G', 'Am'], 0.9, 0.35), (40, 100, ['C', 'G', 'F', 'C'], 1.0, 0.55),
        (25, 88, ['F', 'G', 'C', 'C'], 0.85, 0.4)]
parts = []
for i, (d, bpm, prog, amp, dens) in enumerate(PLAN):
    parts.append(section(d + 2, bpm, prog, amp, dens, i))
# crossfade the sections
x = INT = None
out = parts[0]
for p in parts[1:]:
    f = 2 * SR
    ramp = np.linspace(0, 1, f)
    out[-f:] = out[-f:] * (1 - ramp) + p[:f] * ramp
    out = np.concatenate([out, p[f:]])
# simple room reverb
ir = rng.normal(0, 1, int(1.2 * SR)) * np.exp(-np.arange(int(1.2 * SR)) / (0.35 * SR)) * 0.02
from numpy.fft import rfft, irfft
L = len(out) + len(ir)
wet = irfft(rfft(out, L) * rfft(ir, L), L)[:len(out)]
mix = out + wet * 0.8
mix = mix / np.max(np.abs(mix)) * 0.8
st = np.stack([mix, np.roll(mix, int(0.008 * SR))], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('music', len(mix) / SR)
