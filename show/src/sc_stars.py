# SCÉNA HVĚZDY — tunel z kopií 3D objektu media/stars.obj (stars_vert.glsl), stopy a záře.
#   tempo + energie → rychlost letu tunelem, kopák → nafouknutí všech kopií a záblesk, virbl → pootočení tunelu
#   pásma → každá kopie září a vlní se podle svého pásma, drop → barvy se přetočí a tunel se rozletí rychleji
import math, random

SHOW = '/project1/show'
Sc = '/project1/show/stars'
ROWS = 8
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
	on = A['on']; R = P('Reactivity'); B = A['busy'] if on else 0; e = A['energy']
	eS = lp('eS', e * on, dt, 2.5, 1.0); eL = lp('eL', eS, dt, .1)
	bpm = lp('bpm', A['bpm'] if (on and A['bpm']) else 100.0, dt, .8)
	if on and eS - eL > .13 and eS > .45 and now - S.get('lastDrop', -99) > 8: S['lastDrop'] = now; S['surgeT'] = 1.0
	S['surgeT'] = S.get('surgeT', 0.0) * math.exp(-dt / 4.0)
	surge = lp('surge', S['surgeT'], dt, 3.0, 2.0)
	# let tunelem: jedna řada za dobu, s energií a dropem rychleji
	speed = lp('spd', (bpm / 60.0) * 3.0 * (.4 + eS * .8 + surge * .8) * P('Sspeed') if on else .8, dt, 2.0, 1.0)
	S['travel'] = S.get('travel', 0.0) + dt * speed
	if on and A['snareHit']: S['spinT'] = S.get('spinT', 0.0) + random.choice((-1, 1)) * .35 * R
	S['spin'] = lp('spin', S.get('spinT', 0.0), dt, 3.0) + S['t'] * .05
	punch = lp('punch', A['kickEnv'] * on * R * P('Spunch'), dt, 25.0, 6.0)
	S['hue'] = S.get('hue', 0.0) + dt * (.01 + surge * .25 + A['centroid'] * .03 * on)
	m = op(Sc + '/mat')
	setv(m, 0, (S['t'], S['travel'], S['spin'], ROWS))
	setv(m, 1, (punch, (.5 + eS + B * .5) * P('Swave'), S['hue'], P('Sbright') * (1 + punch * .6)))
	lob = A['LOB'] if on else [.4 + .2 * math.sin(S['t'] + i) for i in range(12)]
	for i in range(3): setv(m, 2 + i, tuple(lob[4 * i:4 * i + 4]))
	op(Sc + '/fb_lvl').par.opacity = min(.93, P('Strails') * (.6 + B * .25 + surge * .1))
	op(Sc + '/fb_xf').par.sx = op(Sc + '/fb_xf').par.sy = 1.004 + speed * .002

def look_name(): return 'hvězdy'
