#[compute]
#version 450
// The charge on the three loops: a thin sheet of magnetised charge, 512 cells round x 12 across per loop
// (em/SPEC.md; a port of em/prototype.html). One work group = one row across. `pc.mode` picks the pass.
layout(local_size_x = 12, local_size_y = 1, local_size_z = 1) in;
const int NS = 512, NW = 12, NL = 3, SEC = 32;
const float DT = 1.0 / 120.0;
struct Loop { vec4 e1; vec4 n; vec4 p; vec4 link; };       // e1.xyz R; n.xyz W; p: load, kick, washer, link cell a
struct Blob { ivec4 at; vec4 g; };                          // loop, i, -, -; j, amount, sigS, sigW (0 = full width)
layout(set = 0, binding = 0, std430) buffer Q { float q[]; };        // 3*512*12
layout(set = 0, binding = 1, std430) buffer U { float u[]; };
layout(set = 0, binding = 2, std430) buffer V { float v[]; };        // 3*512*13
layout(set = 0, binding = 3, std430) buffer D { float d[]; };        // q[i+1]-q[i], for the smoothing
layout(set = 0, binding = 4, std430) buffer Row { vec4 row[]; };     // f, Es, leak x, sum of u ; then nt.xyz per row
layout(set = 0, binding = 5, std430) buffer Mean { vec4 mean[3]; };  // ub, dub
layout(set = 0, binding = 6, std430) readonly buffer Field { float F[]; };
layout(set = 0, binding = 7, std430) readonly buffer Par {
	Loop L[3];
	vec4 B;      // b.xyz of the field (B = n1 + b), fmax
	vec4 S;      // ship x, z, gE*VT, blobs
	vec4 c;      // cs, cw, gamma, visc
	vec4 k;      // leak, bleed, rim, link
	vec4 m;      // kI, kM, ground, paint blend
	ivec4 lk[6]; // loop a, i, loop b, j ; loop b < 0 = to ground
	Blob b[48];
} P;
layout(set = 0, binding = 8, std430) buffer Sector { vec4 sector[]; };  // 3*32: mean and peak negative, positive
layout(rgba16f, set = 0, binding = 9) uniform restrict image2D img;      // 512 x 36: negative, positive, current, afterglow
layout(push_constant, std430) uniform PC { int mode; int first; int pad0; int pad1; } pc;
shared float acc[12];
shared vec4 acc4[12];

