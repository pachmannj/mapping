# Vyrobí vlastní ukázkovou skladbu media/demo/demo_beat.wav (124 BPM, 32 taktů ≈ 62 s, smyčka).
# Je celá syntetizovaná tímto skriptem → žádná autorská práva, smí být v repu.
# Show ji přehrává, když ve složce music nejsou žádné skladby (čerstvě stažené repo), takže vizuály hned reagují.
# Spuštění:  python3 tools/make_demo_beat.py   (potřebuje numpy)
import os, wave
import numpy as np

SR, BPM, BARS = 44100, 124, 32
beat = 60 / BPM
N = int(SR * beat * 4 * BARS)
t = np.arange(N) / SR
out = np.zeros(N)
rng = np.random.default_rng(7)

def at(b):                                      # doba (v dobách od začátku) → index vzorku
	return int(b * beat * SR)

def add(sig, b, gain=1.0):
	i = at(b); j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * gain

def env(n, a=.002, d=.2):
	x = np.arange(n) / SR
	return np.minimum(1, x / a) * np.exp(-x / d)

def kick():
	n = int(.45 * SR); x = np.arange(n) / SR
	f = 48 + 110 * np.exp(-x / .035)
	return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .16) * 1.1

def snare():
	n = int(.3 * SR); x = np.arange(n) / SR
	return (rng.standard_normal(n) * env(n, .001, .07) * .6 + np.sin(2 * np.pi * 190 * x) * env(n, .001, .05) * .5)

def hat(open_=False):
	n = int((.25 if open_ else .06) * SR)
	s = rng.standard_normal(n); s = np.diff(np.concatenate([[0], s]))          # zvýrazní výšky
	return s * env(n, .0005, .08 if open_ else .015) * .22

def bass(freq, length):
	n = int(length * SR); x = np.arange(n) / SR
	s = np.sign(np.sin(2 * np.pi * freq * x)) * .5 + np.sin(2 * np.pi * freq * x)
	return s * env(n, .005, length * .6) * .28

def pad(freqs, length):
	n = int(length * SR); x = np.arange(n) / SR
	s = sum(np.sin(2 * np.pi * f * x + np.sin(2 * np.pi * .3 * x) * 2) for f in freqs) / len(freqs)
	a = np.minimum(1, x / 1.5) * np.minimum(1, (length - x) / 1.0)
	return s * a * .22

CHORDS = [[110, 130.8, 164.8], [87.3, 110, 130.8], [98, 123.5, 146.8], [82.4, 103.8, 123.5]]   # Am F G E
ROOTS = [55, 43.65, 49, 41.2]

for bar in range(BARS):
	b0 = bar * 4
	intro, build, brk, drop = bar < 8, 8 <= bar < 16, 16 <= bar < 20, bar >= 20
	ch = (bar // 2) % 4
	if bar % 2 == 0: add(pad(CHORDS[ch], beat * 8), b0, .8 if brk else .5)
	for k in range(4):
		b = b0 + k
		if build or drop: add(kick(), b)
		if not brk: add(hat(), b + .5, 1.3 if drop else .8)
		if drop: add(hat(), b + .25, .5); add(hat(), b + .75, .5)
		if (build or drop) and k in (1, 3): add(snare(), b, .9 if drop else .5)
		if build or drop:
			add(bass(ROOTS[ch], beat * .45), b + .5)
			if drop: add(bass(ROOTS[ch] * 2, beat * .2), b + .75, .6)
	if drop and bar % 4 == 3: add(hat(True), b0 + 3.5, 1.2)
	if brk:                                                          # nájezd: rostoucí šum a zrychlující virbl
		n = int(beat * 4 * SR); r = rng.standard_normal(n) * np.linspace(0, .35, n) * ((bar - 16 + np.linspace(0, 1, n)) / 4)
		add(r, b0)
		if bar >= 18:
			for k in range(16 if bar == 19 else 8): add(snare(), b0 + k * (4 / (16 if bar == 19 else 8)), .35 + .3 * (bar - 18))

out = np.tanh(out * 1.2)
out /= np.max(np.abs(out)) / .9
here = os.path.dirname(os.path.abspath(__file__))
dst = os.path.join(here, '..', 'media', 'demo', 'demo_beat.wav')
os.makedirs(os.path.dirname(dst), exist_ok=True)
with wave.open(dst, 'wb') as w:
	w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
	w.writeframes((out * 32767).astype('<i2').tobytes())
print('hotovo:', os.path.normpath(dst), round(N / SR, 1), 's')
