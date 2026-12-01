# DJ SHOW — sestavení scén (spouští ho build.py; používá jeho pomocné funkce mk, setp, expr, glsl, res, uniforms …)
SHOWP = "op('/project1/show').par."
KN = 500                                                           # body tunelu Krasohledu: KN × KN
HN = 500                                                           # body Heat: HN × HN

def custom_res(o, w, h):
	setp(o, 'outputresolution', 'custom')
	o.par.resolutionw.expr = ''; o.par.resolutionh.expr = ''
	o.par.resolutionw = w; o.par.resolutionh = h

def black_bg(o):
	for n, v in (('bgcolorr', 0), ('bgcolorg', 0), ('bgcolorb', 0), ('bgcolora', 1)): setp(o, n, v)

def additive(m):
	for n, v in (('blending', True), ('srcblend', 'one'), ('destblend', 'one'), ('depthtest', False), ('depthwriting', False), ('cullface', 'neither')): setp(m, n, v)

def instmat(parent, name, pos, col, x, y):
	"""sdílený materiál: instance obdélníku čtou polohu a barvu z textur (src/glsl/inst_*.glsl)"""
	vd = textfile(parent, name + '_vert', GL + '/inst_vert.glsl', x - 200, y)
	pd = textfile(parent, name + '_pixel', GL + '/inst_pixel.glsl', x - 200, y - 120)
	m = mk(parent, glslMAT, name, x, y); m.par.vdat = vd; m.par.pdat = pd
	uniforms(m, ['uI0'])
	for n, v in (('vec0valuex', 2), ('vec0valuey', 1280), ('vec0valuez', 720)): setp(m, n, v)   # bezpečné výchozí hodnoty
	m.seq.sampler.numBlocks = 2
	setp(m, 'sampler0name', 'sPos'); m.par.sampler0top = pos
	setp(m, 'sampler1name', 'sCol'); m.par.sampler1top = col
	additive(m)
	return m

def instgeo(parent, name, mat, count, x, y):
	g = mk(parent, geometryCOMP, name, x, y)
	for c in list(g.children): c.destroy()
	r = g.create(rectangleSOP, 'quad'); r.par.sizex = 1; r.par.sizey = 1; r.render = r.display = True
	setp(g, 'instancing', True); setp(g, 'instancecountmode', 'manual'); setp(g, 'numinstances', count)
	g.par.material = mat
	return g

def bloom(parent, src, x, y, amount_expr):
	"""záře: rozmazaná kopie přičtená k obrazu"""
	bl = mk(parent, blurTOP, 'bloom_blur', x, y - 150, (src,)); setp(bl, 'size', 24)
	lv = mk(parent, levelTOP, 'bloom_lvl', x + 200, y - 150, (bl,)); expr(lv, 'brightness1', amount_expr)
	ad = mk(parent, compositeTOP, 'bloom_add', x + 400, y, (src, lv)); setp(ad, 'operand', 'add')
	return ad

def trails(parent, src, x, y, prefix='fb'):
	"""ozvěna obrazu: předchozí snímek se lehce přiblíží, zeslábne a složí s novým"""
	fb = mk(parent, feedbackTOP, prefix, x, y - 150, (src,))
	xf = mk(parent, transformTOP, prefix + '_xf', x + 200, y - 150, (fb,))
	lv = mk(parent, levelTOP, prefix + '_lvl', x + 400, y - 150, (xf,)); setp(lv, 'opacity', .8)
	cp = mk(parent, compositeTOP, prefix + '_comp', x + 600, y, (src, lv)); setp(cp, 'operand', 'maximum')   # maximum: stopy nikdy nepřetečou do bílé
	fb.par.top = cp
	return cp

