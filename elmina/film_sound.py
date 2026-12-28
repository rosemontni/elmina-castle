"""Sound for the castle film, computed from noise and tones: sea, footsteps, gate, lock (owner: Claude).
  python elmina/film_sound.py OUT.wav
Times follow KEYS and SHUT in film.py; the steps follow its walking movement."""
import sys
import wave

import numpy as np

R, END = 48000, 84
rng = np.random.default_rng(5)
n = R * END
t = np.arange(n) / R


def ramp(a, b, x):
    s = np.clip((x - a) / (b - a), 0, 1)
    return s * s * (3 - 2 * s)


def band(x, lo, hi):
    F = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / R)
    return np.fft.irfft(F / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), len(x))


def room(x, seconds, wet):
    m = int(R * seconds)
    out = []
    for _ in range(2):
        h = rng.normal(size=m) * np.exp(-6.9 * np.arange(m) / m)
        h = band(h, 90, 2600)
        h /= np.sqrt((h ** 2).sum())
        k = 1 << int(np.ceil(np.log2(len(x) + m)))
        out.append(x + wet * np.fft.irfft(np.fft.rfft(x, k) * np.fft.rfft(h, k), k)[:len(x)])
    return np.array(out)


# sea: slow swells of filtered noise, near from above, faint behind walls, fainter once the gate is shut
sea = []
for c in range(2):
    swell = .55 + .28 * np.sin(2 * np.pi * t / 8.7 + c * .5) + .17 * np.sin(2 * np.pi * t / 5.3 + 1 + c * .4)
    x = band(rng.normal(size=n), 70, 900) * swell + .5 * band(rng.normal(size=n), 700, 3800) * swell ** 3
    dull = band(x, 50, 240)
    inside = ramp(26.5, 28, t) * (1 - ramp(29.8, 31.5, t)) * .7 + ramp(46, 49.5, t)
    level = (1 - .35 * ramp(6, 17, t)) * (1 - .3 * ramp(30, 34, t))
    sea.append((x * (1 - inside) + dull * inside * (1 - .55 * ramp(58.6, 62.2, t))) * level)
sea = np.array(sea)
sea *= .055 / np.sqrt((sea[:, :R * 10] ** 2).mean())

# steps: one for each low point of the walking movement, stone underfoot, wood on the lifting parts of the two bridges
walk, wood = np.zeros(n), np.zeros(n)
for k in range(200):
    at = (k + .75) / 1.75
    if not 16.6 < at < 52.0:
        continue
    m = int(.22 * R)
    s = np.arange(m) / R
    onwood = 17.4 < at < 19.8 or 22.9 < at < 24.6
    hit = band(rng.normal(size=m), 90, 420 if onwood else 1300) * np.exp(-s * (26 if onwood else 42))
    grit = band(rng.normal(size=m), 1500, 5000) * np.exp(-((s - .05) / .03) ** 2) * .25
    q = hit / np.abs(hit).max() + grit
    i = int((at + rng.normal(0, .012)) * R)
    (wood if onwood else walk)[i:i + m] += q * rng.uniform(.8, 1.05) * .15 * (1 if at < 50 else .7)
steps = room(walk, .9, .35) + room(wood, .3, .3)

# gate: two leaves turning on iron, meeting; then a bolt and the lock
gate = np.zeros(n)
m = int(3.5 * R)
s = np.arange(m) / R
pitch = 74 + 16 * np.sin(2 * np.pi * .4 * s) + 5 * np.cumsum(rng.normal(size=m)) / np.sqrt(np.arange(1, m + 1)) * .4
grain = np.clip(np.sin(2 * np.pi * np.cumsum(pitch) / R), .55, 1) - .55
groan = band(grain * (1 + .6 * rng.normal(size=m)), 130, 900) * np.sin(np.pi * s / 3.5) ** .7
i = int(58.65 * R)
gate[i:i + m] += groan / np.abs(groan).max() * .06


def strike(at, tones, decay, noise, level, length=1.2):
    m = int(length * R)
    s = np.arange(m) / R
    x = sum(a * np.sin(2 * np.pi * f * s + f) * np.exp(-s * d) for f, a, d in tones)
    x = x + noise * band(rng.normal(size=m), 120, 2500) * np.exp(-s * decay)
    x[:48] *= np.linspace(0, 1, 48)
    i = int(at * R)
    gate[i:i + m] += level * x / np.abs(x).max()


strike(62.12, [(58, 1, 9), (91, .7, 11), (143, .4, 16)], 30, .9, .52)
i, m = int(63.0 * R), int(.42 * R)
slide = band(rng.normal(size=m), 500, 2600) * np.hanning(m) * (1 + .5 * np.sin(2 * np.pi * 31 * np.arange(m) / R))
gate[i:i + m] += slide / np.abs(slide).max() * .10
strike(63.42, [(412, .8, 26), (1130, .5, 34), (187, 1, 20)], 60, .8, .34)
strike(64.05, [(1480, .5, 42), (2350, .3, 55), (640, .8, 36)], 90, .8, .20)
strike(64.24, [(980, .5, 38), (310, 1, 24)], 70, .8, .30)
gate = room(gate, 1.7, .55)

mix = (sea + steps + gate) * (ramp(0, 2, t) * (1 - ramp(77.5, 83, t)))
peak = np.abs(mix).max()
print('peak', round(float(peak), 3))
mix *= min(1, .89 / peak)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((mix.T * 32767).astype('<i2').tobytes())
