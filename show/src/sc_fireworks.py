# SCÉNA OHŇOSTROJ — rachejtle odpalované hudbou, jiskry počítané přesně ze vzorce (fw_sim.glsl), dlouhá expozice,
# kouř nasvícený výbuchy, neonová spirála s duhovým rozkladem na dropu.
#   kopák        → odpal rachejtle (výška a velikost podle energie a síly úderu), barva podle pásem
#   virbl        → malá praskavá rachejtle vysoko
#   drop         → finále: salva rachejtlí + neonová spirála s duhovým rozkladem barev, která pomalu dozní
#   ticho        → občas osamělá rachejtle
import math, random
import numpy as np

SHOW = '/project1/show'
Fc = '/project1/show/fireworks'
N = 16                                              # rachejtlí najednou (sloty, nejstarší se přepíše)
S = {}

def P(name): return getattr(op(SHOW).par, name).eval()
def f(name): return op(Fc + '/' + name)

def num(x):
	# TD 2025.33230 převádí subnormální čísla (např. doznívající záblesk 5e-324) na 1.8e308 → bílý obraz; NaN/inf taky pryč
	x = float(x)
	return 0.0 if x != x or abs(x) < 1e-12 or abs(x) > 1e12 else x

def setv(o, i, v):
	p = o.par
	getattr(p, 'vec%dvaluex' % i).val, getattr(p, 'vec%dvaluey' % i).val = num(v[0]), num(v[1])
	getattr(p, 'vec%dvaluez' % i).val, getattr(p, 'vec%dvaluew' % i).val = num(v[2]), num(v[3])

def lp(key, x, dt, up=3.0, down=None):
	v = S.setdefault(key, x)
	r = up if x > v else (down if down is not None else up)
	S[key] = v + (x - v) * (1 - math.exp(-dt * r))
	return S[key]

def shells():
	S.setdefault('sh', [dict(t0=-99.0, x=0.0, y=.5, rise=1.0, hue=0.0, size=.6, type=0, bright=1.0) for _ in range(N)])
	return S['sh']

def launch(t, x=None, y=None, size=.6, typ=None, hue=None, rise=None, bright=1.0):
	sh = shells()
	slot = min(range(N), key=lambda i: sh[i]['t0'])  # nejstarší slot
	if typ is None: typ = random.choices([0, 1, 2, 3], weights=[.5, .2, .15, .15])[0]
	sh[slot] = dict(t0=t, x=random.uniform(-1.35, 1.35) if x is None else x, y=random.uniform(.15, .7) if y is None else y,
		rise=random.uniform(.7, 1.05) if rise is None else rise, hue=random.random() if hue is None else hue,
		size=size, type=typ, bright=bright)

def shell_array():
	"""parametry rachejtlí jako textura 16×2 pro shadery (řádek 0 poloha a čas, řádek 1 vzhled)"""
	a = np.zeros((2, N, 4), dtype=np.float32)
	t = S.get('t', 0.0)
	for i, s in enumerate(shells()):
		age = t - s['t0']
		alive = age < s['rise'] + (4.2 if s['type'] == 1 else 2.8)
		a[0, i] = (s['x'], s['y'], age if alive else -1.0, s['rise'])
		a[1, i] = (s['hue'], s['size'], s['type'], s['bright'])
	return a

def update(A, dt, now):
	S['t'] = S.get('t', 0.0) + dt
	t = S['t']
	on = A['on']; R = P('Reactivity'); B = A['busy'] if on else 0; e = A['energy']
	eS = lp('eS', e * on, dt, 3.0, 1.0)
	eL = lp('eL', eS, dt, .1)
	tempo = (A['bpm'] / 120.0) if (on and A['bpm']) else 1.0
	# barva podle hudby: výšky → studené (modrá, tyrkys), basy → teplé (červená, zlatá), k tomu náhoda
	# paleta ohňostroje: červená, zlatá, růžová, bílozlatá, modrá, zelená, fialová; výšky přidávají studené, basy teplé
	pal = [0.0, .1, .93, .14, .6, .33, .78]
	w = [1 + (1 - A['centroid']) * 2, 1.5 + (1 - A['centroid']), 1.2, 1, .6 + A['centroid'] * 2, .5 + A['centroid'], .7]
	hue_c = (random.choices(pal, weights=w)[0] + random.uniform(-.03, .03)) % 1.0
	rise_k = 1.0 / max(.7, min(1.5, tempo))
	if on and A['kickHit'] and t - S.get('lastK', -9) > .22 / P('Wdensity'):
		S['lastK'] = t
		launch(t, size=(.45 + eS * .35 + A['kickHit'] * .25) * P('Wsize'), y=random.uniform(.1, .45 + eS * .35),
			hue=hue_c, rise=random.uniform(.65, .95) * rise_k)
	if on and A['snareHit'] > .5 and t - S.get('lastS', -9) > .6:
		S['lastS'] = t
		launch(t, size=.32 * P('Wsize'), typ=3, y=random.uniform(.5, .8), rise=.45 * rise_k, hue=hue_c)
	# drop → finále
	if on and eS - eL > .13 and eS > .45 and now - S.get('lastDrop', -99) > 10:
		S['lastDrop'] = now; S['spiralT'] = 1.0
		for j in range(6):
			launch(t - j * .07, x=-1.2 + j * .48 + random.uniform(-.1, .1), size=(.7 + random.random() * .3) * P('Wsize'),
				y=random.uniform(.35, .7), rise=random.uniform(.6, 1.1), hue=(hue_c + j * .13) % 1.0, typ=random.choice([0, 0, 1, 2]))
	if not on and t - S.get('lastIdle', -9) > random.uniform(1.6, 3.2):
		S['lastIdle'] = t; launch(t, size=.5 * P('Wsize'))
	# spirála: drop ji zapne, pomalu dozní; při rozjeté písničce lehce doutná
	S['spiralT'] = S.get('spiralT', 0.0) * math.exp(-dt / 4.5)
	spiral = lp('spiral', min(1.0, S['spiralT'] + max(0.0, eS - .75) * .6) * P('Wspiral'), dt, 4.0, 1.0)
	S['spin'] = S.get('spin', 0.0) + dt * (.25 + spiral * .8) * tempo
	ca = lp('ca', (spiral * .012 + A['kickEnv'] * .002 * on) * P('Wchroma'), dt, 10.0, 3.0)
	# do shaderů
	f('shells').cook(force=True)
	g = f('sim')
	setv(g, 0, (t, .32, 0, 0))
	setv(g, 1, (P('Wspark'), P('Wbright'), 1.0, 0))
	setv(f('trail'), 0, (min(.97, .86 + P('Wtrail') * .08 + B * .03), .0009, 0, 0))
	fin = f('final'); asp = fin.width / max(1, fin.height)
	setv(fin, 0, (t, spiral, ca, asp))
	setv(fin, 1, (math.sin(t * .13) * .5, math.cos(t * .11) * .25 + .15, S['spin'], P('Wsmoke')))
	r = f('render')
	setv(f('mat'), 0, (1.0, r.width, r.height, 0))

def look_name(): return 'ohňostroj'
