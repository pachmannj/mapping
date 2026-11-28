# SCÉNA HVĚZDY — 3D objekt media/stars.obj v původní poloze jako tekutý kov (stars_vert / stars_pixel.glsl):
# povrch se pomalu přelévá a stéká jako vosk v lávové lampě, kov odráží studiová světla. Bez kopií, bez barev.
#   energie a hutnost → rychlost a síla přelévání (v klidu skoro stojí, v plné hudbě se kov valí)
#   basy → velikost boulí, kopák → kov se „nadechne“ a světla krátce rozjasní, dlouhý tón → víc stékání
import math

SHOW = '/project1/show'
Sc = '/project1/show/stars'
S = {}

def P(name): return getattr(op(SHOW).par, name).eval()

def num(x):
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

def update(A, dt, now):
	on = A['on']; R = P('Reactivity'); B = A['busy'] if on else 0; e = A['energy']
	eS = lp('eS', e * on, dt, 1.5, .6); bS = lp('bS', B, dt, 1.0, .5)
	# čas proudění: plyne pomalu, s energií rychleji (plynule, žádné skoky)
	speed = lp('spd', (.6 + eS * 2.0 + bS * .8) * P('Sspeed'), dt, 1.0, .5)
	S['t'] = S.get('t', 0.0) + dt * speed
	amp = lp('amp', (.14 + eS * .22 + A['bands']['sub'] * .12 * on) * P('Swave'), dt, 2.0, .7)
	drip = lp('drip', (.15 + A['sustain'] * .6 * on) * P('Swave'), dt, .8, .4)
	breath = lp('br', A['kickEnv'] * on * R * P('Spunch'), dt, 12.0, 3.0)
	setv(op(Sc + '/mat'), 0, (S['t'], amp, drip, breath))
	setv(op(Sc + '/mat'), 1, (.32 * (1 + A['bands']['low'] * .3 * on), 0, 0, 0))
	setv(op(Sc + '/mat'), 2, (breath * .8 * P('Sbright'), P('Sgold'), 0, 0))

def look_name(): return 'hvězdy'