# ───────────────────────── KRASOHLED 2.0 ─────────────────────────
def build_krasohled(SH):
	K = mk(SH, baseCOMP, 'krasohled', -1100, 0)
	N = KN
	tube = glsl(K, 'tube', 'krasohled_tube.glsl', -800, 0, ['uK0', 'uK1', 'uK2', 'uK3', 'uK4', 'uL0', 'uL1', 'uL2'], fmt='rgba32float')
	custom_res(tube, N, N); setp(tube, 'numcolorbufs', 2)
	col = mk(K, renderselectTOP, 'tube_col', -600, -100); col.par.top = tube; setp(col, 'bufferindex', 1); setp(col, 'format', 'rgba16float')
	m = instmat(K, 'mat', tube, col, -400, -250)
	instgeo(K, 'geo', m, N * N, -200, -250)
	cam = mk(K, cameraCOMP, 'cam', -200, -400); expr(cam, 'tz', SHOWP + "Klength * .5 + 3.5"); setp(cam, 'fov', 70); setp(cam, 'far', 100)
	rend = mk(K, renderTOP, 'render', 0, -250)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend)
	# kaskáda zrcadel z videa: 0°, 90°, 45°, 180°, 90° (3. a 5. se točí s hudbou), počet volí parametr Zrcadla
	sw = glsl(K, 'mirrors', 'krasohled_mirrors.glsl', 400, -250, ['uM0', 'uM1'], (rend,))
	base = mk(K, nullTOP, 'base', 1150, -250, (sw,))
	glow = bloom(K, base, 1300, -250, SHOWP + "Bloom * .7")
	mk(K, nullTOP, 'out1', 2300, -250, (trails(K, glow, 1800, -250),))

# ───────────────────────── VORTEX 2.0 (POPs) ─────────────────────────
def build_vortex(SH):
	V = mk(SH, baseCOMP, 'vortex', -1100, -150)
	wave = mk(V, selectCHOP, 'wave', -800, 200); wave.par.chop = SH.op('a_in').path
	geo = mk(V, geometryCOMP, 'geo', -400, 0)
	for c in list(geo.children): c.destroy()
	emit = mk(geo, choptoPOP, 'emit', -600, 0); emit.par.chop = wave.path
	setp(emit, 'surftype', 'points'); setp(emit, 'attrscope', 'P(0) P(1)')
	parts = mk(geo, particlePOP, 'particles', -400, 0, (emit,))
	for n, v in (('maxparticles', 200000), ('birthrate', 50000), ('life', 5), ('lifevariance', .4), ('rndinputpts', True),
	             ('jitterbirthpos', True), ('createpointprim', True), ('damping', 0), ('initvelocityx', 0), ('initvelocityy', 0), ('initvelocityz', 0)):
		setp(parts, n, v)
	fd = textfile(geo, 'forces_dat', GL + '/vortex_forces.glsl', -200, -150)
	f = mk(geo, glslPOP, 'forces', -200, 0, (parts,))
	f.par.computedat = fd
	# Color a PointScale vznikají v Particle POP při zrodu částice; GLSL POP je jen přepisuje (druhá deklarace = chyba kompilace)
	parts.seq.attr.numBlocks = 2
	setp(parts, 'attr0name', 'color'); setp(parts, 'attr1name', 'pointscale')
	setp(f, 'outputattrs', 'PartVel Color PointScale')
	uniforms(f, ['uS%d' % i for i in range(11)] + ['uL0', 'uL1', 'uL2'])
	for i in range(14): setp(f, 'vec%dtype' % i, 'vec4')
	cull = mk(geo, deletePOP, 'cull', 0, 0, (f,))                     # z videa: Delete POP za poloměrem
	setp(cull, 'invert', 'keep'); cull.seq.bound.numBlocks = 1
	for n, v in (('bound0enabled', True), ('bound0type', 'boundingsphere'), ('bound0scalex', 7), ('bound0scaley', 7), ('bound0scalez', 7)): setp(cull, n, v)
	out = mk(geo, nullPOP, 'out', 200, 0, (cull,)); out.display = out.render = True
	parts.par.targetpop = out
	mat = mk(geo, pointspriteMAT, 'mat', 200, -200)
	setp(mat, 'pointscaleattrib', 'PointScale'); expr(mat, 'pointsize', SHOWP + "Vsize")
	additive(mat)
	geo.par.material = mat
	org = mk(V, nullCOMP, 'origin', -400, -200)
	cam = mk(V, cameraCOMP, 'cam', -400, -350)
	setp(cam, 'viewanglemethod', 'vertfov'); setp(cam, 'fov', 60.16); setp(cam, 'near', .1); setp(cam, 'far', 100); cam.par.lookat = org; cam.par.tz = 4
	rend = mk(V, renderTOP, 'render', -200, -200)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend)
	tr = trails(V, rend, 0, -200)
	glow = bloom(V, tr, 800, -200, "1")
	co = glsl(V, 'compose', 'vortex_compose.glsl', 1400, -200, ['uC0'], (glow,))
	mk(V, nullTOP, 'out1', 1600, -200, (co,))
	setp(parts, 'play', False)                                         # simulaci spouští až sc_vortex, když je scéna aktivní

