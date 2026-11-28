# SCÉNA LOTOSY — koláž ve stylu videa (kulaté okno, duhová zeď, lampiony, lotosy), celá ze shaderu lotus.glsl.
#   rytmus  → lotosy se plynule rozevírají a přivírají jako mávnutí na kopák (každý v jiné fázi), s energií víc rozvité
#   tempo   → lampiony stoupají rychleji; kopák je rozzáří; výšky rozjiskří duhovou zeď; velký lampion se kývá v taktu
import math

SHOW = '/project1/show'
Lc = '/project1/show/lotus'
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
	S['t'] = S.get('t', 0.0) + dt
	on = A['on']; R = P('Reactivity'); e = A['energy']
	eS = lp('eS', e * on, dt, 2.5, 1.0)
	bpm = lp('bpm', A['bpm'] if (on and A['bpm']) else 90.0, dt, .8)
	S['bp'] = S.get('bp', 0.0) + dt * bpm / 60.0
	# kopák = mávnutí: lotos se na úder rozevře a během dvou dob zase přivře (měkká obálka, žádné cuknutí)
	if on and A['kickHit']: S['f1T'] = 1.0; S['f2T'] = S.get('f2T', 0.0) + .6
	S['f1T'] = S.get('f1T', 0.0) * math.exp(-dt * 1.6); S['f2T'] = min(1.0, S.get('f2T', 0.0)) * math.exp(-dt * 1.2)
	f1 = lp('f1', S['f1T'] * R, dt, 7.0, 2.5); f2 = lp('f2', S['f2T'] * R, dt, 5.0, 2.0)
	base = .25 + eS * .45 if on else .4 + .25 * math.sin(S['t'] * .4)
	o1 = min(1.0, (base + f1 * .45) * P('Lbloom')); o2 = min(1.0, (base * .9 + f2 * .5) * P('Lbloom'))
	S['lph'] = S.get('lph', 0.0) + dt * (.5 + eS * 1.2) * bpm / 100.0 * P('Llanterns')
	glow = lp('glow', A['kickEnv'] * on * R, dt, 15.0, 4.0)
	shim = lp('shim', (A['hatEnv'] + A['bands']['air'] * .5) * on, dt, 10.0, 3.0)
	g = op(Lc + '/scene'); asp = g.width / max(1, g.height)
	setv(g, 0, (S['t'], o1, o2, asp))
	setv(g, 1, (S['lph'], shim * P('Lshimmer'), glow, math.sin(S['bp'] * math.pi / 2)))
	setv(g, 2, (P('Lbright'), S['t'] * .03 + A['centroid'] * .2 * on, 0, 0))

def look_name(): return 'lotosy'
