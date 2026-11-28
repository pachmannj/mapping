// OHŇOSTROJ — jiskry bez simulace: poloha každé jiskry se spočítá přesně ze vzorce (let s odporem vzduchu a gravitací)
// z parametrů své rachejtle, takže nic neakumuluje chybu a výkon je stálý. Každý pixel = jedna jiskra.
// Řádky textury jsou rozdělené mezi 16 rachejtlí; jejich parametry posílá sc_fireworks.py jako texturu 16×2 (vstup 0):
//   řádek 0: x odpalu, výška výbuchu, stáří (s, < 0 = neaktivní), doba stoupání (s)
//   řádek 1: odstín, velikost (rychlost jisker), druh (0 pivoňka, 1 vrba, 2 prstenec, 3 praskavá, 4 fontána zespodu), jas
// Výstup 0 = poloha (x, y, 0, velikost), výstup 1 = barva (rgb, jas)
uniform vec4 uF0;   // čas, gravitace, třpyt (hi-haty), -
uniform vec4 uF1;   // velikost jisker, celkový jas, sytost barev, -
layout(location = 0) out vec4 oPos;
layout(location = 1) out vec4 oCol;

float pcg(uint v) {
	uint st = v * 747796405u + 2891336453u;
	uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u;
	return float((w >> 22u) ^ w) / 4294967295.;
}
vec3 hsv(float h, float s, float v) { return v * mix(vec3(1.), clamp(abs(mod(h * 6. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.), s); }
void hide() { oPos = vec4(0., 0., 0., 0.); oCol = vec4(0.); }

void main() {
	ivec2 ip = ivec2(gl_FragCoord.xy);
	vec2 res = uTDOutputInfo.res.zw;
	float rowsPer = res.y / 16.;
	int si = int(floor(float(ip.y) / rowsPer));
	vec4 A = texelFetch(sTD2DInputs[0], ivec2(si, 0), 0), B = texelFetch(sTD2DInputs[0], ivec2(si, 1), 0);
	float age = A.z, rise = max(A.w, .05);
	if (age < 0.) { hide(); return; }
	uint ui = uint(ip.y) * uint(res.x) + uint(ip.x);
	float r1 = pcg(ui * 4u), r2 = pcg(ui * 4u + 1u), r3 = pcg(ui * 4u + 2u), r4 = pcg(ui * 4u + 3u);
	float g = uF0.y;
	vec2 burst = A.xy;
	vec3 col; float a, sz = 1.;
	if (age < rise) {                                    // RAKETA: hlava + jiskřivá stopa za ní
		if (r2 > .06) { hide(); return; }                // na raketu stačí malá část bodů
		float tt = age - r1 * .45;                        // bod stopy = kde raketa byla před chvílí
		if (tt < 0.) { hide(); return; }
		float s = tt / rise, e = 1. - pow(1. - s, 2.2);
		vec2 p = vec2(burst.x + sin(s * 3. + float(si)) * .015, mix(-1.15, burst.y, e));
		p += (vec2(r3, r4) - .5) * .02 * r1;
		col = mix(vec3(1., .95, .8), vec3(1., .55, .2), r1);
		a = pow(1. - r1, 3.) * .3;
		oPos = vec4(p, 0., uF1.x * (1.3 - r1));
		oCol = vec4(col, a * uF1.y);
		return;
	}
	float ta = age - rise;
	float hue = B.x, size = B.y, type = B.z, bright = B.w;
	if (type > 3.5) {                                    // FONTÁNA zespodu: jiskry chrlí nahoru v úzkém kuželu ~1 s
		float te = r3 * 1.1, t2 = ta - te;
		if (t2 < 0. || t2 > .9) { hide(); return; }
		float an = 1.5708 + (r1 - .5) * .35;
		vec2 v = vec2(cos(an), sin(an)) * size * (1.6 + r2 * .6);
		vec2 p = vec2(burst.x, -1.05) + v * t2 - vec2(0., .9 * t2 * t2);
		float tl = r4 * r4 * .07;                        // část bodů tvoří ocas za jiskrou
		p -= v * tl;
		col = mix(vec3(1., .95, .8), hsv(hue, .6 * uF1.z, 1.), smoothstep(0., .5, t2));
		a = (1. - t2 / .9) * bright * .6 * (1. - r4 * .7);
		oPos = vec4(p, 0., uF1.x * .9); oCol = vec4(col, a * uF1.y); return;
	}
	// směr jiskry: koule promítnutá do obrazu (prstenec = elipsa)
	// ~110 paprsků na výbuch: body sdílejí směr svého paprsku → ostré dlouhé paprsky jako na videu
	float ray = floor(r1 * 110.), sd = float(si) * 17.13;
	float z = fract(sin(ray * 12.9898 + sd) * 43758.55) * 2. - 1., ph = fract(sin(ray * 78.233 + sd) * 24634.63) * 6.2832;
	vec2 dir = sqrt(1. - z * z) * vec2(cos(ph), sin(ph)) * (.85 + .15 * z);
	if (type > 1.5 && type < 2.5) dir = vec2(cos(ph), sin(ph) * .4);
	float k = type > .5 && type < 1.5 ? 1.0 : 1.7;      // odpor vzduchu (vrba plachtí dlouho)
	float gg = type > .5 && type < 1.5 ? g * 1.6 : g;
	// každá jiskra je paprsek: body jsou rozložené i kousek do minulosti její dráhy → paprskovité stopy jako ve videu
	float tail = pow(r4, 1.15) * .38;                   // dlouhý paprsek za hlavou jiskry
	float tt = max(ta - tail, 0.);
	float v0 = size * 3.1 * (.9 + .2 * fract(sin(ray * 3.1 + sd) * 911.7));
	float ek = exp(-k * tt);
	vec2 p = burst + dir * v0 * (1. - ek) / k;
	p.y -= gg * (tt / k - (1. - ek) / (k * k));
	float L = (type > .5 && type < 1.5 ? 3.6 : 2.2) * (.8 + .4 * fract(r3 * 13.1));   // životnost jiskry
	if (ta > L) { hide(); return; }
	float fade = 1. - smoothstep(L * .5, L, ta);
	// barva: bílý záblesk → barva rachejtle → oranžovočervené dohasínání
	vec3 c0 = type > .5 && type < 1.5 ? vec3(1., .72, .3) : hsv(hue + (r1 - .5) * .06, .78 * uF1.z, 1.);
	col = mix(vec3(1., .97, .85), c0, smoothstep(0., .22, ta) * (.35 + .65 * r4));   // hlava paprsku zlatobílá, konec v barvě
	col = mix(col, vec3(1., .32, .08), smoothstep(L * .45, L, ta) * .75);
	a = fade * bright * .55 * (1. + .8 * exp(-ta * 10.)) * (.6 + .4 * smoothstep(.0, .5, ta)) * (1. - r4 * .55);
	if (type > 2.5) a *= ta > L * .45 ? step(.55, fract(sin(ta * 37. + r1 * 91.) * 43.7)) * 2.2 : 1.;   // praskání
	a *= 1. + uF0.z * step(.75, fract(sin(floor(uF0.x * 24.) + r2 * 77.) * 43.7)) * step(.6, ta) * 1.5;  // třpyt na hi-haty
	sz = uF1.x * (1. + exp(-ta * 5.) * 1.2) * (1. - r4 * .5);
	oPos = vec4(p, 0., sz);
	oCol = vec4(col, max(a, 0.) * uF1.y);
}