# ───────────────────────── ECHOES 2.0 ─────────────────────────
def build_echoes(SH):
	E = mk(SH, baseCOMP, 'echoes', -1100, -300)
	field = glsl(E, 'field', 'echoes_field.glsl', -800, 0, ['uE0', 'uE1', 'uE2'] + ['uR%d' % i for i in range(8)] + ['uL0', 'uL1', 'uL2', 'uE3'])
	prev = field
	for i in range(5):                                               # z videa: 5× Edge TOP, alfa = 1
		prev = mk(E, edgeTOP, 'edge%d' % (i + 1), -600 + i * 130, 0, (prev,)); setp(prev, 'alphaoutputmenu', 'one')
	fb1 = trails(E, prev, 100, 0, 'fb1')                              # feedback: jas 0,9 + add
	E.op('fb1_xf').bypass = True; setp(E.op('fb1_lvl'), 'opacity', 1)
	lim = mk(E, limitTOP, 'limit', 800, 0, (fb1,)); setp(lim, 'quantpos', 'round'); setp(lim, 'posstep', .03)
	dis = mk(E, displaceTOP, 'displace', 950, 0, (fb1, lim))
	e6 = mk(E, edgeTOP, 'edge6', 1100, 0, (dis,)); setp(e6, 'alphaoutputmenu', 'one')
	fb2 = trails(E, e6, 1250, 0, 'fb2')                               # druhá ozvěna se zoomem 0,99
	lv = mk(E, levelTOP, 'out_lvl', 1950, 0, (fb2,)); setp(lv, 'contrast', 1.3); setp(lv, 'inlow', .1)
	mk(E, nullTOP, 'out1', 2100, 0, (lv,))

# ───────────────────────── HEAT 2.0 ─────────────────────────
def build_heat(SH):
	H = mk(SH, baseCOMP, 'heat', -1100, -450)
	N = HN
	start = glsl(H, 'start', 'heat_start.glsl', -800, 200, ['uH0'], fmt='rgba32float'); custom_res(start, N, N)
	zero = mk(H, constantTOP, 'zero', -800, 0)
	custom_res(zero, N, N); setp(zero, 'format', 'rgba32float')
	for n in ('colorr', 'colorg', 'colorb', 'alpha'): setp(zero, n, 0)
	fb = mk(H, feedbackTOP, 'state', -600, 0, (zero,))
	sim = glsl(H, 'sim', 'heat_sim.glsl', -400, 0, ['uH0', 'uH1', 'uH2', 'uH3', 'uR0', 'uR1', 'uR2', 'uR3', 'uL0', 'uL1', 'uL2', 'uH4'], (fb, start), 'rgba32float')
	setp(sim, 'numcolorbufs', 3)
	fb.par.top = sim
	pos = mk(H, renderselectTOP, 'pos', -200, 50); pos.par.top = sim; setp(pos, 'bufferindex', 1); setp(pos, 'format', 'rgba32float')
	col = mk(H, renderselectTOP, 'col', -200, -50); col.par.top = sim; setp(col, 'bufferindex', 2); setp(col, 'format', 'rgba16float')
	m = instmat(H, 'mat', pos, col, 0, -200)
	instgeo(H, 'geo', m, N * N, 200, -200)
	cam = mk(H, cameraCOMP, 'cam', 200, -350); setp(cam, 'projection', 'ortho'); setp(cam, 'orthowidth', 2 * 16 / 9); cam.par.tz = 5
	rend = mk(H, renderTOP, 'render', 400, -200)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend)
	glow = bloom(H, rend, 600, -200, "1")
	mk(H, nullTOP, 'out1', 1200, -200, (glow,))


