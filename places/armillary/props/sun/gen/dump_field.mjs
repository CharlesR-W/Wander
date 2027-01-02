// Runs the loop-system simulation in places/armillary/em/prototype.html and saves what the Sun hall's instruments show.
// node dump_field.mjs <outdir>  -> H.f32 G.f32 EST.f32 (128x128, one 12.8 km tile), scope.f32 (600 frames x 3 loops x 128 angles), pens.f32 (1200 x 4)
import fs from 'node:fs';
const html = fs.readFileSync(new URL('../../../em/prototype.html', import.meta.url), 'utf8');
let src = html.match(/<script id="physics">([\s\S]*?)<\/script>/)[1];
src = src.replace('fieldAndDrives(0); return S; }', 'fieldAndDrives(0); S.H = H; S.G = G; S.H2 = H2; S.G2 = G2; S.sample3 = (x,z)=>[0,1,2].map(c=>sample(F[c],x,z)); return S; }');
const S = new Function(src + '\nreturn makeEM;')()({}); S.auto = false;
const out = process.argv[2], w = (n, a) => fs.writeFileSync(`${out}/${n}.f32`, Buffer.from(Float32Array.from(a).buffer));
w('H', S.H2); w('G', S.G2);
S.step(40); const scope = [];
for (let t = 0; t < 600; t++){ if (t === 210) S.strike(); S.step(.1); for (const L of S.loops) for (let i = 0; i < 128; i++){ let m = 0; for (let k = 0; k < 4; k++) for (let j = 0; j < S.Nw; j++) m += L.q[((i*4+k)*S.Nw)+j]; scope.push(m/(4*S.Nw)); } }
w('scope', scope);
const dot = (a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2], pens = [], [I, Mi, Ha] = S.loops;
for (let k = 0; k < 1200; k++){ const x = k*45, z = k*45*800/12800, b = S.sample3(x, z), B = [Ha.n0[0]+b[0], Ha.n0[1]+b[1], Ha.n0[2]+b[2]]; pens.push(dot(B,Ha.n0), dot(B,Mi.n0), dot(B,I.n0), Math.atan2(dot(B,Mi.n0), dot(B,Ha.n0))); }
w('pens', pens);
