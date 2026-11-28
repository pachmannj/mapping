// HVĚZDY — aditivní neonová barva s mlhou do hloubky
in Vertex { vec3 col; float fog; } iV;
layout(location = 0) out vec4 fragColor[TD_NUM_COLOR_BUFFERS];
void main() { fragColor[0] = TDOutputSwizzle(vec4(iV.col * iV.fog * .12, 1.)); }