# ───────────────────────── PTÁK ─────────────────────────
def build_bird(SH):
	"""KŘÍDLA (místo Ptáka): abstraktní mávající křídla v barvách termokamery, stíny rozlévající se do krajů,
	v pozadí skutečné hejno špačků z videa (Pexels 3851642)."""
	Bc = mk(SH, baseCOMP, 'bird', -1100, -600)
	vid = mk(Bc, moviefileinTOP, 'video', -900, 0)
	vid.par.file = 'media/murmuration_3851642.mp4'                    # relativně ke složce show
	setp(vid, 'playmode', 'sequential'); setp(vid, 'play', True)
	setp(vid, 'loopcrossfadeunit', 'seconds'); setp(vid, 'loopcrossfade', 1.0)
	sm = mk(Bc, resolutionTOP, 'video_sm', -700, 0, (vid,)); custom_res(sm, 960, 540)
	dk = glsl(Bc, 'dark', 'wings_dark.glsl', -500, 0, [], (sm,)); setp(dk, 'format', 'rgba8fixed')
	db = mk(Bc, blurTOP, 'dark_blur', -300, -150, (dk,)); setp(db, 'size', 24)
	fz = mk(Bc, constantTOP, 'flock_zero', -300, -300); custom_res(fz, 960, 540); setp(fz, 'format', 'rgba16float')
	for n in ('colorr', 'colorg', 'colorb'): setp(fz, n, 0)
	ffb = mk(Bc, feedbackTOP, 'flock_fb', -100, -300, (fz,))
	flock = glsl(Bc, 'flock', 'wings_flock.glsl', 100, 0, ['uF0'], (dk, db, ffb))
	ffb.par.top = flock
	setp(flock, 'vec0valuex', .9); setp(flock, 'vec0valuey', 1)
	w = glsl(Bc, 'wings', 'wings.glsl', 300, 0, ['uW0', 'uW1', 'uW2', 'uL0', 'uL1', 'uL2'], (flock,), custom_res=True)
	for n_, v_ in (('vec1valuex', 1.78), ('vec1valuey', 1), ('vec1valuew', 1), ('vec2valuew', 1)): setp(w, n_, v_)
	sz = mk(Bc, constantTOP, 'spill_zero', 300, -300); setp(sz, 'format', 'rgba16float'); res(sz)
	for n in ('colorr', 'colorg', 'colorb'): setp(sz, n, 0)
	sfb = mk(Bc, feedbackTOP, 'spill_fb', 500, -300, (sz,))
	sp = glsl(Bc, 'spill', 'wings_spill.glsl', 700, 0, ['uS0'], (sfb, w), custom_res=True)
	sfb.par.top = sp
	setp(sp, 'vec0valuex', .9); setp(sp, 'vec0valuey', .004); setp(sp, 'vec0valuew', 1.78)
	glow = bloom(Bc, sp, 900, 0, "0.7")
	mk(Bc, nullTOP, 'out1', 1500, 0, (glow,))

# ───────────────────────── KVĚT (skutečná lilie) ─────────────────────────
def build_flower(SH):
	"""KVĚT: jedna květina, která se podle beatu proměňuje v další druhy — stejná síť jako Kytice (sc_flower.py → sc_bouquet.run)"""
	build_bouquet(SH, 'flower', -1100, -750, ty=.1)

