// OHŇOSTROJ — dlouhá expozice: předchozí snímek pomalu bledne a klesá dolů (stopy jisker se protáhnou jako na fotce)
// vstup 0 = předchozí snímek (Feedback TOP), vstup 1 = vykreslené jiskry
uniform vec4 uT0;   // útlum stop, pokles za snímek, -, -
out vec4 fragColor;
void main() {
	vec2 uv = vUV.st;
	vec3 prev = texture(sTD2DInputs[0], uv + vec2(0., uT0.y)).rgb * clamp(uT0.x, 0., .985);
	vec3 cur = texture(sTD2DInputs[1], uv).rgb;
	fragColor = vec4(max(cur, prev) + cur * .3, 1.);
}
