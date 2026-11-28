// HVĚZDY — tunel z kopií 3D objektu (media/stars.obj): kopie stojí v kruzích po 6 a v řadách do hloubky, celý tunel
// pluje ke kameře (rychlost podle tempa). Každá kopie poslouchá jedno frekvenční pásmo: podle něj září a vlní se
// (vlna běží po objektu), kopák všechny nafoukne. Barvy neonové, každý kruh jiný odstín.
uniform vec4 uX0;   // čas, posun tunelu, otáčení, počet řad
uniform vec4 uX1;   // nafouknutí (kopák), síla vlnění, odstín, jas
uniform vec4 uL0; uniform vec4 uL1; uniform vec4 uL2;
out Vertex { vec3 col; float fog; } oV;

float band(float i) {
	i = clamp(i, 0., 11.);
	vec4 v = i < 3.5 ? uL0 : (i < 7.5 ? uL1 : uL2);
	float j = mod(i, 4.);
	return j < .5 ? v.x : (j < 1.5 ? v.y : (j < 2.5 ? v.z : v.w));
}
vec3 hsv(float h, float s, float v) { return v * mix(vec3(1.), clamp(abs(mod(h * 6. + vec3(0., 4., 2.), 6.) - 3.) - 1., 0., 1.), s); }

void main() {
	float fi = float(TDInstanceID());
	vec3 p = TDPos(), nm = TDNormal();
	float ring = mod(fi, 6.), row = floor(fi / 6.);
	float b = band(mod(fi * 5., 12.));
	// vlna běží po objektu, síla podle pásma
	p += nm * sin(p.x * 2.4 - uX0.x * 4. + fi * .7) * uX1.y * (.04 + b * .22);
	p *= 1. + uX1.x * (.12 + b * .15);
	// rozestavení: kruh 6 kopií kolem osy, řady do hloubky, tunel pluje ke kameře
	float ang = ring * 1.0472 + row * .42 + uX0.z;
	float c = cos(ang), s = sin(ang);
	vec2 xy = mat2(c, -s, s, c) * p.xy * .2 + mat2(c, -s, s, c) * vec2(1.3, 0.);   // objekt je 10 jednotek široký → zmenšit
	float L = max(uX0.w, 1.) * 3.;
	float z = -mod(row * 3. - uX0.y, L) + 1.5;
	vec4 wp = TDDeform(vec3(xy, p.z * .1 + z));
	gl_Position = TDWorldToProj(wp);
	oV.fog = smoothstep(-L + 1.5, -L * .45, z) * smoothstep(.5, -2., z);   // nejbližší kopie plynule mizí
	oV.col = hsv(uX1.z + ring * .07 + row * .045, .8, 1.) * (.2 + b * 1.4) * uX1.w;
}