# ───────────────────────── KYTICE (květiny z bodů) ─────────────────────────
def build_bouquet(SH, name='bouquet', x=-1100, y=-900, ty=.75):
	Q = mk(SH, baseCOMP, name, x, y)
	PW, PH = 1024, 320                                                  # 327 tisíc bodů (víc přetěžovalo grafiku MacBooku Air → trhání)
	sim = glsl(Q, 'sim', 'bouquet_sim.glsl', -400, 0, ['uA0', 'uA1', 'uA2', 'uA3', 'uL0', 'uL1', 'uL2', 'uA4', 'uH0', 'uH1', 'uH2', 'uH3', 'uH4', 'uM0', 'uM1'], fmt='rgba16float')   # 16 bitů stačí, polovina přenosu
	custom_res(sim, PW, PH); setp(sim, 'numcolorbufs', 2)
	for n_, v_ in (('vec0valuey', .6), ('vec1valuex', 9), ('vec1valuew', 1), ('vec2valuez', 1), ('vec12valuex', .5), ('vec12valuey', 2)): setp(sim, n_, v_)
	for i_ in range(8, 12): setp(sim, 'vec%dvaluex' % i_, 99)        # bez ran: stáří 99 s
	setp(sim, 'vec14valuey', 1)                                           # velikost květu (režim jedné květiny)
	col = mk(Q, renderselectTOP, 'col', -200, -100); col.par.top = sim; setp(col, 'bufferindex', 1); setp(col, 'format', 'rgba16float')
	vd = textfile(Q, 'mat_vert', GL + '/bouquet_vert.glsl', -200, -300)
	pd = textfile(Q, 'mat_pixel', GL + '/bouquet_pixel.glsl', -200, -420)
	m = mk(Q, glslMAT, 'mat', 0, -300); m.par.vdat = vd; m.par.pdat = pd
	uniforms(m, ['uI0', 'uD0'])
	for n_, v_ in (('vec0valuex', 1.2), ('vec0valuey', 1280), ('vec0valuez', 720), ('vec1valuex', 3.5), ('vec1valuey', 12), ('vec1valuez', 4), ('vec1valuew', 12)): setp(m, n_, v_)
	m.seq.sampler.numBlocks = 2
	setp(m, 'sampler0name', 'sPos'); m.par.sampler0top = sim
	setp(m, 'sampler1name', 'sCol'); m.par.sampler1top = col
	additive(m)
	instgeo(Q, 'geo', m, PW * PH, 200, -300)
	tgt = mk(Q, nullCOMP, 'target', 0, -600); tgt.par.ty = ty
	cam = mk(Q, cameraCOMP, 'cam', 200, -450); setp(cam, 'viewanglemethod', 'vertfov'); setp(cam, 'fov', 42); cam.par.tz = 3.6; setp(cam, 'near', .05); setp(cam, 'far', 50)
	setp(cam, 'lookat', tgt.path)
	rend = mk(Q, renderTOP, 'render', 400, -300)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend); setp(rend, 'numcolorbufs', 3)
	# ve znacích stačí body kreslit v polovičním rozlišení (obraz se stejně rozloží na buňky) → grafika má rezervu, nic se netrhá
	half = " * (1 if op('/project1/show').par.Qstyle == 'points' else .5)"
	expr(rend, 'resolutionw', RES[0] + half); expr(rend, 'resolutionh', RES[1] + half)
	# hloubka ostrosti po vrstvách: středně a hodně rozostřené světlo se rozmaže jako celý obraz (levné, bez trhání)
	l1 = mk(Q, renderselectTOP, 'dof_mid', 400, -500); l1.par.top = rend; setp(l1, 'bufferindex', 1); setp(l1, 'format', 'rgba16float')
	l2 = mk(Q, renderselectTOP, 'dof_far', 400, -650); l2.par.top = rend; setp(l2, 'bufferindex', 2); setp(l2, 'format', 'rgba16float')
	b1 = mk(Q, blurTOP, 'dof_mid_blur', 600, -500, (l1,)); setp(b1, 'size', 6)
	b2 = mk(Q, blurTOP, 'dof_far_blur', 600, -650, (l2,)); setp(b2, 'size', 18)
	dof = mk(Q, compositeTOP, 'dof', 800, -300, (rend, b1, b2)); setp(dof, 'operand', 'add')
	gl = mk(Q, moviefileinTOP, 'glyphs', 800, -500); gl.par.file = 'media/glyphs.png'   # atlas znaků (tools/make_glyphs.py)
	asc = glsl(Q, 'ascii', 'bouquet_ascii.glsl', 1000, -300, ['uS0', 'uS1'], (dof, gl), custom_res=True)   # znaky v plném rozlišení
	for n_, v_ in (('vec0valuex', 9), ('vec0valuey', 1), ('vec0valuez', 1.6), ('vec1valuez', 1)): setp(asc, n_, v_)
	glow = bloom(Q, asc, 1200, -300, "0.7")
	mk(Q, nullTOP, 'out1', 1800, -300, (glow,))

