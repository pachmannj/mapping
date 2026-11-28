// HVĚZDY — tekutý kov (chrom / stříbro): barva je jen odraz studiového prostředí (tmavá podlaha, světlá obloha,
// dvě světelné plochy a pruhové okno), Fresnel na hranách. Kopák rozjasní světla.
uniform vec4 uM0;   // jas světel (kopák), teplota kovu (0 stříbro → 1 lehce zlatavé), -, -
in Vertex { vec3 wp; vec3 wn; vec3 cam; } iV;
layout(location = 0) out vec4 fragColor[TD_NUM_COLOR_BUFFERS];

vec3 env(vec3 r) {
	float y = r.y;
	vec3 c = mix(vec3(.015), vec3(.08, .085, .09), smoothstep(-.4, .0, y));       // tmavá podlaha → horizont
	c = mix(c, vec3(.75, .78, .82), smoothstep(-.1, .8, y));                       // světlá obloha
	float b1 = smoothstep(.93, .975, dot(r, normalize(vec3(.6, .55, .55))));      // softbox vpravo nahoře
	float b2 = smoothstep(.95, .985, dot(r, normalize(vec3(-.75, .25, .4))));      // softbox vlevo
	float strip = smoothstep(.04, .0, abs(r.y - .25)) * smoothstep(.2, .6, -r.z);  // pruhové okno vzadu
	return c + (b1 * 3.2 + b2 * 2.2 + strip * 1.2) * (1. + uM0.x);
}
void main() {
	vec3 v = normalize(iV.cam - iV.wp), n = normalize(iV.wn);
	if (dot(n, v) < 0.) n = -n;                          // tenké pásy jsou vidět z obou stran
	vec3 r = reflect(-v, n);
	float fres = .6 + .4 * pow(1. - max(dot(n, v), 0.), 5.);
	vec3 tint = mix(vec3(.92, .94, .97), vec3(1., .86, .62), uM0.y);
	vec3 c = env(r) * tint * fres;
	fragColor[0] = TDOutputSwizzle(vec4(c, 1.));
}
