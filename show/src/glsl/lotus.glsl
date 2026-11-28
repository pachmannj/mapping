// LOTOSY — koláž ve stylu videa: kulaté okno (moon gate) s duhovým lemem, za ním třpytivá duhová zeď, zeleň a zábradlí,
// plovoucí lampiony, velký zlatý lampion, dva lotosy, které rozkvétají s hudbou, a list leknínu. Všechno je ze shaderu.
uniform vec4 uO0;   // čas, rozkvět lotosu 1, rozkvět lotosu 2, poměr stran
uniform vec4 uO1;   // fáze lampionů (hudební čas), třpyt zdi (výšky), záře (kopák), kývání velkého lampionu
uniform vec4 uO2;   // jas, posun duhy, -, -
out vec4 fragColor;

float h1(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	float a = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5), b = fract(sin(dot(i + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5);
	float c = fract(sin(dot(i + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), d = fract(sin(dot(i + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5);
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y); }
vec3 hue(float h) { return clamp(abs(mod(h * 6. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.); }
float sdBox(vec2 p, vec2 b, float r) { vec2 d = abs(p) - b + r; return length(max(d, 0.)) + min(max(d.x, d.y), 0.) - r; }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
void over(inout vec3 c, vec3 col, float a) { c = mix(c, col, clamp(a, 0., 1.)); }

// okvětní lístek lotosu: protáhlá kapka (špička nahoře), q v souřadnicích lístku
float petal(vec2 q, float w, float h) {
	q.y /= h; q.x /= w * (1.15 - .32 * smoothstep(.3, 1.05, q.y));  // široký oblý lístek, jen lehce špičatý
	return length(q - vec2(0., .46)) - .54;
}
// lotos: střed c, velikost s, rozkvět o (0 poupě → 1 rozvitý)
void lotus(inout vec3 col, vec2 p, vec2 c, float s, float o, float glow) {
	vec2 q = (p - c) / s;
	// zadní řada (5 lístků) → přední řada (4) → nejbližší (2), čím rozvitější, tím víc se rozevřou do stran
	for (int row = 0; row < 3; row++) {
		float fr = float(row);
		float n = row == 0 ? 5. : (row == 1 ? 4. : 2.);
		for (int i = 0; i < 5; i++) {
			if (float(i) >= n) break;
			float k = (float(i) - (n - 1.) * .5) / max(n - 1., 1.);   // −0,5 … 0,5
			float ang = k * mix(.4, 2.3 - fr * .45, o);            // rozevření do stran
			vec2 pq = rot(ang) * (q - vec2(k * .12 * o, -.05 - fr * .06));
			float h = mix(1.0, .85 + fr * .05, o) * (1. - fr * .12), w = mix(.48, .66, o) * (1. - fr * .08);
			float d = petal(pq, w, h);
			float a = smoothstep(.02, -.02, d);
			if (a <= 0.) continue;
			float v = clamp(pq.y / h, 0., 1.);
			vec3 pc = mix(vec3(1., .78, .85), vec3(.95, .18, .5), smoothstep(.0, .55, v) * (.75 + .25 * abs(pq.x / w)));   // sytě růžový, světlý jen u báze
			pc *= .75 + .25 * fr + .15 * smoothstep(.0, -.08, d);            // přední řady světlejší, lem jemně tmavší
			pc += vec3(.25, .05, .12) * pow(1. - abs(pq.x / (w * .9)), 6.) * .4; // žilka uprostřed
			over(col, pc * (1. + glow * .35), a);
		}
		// semeník (žlutý) mezi zadní a přední řadou, vidět, když je lotos rozvitý
		if (row == 0) {
			float sd = length((q - vec2(0., .34)) / vec2(.3, .13)) - 1.;
			over(col, vec3(1., .82, .25) * (1. + glow * .5), smoothstep(.05, -.05, sd) * smoothstep(.3, .7, o));
		}
	}
}

void main() {
	float asp = max(uO0.w, .1), t = uO0.x;
	vec2 uv = vUV.st, p = (uv - .5) * vec2(asp, 1.) * 2.;     // výška obrazu = 2
	vec3 col = vec3(.02, .02, .03);
	vec2 gc = vec2(-.15, .05); float R = 1.05;
	float rg = length(p - gc);
	// ZA OKNEM: třpytivá duhová zeď (vodorovné jiskřivé pruhy) + zeleň a zábradlí
	if (rg < R) {
		float stripe = fract(p.y * 34. + n2(p * vec2(2., 30.)) * .6);
		float glitter = step(.75, n2(p * vec2(160., 90.) + floor(t * 6.))) * (.4 + uO1.y);
		vec3 iri = mix(vec3(.86, .78, .95), hue(p.x * .35 + p.y * .6 + uO2.y + t * .02) * .5 + .55, .45);
		vec3 wall = iri * (.75 + .25 * stripe) + glitter * .35;
		col = wall;
		// zeleň (keře) dole
		float bush = n2(p * 5.) * .6 + n2(p * 13.) * .4;
		float gmask = smoothstep(-.15 + bush * .35, -.35 + bush * .3, p.y);
		col = mix(col, vec3(.12, .3, .1) * (.5 + bush) + vec3(.4, .2, .3) * step(.82, n2(p * 30.)) * .5, gmask);
		// zábradlí
		float rail = step(abs(p.y + .55), .025) + step(abs(p.y + .9), .03);
		float post = step(abs(fract((p.x + 2.) * 2.2) - .5), .04) * step(-.95, p.y) * step(p.y, -.5);
		over(col, vec3(.08, .08, .1), max(rail, post));
	}
	// RÁM OKNA: tmavý prstenec s duhovým lemem
	float ring = abs(rg - R - .06) - .06;
	over(col, vec3(.13, .13, .15) + hue(atan(p.y - gc.y, p.x - gc.x) * .3 + t * .05) * .25 * smoothstep(.02, 0., abs(rg - R)), smoothstep(.01, -.01, ring));
	// LAMPIONY: malé oranžové stoupají (rychlost podle tempa), mihotají se
	for (int i = 0; i < 34; i++) {
		float fi = float(i);
		float x = (h1(fi * 3.1) * 2. - 1.) * asp * 1.1;
		float y = fract(h1(fi * 7.7) + uO1.x * (.04 + h1(fi) * .05)) * 2.6 - 1.3;
		float sz = .018 + h1(fi * 5.3) * .03;
		vec2 lq = p - vec2(x + sin(uO1.x * .7 + fi) * .03, y);
		float d = sdBox(lq, vec2(sz * .75, sz), sz * .5);
		float fl = .8 + .2 * sin(t * 9. + fi * 3.) + uO1.z * .4;
		vec3 lc = mix(vec3(1., .55, .2), vec3(1., .85, .5), h1(fi * 11.));
		over(col, lc * fl, smoothstep(.006, -.006, d));
		col += lc * exp(-max(d, 0.) / (sz * 1.2)) * .25 * fl;                  // záře kolem
	}
	// VELKÝ ZLATÝ LAMPION vpravo nahoře, kývá se
	vec2 bq = rot(uO1.w * .15) * (p - vec2(asp * .82, 1.15)) + vec2(0., .38);
	float bd = sdBox(bq, vec2(.17, .25), .12);
	float ribs = .7 + .3 * smoothstep(.0, .015, abs(fract(bq.x * 9.) - .5) - .35);
	over(col, vec3(1., .72, .15) * ribs * (1. + uO1.z * .5) + vec3(.6, .2, 0.) * step(abs(bq.y), .02), smoothstep(.01, -.01, bd));
	over(col, vec3(.5, .1, .05), smoothstep(.01, -.01, sdBox(bq - vec2(0., .27), vec2(.08, .025), .01)) + smoothstep(.01, -.01, sdBox(bq + vec2(0., .27), vec2(.08, .025), .01)));
	col += vec3(1., .6, .15) * exp(-max(bd, 0.) * 9.) * .25 * (1. + uO1.z);
	// LIST LEKNÍNU dole vpravo
	vec2 lp = (p - vec2(.65, -1.02)) / vec2(.75, .28);
	float ld = length(lp) - 1.;
	float vein = smoothstep(.04, 0., abs(fract(atan(lp.y, lp.x) * 2.5) - .5) * length(lp));
	over(col, mix(vec3(.35, .75, .15), vec3(.55, .9, .3), vein * .5) * (.8 + .2 * n2(lp * 4.)), smoothstep(.02, -.02, ld));
	// STONEK a LOTOSY
	over(col, vec3(.4, .65, .2), smoothstep(.012, 0., abs(p.x - .78 - sin(p.y * 1.3) * .04)) * step(-1.1, p.y) * step(p.y, .2));
	lotus(col, p, vec2(.8, .15), .72, uO0.z, uO1.z);
	lotus(col, p, vec2(.0, -.72), .7, uO0.y, uO1.z);
	fragColor = TDOutputSwizzle(vec4(col * uO2.x, 1.));
}