# ───────────────────────── KYTICE (vrácená verze: bez znaků, květy se vlní jako ve větru, vlna světla na kopák) ─────────────────────────
def build_kytice(SH):
	Q = mk(SH, baseCOMP, 'bouquet', -1100, -900)
	PW, PH = 1024, 384                                                  # 393 tisíc bodů (víc přetěžovalo grafiku MacBooku Air → trhání)
	sim = glsl(Q, 'sim', 'kytice_sim.glsl', -400, 0, ['uA0', 'uA1', 'uA2', 'uA3', 'uL0', 'uL1', 'uL2'], fmt='rgba16float')
	custom_res(sim, PW, PH); setp(sim, 'numcolorbufs', 2)
	for n_, v_ in (('vec0valuey', .6), ('vec1valuex', 9), ('vec1valuew', 1), ('vec2valuez', 1)): setp(sim, n_, v_)
	col = mk(Q, renderselectTOP, 'col', -200, -100); col.par.top = sim; setp(col, 'bufferindex', 1); setp(col, 'format', 'rgba16float')
	vd = textfile(Q, 'mat_vert', GL + '/bouquet_vert.glsl', -200, -300)
	pd = textfile(Q, 'mat_pixel', GL + '/bouquet_pixel.glsl', -200, -420)
	m = mk(Q, glslMAT, 'mat', 0, -300); m.par.vdat = vd; m.par.pdat = pd
	uniforms(m, ['uI0', 'uD0'])
	for n_, v_ in (('vec0valuex', 1.2), ('vec0valuey', 1280), ('vec0valuez', 720), ('vec1valuex', 3.5), ('vec1valuey', 12), ('vec1valuez', 4), ('vec1valuew', 12)): setp(m, n_, v_)
	m.seq.sampler.numBlocks = 2
	setp(m, 'sampler0name', 'sPos'); m.par.sampler0top = sim
	setp(m, 'sampler1name', 'sCol'); m.par.sampler1top = col
	additive(m)
	instgeo(Q, 'geo', m, PW * PH, 200, -300)
	tgt = mk(Q, nullCOMP, 'target', 0, -600); tgt.par.ty = .55
	cam = mk(Q, cameraCOMP, 'cam', 200, -450); setp(cam, 'viewanglemethod', 'vertfov'); setp(cam, 'fov', 42); cam.par.tz = 3.6; setp(cam, 'near', .05); setp(cam, 'far', 50)
	setp(cam, 'lookat', tgt.path)
	rend = mk(Q, renderTOP, 'render', 400, -300)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend); setp(rend, 'numcolorbufs', 3)
	half = " * (1 if op('/project1/show').par.Qstyle == 'points' else .5)"     # ve znacích stačí poloviční rozlišení bodů
	expr(rend, 'resolutionw', RES[0] + half); expr(rend, 'resolutionh', RES[1] + half)
	# hloubka ostrosti po vrstvách: středně a hodně rozostřené světlo se rozmaže jako celý obraz (levné, bez trhání)
	l1 = mk(Q, renderselectTOP, 'dof_mid', 400, -500); l1.par.top = rend; setp(l1, 'bufferindex', 1); setp(l1, 'format', 'rgba16float')
	l2 = mk(Q, renderselectTOP, 'dof_far', 400, -650); l2.par.top = rend; setp(l2, 'bufferindex', 2); setp(l2, 'format', 'rgba16float')
	b1 = mk(Q, blurTOP, 'dof_mid_blur', 600, -500, (l1,)); setp(b1, 'size', 6)
	b2 = mk(Q, blurTOP, 'dof_far_blur', 600, -650, (l2,)); setp(b2, 'size', 18)
	dof = mk(Q, compositeTOP, 'dof', 800, -300, (rend, b1, b2)); setp(dof, 'operand', 'add')
	# znaky (ASCII / písmena) jako v Květu — přepíná záložka Kytice → Styl; ve stylu Body se obraz nemění
	gl = mk(Q, moviefileinTOP, 'glyphs', 800, -500); gl.par.file = 'media/glyphs.png'
	asc = glsl(Q, 'ascii', 'bouquet_ascii.glsl', 1000, -300, ['uS0', 'uS1'], (dof, gl), custom_res=True)
	for n_, v_ in (('vec0valuex', 9), ('vec0valuey', 0), ('vec0valuez', 1.6), ('vec1valuez', 1)): setp(asc, n_, v_)
	glow = bloom(Q, asc, 1200, -300, "0.7")
	mk(Q, nullTOP, 'out1', 1800, -300, (glow,))

