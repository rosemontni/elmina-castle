"""Sound for the castle film from five recordings in elmina/sounds: sea, footsteps, lock. The groan of the gate is computed (owner: Claude).
  python elmina/film_sound.py OUT.wav
Times follow KEYS and SHUT in film.py; the steps follow its walking movement."""
import os
import subprocess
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


def tape(name, channels=1):
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sounds', name + '.mp3')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(channels), '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, channels).T.astype(float)


# sea: recorded waves, near from above, faint behind walls, fainter once the gate is shut
waves, over = tape('866070', 2), 5 * R                              # 66 s, joined to itself with a slow cross-fade
fade = ramp(0, over, np.arange(over))
sea = np.concatenate([waves[:, :-over], waves[:, -over:] * (1 - fade) + waves[:, :over] * fade, waves[:, over:]], 1)[:, :n]
inside = ramp(26.5, 28, t) * (1 - ramp(29.8, 31.5, t)) * .7 + ramp(46, 49.5, t)
level = (1 - .35 * ramp(6, 17, t)) * (1 - .3 * ramp(30, 34, t))
sea = np.array([(x * (1 - inside) + band(x, 50, 260) * inside * (1 - .55 * ramp(58.6, 62.2, t))) * level for x in sea])
sea *= .036 / np.sqrt((sea[:, :R * 10] ** 2).mean())


# steps: whole recorded steps in the order they were walked, one for each low point of the walking movement
def cut_steps(name, a, b):
    x = tape(name)[0]
    h = R // 100
    db = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6)
    rise, on = np.maximum(0, db[2:] - db[:-2]), []
    for i in np.argsort(-rise):
        if rise[i] < 8:
            break
        if a < i / 100 < b and all(abs(i - j) > 40 for j in on) and db[i:i + 6].max() > np.percentile(db, 90) - 14:
            on.append(i)
    out = []
    for i, j in zip(sorted(on), sorted(on)[1:]):
        if not 45 < j - i < 85:
            continue
        q = x[max(0, i * h - 480):j * h - 480].copy()
        q[:240] *= np.linspace(0, 1, 240)
        q[-1920:] *= np.linspace(1, 0, 1920) ** 2
        out.append(q / np.abs(q).max())
    return out


stone, planks = cut_steps('409610', 16, 33), cut_steps('253090', 3.5, 10.5)
print('steps cut: stone', len(stone), 'wood', len(planks))
walk, wood, indoors, a, b = np.zeros(n), np.zeros(n), np.zeros(n), 0, 0
for k in range(200):
    at = (k + .75) / 1.75
    if not 16.6 < at < 52.0:
        continue
    onwood = 17.4 < at < 19.8 or 22.9 < at < 24.6
    q = planks[b % len(planks)] if onwood else stone[a % len(stone)]
    a, b = a + (not onwood), b + onwood
    q = q * rng.uniform(.85, 1.05) * (.30 if onwood else .26) * (1 if at < 50 else .7)
    i = int((at - .01 + rng.normal(0, .010)) * R)
    under = 26.3 < at < 30 or at > 46                               # the gate passage and the vaulted room ring
    (wood if onwood else indoors if under else walk)[i:i + len(q)] += q
steps = room(walk, .5, .10) + room(wood, .3, .12) + room(indoors, 1.3, .45)

# gate: two leaves turning on iron, meeting; then a bolt and the lock
gate = np.zeros(n)
m = int(3.5 * R)
s = np.arange(m) / R
pitch = 74 + 16 * np.sin(2 * np.pi * .4 * s) + 5 * np.cumsum(rng.normal(size=m)) / np.sqrt(np.arange(1, m + 1)) * .4
grain = np.clip(np.sin(2 * np.pi * np.cumsum(pitch) / R), .55, 1) - .55
groan = band(grain * (1 + .6 * rng.normal(size=m)), 130, 900) * np.sin(np.pi * s / 3.5) ** .7
i = int(58.65 * R)
gate[i:i + m] += groan / np.abs(groan).max() * .035


def strike(at, tones, decay, noise, level, length=1.2):
    m = int(length * R)
    s = np.arange(m) / R
    x = sum(a * np.sin(2 * np.pi * f * s + f) * np.exp(-s * d) for f, a, d in tones)
    x = x + noise * band(rng.normal(size=m), 120, 2500) * np.exp(-s * decay)
    x[:48] *= np.linspace(0, 1, 48)
    i = int(at * R)
    gate[i:i + m] += level * x / np.abs(x).max()


strike(62.12, [(58, 1, 9), (91, .7, 11), (143, .4, 16)], 30, .9, .34)     # the weight of the leaves
door = tape('661641')[0]                                               # a cell door shut, then locked
for a, b, at, loud in ((1.22, 3.6, 62.03, .50), (8.05, 10.4, 63.40, .42)):
    q = door[int(a * R):int(b * R)].copy()
    q[:240] *= np.linspace(0, 1, 240)
    q[-9600:] *= np.linspace(1, 0, 9600)
    i = int(at * R)
    gate[i:i + len(q)] += loud * q / np.abs(q).max()
gate = room(gate, 1.7, .30)

mix = (sea + steps + gate) * (ramp(0, 2, t) * (1 - ramp(77.5, 83, t)))
peak = np.abs(mix).max()
print('peak', round(float(peak), 3))
mix *= min(1, .89 / peak)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((mix.T * 32767).astype('<i2').tobytes())
