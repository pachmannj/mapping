// OHŇOSTROJ — kouř nasvícený výbuchy, neonová spirála a duhový rozklad barev (na dropu)
// vstup 0 = jiskry se stopami, vstup 1 = parametry rachejtlí (16×2, viz fw_sim.glsl)
uniform vec4 uP0;   // čas, síla spirály (0–1), duhový rozklad, poměr stran
uniform vec4 uP1;   // střed spirály x, y, otáčení spirály, hustota kouře
out vec4 fragColor;

vec3 hsv(float h, float s, float v) { return v * mix(vec3(1.), clamp(abs(mod(h * 6. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.), s); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	float a = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5), b = fract(sin(dot(i + vec2(1., 0.), vec2(127.1, 311.7))) * 43758.5);
	float c = fract(sin(dot(i + vec2(0., 1.), vec2(127.1, 311.7))) * 43758.5), d = fract(sin(dot(i + vec2(1., 1.), vec2(127.1, 311.7))) * 43758.5);
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y); }
float fbm(vec2 p) { float s = 0., w = .5; for (int i = 0; i < 5; i++) { s += n2(p) * w; p *= 2.03; w *= .5; } return s; }

void main() {
	vec2 uv = vUV.st;
	float asp = max(uP0.w, .1), t = uP0.x;
	vec2 q = (uv - .5) * vec2(asp, 1.) * 2.;            // stejné souřadnice jako jiskry (výška obrazu = 2)
	// duhový rozklad: červená a modrá posunuté od středu
	vec2 cd = (uv - .5) * uP0.z;
	vec3 col = vec3(texture(sTD2DInputs[0], uv + cd).r, texture(sTD2DInputs[0], uv).g, texture(sTD2DInputs[0], uv - cd).b);
	// kouř: šumové mraky, které rozsvítí každý výbuch barvou své rachejtle
	float sm = fbm(q * 1.3 + vec2(t * .03, t * .05)) * fbm(q * .6 - vec2(t * .02, 0.));
	vec3 light = vec3(0.);
	for (int i = 0; i < 16; i++) {
		vec4 A = texelFetch(sTD2DInputs[1], ivec2(i, 0), 0), B = texelFetch(sTD2DInputs[1], ivec2(i, 1), 0);
		float ta = A.z - A.w;
		if (A.z < 0. || ta < 0.) continue;
		float d = length(q - A.xy);
		float r = .35 + B.y * .9;
		vec3 c = B.z > .5 && B.z < 1.5 ? vec3(1., .7, .3) : hsv(B.x, .65, 1.);
		light += c * exp(-d * d / (r * r)) * exp(-ta * 1.1) * (1. + 1.5 * exp(-ta * 8.)) * B.w;
	}
	col += light * (sm * sm * 1.4 + .04) * uP1.w * .45 + vec3(.02, .03, .07) * smoothstep(.2, -1., q.y) * sm * uP1.w;
	// neonová spirála (logaritmická, 9 ramen), barva od fialové po tyrkysovou, na dropu
	if (uP0.y > .002) {
		vec2 s = q - uP1.xy;
		float r = length(s), an = atan(s.y, s.x);
		float f = fract(an / 6.2832 * 7. + log(max(r, .02)) * 1.4 - uP1.z);
		float d = abs(f - .5) * r * 6.;
		float line = (1. - smoothstep(.12, .2 + r * .05, d)) * smoothstep(.05, .35, r) * smoothstep(2.6, 1.2, r);
		// pásy jsou široké neonové stuhy (smoothstep .12–.2)
		vec3 sc = mix(vec3(.6, .2, 1.), vec3(.1, .95, 1.), .5 + .5 * sin(an * 2. + t));
		// spirála má vlastní jemný duhový lem
		// „rozbité“ obdélníky (glitch) podél pásů
		vec2 cell = floor(uv * vec2(48., 64.));
		float gb = step(.86, fract(sin(dot(cell, vec2(12.9, 78.2)) + floor(t * 8.)) * 43758.5)) * (1. - smoothstep(.0, .45, d));
		col += sc * gb * uP0.y * .5;
		col += sc * line * uP0.y * 1.1 + vec3(1., .2, .6) * (1. - smoothstep(.0, .09 + r * .03, d)) * uP0.y * .15 * smoothstep(.05, .35, r);
	}
	fragColor = TDOutputSwizzle(vec4(max(col, 0.), 1.));
}