# ───────────────────────── OHŇOSTROJ ─────────────────────────
def build_fireworks(SH):
	Fw = mk(SH, baseCOMP, 'fireworks', -1100, -1050)
	# parametry 16 rachejtlí jako textura 16×2 (plní ji sc_fireworks.shell_array)
	cb = mk(Fw, textDAT, 'shells_cb', -900, 200)
	cb.text = """# parametry rachejtlí z modulu scény → textura 16×2 (rgba32float)
def onCook(scriptOp):
	scriptOp.copyNumpyArray(op('/project1/show/sc_fireworks').module.shell_array())
	return
"""
	sh = mk(Fw, scriptTOP, 'shells', -700, 200); sh.par.callbacks = cb; setp(sh, 'format', 'rgba32float')
	sim = glsl(Fw, 'sim', 'fw_sim.glsl', -500, 0, ['uF0', 'uF1'], (sh,), fmt='rgba16float')
	custom_res(sim, 512, 128); setp(sim, 'numcolorbufs', 2)               # 65 tisíc jisker (16 rachejtlí × 4 096)
	setp(sim, 'vec0valuey', .32); setp(sim, 'vec1valuex', 1); setp(sim, 'vec1valuey', 1); setp(sim, 'vec1valuez', 1)
	col = mk(Fw, renderselectTOP, 'col', -300, -100); col.par.top = sim; setp(col, 'bufferindex', 1); setp(col, 'format', 'rgba16float')
	m = instmat(Fw, 'mat', sim, col, -100, -250)
	instgeo(Fw, 'geo', m, 512 * 128, 100, -250)
	cam = mk(Fw, cameraCOMP, 'cam', 100, -400); setp(cam, 'projection', 'ortho'); setp(cam, 'orthowidth', 2 * 16 / 9); cam.par.tz = 5
	rend = mk(Fw, renderTOP, 'render', 300, -250)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend)
	z = mk(Fw, constantTOP, 'trail_zero', 300, -450); setp(z, 'format', 'rgba16float'); res(z)
	for n in ('colorr', 'colorg', 'colorb'): setp(z, n, 0)
	tfb = mk(Fw, feedbackTOP, 'trail_fb', 500, -450, (z,))
	tr = glsl(Fw, 'trail', 'fw_trail.glsl', 600, -250, ['uT0'], (tfb, rend), custom_res=True)
	tfb.par.top = tr; setp(tr, 'vec0valuex', .9)
	fin = glsl(Fw, 'final', 'fw_final.glsl', 800, -250, ['uP0', 'uP1'], (tr, sh), custom_res=True)
	setp(fin, 'vec0valuew', 1.78); setp(fin, 'vec1valuew', 1)
	glow = bloom(Fw, fin, 1000, -250, "0.9")
	mk(Fw, nullTOP, 'out1', 1600, -250, (glow,))

# ───────────────────────── LOTOSY (koláž: kulaté okno, duhová zeď, lampiony, lotosy) ─────────────────────────
def build_lotus(SH):
	L = mk(SH, baseCOMP, 'lotus', -1100, -1200)
	g = glsl(L, 'scene', 'lotus.glsl', 0, 0, ['uO0', 'uO1', 'uO2'], custom_res=True)
	for n_, v_ in (('vec0valuey', .5), ('vec0valuez', .5), ('vec0valuew', 1.78), ('vec2valuex', 1)): setp(g, n_, v_)
	glow = bloom(L, g, 200, 0, "0.35")
	mk(L, nullTOP, 'out1', 800, 0, (glow,))

# ───────────────────────── HVĚZDY (tunel z kopií 3D objektu media/stars.obj) ─────────────────────────
def build_stars(SH):
	"""HVĚZDY: objekt stars.obj v původní poloze jako tekutý kov, přelévá se jako lávová lampa (sc_stars.py)"""
	St = mk(SH, baseCOMP, 'stars', -1100, -1350)
	vd = textfile(St, 'mat_vert', GL + '/stars_vert.glsl', -400, -100)
	pd = textfile(St, 'mat_pixel', GL + '/stars_pixel.glsl', -400, -220)
	m = mk(St, glslMAT, 'mat', -200, -100); m.par.vdat = vd; m.par.pdat = pd
	uniforms(m, ['uX0', 'uX1', 'uM0'])
	for n_, v_ in (('vec0valuey', .15), ('vec1valuex', .32)): setp(m, n_, v_)
	setp(m, 'cullface', 'neither')
	g = mk(St, geometryCOMP, 'geo', 0, -100)
	for c in list(g.children): c.destroy()
	f = g.create(fileinSOP, 'obj'); f.par.file = 'media/stars.obj'   # relativně → funguje i v jiné složce / na jiném počítači; f.render = f.display = True
	g.par.material = m
	cam = mk(St, cameraCOMP, 'cam', 0, -250); setp(cam, 'viewanglemethod', 'horzfov'); setp(cam, 'fov', 75); cam.par.tz = 10.5
	setp(cam, 'near', .1); setp(cam, 'far', 100)
	rend = mk(St, renderTOP, 'render', 200, -100)
	rend.par.camera = cam.path; rend.par.geometry = 'geo'
	res(rend, 'rgba16float'); black_bg(rend); setp(rend, 'antialias', 'aa4x')
	glow = bloom(St, rend, 400, -100, "0.25")
	mk(St, nullTOP, 'out1', 1000, -100, (glow,))
