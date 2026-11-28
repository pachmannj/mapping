// HVĚZDY — 3D objekt (media/stars.obj) v původní poloze jako tekutý kov: povrch se pomalu přelévá jako vosk v lávové
// lampě (nízkofrekvenční 3D proudění, boule stoupají nahoru, kov stéká a odkapává dolů). Normály se přepočítají
// z gradientu deformace, aby odlesky kovu sledovaly tvar. Hudba mění rychlost a sílu přelévání a kopák „nadechne“ kov.
uniform vec4 uX0;   // čas proudění, síla přelévání, stékání dolů, nadechnutí (kopák)
uniform vec4 uX1;   // měřítko boulí, -, -, -
out Vertex { vec3 wp; vec3 wn; vec3 cam; } oV;

vec3 n3(vec3 p) {                                      // hladké vektorové pole (součet sinů)
	return vec3(sin(p.y * 1.3 + sin(p.z * .9 + p.x * .7)), sin(p.z * 1.1 + sin(p.x * 1.2 + p.y * .5)), sin(p.x * 1.0 + sin(p.y * 1.4 - p.z * .6)));
}
float field(vec3 p) {                                  // lávová lampa: boule stoupají (pole se posouvá nahoru)
	float t = uX0.x;
	vec3 q = p * uX1.x + vec3(0., -t * .35, t * .05);
	vec3 w = n3(q * .8 + vec3(t * .07));
	return dot(n3(q + w * .9), vec3(.45)) + .25 * sin(length(p.xy) * 1.2 - t * .6);
}
void main() {
	vec3 p = TDPos(), n = normalize(TDNormal());
	float f = field(p);
	float e = .08;
	vec3 g = vec3(field(p + vec3(e, 0., 0.)) - f, field(p + vec3(0., e, 0.)) - f, field(p + vec3(0., 0., e)) - f) / e;
	float amp = uX0.y * (1. + uX0.w * .6);
	vec3 d = n * f * amp;
	d.y -= uX0.z * pow(max(f, 0.), 2.) * .9;                 // kov stéká: kladné boule se protahují dolů
	vec3 pp = p + d;
	vec3 nn = normalize(n - (g - n * dot(g, n)) * amp * 1.4);   // normála podle sklonu deformace
	vec4 wp = TDDeform(pp);
	oV.wp = wp.xyz;
	oV.wn = normalize(TDDeformNorm(nn));
	oV.cam = uTDMats[TDCameraIndex()].camInverse[3].xyz;   // poloha kamery pro odrazy
	gl_Position = TDWorldToProj(wp);
}
