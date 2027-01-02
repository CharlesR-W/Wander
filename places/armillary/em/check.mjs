// Numerical checks of the physics block of prototype.html, without WebGL:  node check.mjs [name=value ...]
import fs from 'node:fs';
const html = fs.readFileSync(new URL('./prototype.html', import.meta.url), 'utf8');
const makeEM = new Function(html.match(/<script id="physics">([\s\S]*?)<\/script>/)[1] + '\nreturn makeEM;')();
const over = Object.fromEntries(process.argv.slice(2).map(a => { const [k, v] = a.split('='); return [k, +v]; }));
const f2 = x => (+x).toFixed(2), quiet = { rain:0, gE:0, kI:0, kM:0, link:0, leak:0, bleed:0, lapse:0 };
const maxq = S => S.loops.map(L => L.q.reduce((m, x) => Math.max(m, Math.abs(x)), 0));

// 1. one rim pulse. In the rim-wave solution across the sheet, q ~ exp(-f w / cw) with u = +cs q.
function pulse(L, S, i0, dir, amp = 1){ const {cs, cw} = S.P, f = L.f[i0];
  for (let i = 0; i < S.Ns; i++){ let d = i - i0; if (d > 256) d -= 512; if (d < -256) d += 512; const g = amp*Math.exp(-((d*L.ds)**2)/(2*36));
    for (let j = 0; j < S.Nw; j++){ const w = (j + .5)*L.dw, s = dir*f > 0 ? w : L.W - w, k = g*Math.exp(-Math.abs(f)*s/cw); L.q[i*S.Nw+j] = k; L.u[i*S.Nw+j] = dir*cs*k; } } }
function track(L, S){ let best = 0, bi = 0; const row = [];   // where the charge is densest, and the share of |q| near there in the lower half of w
  for (let i = 0; i < S.Ns; i++){ let s = 0; for (let j = 0; j < S.Nw; j++) s += Math.abs(L.q[i*S.Nw+j]); row.push(s); if (s > best){ best = s; bi = i; } }
  let lo = 0, all = 0; for (let k = -12; k <= 12; k++) for (let j = 0; j < S.Nw; j++){ const a = Math.abs(L.q[((bi+k+512)%512)*S.Nw+j]); all += a; if (j < S.Nw/2) lo += a; } return [bi, lo/all, best/S.Nw]; }
{ const S = makeEM({...over, ...quiet}); S.auto = false;
  console.log('A. Halo (f the same all round). Rim pulse started each way: speed, rim');
  for (const dir of [1, -1]){ S.halo.q.fill(0); S.halo.u.fill(0); S.halo.v.fill(0); pulse(S.halo, S, 256, dir); const a = track(S.halo, S); S.step(4); const b = track(S.halo, S);
    console.log(`   started ${dir > 0 ? '+s' : '-s'}: moved ${f2((b[0]-a[0])*S.halo.ds/4)} m/s, share on the outer half ${f2(a[1])} -> ${f2(b[1])}, height ${f2(a[2])} -> ${f2(b[2])}`); }
  // a one-rim blob of charge with no current: which way does it go?
  for (const rim of [0, 11]){ S.halo.q.fill(0); S.halo.u.fill(0); S.halo.v.fill(0); S.blob(S.halo, 256, rim, 5, 6, .8); S.step(3); let L = 0, R = 0;
    for (let i = 0; i < 512; i++) for (let j = 0; j < 6; j++){ const a = Math.abs(S.halo.q[i*12 + (rim ? 11-j : j)]); if (i > 290) R += a; if (i < 222) L += a; }
    console.log(`   blob on the ${rim ? 'inner' : 'outer'} rim after 3 s: that rim's charge gone +s ${f2(R/(L+R)*100)} %, -s ${f2(L/(L+R)*100)} %`); }
  console.log('B. Middle loop (f ~ cosine). Rim pulse sent through a sign change:'); const L = S.middle; let i0 = 0; for (let i = 0; i < 512; i++) if (L.f[i] > L.f[i0]) i0 = i;
  L.q.fill(0); L.u.fill(0); L.v.fill(0); pulse(L, S, i0, 1);
  for (let t = 0; t <= 20; t += 2){ const [i, lo, h] = track(L, S); console.log(`   t ${String(t).padStart(2)} s  cell ${String(i).padStart(3)}  f ${f2(L.f[i]).padStart(5)}  share on rim 0 half ${f2(lo)}  height ${f2(h)}`); S.step(2); } }

// 2. calm, then a strike
{ const S = makeEM(over); S.auto = false; const glow = L => L.q.reduce((n, x) => n + (Math.abs(x) > .25), 0)/L.q.length*100; let acc = [0,0,0], n = 0, wind = 0, lee = 0, peak = 0, med = [];
  for (let t = 0; t < 120; t++){ S.step(1); if (t > 20){ n++; S.loops.forEach((L, k) => acc[k] += glow(L)); peak = Math.max(peak, ...maxq(S));
    for (const L of S.loops) for (let i = 0; i < 512; i++) for (let j = 0; j < 12; j++){ const g = Math.max(0, Math.abs(L.q[i*12+j]) - .25); if (L.rad[i*3] > 0) wind += g; else lee += g; } } }
  console.log(`C. calm, 100 s: % of cells above 0.25: ${S.loops.map((L, k) => L.name + ' ' + f2(acc[k]/n)).join(', ')}; peak |q| ${f2(peak)}; glow windward/leeward ${f2(wind/lee)}`);
  const rim = [0, 11].map(j => { let s = 0; for (let i = 0; i < 512; i++) s += S.halo.q[i*12+j]; return f2(s/512); }); console.log(`   Halo mean charge, outer rim ${rim[0]}, inner rim ${rim[1]}; turn ${f2(S.turn*57.3)} deg`);
  S.strike(); for (const t of [.5, 1, 1.5, 3, 5, 10, 15, 20, 27, 40]){ while (S.t < S.lastStrike + t - 1e-6) S.step(1/60); console.log(`   ${String(t).padStart(4)} s after the strike  max|q| ${S.loops.map((L, k) => L.name + ' ' + f2(maxq(S)[k])).join('  ')}   % lit ${S.loops.map(L => f2(glow(L))).join(' ')}`); } }

// 3. ten minutes with lightning, and the cost
{ const S = makeEM(over); S.next = 5; let worst = 0, strikes = 0; S.onStrike = () => strikes++; const t0 = performance.now();
  for (let t = 0; t < 600; t++){ S.step(1); worst = Math.max(worst, ...maxq(S)); } const ms = performance.now() - t0;
  console.log(`D. 600 s, ${strikes} strikes: largest |q| ever ${f2(worst)}, at the end ${maxq(S).map(f2)}; ${(ms/36000).toFixed(3)} ms per 60 Hz frame (two substeps)`); }

// 4. the survey: how like the real ghost is the resolved one, where it has been flown
for (const focus of [600, 900, 1200, 1500, 2000]){ const S = makeEM({...over, lines:12, focus}); S.resolve(); const c = (A, B) => { let n=0,a=0,b=0,aa=0,bb=0,ab=0; for (let i = 0; i < A.length; i++) if (S.den[i] > 4){ n++; a+=A[i]; b+=B[i]; aa+=A[i]*A[i]; bb+=B[i]*B[i]; ab+=A[i]*B[i]; } return (ab/n-a*b/n/n)/Math.sqrt((aa/n-a*a/n/n)*(bb/n-b*b/n/n)); };
  console.log(`E. focus ${focus} m: correlation with the ghost range ${f2(c(S.est, S.G))}, with the visible range ${f2(c(S.est, S.H))}`); }