int w1(int i) { return i & (NS - 1); }
int ix(int l, int i, int j) { return (l * NS + w1(i)) * NW + j; }
int iv(int l, int i, int j) { return (l * NS + w1(i)) * (NW + 1) + j; }
float samp(int ch, vec2 p) {
	p /= 100.0; vec2 f = floor(p); ivec2 a = ivec2(f), i0 = a & 127, i1 = (a + 1) & 127; f = p - f; int o = ch * 16384;
	return mix(mix(F[o + i0.y * 128 + i0.x], F[o + i0.y * 128 + i1.x], f.x), mix(F[o + i1.y * 128 + i0.x], F[o + i1.y * 128 + i1.x], f.x), f.y);
}
void main() {
	int g = int(gl_WorkGroupID.x), j = int(gl_LocalInvocationID.x), l = g / NS, i = g % NS;
	if (pc.mode == 0) {                                   // once a frame: what drives each row
		if (j > 0) return;
		vec3 e1 = P.L[l].e1.xyz, n = P.L[l].n.xyz, e2 = cross(n, e1);
		float a = 6.28318530718 * float(i) / float(NS), co = cos(a), si = sin(a), R = P.L[l].e1.w;
		vec3 rad = co * e1 + si * e2, tn = -si * e1 + co * e2, Bh = normalize(P.B.xyz);
		vec2 x = P.S.xy + R * rad.xz;
		float f = P.B.w * (P.L[l].p.z > 0.5 ? dot(Bh, n) : dot(Bh, rad));
		float Es = -P.S.z * (tn.x * samp(3, x) + tn.y * samp(4, x) + tn.z * samp(5, x));
		row[g] = vec4(f, Es, rad.x < 0.0 ? P.k.z : 1.0, row[g].w);
		row[g + NL * NS] = vec4(dot(P.L[0].n.xyz, tn), dot(P.L[1].n.xyz, tn), dot(P.L[2].n.xyz, tn), 0.0);
	} else if (pc.mode == 1) {                            // one group: mean current of each loop and its change
		float s0 = 0.0, s1 = 0.0, s2 = 0.0;
		for (int r = j; r < NS; r += 12) { s0 += row[r].w; s1 += row[r + NS].w; s2 += row[r + 2 * NS].w; }
		acc4[j] = vec4(s0, s1, s2, 0.0);
		memoryBarrierShared(); barrier();
		if (j > 0) return;
		vec4 t = vec4(0.0); for (int r = 0; r < 12; r++) t += acc4[r];
		t /= float(NS * NW);
		for (int r = 0; r < 3; r++) { float s = t[r] + (pc.first == 1 ? P.L[r].p.y : 0.0); mean[r] = vec4(s, s - mean[r].x, 0.0, 0.0); }
	} else if (pc.mode == 2) {                            // u, the current along
		float cs = P.c.x, cw = P.c.y, ds = 6.28318530718 * P.L[l].e1.w / float(NS);
		float fa = row[g].x * DT * cs / cw / 4.0, fb = row[l * NS + w1(i + 1)].x * DT * cs / cw / 4.0;
		vec3 nt = row[g + NL * NS].xyz, du = vec3(mean[0].y, mean[1].y, mean[2].y); du[l] = 0.0;
		float E = row[g].y + (P.L[l].p.x - mean[l].x) * 0.5 + P.m.y / DT * dot(du, nt);
		int a = ix(l, i, j), b = ix(l, i + 1, j);
		float dq = q[b] - q[a]; d[a] = dq;
		float un = u[a] + (pc.first == 1 ? P.L[l].p.y : 0.0);
		un = (un - DT * cs * cs / ds * dq + fa * (v[iv(l, i, j)] + v[iv(l, i, j + 1)]) + fb * (v[iv(l, i + 1, j)] + v[iv(l, i + 1, j + 1)]) + DT * E) * (1.0 - P.c.z * DT);
		u[a] = un; acc[j] = un;
		memoryBarrierShared(); barrier();
		if (j == 0) { float s = 0.0; for (int r = 0; r < 12; r++) s += acc[r]; row[g].w = s; }
	} else if (pc.mode == 3) {                            // v, the current across; none through the rims
		if (j == 0) return;
		float cs = P.c.x, cw = P.c.y, dw = P.L[l].n.w / float(NW);
		int o = iv(l, i, j);
		v[o] = (v[o] - DT * cw * cw / dw * (q[ix(l, i, j)] - q[ix(l, i, j - 1)])
			- row[g].x * DT * cw / cs / 4.0 * (u[ix(l, i, j)] + u[ix(l, i, j - 1)] + u[ix(l, i - 1, j)] + u[ix(l, i - 1, j - 1)])) * (1.0 - P.c.z * DT);
	} else if (pc.mode == 4) {                            // q, the charge
		float ds = 6.28318530718 * P.L[l].e1.w / float(NS), dw = P.L[l].n.w / float(NW);
		int a = ix(l, i, j), b = ix(l, i - 1, j), m = iv(l, i, j);
		float Q0 = q[a], A = abs(Q0), k = P.k.x + max(0.0, A - 1.0) * P.k.y;
		if (j == 0 || j == NW - 1) k *= row[g].z;
		float Q1 = Q0 - DT / ds * (u[a] - u[b]) - DT / dw * (v[m + 1] - v[m]) + P.c.w * DT / (ds * ds) * (d[a] - d[b]) - DT * k * Q0;
		if (pc.first == 1) for (int r = 0; r < int(P.S.w); r++) if (P.b[r].at.x == l) {
			int di = i - P.b[r].at.y; di -= NS * int(round(float(di) / float(NS)));
			float x = float(di) * ds, sg = P.b[r].g.z, y = (float(j) - P.b[r].g.x) * dw, sw = P.b[r].g.w;
			if (abs(x) < 3.5 * sg) Q1 += P.b[r].g.y * exp(-x * x / (2.0 * sg * sg)) * (sw > 0.0 ? exp(-y * y / (2.0 * sw * sw)) : 1.0);
		}
		q[a] = Q1;
	} else if (pc.mode == 5) {                            // 54 groups: charge shared where loops join, and the drain to ground
		ivec4 t = P.lk[g / 9]; int o = g % 9 - 4, a = ix(t.x, t.y + o, j);
		if (t.z < 0) { q[a] *= 1.0 - P.m.z * DT; return; }
		int b = ix(t.z, t.w + o, j);
		float ra = 1.0 / (6.28318530718 * P.L[t.x].e1.w / float(NS) * P.L[t.x].n.w / float(NW)), rb = 1.0 / (6.28318530718 * P.L[t.z].e1.w / float(NS) * P.L[t.z].n.w / float(NW));
		float f = P.k.w * DT * 2.0 / (ra + rb) * (q[a] - q[b]);
		q[a] -= f * ra; q[b] += f * rb;
	} else if (pc.mode == 6) {                            // once a frame: the picture of it, for the shaders
		int a = ix(l, i, j); float Q = q[a];
		vec4 old = imageLoad(img, ivec2(i, l * NW + j));
		float glow = mix(old.a, Q, P.m.w);
		imageStore(img, ivec2(i, l * NW + j), vec4(max(0.0, -Q), max(0.0, Q), 0.5 * (u[a] + u[ix(l, i - 1, j)]), glow));
	} else if (pc.mode == 7) {                            // 96 groups: what lamps and sound need
		int sl = g / SEC, s = g % SEC, span = NS / SEC; vec2 su = vec2(0.0), mx = vec2(0.0);
		for (int r = 0; r < span; r++) { float Q = q[ix(sl, s * span + r, j)]; vec2 x = vec2(max(0.0, -Q), max(0.0, Q)); su += x; mx = max(mx, x); }
		acc4[j] = vec4(su / float(span), mx);
		memoryBarrierShared(); barrier();
		if (j > 0) return;
		vec2 t = vec2(0.0), m = vec2(0.0); for (int r = 0; r < 12; r++) { t += acc4[r].xy / 12.0; m = max(m, acc4[r].zw); }
		sector[g] = vec4(t, m);
	}
}
