// The design page for `wander design` (tools/wander/design.py inlines this file into index.html).
// All geometry comes resolved from Python (spaces, wall pieces, openings, solids, route points), so the
// plan, the sections and the walk draw the same walls and doors.
import * as THREE from './three.module.min.js';

const DATA = JSON.parse(document.getElementById('design-data').textContent);
const Q = new URLSearchParams(location.search);
const FRAME = Q.get('frame') === '1';
const $ = (s) => document.querySelector(s);
const FONT = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", sans-serif';
const INK = '#24272c', INK2 = '#3a3e45', MUTED = '#6d717a', FAINT = '#a4a7ad', PAPER = '#fbfaf6';
const BLOCKC = '#a89f90', BLOCKS = '#6f675b';
const ROUTE = '#c4552b', SIGHT = '#2f7d6d', BLOCK = '#c0392b', GLASS = '#4f93c9', LANDMARK = '#46525e';
const PALETTE = ['#5f94c4', '#7fae6f', '#d0944f', '#a97cb8', '#d07474', '#4fa9a2', '#b0a04a', '#7d86c9'];
let ai = Math.max(0, Math.min(DATA.alts.length - 1, +(Q.get('alt') || 0)));
const M = () => DATA.alts[ai];

// ------------------------------------------------------------------ small helpers
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const f1 = (v) => (Math.round(v * 10) / 10).toString();
const f2 = (v) => (Math.round(v * 100) / 100).toFixed(2);
const lvl = (v) => (Math.abs(v) < 0.005 ? '±0.00' : (v > 0 ? '+' : '−') + Math.abs(v).toFixed(2));
const secs = (t) => { t = Math.round(t); return t < 60 ? `${t} s` : `${Math.floor(t / 60)} min ${String(t % 60).padStart(2, '0')} s`; };
const clock = (t) => { t = Math.max(0, Math.round(t)); return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`; };
const area = (v) => Math.round(v).toLocaleString('en-GB').replace(/,/g, '\u2009');
const measureCtx = document.createElement('canvas').getContext('2d');
const tw = (text, size = 12, weight = 400) => { measureCtx.font = `${weight} ${size}px ${FONT}`; return measureCtx.measureText(text).width; };
const el = (tag, attrs = {}, html = '') => { const e = document.createElement(tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); if (html) e.innerHTML = html; return e; };
function hex2rgb(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function mix(a, b, t) { const A = hex2rgb(a), B = hex2rgb(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); }

const ALL_LEVELS = [...new Set(DATA.alts.flatMap((a) => a.levels.map((l) => +l.toFixed(2))))].sort((a, b) => a - b);
function levelColor(l) {
  let best = 0;
  ALL_LEVELS.forEach((v, i) => { if (Math.abs(v - l) < Math.abs(ALL_LEVELS[best] - l)) best = i; });
  return PALETTE[best % PALETTE.length];
}
const isStair = (s) => s.kind === 'stair' || s.kind === 'ramp';
const hasCeiling = (s) => s.kind !== 'outdoor' && s.kind !== 'deck';
const spaceLevel = (s) => (isStair(s) ? Math.max(s.level, s.top) : s.level);
const spaceLevels = (s) => (isStair(s) ? [s.level, s.top] : [s.level]);
function fillOf(s) {
  if (s.kind === 'outdoor') return '#e8edf0';
  const base = levelColor(spaceLevel(s));
  return mix(base, '#ffffff', s.kind === 'corridor' ? 0.7 : s.kind === 'deck' ? 0.5 : isStair(s) ? 0.45 : 0.6);
}
const strongOf = (s) => (s.kind === 'outdoor' ? '#9aa8b1' : levelColor(spaceLevel(s)));
function floorAtS(s, x, z) {
  if (!isStair(s)) return s.level;
  if (s.slope) {
    const [px, pz] = s.slope.p, dx = s.slope.q[0] - px, dz = s.slope.q[1] - pz;
    return s.level + (s.top - s.level) * clamp(((x - px) * dx + (z - pz) * dz) / (dx * dx + dz * dz), 0, 1);
  }
  const t = { E: (x - s.x0) / s.w, W: (s.x1 - x) / s.w, S: (z - s.z0) / s.d, N: (s.z1 - z) / s.d }[s.rise];
  return s.level + (s.top - s.level) * clamp(t, 0, 1);
}
const inRect = (r, x, z, tol = 0.001) => x >= r.x0 - tol && x <= r.x1 + tol && z >= r.z0 - tol && z <= r.z1 + tol;
// Arc rooms and turned boxes ("shaped": tools/wander/design_shapes.py) carry `quads`, convex floor pieces with corners in order;
// openings that touch one carry a gate `g` {p, n: across, t: along, w, gap} instead of an axis and wall lines.
function inQuad(q, x, z, tol) {
  let sg = 0;
  for (let i = 0; i < 4; i++) {
    const [ax, az] = q[i], [bx, bz] = q[(i + 1) % 4], L = Math.hypot(bx - ax, bz - az), side = (px, pz) => ((bx - ax) * (pz - az) - (bz - az) * (px - ax)) / L;
    if (!i) sg = Math.sign(side(...q[2]));
    if (side(x, z) * sg < -tol) return false;
  }
  return true;
}
const inShape = (r, x, z, tol = 0.001) => (r.quad ? inQuad(r.quad, x, z, tol) : inRect(r, x, z, tol) && (!r.quads || r.quads.some((q) => inQuad(q, x, z, tol))));
const areaOf = (s) => s.area ?? s.w * s.d;
const outline = (s) => (!s.quads ? [[s.x0, s.z0], [s.x1, s.z0], [s.x1, s.z1], [s.x0, s.z1]] : s.arc
  ? [s.quads[0][0], ...s.quads.map((q) => q[1]), ...[...s.quads].reverse().map((q) => q[2]), s.quads[0][3]] : s.quads.length > 1 ? [...s.quads.flatMap((q) => [q[3], q[0]]), ...[...s.quads].reverse().flatMap((q) => [q[1], q[2]])] : s.quads[0]);
// A shell's silhouette on a plane: the hull of its two end circles (or of a globe's outline). proj: [x, y, z] -> [a, b]
function hull(pts) {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const half = (L) => L.reduce((h, p) => { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); return h; }, []).slice(0, -1);
  return [...half(P), ...half(P.reverse())];
}
const gatePt = (g, u, v) => [g.p[0] + g.t[0] * u + g.n[0] * v, g.p[1] + g.t[1] * u + g.n[1] * v];
const lerp2 = (a, b, f) => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
const compass = (dx, dz) => ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][Math.round(((Math.atan2(dx, -dz) * 180 / Math.PI + 360) % 360) / 45) % 8];
const byId = () => Object.fromEntries(M().spaces.map((s) => [s.id, s]));
function routeOrder(m) {
  const seen = new Set(), out = [];
  m.route.steps.forEach((st) => { if (!seen.has(st.space)) { seen.add(st.space); out.push(st); } });
  return out;
}
function kindWord(s) { return { room: 'room', corridor: 'corridor', outdoor: 'outdoor', stair: 'stair', ramp: 'ramp', deck: 'gallery / deck' }[s.kind]; }
function sizeText(s) { return `${s.arc ? 'arc ' : ''}${f1(s.w)} × ${f1(s.d)} m`; }
function levelText(s) { return isStair(s) ? `${lvl(s.level)} → ${lvl(s.top)}, up to the ${s.slope ? compass(s.slope.q[0] - s.slope.p[0], s.slope.q[1] - s.slope.p[1]) : s.rise}` : `floor ${lvl(s.level)}`; }

// ------------------------------------------------------------------ header, warnings, key art, rooms
function renderHeader() {
  const m = M();
  $('#title').textContent = m.title;
  document.title = `${m.title} · design`;
  const tabs = $('#tabs');
  tabs.innerHTML = '';
  if (DATA.alts.length > 1) DATA.alts.forEach((a, i) => {
    const b = el('button', { class: i === ai ? 'on' : '', title: a.file }, esc(a.variant));
    b.onclick = () => switchAlt(i);
    tabs.append(b);
  });
  $('#stats').innerHTML = `<span>walk <b>${clock(m.route.time)}</b> along the route</span>` +
    `<span><b>${Math.round(m.route.length)}</b> m at ${m.speed} m/s</span>` +
    `<span><b>${m.stats.spaces}</b> spaces</span><span><b>${area(m.stats.area)}</b> m² floor</span>`;
  $('#warnings').innerHTML = m.warnings.length ? `<div class="panel"><b>${m.warnings.length} thing${m.warnings.length > 1 ? 's' : ''} to check</b><ul>${m.warnings.map((w) => `<li>${esc(w)}</li>`).join('')}</ul></div>` : '';
  $('#foot').textContent = `${m.file} · places/${DATA.slug}/ · generated by wander design`;
}

function renderArt() {
  const m = M(), strip = $('#strip'), sp = byId();
  strip.innerHTML = '';
  // spaces with neither art nor a purpose (stair flights, landings) are left out of the strip
  routeOrder(m).filter((st) => sp[st.space].art || sp[st.space].purpose).forEach((st, i) => {
    const s = sp[st.space];
    if (i) strip.append(el('div', { class: 'arrow' }, '→'));
    const card = el('div', { class: 'art' + (s.art && !s.art_missing ? '' : ' plain') });
    const sw = `<div class="swatch" style="background:${strongOf(s)}"></div>`;
    if (s.art && !s.art_missing) {
      const box = el('div', { class: 'img' }, `<img loading="lazy" src="../${esc(s.art)}" alt="${esc(s.label)}">${sw}`);
      box.onclick = () => { const lb = $('#lightbox'); lb.querySelector('img').src = `../${s.art}`; lb.querySelector('div').textContent = `${s.label} · ${s.art}`; lb.style.display = 'flex'; };
      card.append(box);
    } else {
      card.append(el('div', { class: 'img plain' }, `${sw}<div class="big">${esc(s.label)}</div><div class="p">${esc(s.purpose || kindWord(s) + ', ' + sizeText(s))}${s.art_missing ? `<br><i>image missing: ${esc(s.art)}</i>` : ''}</div>`));
    }
    card.append(el('div', { class: 'cap' }, `<b>${esc(s.label)}</b><span class="t">at ${clock(st.t0)}</span>`));
    strip.append(card);
  });
}
$('#lightbox').onclick = () => { $('#lightbox').style.display = 'none'; };

function artEmpty() { if (!$('#strip').children.length) $('#strip').innerHTML = '<div class="hint">No space has `art` or a `purpose` yet.</div>'; }
function renderRooms() {
  const m = M(), sp = byId(), box = $('#roomCards');
  box.innerHTML = '';
  const order = routeOrder(m).map((st) => sp[st.space]);
  m.spaces.forEach((s) => { if (!order.includes(s)) order.push(s); });
  const lists = [['furniture', 'Furniture'], ['read', 'Things to read'], ['lights', 'Light'], ['notes', 'Notes']];
  const empty = order.filter((s) => !s.purpose && !lists.some(([k]) => s[k].length));
  for (const s of order) {
    if (empty.includes(s)) continue;
    let h = `<div class="sw" style="background:${strongOf(s)}"></div><h3>${esc(s.label)} <span class="id">${esc(s.id)}</span></h3>`;
    h += `<div class="m">${kindWord(s)} · ${sizeText(s)}${hasCeiling(s) ? `, ${f1(s.h)} m high` : ''} · ${levelText(s)} · ${area(areaOf(s))} m²</div>`;
    if (s.purpose) h += `<div class="purpose">${esc(s.purpose)}</div>`;
    for (const [k, title] of lists) if (s[k].length) h += `<h4>${title}</h4><ul>${s[k].map((x) => `<li>${esc(x)}</li>`).join('')}</ul>`;
    box.append(el('div', { class: 'panel room' }, h));
  }
  if (empty.length) box.append(el('div', { class: 'panel room rest' }, `<h4 style="margin-top:0">Also in the design, nothing listed yet</h4><ul>${empty.map((s) =>
    `<li><b>${esc(s.label)}</b> <span class="m">${kindWord(s)} · ${sizeText(s)} · ${levelText(s)}</span></li>`).join('')}</ul>`));
}

// ------------------------------------------------------------------ route diagram
function lanes() {
  const L = [];
  return (x0, x1) => { for (let i = 0; ; i++) { if (L[i] === undefined || L[i] < x0) { L[i] = x1; return i; } } };
}
function renderRoute() {
  const m = M(), sp = byId(), box = $('#routeBox');
  const W = Math.max(600, box.clientWidth - 28), T = m.route.time, steps = m.route.steps;
  const padL = 46, padR = 46, k = (W - padL - padR) / Math.max(T, 1), X = (t) => padL + t * k;
  $('#routeSub').textContent = `${steps.length} stretches · ${secs(T)} at ${m.speed} m/s · beats numbered as on the plan`;
  // beats above the bar
  const beatLane = lanes(), beatItems = m.beats.map((b, i) => {
    const text = `${i + 1}  ${b.text}  ${clock(b.t)}`, w = tw(text, 12.5) + 14, x = X(b.t);
    const anchorEnd = x + w > W - 4;
    const x0 = anchorEnd ? x - w : x, lane = beatLane(x0, x0 + w + 8);
    return { b, i, x, x0, w, lane, anchorEnd, text };
  });
  const nB = beatItems.length ? Math.max(...beatItems.map((b) => b.lane)) + 1 : 0;
  const barY = 14 + nB * 19 + (nB ? 10 : 0), barH = 34;
  // space labels under the bar
  const labItems = steps.map((st, i) => {
    const s = sp[st.space], dur = st.t1 - st.t0, name = s.label, sub = `${secs(dur)} · ${clock(st.t0)}`;
    const w = Math.max(tw(name, 12.5, 600), tw(sub, 11.5)) + 4, cx = (X(st.t0) + X(st.t1)) / 2;
    return { st, s, name, sub, w, cx, x0: clamp(cx - w / 2, 2, W - w - 2), lane: -1, dur };
  });
  // the longest stretches get labels first; short stairs and landings that do not fit in two rows keep only the bar (hover it)
  const taken = [[], []];
  [...labItems].sort((a, b) => b.dur - a.dur).forEach((l) => {
    for (let lane = 0; lane < 2; lane++) {
      if (!taken[lane].some(([a, b]) => l.x0 < b + 10 && l.x0 + l.w > a - 10)) { taken[lane].push([l.x0, l.x0 + l.w]); l.lane = lane; break; }
    }
  });
  const nL = Math.max(1, ...labItems.map((l) => l.lane + 1));
  const labY = barY + barH + 8, axisY = labY + nL * 32 + 8, profY = axisY + 30, profH = 64;
  const ys = m.route.pts.map((p) => p.y), ymin = Math.min(...ys), ymax = Math.max(...ys), flat = ymax - ymin < 0.05;
  const lv = m.levels.filter((l) => l >= ymin - 0.01 && l <= ymax + 0.01);
  const H = flat ? axisY + 26 : profY + profH + 16;
  let o = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family='${FONT}'>`;
  // bar
  labItems.forEach(({ st, s, dur }) => {
    const x0 = X(st.t0), x1 = X(st.t1), w = Math.max(1, x1 - x0);
    o += `<rect x="${x0}" y="${barY}" width="${w}" height="${barH}" fill="${fillOf(s)}" stroke="#fff" stroke-width="1.5"><title>${esc(s.label)}: ${secs(dur)}, ${f1(st.d)} m, enter at ${clock(st.t0)}</title></rect>`;
    o += `<rect x="${x0}" y="${barY + barH - 4}" width="${w}" height="4" fill="${strongOf(s)}" pointer-events="none"/>`;
    if (isStair(s) && w > 14) o += `<path d="M${x0 + 4} ${barY + barH - 9} L${x1 - 4} ${barY + 8}" stroke="${INK2}" stroke-width="1" fill="none" stroke-dasharray="2 2"/>`;
    if (w > tw(Math.round(dur) + ' s', 11.5) + 8) o += `<text x="${(x0 + x1) / 2}" y="${barY + barH / 2 + 3}" font-size="11.5" text-anchor="middle" fill="${INK2}">${Math.round(dur)} s</text>`;
  });
  // rides: time passes, nothing is walked
  m.route.rides.forEach((r) => {
    const x0 = X(r.t0), x1 = X(r.t1), y = barY + barH / 2, tx = `${r.label} ${Math.round(r.t1 - r.t0)} s`, short = `${Math.round(r.t1 - r.t0)} s`, fit = [tx, short].find((v) => tw(v, 11) + 4 < x1 - x0);
    o += `<g><title>${esc(r.label)}: ${secs(r.t1 - r.t0)}, from ${clock(r.t0)}</title><rect x="${x0}" y="${barY}" width="${x1 - x0}" height="${barH}" fill="${PAPER}"/><path d="M${x0 + 2} ${y + 5} H${x1 - 2}" stroke="${INK2}" stroke-width="2" stroke-dasharray="5 4"/>`;
    o += `<circle cx="${x0 + 2}" cy="${y + 5}" r="2.6" fill="${INK2}"/><circle cx="${x1 - 2}" cy="${y + 5}" r="2.6" fill="${INK2}"/>${fit ? `<text x="${(x0 + x1) / 2}" y="${y - 3}" font-size="11" text-anchor="middle" fill="${INK2}">${esc(fit)}</text>` : ''}</g>`;
  });
  // labels
  labItems.forEach((l) => {
    if (l.lane < 0) return;
    const y = labY + l.lane * 32;
    if (l.lane > 0 || Math.abs(l.cx - (l.x0 + l.w / 2)) > 2) o += `<path d="M${l.cx} ${barY + barH} L${l.cx} ${y + 2}" stroke="${FAINT}" stroke-width=".8"/>`;
    o += `<text x="${l.x0 + l.w / 2}" y="${y + 12}" font-size="12.5" font-weight="600" text-anchor="middle" fill="${INK}">${esc(l.name)}</text>`;
    o += `<text x="${l.x0 + l.w / 2}" y="${y + 26}" font-size="11.5" text-anchor="middle" fill="${MUTED}">${l.sub}</text>`;
  });
  // beats
  beatItems.forEach((b) => {
    const y = 14 + b.lane * 19;
    o += `<path d="M${b.x} ${y + 4} L${b.x} ${barY}" stroke="${INK2}" stroke-width="1"/><circle cx="${b.x}" cy="${barY}" r="3.5" fill="${INK2}"/>`;
    o += `<text x="${b.anchorEnd ? b.x - 5 : b.x + 5}" y="${y + 4}" font-size="12.5" text-anchor="${b.anchorEnd ? 'end' : 'start'}" fill="${INK}"><tspan font-weight="700">${b.i + 1}</tspan> ${esc(b.b.text)} <tspan fill="${MUTED}">${clock(b.b.t)}</tspan></text>`;
  });
  // time axis
  const step = [5, 10, 15, 30, 60, 120, 300, 600].find((s) => s * k >= 64) || 600;
  o += `<path d="M${padL} ${axisY} L${X(T)} ${axisY}" stroke="${FAINT}"/>`;
  for (let t = 0; t <= T + 1e-6; t += step) o += `<path d="M${X(t)} ${axisY} L${X(t)} ${axisY + 5}" stroke="${FAINT}"/><text x="${X(t)}" y="${axisY + 18}" font-size="11" text-anchor="middle" fill="${MUTED}">${clock(t)}</text>`;
  o += `<text x="${X(T) + 6}" y="${axisY + 4}" font-size="12" font-weight="650" fill="${INK}">${clock(T)}</text>`;
  // level profile
  if (!flat) {
    const Y = (y) => profY + profH - ((y - ymin) / (ymax - ymin)) * (profH - 10) - 5;
    let lastY = -1e9;
    lv.sort((a, b) => b - a).forEach((l) => {
      o += `<path d="M${padL} ${Y(l)} L${X(T)} ${Y(l)}" stroke="${mix(levelColor(l), '#ffffff', 0.3)}" stroke-dasharray="3 3"/>`;
      if (Y(l) - lastY >= 11) { o += `<text x="${padL - 6}" y="${Y(l) + 4}" font-size="11" text-anchor="end" fill="${MUTED}">${lvl(l)}</text>`; lastY = Y(l); }
    });
    o += `<path d="${m.route.pts.map((p, i) => `${i && p.ride === undefined ? 'L' : 'M'}${X(p.t).toFixed(1)} ${Y(p.y).toFixed(1)}`).join(' ')}" stroke="${ROUTE}" stroke-width="2" fill="none"/>`;
    m.route.pts.forEach((p, i) => { if (p.ride !== undefined) { const q = m.route.pts[i - 1]; o += `<path d="M${X(q.t)} ${Y(q.y)} L${X(p.t)} ${Y(p.y)}" stroke="${ROUTE}" stroke-width="1.6" stroke-dasharray="4 4"/>`; } });
    o += `<text x="${X(T) + 6}" y="${profY + profH / 2}" font-size="11" fill="${MUTED}">floor</text>`;
  }
  box.innerHTML = o + '</svg>';
}

// ------------------------------------------------------------------ plan
const plan = { k: 0, vx: 0, vz: 0, level: null, fitted: false, pinned: null };
function planSize() {
  const m = M(), box = $('#planBox'), b = m.bounds, W = box.clientWidth;
  const aspect = (b[3] - b[1] + 8) / (b[2] - b[0] + 8);
  const H = Math.round(clamp(W * aspect, 380, window.innerHeight * 0.74));
  box.style.height = H + 'px';
  return [W, H];
}
function fitPlan() {
  const m = M(), b = m.bounds, [W, H] = planSize();
  const mg = 3.5, bw = b[2] - b[0] + 2 * mg, bh = b[3] - b[1] + 2 * mg;
  plan.k = Math.min(W / bw, H / bh);
  plan.vx = (b[0] + b[2]) / 2 - W / plan.k / 2;
  plan.vz = (b[1] + b[3]) / 2 - H / plan.k / 2;
  plan.fitted = true;
}
function visibleAt(s) { return plan.level === null || spaceLevels(s).some((l) => Math.abs(l - plan.level) < 0.01); }
function depth(s, sp) { let d = 0, p = s.parent; while (p) { d++; p = sp[p].parent; } return d; }
function wallLine(w) {
  const off = w.t / 2 * ({ N: -1, S: 1, E: 1, W: -1 }[w.side]);
  return w.fixed + off;
}
const pt = (axis, along, fixed) => (axis === 'x' ? [along, fixed] : [fixed, along]);

function renderPlan() {
  const m = M(), sp = byId(), box = $('#planBox');
  const [W, H] = planSize();
  if (!plan.fitted) fitPlan();
  const k = plan.k, X = (x) => (x - plan.vx) * k, Z = (z) => (z - plan.vz) * k;
  let o = `<svg width="${W}" height="${H}" font-family='${FONT}'><defs>
    <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0 L0 6" stroke="rgba(40,44,50,.16)" stroke-width="1.2"/></pattern>
    <pattern id="snow" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".8" fill="rgba(90,110,125,.22)"/></pattern></defs>`;
  o += `<rect width="${W}" height="${H}" fill="${PAPER}"/>`;
  // grid
  const g1 = k >= 7 ? 1 : k >= 1.5 ? 5 : 25, g2 = g1 === 1 ? 5 : g1 * 5;
  const gx0 = Math.ceil(plan.vx / g1), gx1 = Math.floor((plan.vx + W / k) / g1);
  const gz0 = Math.ceil(plan.vz / g1), gz1 = Math.floor((plan.vz + H / k) / g1);
  let grid = '';
  for (let i = gx0; i <= gx1; i++) { const major = (i * g1) % g2 === 0; grid += `<path d="M${X(i * g1).toFixed(1)} 0 V${H}" stroke="${major ? '#dcd6cb' : '#ece8e0'}"/>`; if (major) grid += `<text x="${X(i * g1) + 3}" y="11" font-size="9.5" fill="${FAINT}">${i * g1}</text>`; }
  for (let i = gz0; i <= gz1; i++) { const major = (i * g1) % g2 === 0; grid += `<path d="M0 ${Z(i * g1).toFixed(1)} H${W}" stroke="${major ? '#dcd6cb' : '#ece8e0'}"/>`; if (major) grid += `<text x="3" y="${Z(i * g1) - 3}" font-size="9.5" fill="${FAINT}">${i * g1}</text>`; }
  o += grid;
  const D = (pts) => pts.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)} ${Z(p[1]).toFixed(1)}`).join(' ');
  // structure: seen, not walked, so it lies under the rooms
  for (const st of m.structures) {
    const path = st.path.map((p) => [p[0], p[2]]);
    if (st.shape === 'sphere') {
      o += `<circle cx="${X(path[0][0])}" cy="${Z(path[0][1])}" r="${st.radius * k}" fill="${LANDMARK}" fill-opacity=".14" stroke="${LANDMARK}" stroke-opacity=".7" stroke-dasharray="6 3"><title>${esc(st.label)}</title></circle>`;
      continue;
    }
    if (st.shape === 'disc') {
      const c = st.centre, hole = path.map(([x, z]) => [c[0] + (x - c[0]) * st.hole / st.radius, c[2] + (z - c[2]) * st.hole / st.radius]);
      o += `<path d="${D(path)}Z ${st.hole ? D(hole) + 'Z' : ''}" fill="${LANDMARK}" fill-opacity=".1" fill-rule="evenodd" stroke="${LANDMARK}" stroke-opacity=".5" stroke-dasharray="6 3"><title>${esc(st.label)}</title></path>`;
    } else o += `<path d="${D(path)}" stroke="${LANDMARK}" stroke-width="${Math.max(2, st.thickness * k)}" stroke-opacity=".28" fill="none" stroke-linejoin="round"><title>${esc(st.label)}</title></path><path d="${D(path)}" stroke="${LANDMARK}" stroke-width=".8" stroke-opacity=".7" stroke-dasharray="6 3" fill="none"/>`;
  }
  for (const sh of m.shells || []) {
    const t = `<title>${esc(sh.label)}</title>`;
    if (sh.shape === 'globe') { o += `<circle cx="${X(sh.centre[0])}" cy="${Z(sh.centre[2])}" r="${sh.radius * k}" fill="${GLASS}" fill-opacity=".12" stroke="${INK2}" stroke-width="1.2">${t}</circle>`; continue; }
    o += `<path d="${D(hull(sh.rims.flat().map((p) => [p[0], p[2]])))}Z" fill="#fff" fill-opacity=".55" stroke="${INK2}" stroke-width="1.4">${t}</path>`;
    if (sh.slot) o += `<path d="${D(sh.slot.map((p) => [p[0], p[2]]))}Z" fill="${GLASS}" fill-opacity=".3" stroke="${GLASS}" stroke-width=".8"/>`;
  }
  // spaces
  const order = [...m.spaces].sort((a, b) => (a.kind === 'outdoor' ? 0 : 1) - (b.kind === 'outdoor' ? 0 : 1) || a.level - b.level || depth(a, sp) - depth(b, sp));
  for (const s of order) {
    const vis = visibleAt(s), op = vis ? 1 : 0.15;
    if (s.quads) {
      const d = D(outline(s)) + 'Z';
      o += `<g opacity="${op}"><path data-id="${s.id}" d="${d}" fill="${fillOf(s)}"/>`;
      if (s.kind === 'outdoor' || s.kind === 'deck') o += `<path d="${d}" fill="url(#${s.kind === 'deck' ? 'hatch' : 'snow'})" ${s.kind === 'outdoor' ? 'stroke="#a9b6bf" stroke-dasharray="5 4"' : ''} pointer-events="none"/>`;
      if (s.slope) {
        const { p, q } = s.slope, run = Math.hypot(q[0] - p[0], q[1] - p[1]), ux = (q[0] - p[0]) / run, uz = (q[1] - p[1]) / run, hw = (s.rise === 'N' || s.rise === 'S' ? s.w : s.d) / 2;
        const n = Math.max(2, Math.round(Math.abs(s.top - s.level) / 0.175)), every = Math.max(1, Math.ceil(3 / (run / n * k)));
        let tr = '';
        for (let i = 1; i < n; i += every) { const c = lerp2(p, q, i / n); tr += D([[c[0] - uz * hw, c[1] + ux * hw], [c[0] + uz * hw, c[1] - ux * hw]]); }
        const [a0, a1] = s.top > s.level ? [0.12, 0.88] : [0.88, 0.12], a = lerp2(p, q, a0), b = lerp2(p, q, a1), sg = Math.sign(a1 - a0), bx = X(b[0]), bz = Z(b[1]), vx = ux * sg, vz = uz * sg;
        o += `<path d="${tr}" stroke="rgba(40,44,50,.35)" stroke-width=".8" pointer-events="none"/><path d="${D([a, b])} M${bx - vx * 7 - vz * 4} ${bz - vz * 7 + vx * 4} L${bx} ${bz} L${bx - vx * 7 + vz * 4} ${bz - vz * 7 - vx * 4}" stroke="${INK2}" stroke-width="1.3" fill="none" pointer-events="none"/><circle cx="${X(a[0])}" cy="${Z(a[1])}" r="2.2" fill="${INK2}"/>`;
      }
      o += '</g>';
      continue;
    }
    const x = X(s.x0), y = Z(s.z0), w = s.w * k, h = s.d * k;
    o += `<g opacity="${op}"><rect data-id="${s.id}" x="${x}" y="${y}" width="${w}" height="${h}" fill="${fillOf(s)}" ${s.kind === 'deck' ? 'fill-opacity=".92"' : ''}/>`;
    if (s.kind === 'outdoor') o += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#snow)" stroke="#a9b6bf" stroke-dasharray="5 4" pointer-events="none"/>`;
    if (s.kind === 'deck') o += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#hatch)" pointer-events="none"/>`;
    if (isStair(s)) {
      const along = s.rise === 'N' || s.rise === 'S', run = along ? s.d : s.w, n = Math.max(2, Math.round(Math.abs(s.top - s.level) / 0.175));
      const every = Math.max(1, Math.ceil(3 / (run / n * k)));
      let p = '';
      for (let i = 1; i < n; i += every) {
        const f = i / n;
        if (along) { const zz = Z(s.z0 + s.d * f); p += `M${x} ${zz} H${x + w}`; } else { const xx = X(s.x0 + s.w * f); p += `M${xx} ${y} V${y + h}`; }
      }
      o += `<path d="${p}" stroke="rgba(40,44,50,.35)" stroke-width=".8" pointer-events="none"/>`;
      const c = [x + w / 2, y + h / 2], d = { N: [0, -1], S: [0, 1], E: [1, 0], W: [-1, 0] }[s.rise], L = (along ? h : w) * 0.38;
      const a = [c[0] - d[0] * L, c[1] - d[1] * L], b = [c[0] + d[0] * L, c[1] + d[1] * L];
      o += `<path d="M${a[0]} ${a[1]} L${b[0]} ${b[1]}" stroke="${INK2}" stroke-width="1.3" pointer-events="none"/><circle cx="${a[0]}" cy="${a[1]}" r="2.2" fill="${INK2}"/>`;
      o += `<path d="M${b[0] - d[0] * 7 - d[1] * 4} ${b[1] - d[1] * 7 + d[0] * 4} L${b[0]} ${b[1]} L${b[0] - d[0] * 7 + d[1] * 4} ${b[1] - d[1] * 7 - d[0] * 4}" stroke="${INK2}" stroke-width="1.3" fill="none"/>`;
    }
    o += '</g>';
  }
  // walls (cut at 1.2 m above each floor), rails
  for (const w of m.walls) {
    if (w.skin) continue;
    const s = sp[w.space], vis = visibleAt(s);
    const base = isStair(s) ? Math.min(s.level, s.top) : s.level, cut = base + (w.rail ? 0.5 : 1.2);
    if (w.a) {
      for (const p of w.pieces) {
        if (!s.slope && !(p[2] <= cut + 1e-3 && p[3] >= cut - 1e-3)) continue;
        const e = w.rail ? 0 : w.t / 2, d = D([p[0], p[1]].map((u) => { const c = lerp2(w.a, w.b, u / w.hi); return [c[0] + w.n[0] * e, c[1] + w.n[1] * e]; }));
        o += w.rail ? `<path d="${d}" stroke="${INK2}" stroke-width="1.1" opacity="${vis ? 0.85 : 0.12}"/>`
          : `<path d="${d}" stroke="${INK}" stroke-width="${Math.max(1.8, w.t * k)}" stroke-linecap="square" opacity="${vis ? 1 : 0.15}"/>`;
      }
      continue;
    }
    const line = wallLine(w);
    for (const p of w.pieces) {
      if (!(p[2] <= cut + 1e-3 && p[3] >= cut - 1e-3)) continue;
      const ext = !w.rail && (w.side === 'N' || w.side === 'S') ? w.t : 0;
      const u0 = p[0] - (Math.abs(p[0] - w.lo) < 1e-3 ? ext : 0), u1 = p[1] + (Math.abs(p[1] - w.hi) < 1e-3 ? ext : 0);
      const [ax, az] = pt(w.axis, u0, line), [bx, bz] = pt(w.axis, u1, line);
      o += w.rail
        ? `<path d="M${X(ax)} ${Z(az)} L${X(bx)} ${Z(bz)}" stroke="${INK2}" stroke-width="1.1" opacity="${vis ? 0.85 : 0.12}"/>`
        : `<path d="M${X(ax)} ${Z(az)} L${X(bx)} ${Z(bz)}" stroke="${INK}" stroke-width="${Math.max(1.8, w.t * k)}" opacity="${vis ? 1 : 0.15}"/>`;
    }
  }
  // blocks: solid masses standing in spaces (drawn whole, as a filled outline)
  for (const b of m.blocks || []) {
    if (b.quad) { o += `<path d="${D(b.quad)}Z" fill="${BLOCKC}" stroke="${BLOCKS}" stroke-width="1" opacity="${visibleAt(sp[b.space]) ? 0.92 : 0.15}"><title>${esc(b.label || b.id)}: ${f1(b.w)} × ${f1(b.d)} m, ${f2(b.h)} m high</title></path>`; continue; }
    const s = sp[b.space], vis = visibleAt(s), x = X(b.x0), y = Z(b.z0), w = (b.x1 - b.x0) * k, h = (b.z1 - b.z0) * k;
    o += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${BLOCKC}" stroke="${BLOCKS}" stroke-width="1" opacity="${vis ? 0.92 : 0.15}"><title>${esc(b.label || b.id)}: ${f1(b.x1 - b.x0)} × ${f1(b.z1 - b.z0)} m, ${f2(b.h)} m high</title></rect>`;
  }
  // openings: door leaves, windows
  for (const l of m.links) {
    const a = sp[l.a], b = l.b ? sp[l.b] : null, vis = visibleAt(a) || (b && visibleAt(b));
    if (l.kind === 'window' && l.g) {
      for (const v of l.b ? [0.05, l.g.gap - 0.05] : [0.05]) o += `<path d="${D([gatePt(l.g, -l.w / 2, v), gatePt(l.g, l.w / 2, v)])}" stroke="${GLASS}" stroke-width="${Math.max(2.2, 0.08 * k)}" opacity="${vis ? 1 : 0.2}"><title>window ${f1(l.w)} m, sill ${f2(l.y0 - l.base)} m${l.label ? ' · ' + esc(l.label) : ''}</title></path>`;
    } else if (l.kind === 'window') {
      for (const line of [...new Set([l.line_a, l.line_b])]) {
        const t = 0.1, side = l.side, off = (line === l.line_a ? 1 : -1) * t / 2 * ({ N: -1, S: 1, E: 1, W: -1 }[side]);
        const [ax, az] = pt(l.axis, l.u0, line + (l.mode === 'adjacent' || l.mode === 'outside' ? off : 0)), [bx, bz] = pt(l.axis, l.u1, line + (l.mode === 'adjacent' || l.mode === 'outside' ? off : 0));
        o += `<path d="M${X(ax)} ${Z(az)} L${X(bx)} ${Z(bz)}" stroke="${GLASS}" stroke-width="${Math.max(2.2, 0.08 * k)}" opacity="${vis ? 1 : 0.2}"><title>window ${f1(l.w)} m, sill ${f2(l.y0 - l.base)} m${l.label ? ' · ' + esc(l.label) : ''}</title></path>`;
      }
    } else if (l.kind === 'door') {
      // swing into the room rather than the corridor or the outside
      const intoB = b && !(b.kind === 'corridor' || b.kind === 'outdoor') && !(a.kind !== 'corridor' && a.kind !== 'outdoor' && l.mode === 'nested');
      const line = intoB ? l.line_b : l.line_a, dir = intoB ? l.n : [-l.n[0], -l.n[1]];
      const at = (u) => (l.g ? gatePt(l.g, u * l.w / 2, intoB ? l.g.gap : 0) : pt(l.axis, u < 0 ? l.u0 : l.u1, line));
      const [hx, hz] = at(-1), [ex, ez] = at(1);
      const lx = hx + dir[0] * l.w, lz = hz + dir[1] * l.w;
      const A = [X(lx) - X(hx), Z(lz) - Z(hz)], B = [X(ex) - X(hx), Z(ez) - Z(hz)], sweep = A[0] * B[1] - A[1] * B[0] > 0 ? 1 : 0;
      o += `<g opacity="${vis ? 1 : 0.2}"><path d="M${X(hx)} ${Z(hz)} L${X(lx)} ${Z(lz)}" stroke="${INK2}" stroke-width="1.2"/><path d="M${X(lx)} ${Z(lz)} A${l.w * k} ${l.w * k} 0 0 ${sweep} ${X(ex)} ${Z(ez)}" stroke="${INK2}" stroke-width=".8" stroke-dasharray="2 2" fill="none"/><title>door ${f1(l.w)} m${l.label ? ' · ' + esc(l.label) : ''}</title></g>`;
    }
  }
  // landmarks
  for (const lm of m.landmarks) {
    const [x, z] = lm.at;
    o += lm.shape === 'box'
      ? `<rect x="${X(x - lm.w / 2)}" y="${Z(z - lm.d / 2)}" width="${lm.w * k}" height="${lm.d * k}" fill="${LANDMARK}"/>`
      : `<circle cx="${X(x)}" cy="${Z(z)}" r="${Math.max(3, lm.r * k)}" fill="${LANDMARK}"/>`;
  }
  // section cuts
  for (const s of m.sections) {
    const [ax, az] = s.from, [bx, bz] = s.to, dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), v = [dz / L, -dx / L];
    o += `<path d="M${X(ax)} ${Z(az)} L${X(bx)} ${Z(bz)}" stroke="#7a5a8c" stroke-width="1.2" stroke-dasharray="10 4 2 4" opacity=".8"/>`;
    for (const [px, pz] of [[ax, az], [bx, bz]]) {
      const sx = X(px), sz = Z(pz);
      o += `<path d="M${sx} ${sz} L${sx + v[0] * 16} ${sz + v[1] * 16}" stroke="#7a5a8c" stroke-width="1.6"/><path d="M${sx + v[0] * 16 - v[1] * 4 - v[0] * 5} ${sz + v[1] * 16 + v[0] * 4 - v[1] * 5} L${sx + v[0] * 16} ${sz + v[1] * 16} L${sx + v[0] * 16 + v[1] * 4 - v[0] * 5} ${sz + v[1] * 16 - v[0] * 4 - v[1] * 5}" stroke="#7a5a8c" stroke-width="1.6" fill="none"/>`;
      o += `<circle cx="${sx}" cy="${sz}" r="9" fill="#fff" stroke="#7a5a8c" stroke-width="1.2"/><text x="${sx}" y="${sz + 4}" font-size="11" font-weight="700" text-anchor="middle" fill="#7a5a8c">${esc(s.name)}</text>`;
    }
  }
  // sightlines
  for (const s of m.sightlines) {
    const end = s.clear ? s.to : s.block, col = s.clear ? SIGHT : BLOCK;
    o += `<path d="M${X(s.from[0])} ${Z(s.from[2])} L${X(end[0])} ${Z(end.length === 3 ? end[2] : end[1])}" stroke="${col}" stroke-width="1.6" stroke-dasharray="6 4"><title>sightline ${esc(s.label)}: ${s.clear ? 'clear' : 'blocked by the ' + esc(s.blocked_by)}, ${f1(s.len)} m</title></path>`;
    o += `<circle cx="${X(s.from[0])}" cy="${Z(s.from[2])}" r="3.5" fill="#fff" stroke="${col}" stroke-width="1.6"/>`;
    if (!s.clear) { const bx = X(s.block[0]), bz = Z(s.block[1]); o += `<path d="M${bx - 5} ${bz - 5} L${bx + 5} ${bz + 5} M${bx + 5} ${bz - 5} L${bx - 5} ${bz + 5}" stroke="${BLOCK}" stroke-width="2.2"/>`; }
  }
  // route
  const P = m.route.pts.map((p) => [X(p.x), Z(p.z)]), ride = m.route.pts.map((p) => p.ride !== undefined);
  for (const c of m.cars) {   // car links, ridden on the route or not
    const [a, b] = c.spots.map((v) => [X(v[0]), Z(v[2])]);
    o += `<g><title>${esc(c.label)}: ${esc(sp[c.a].label)} ↔ ${esc(sp[c.b].label)}, ${secs(c.time)}</title><path d="${D(Array.from({ length: c.around ? 25 : 2 }, (_, i, n = c.around ? 24 : 1) => { const r = rideAt(c, ...c.spots, i / n); return [r[0], r[2]]; }))}" fill="none" stroke="${ROUTE}" stroke-width="2" stroke-dasharray="1.5 5" stroke-linecap="round"/>${[a, b].map((v) => `<circle cx="${v[0]}" cy="${v[1]}" r="4" fill="#fff" stroke="${ROUTE}" stroke-width="1.6"/>`).join('')}</g>`;
  }
  o += `<path d="${P.map((p, i) => `${i && !ride[i] ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ')}" stroke="#fff" stroke-width="5" fill="none" stroke-linejoin="round" opacity=".7"/>`;
  o += `<path d="${P.map((p, i) => `${i && !ride[i] ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ')}" stroke="${ROUTE}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>`;
  let acc = 40;
  for (let i = 1; i < P.length; i++) {
    const [ax, az] = P[i - 1], [bx, bz] = P[i], L = Math.hypot(bx - ax, bz - az);
    if (L < 1e-6 || ride[i]) continue;
    const ux = (bx - ax) / L, uz = (bz - az) / L;
    let d = acc;
    while (d < L) { const cx = ax + ux * d, cz = az + uz * d; o += `<path d="M${cx - ux * 6 - uz * 4} ${cz - uz * 6 + ux * 4} L${cx + ux * 3} ${cz + uz * 3} L${cx - ux * 6 + uz * 4} ${cz - uz * 6 - ux * 4}Z" fill="${ROUTE}"/>`; d += 90; }
    acc = d - L;
  }
  o += `<circle cx="${P[0][0]}" cy="${P[0][1]}" r="6" fill="${ROUTE}" stroke="#fff" stroke-width="2"/>`;
  const E = P[P.length - 1];
  o += `<rect x="${E[0] - 6}" y="${E[1] - 6}" width="12" height="12" fill="${ROUTE}" stroke="#fff" stroke-width="2"/>`;
  // labels: spaces (largest first), then avoid each other, the pins and the corner furniture
  const placed = [[W - 64, 0, W, 70], [0, H - 44, 190, H]];
  const hit = (r) => placed.some((q) => r[0] < q[2] && r[2] > q[0] && r[1] < q[3] && r[3] > q[1]);
  m.beats.forEach((b) => { placed.push([X(b.x) - 10, Z(b.z) - 10, X(b.x) + 10, Z(b.z) + 10]); });
  let labels = '';
  const sorted = order.filter(visibleAt).sort((a, b) => areaOf(b) - areaOf(a));
  for (const s of sorted) {
    const name = s.label, dim = isStair(s) ? `${sizeText(s)} · ${lvl(s.level)}→${lvl(s.top)}` : `${sizeText(s)}${s.kind === 'deck' ? ' · ' + lvl(s.level) : s.kind !== 'outdoor' ? ' · h ' + f1(s.h) : ''}`;
    const nw = tw(name, 12, 650), dw = tw(dim, 11), bw = Math.max(nw, dw) + 8;
    const x0 = X(s.x0), y0 = Z(s.z0), x1 = X(s.x1), y1 = Z(s.z1), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    const ital = s.kind === 'outdoor' ? ' font-style="italic"' : '';
    const tries = [];
    const fr = [0.5, 0.32, 0.68, 0.2, 0.8];
    if (!s.quads) for (const fy of fr) for (const fx of [0.5, 0.3, 0.7]) {
      const px = x0 + (x1 - x0) * fx, py = y0 + (y1 - y0) * fy;
      if (bw < x1 - x0 - 4 && 30 < y1 - y0 - 4) tries.push({ r: [px - bw / 2, py - 15, px + bw / 2, py + 15], two: true, inside: true });
    }
    if (!s.quads) for (const fy of fr) for (const fx of [0.5, 0.3, 0.7]) {
      const px = x0 + (x1 - x0) * fx, py = y0 + (y1 - y0) * fy;
      if (nw + 8 < x1 - x0 - 4 && 16 < y1 - y0 - 2) tries.push({ r: [px - nw / 2 - 4, py - 8, px + nw / 2 + 4, py + 8], two: false, inside: true });
    }
    const outs = [];
    if (s.quads) {   // beside the room, straight out from a point of its middle line; on it when it is wide enough
      for (const f of fr) {
        const q = s.quads[Math.min(s.quads.length - 1, Math.floor(f * s.quads.length))], e = s.arc ? 0.5 : f;
        const long = s.arc || s.w >= s.d, A = long ? lerp2(q[0], q[1], e) : lerp2(q[1], q[2], e), B = long ? lerp2(q[3], q[2], e) : lerp2(q[0], q[3], e);
        const wide = Math.hypot(A[0] - B[0], A[1] - B[1]) * k, mx = X((A[0] + B[0]) / 2), my = Z((A[1] + B[1]) / 2);
        if (wide > bw + 6 || (wide > 34 && Math.abs(A[1] - B[1]) > Math.abs(A[0] - B[0]) * 2)) tries.push({ r: [mx - bw / 2, my - 15, mx + bw / 2, my + 15], two: true });
        else if (wide > nw + 8) tries.push({ r: [mx - nw / 2 - 4, my - 8, mx + nw / 2 + 4, my + 8], two: false });
        for (const [a, b] of [[A, B], [B, A]]) {
          const L = Math.hypot(a[0] - b[0], a[1] - b[1]), vx = (a[0] - b[0]) / L, vz = (a[1] - b[1]) / L, off = 8 + Math.abs(vx) * bw / 2 + Math.abs(vz) * 15, ox = X(a[0]) + vx * off, oy = Z(a[1]) + vz * off;
          outs.push({ r: [ox - bw / 2, oy - 15, ox + bw / 2, oy + 15], two: true, lead: [X(a[0]), Z(a[1])] });
        }
      }
    } else for (const [dx, dy] of [[0, -1], [0, 1], [1, 0], [-1, 0]]) {
      const ox = dx > 0 ? x1 + 8 + bw / 2 : dx < 0 ? x0 - 8 - bw / 2 : cx;
      const oy = dy > 0 ? y1 + 8 + 15 : dy < 0 ? y0 - 8 - 15 : cy;
      outs.push({ r: [ox - bw / 2, oy - 15, ox + bw / 2, oy + 15], two: true, out: [dx, dy] });
    }
    // outside spots that do not cover another space first, then any
    const anc = new Set(); for (let p = s.parent; p; p = sp[p].parent) anc.add(p);
    const onOther = (r) => sorted.some((o) => o !== s && !anc.has(o.id) && o.kind !== 'outdoor' && (!o.quads || [0, 0.25, 0.5, 0.75, 1].some((u) => [0, 0.5, 1].some((v) => inShape(o, plan.vx + (r[0] + (r[2] - r[0]) * u) / k, plan.vz + (r[1] + (r[3] - r[1]) * v) / k)))) && r[0] < X(o.x1) && r[2] > X(o.x0) && r[1] < Z(o.z1) && r[3] > Z(o.z0));
    tries.push(...outs.filter((t) => !onOther(t.r)), ...outs.filter((t) => onOther(t.r)));
    const ok = tries.find((t) => t.r[0] >= 0 && t.r[2] <= W && t.r[1] >= 0 && t.r[3] <= H && !hit(t.r));
    if (!ok) continue;
    placed.push(ok.r);
    const lx = (ok.r[0] + ok.r[2]) / 2, ly = (ok.r[1] + ok.r[3]) / 2;
    if (ok.lead) labels += `<path d="M${clamp(ok.lead[0], ok.r[0], ok.r[2])} ${clamp(ok.lead[1], ok.r[1], ok.r[3])} L${ok.lead[0]} ${ok.lead[1]}" stroke="${FAINT}" stroke-width=".8"/>`;
    if (ok.out) {
      const ex = clamp(lx, x0, x1), ey = clamp(ly, y0, y1);
      const sx = ok.out[0] > 0 ? ok.r[0] : ok.out[0] < 0 ? ok.r[2] : lx, sy = ok.out[1] > 0 ? ok.r[1] : ok.out[1] < 0 ? ok.r[3] : ly;
      labels += `<path d="M${sx} ${sy} L${ex} ${ey}" stroke="${FAINT}" stroke-width=".8"/><circle cx="${ex}" cy="${ey}" r="1.8" fill="${FAINT}"/>`;
    }
    const halo = `stroke="${PAPER}" stroke-width="3.2" paint-order="stroke" stroke-linejoin="round"`;
    if (ok.two) labels += `<text x="${lx}" y="${ly - 2}" font-size="12" font-weight="650" text-anchor="middle" fill="${INK}" ${halo}${ital}>${esc(name)}</text><text x="${lx}" y="${ly + 11}" font-size="11" text-anchor="middle" fill="${MUTED}" ${halo}>${esc(dim)}</text>`;
    else labels += `<text x="${lx}" y="${ly + 4}" font-size="12" font-weight="650" text-anchor="middle" fill="${INK}" ${halo}${ital}>${esc(name)}</text>`;
  }
  for (const lm of m.landmarks) {
    const x = X(lm.at[0]), z = Z(lm.at[1]), t = `${lm.label} · ${f1(lm.h)} m`, w = tw(t, 11.5, 600) + 8;
    const cand = [[x + 9, z - 8], [x - w - 9, z - 8], [x - w / 2, z + 9], [x - w / 2, z - 25]].map(([a, b]) => [a, b, a + w, b + 16]).find((r) => !hit(r));
    if (cand) { placed.push(cand); labels += `<text x="${cand[0] + 4}" y="${cand[1] + 12}" font-size="11.5" font-weight="600" fill="${LANDMARK}" stroke="${PAPER}" stroke-width="3" paint-order="stroke">${esc(t)}</text>`; }
  }
  for (const st of m.structures) {
    const w = tw(st.label, 11.5, 600) + 8;
    for (const f of [0.25, 0.75, 0, 0.5, 0.12, 0.38, 0.62, 0.88]) {
      const p = st.shape === 'sphere' ? [st.centre[0], st.centre[2] + st.radius * Math.cos(f * 2 * Math.PI)] : st.shape === 'boom' ? lerp2([st.from[0], st.from[2]], [st.to[0], st.to[2]], f) : [0, 2].map((i) => st.path[Math.round(f * (st.path.length - 1))][i]);
      const x = X(p[0]), z = Z(p[1]), r = [[x - w / 2, z - 24], [x - w / 2, z + 8], [x + 12, z - 8], [x - w - 12, z - 8]].map(([a, b]) => [a, b, a + w, b + 16]).find((r) => r[0] > 0 && r[2] < W && r[1] > 0 && r[3] < H && !hit(r) && !sorted.some((s) => [0, 0.5, 1].some((u) => inShape(s, plan.vx + (r[0] + w * u) / k, plan.vz + (r[1] + 8) / k))));
      if (!r) continue;
      placed.push(r);
      labels += `<text x="${r[0] + 4}" y="${r[1] + 12}" font-size="11.5" font-weight="600" font-style="italic" fill="${LANDMARK}" stroke="${PAPER}" stroke-width="3" paint-order="stroke">${esc(st.label)}</text>`;
      break;
    }
  }
  for (const b of m.blocks || []) {   // block labels, only where the text fits inside (or the block is a single labelled mass)
    if (!b.label || !visibleAt(sp[b.space])) continue;
    const bw = (b.x1 - b.x0) * k, bh = (b.z1 - b.z0) * k, tx = tw(b.label, 10.5, 600), cx = X((b.x0 + b.x1) / 2), cy = Z((b.z0 + b.z1) / 2);
    const r = [cx - tx / 2 - 2, cy - 8, cx + tx / 2 + 2, cy + 8];
    if (tx + 6 > bw || bh < 13 || hit(r)) continue;
    placed.push(r);
    labels += `<text x="${cx}" y="${cy + 3.5}" font-size="10.5" font-weight="600" text-anchor="middle" fill="#3f3a32">${esc(b.label)}</text>`;
  }
  o += labels;
  // beat pins
  m.beats.forEach((b, i) => { o += `<g><circle cx="${X(b.x)}" cy="${Z(b.z)}" r="9" fill="${INK2}" stroke="#fff" stroke-width="1.5"/><text x="${X(b.x)}" y="${Z(b.z) + 4}" font-size="10.5" font-weight="700" text-anchor="middle" fill="#fff">${i + 1}</text><title>${esc(b.text)} (${clock(b.t)})</title></g>`; });
  // highlight
  const hl = plan.pinned || plan.hover;
  if (hl && sp[hl]) { const s = sp[hl]; o += s.quads ? `<path d="${D(outline(s))}Z" fill="none" stroke="${INK}" stroke-width="2" pointer-events="none"/>` : `<rect x="${X(s.x0)}" y="${Z(s.z0)}" width="${s.w * k}" height="${s.d * k}" fill="none" stroke="${INK}" stroke-width="2" pointer-events="none"/>`; }
  // north arrow and scale bar
  o += `<g transform="translate(${W - 34},38)"><circle r="17" fill="#fff" stroke="${INK2}" stroke-width="1"/><path d="M0 -12 L6 7 L0 3 L-6 7Z" fill="${INK2}"/><text y="-21" font-size="11" font-weight="700" text-anchor="middle" fill="${INK2}" dy="-2">N</text></g>`;
  const sb = [1, 2, 5, 10, 20, 50, 100, 200].find((v) => v * k >= 70) || 200, sbw = sb * k;
  o += `<g transform="translate(18,${H - 22})"><rect width="${sbw}" height="6" fill="#fff" stroke="${INK2}"/><rect width="${sbw / 2}" height="6" fill="${INK2}"/><text y="-5" font-size="10.5" fill="${INK2}">0</text><text x="${sbw}" y="-5" font-size="10.5" fill="${INK2}" text-anchor="middle">${sb} m</text><text x="${sbw + 14}" y="6" font-size="10.5" fill="${MUTED}">grid ${g1} m${g2 !== g1 ? ` / ${g2} m` : ''}</text></g>`;
  o += '</svg>';
  const tip = $('#tip');
  box.innerHTML = o;
  box.append(tip);
}

function planUI() {
  const m = M(), bar = $('#planBar');
  bar.innerHTML = '';
  const levels = [...new Set(m.spaces.filter((s) => !isStair(s)).map((s) => +s.level.toFixed(2)))].sort((a, b) => a - b);
  if (levels.length > 1) {
    bar.append(el('span', {}, 'Levels'));
    const mk = (label, v, col) => {
      const c = el('button', { class: 'chip' + (plan.level === v ? ' on' : '') }, (col ? `<i style="background:${col}"></i>` : '') + label);
      c.onclick = () => { plan.level = v; planUI(); renderPlan(); };
      bar.append(c);
    };
    mk('all', null);
    levels.forEach((l) => mk(lvl(l), l, levelColor(l)));
  } else {
    bar.append(el('span', {}, `<span class="chip" style="cursor:default"><i style="background:${levelColor(levels[0] ?? 0)}"></i>one level, ${lvl(levels[0] ?? 0)}</span>`));
  }
  bar.append(el('span', { class: 'spacer' }));
  bar.append(el('span', { class: 'hint' }, 'drag to pan · Ctrl + scroll or buttons to zoom · hover a space for details'));
  for (const [t, f] of [['−', 1 / 1.5], ['+', 1.5], ['fit', 0]]) {
    const b = el('button', { class: 'btn' }, t);
    b.onclick = () => { if (!f) fitPlan(); else zoomPlan(f, $('#planBox').clientWidth / 2, $('#planBox').clientHeight / 2); renderPlan(); };
    bar.append(b);
  }
  const lg = $('#planLegend');
  lg.innerHTML = `<span><svg width="26" height="8"><path d="M1 4 H25" stroke="${ROUTE}" stroke-width="2.4"/></svg>route</span>` +
    `<span><svg width="26" height="8"><path d="M1 4 H25" stroke="${INK}" stroke-width="3"/></svg>wall</span>` +
    `<span><svg width="26" height="8"><path d="M1 4 H25" stroke="${INK2}" stroke-width="1.1"/></svg>rail</span>` +
    `<span><svg width="26" height="8"><path d="M1 4 H25" stroke="${GLASS}" stroke-width="3"/></svg>window</span>` +
    `<span><svg width="26" height="8"><path d="M1 4 H25" stroke="${SIGHT}" stroke-width="1.6" stroke-dasharray="6 4"/></svg>sightline (red: blocked)</span>` +
    `<span><svg width="26" height="8"><path d="M1 4 H25" stroke="#7a5a8c" stroke-width="1.2" stroke-dasharray="10 4 2 4"/></svg>section cut</span>` +
    (m.structures.length ? `<span><svg width="26" height="10"><path d="M1 5 H25" stroke="${LANDMARK}" stroke-width="8" stroke-opacity=".28"/></svg>structure (seen, not walked)</span>` : '') +
    (m.cars.length ? `<span><svg width="26" height="8"><path d="M2 4 H25" stroke="${ROUTE}" stroke-width="2" stroke-dasharray="1.5 5" stroke-linecap="round"/></svg>car</span>` : '') +
    ((m.blocks || []).length ? `<span><svg width="14" height="14"><rect x=".5" y=".5" width="13" height="13" fill="${BLOCKC}" stroke="${BLOCKS}"/></svg>block (shelves, furniture)</span>` : '') +
    `<span><svg width="14" height="14"><rect width="14" height="14" fill="#cfd8e6"/><path d="M0 14 L14 0" stroke="rgba(40,44,50,.3)"/></svg>gallery / deck</span>` +
    `<span><svg width="14" height="14"><rect width="14" height="14" fill="#e8edf0" stroke="#a9b6bf" stroke-dasharray="3 2"/></svg>outdoor</span>`;
  $('#beatList').innerHTML = m.beats.map((b, i) => `<li><span class="pin">${i + 1}</span><span class="t">${clock(b.t)}</span><span>${esc(b.text)}</span></li>`).join('');
}
function zoomPlan(f, sx, sy) {
  const wx = plan.vx + sx / plan.k, wz = plan.vz + sy / plan.k;
  plan.k = clamp(plan.k * f, 0.4, 400);
  plan.vx = wx - sx / plan.k; plan.vz = wz - sy / plan.k;
}
(function planEvents() {
  const box = $('#planBox');
  let drag = null, raf = 0;
  const redraw = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; renderPlan(); }); };
  box.addEventListener('wheel', (e) => {
    if (!e.ctrlKey && !e.metaKey) return;
    e.preventDefault();
    const r = box.getBoundingClientRect();
    zoomPlan(Math.exp(-e.deltaY * 0.004), e.clientX - r.left, e.clientY - r.top);
    redraw();
  }, { passive: false });
  box.addEventListener('dblclick', (e) => { const r = box.getBoundingClientRect(); zoomPlan(1.8, e.clientX - r.left, e.clientY - r.top); redraw(); });
  box.addEventListener('pointerdown', (e) => { drag = { x: e.clientX, y: e.clientY, vx: plan.vx, vz: plan.vz, moved: false }; box.setPointerCapture(e.pointerId); });
  box.addEventListener('pointermove', (e) => {
    const r = box.getBoundingClientRect();
    if (drag) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 3) { drag.moved = true; box.classList.add('drag'); }
      if (drag.moved) { plan.vx = drag.vx - dx / plan.k; plan.vz = drag.vz - dy / plan.k; $('#tip').style.display = 'none'; redraw(); return; }
    }
    // hover: the topmost space under the pointer
    const wx = plan.vx + (e.clientX - r.left) / plan.k, wz = plan.vz + (e.clientY - r.top) / plan.k;
    const sp = byId(), under = M().spaces.filter((s) => visibleAt(s) && inShape(s, wx, wz, 0)).sort((a, b) => depth(b, sp) - depth(a, sp) || spaceLevel(b) - spaceLevel(a));
    const s = under[0];
    const id = s ? s.id : null;
    if (id !== plan.hover) { plan.hover = id; redraw(); }
    showTip(plan.pinned ? sp[plan.pinned] : s, e.clientX - r.left, e.clientY - r.top);
  });
  box.addEventListener('pointerup', (e) => {
    box.classList.remove('drag');
    if (drag && !drag.moved) { plan.pinned = plan.pinned === plan.hover ? null : plan.hover; redraw(); }
    drag = null;
  });
  box.addEventListener('pointerleave', () => { if (!plan.pinned) { plan.hover = null; $('#tip').style.display = 'none'; redraw(); } });
})();
function showTip(s, x, y) {
  const tip = $('#tip'), box = $('#planBox');
  if (!s) { tip.style.display = 'none'; return; }
  tip.innerHTML = `<b>${esc(s.label)}</b> <span class="m">${kindWord(s)}</span><br>${sizeText(s)}${hasCeiling(s) ? `, ${f1(s.h)} m high` : ''} · ${area(areaOf(s))} m²<br>${levelText(s)}` +
    (s.purpose ? `<div style="margin-top:4px">${esc(s.purpose)}</div>` : '') + (plan.pinned ? '<div class="m" style="margin-top:4px">pinned: click again to release</div>' : '');
  tip.style.display = 'block';
  const tw_ = tip.offsetWidth, th = tip.offsetHeight;
  tip.style.left = clamp(x + 16, 4, box.clientWidth - tw_ - 4) + 'px';
  tip.style.top = clamp(y + 16, 4, box.clientHeight - th - 4) + 'px';
}

// ------------------------------------------------------------------ sections
function clipSeg(ax, az, bx, bz, r) {
  let t0 = 0, t1 = 1;
  const dx = bx - ax, dz = bz - az, p = [-dx, dx, -dz, dz], q = [ax - r.x0, r.x1 - ax, az - r.z0, r.z1 - az];
  for (let i = 0; i < 4; i++) {
    if (Math.abs(p[i]) < 1e-12) { if (q[i] < 0) return null; continue; }
    const t = q[i] / p[i];
    if (p[i] < 0) { if (t > t1) return null; if (t > t0) t0 = t; } else { if (t < t0) return null; if (t < t1) t1 = t; }
  }
  return t1 - t0 > 1e-6 ? [t0, t1] : null;
}
// Where a line crosses a space, as [t0, t1] stretches: an arc room can be crossed twice.
function clipSpace(ax, az, bx, bz, s) {
  if (!s.quads) { const c = clipSeg(ax, az, bx, bz, s); return c ? [c] : []; }
  const dx = bx - ax, dz = bz - az, out = [];
  for (const q of s.quads) {
    let t0 = 0, t1 = 1;
    for (let i = 0; i < 4; i++) {
      const [px, pz] = q[i], [rx, rz] = q[(i + 1) % 4], [ox, oz] = q[(i + 2) % 4];
      let nx = rz - pz, nz = px - rx;
      if ((ox - px) * nx + (oz - pz) * nz < 0) { nx = -nx; nz = -nz; }   // inwards
      const a = (ax - px) * nx + (az - pz) * nz, b = dx * nx + dz * nz;
      if (Math.abs(b) < 1e-9) { if (a < 0) t1 = -1; } else if (b > 0) t0 = Math.max(t0, -a / b); else t1 = Math.min(t1, -a / b);
    }
    if (t1 - t0 > 1e-6) out.push([t0, t1]);
  }
  out.sort((a, b) => a[0] - b[0]);
  return out.reduce((m, c) => { const l = m[m.length - 1]; if (l && c[0] - l[1] < 1e-3) l[1] = Math.max(l[1], c[1]); else m.push(c); return m; }, []);
}
function figureSVG(x, yFeet, s) {
  // a 1.75 m person, feet at (x, yFeet), s px per metre
  const h = 1.75 * s, hr = 0.115 * s, top = yFeet - h;
  return `<g fill="${INK2}" opacity=".75"><circle cx="${x}" cy="${top + hr}" r="${hr}"/>` +
    `<path d="M${x - 0.21 * s} ${top + 2.25 * hr} h${0.42 * s} l${0.03 * s} ${0.62 * s} h${-0.08 * s} l-${0.02 * s} ${-0.5 * s} l0 ${0.43 * s} l${-0.05 * s} ${0.77 * s} h${-0.09 * s} l${-0.03 * s} ${-0.7 * s} l${-0.03 * s} ${0.7 * s} h${-0.09 * s} l${-0.05 * s} ${-0.77 * s} l0 ${-0.43 * s} l${-0.02 * s} ${0.5 * s} h${-0.08 * s}Z"/></g>`;
}
function renderSections() {
  const m = M(), sp = byId(), list = $('#sectionList');
  const keep = [...list.querySelectorAll('.scroll')].map((d) => d.scrollLeft);
  list.innerHTML = '';
  if (!m.sections.length) { list.innerHTML = '<div class="hint">No [[section]] in the design file.</div>'; return; }
  const avail = list.clientWidth || 1200;
  m.sections.forEach((sec, si) => {
    const [ax, az] = sec.from, [bx, bz] = sec.to, L = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / L, uz = (bz - az) / L;
    const looking = (() => { const v = [uz, -ux]; return Math.abs(v[0]) > Math.abs(v[1]) ? (v[0] > 0 ? 'E' : 'W') : (v[1] > 0 ? 'S' : 'N'); })();
    const cuts = [];
    for (const s of m.spaces) for (const c of clipSpace(ax, az, bx, bz, s)) cuts.push({ s, u0: c[0] * L, u1: c[1] * L });
    let ymin = m.ground ?? 0, ymax = (m.ground ?? 0) + 3;
    cuts.forEach(({ s }) => { const [lo, hi] = isStair(s) ? [Math.min(s.level, s.top), Math.max(s.level, s.top) + s.h] : [s.level, s.level + (s.kind === 'outdoor' ? 2.5 : s.h)]; ymin = Math.min(ymin, lo); ymax = Math.max(ymax, hi); });
    // landmarks cut or seen beyond the line (on the side we look at)
    const lms = [];
    for (const lm of m.landmarks) {
      const rx = lm.at[0] - ax, rz = lm.at[1] - az, u = rx * ux + rz * uz, beyond = rx * uz - rz * ux;
      const half = lm.shape === 'box' ? Math.max(lm.w, lm.d) / 2 : lm.r;
      if (u < -half || u > L + half || beyond < -half || beyond > 60) continue;
      lms.push({ lm, u, beyond: Math.max(0, beyond - half), half });
      ymax = Math.max(ymax, lm.level + lm.h);
    }
    // places with arcs or structure: what stands beyond the cut, as pale silhouettes, and the structure itself
    const big = m.structures.length > 0, far = [];
    const proj = (x, z) => [(x - ax) * ux + (z - az) * uz, (x - ax) * uz - (z - az) * ux];   // along the cut, beyond it
    if (big || m.spaces.some((s) => s.quads)) for (const S of m.spaces) {
      if (S.kind === 'outdoor') continue;
      const h = S.walls === 'rail' ? 1 : S.h;
      if (S.slope) {
        const [a, b] = [S.slope.p, S.slope.q].map((p) => proj(...p));
        if (a[1] + b[1] > 0) far.push({ S, d: (a[1] + b[1]) / 2, poly: [[a[0], S.level], [b[0], S.top], [b[0], S.top + h], [a[0], S.level + h]] });
        continue;
      }
      const lo = Math.min(S.level, S.top ?? S.level), hi = Math.max(S.level, S.top ?? S.level) + h;
      const seen = (S.quads || [outline(S)]).map((q) => q.map((p) => proj(...p))).filter((q) => q.reduce((t, p) => t + p[1], 0) > 0.1).flat();
      if (!seen.length) continue;
      const us = seen.map((p) => p[0]), a = Math.min(...us), b = Math.max(...us);
      far.push({ S, d: Math.max(...seen.map((p) => p[1])), poly: [[a, lo], [b, lo], [b, hi], [a, hi]] });
    }
    const shells = (m.shells || []).filter((sh) => sh.shape !== 'globe').map((sh) => { const c = sh.rims.flat().map((p) => [...proj(p[0], p[2]), p[1]]); return { sh, near: Math.min(...c.map((p) => p[1])), d: Math.max(...c.map((p) => p[1])), poly: hull(c.map((p) => [p[0], p[2]])) }; })
      .filter((f) => f.d > 0).sort((a, b) => b.d - a.d);
    shells.forEach((f) => f.poly.forEach(([, y]) => { ymin = Math.min(ymin, y); ymax = Math.max(ymax, y); }));
    far.sort((a, b) => b.d - a.d);
    far.forEach((f) => f.poly.forEach(([, y]) => { ymin = Math.min(ymin, y); ymax = Math.max(ymax, y); }));
    m.structures.forEach((st) => st.path.forEach((p) => { ymin = Math.min(ymin, p[1] - st.thickness / 2); ymax = Math.max(ymax, p[1] + st.thickness / 2); }));
    ymin -= 1.0; ymax += 1.2;
    if (sec.height) [ymin, ymax] = sec.height;
    const padL = 54, padR = 30, s = clamp(Math.min((avail - padL - padR - 4) / L, (big ? 640 : 440) / (ymax - ymin)), big ? 1.5 : 14, 60), padT = 14, padB = 34;
    const W = Math.ceil(padL + L * s + padR), H = Math.ceil(padT + (ymax - ymin) * s + padB);
    const X = (u) => padL + u * s, Y = (y) => padT + (ymax - y) * s;
    let o = `<svg width="${W}" height="${H}" font-family='${FONT}'><rect width="${W}" height="${H}" fill="${PAPER}"/>`;
    // metre grid, light
    const gy = s < 6 ? 10 : 1;
    for (let y = Math.ceil(ymin / gy) * gy; y <= ymax; y += gy) o += `<path d="M${padL} ${Y(y)} H${X(L)}" stroke="#efebe4"/>`;
    // ground
    if (m.ground !== null && m.ground !== undefined) {
      o += `<rect x="${padL}" y="${Y(m.ground)}" width="${L * s}" height="${Y(ymin) - Y(m.ground)}" fill="#e9eef2"/>`;
      o += `<path d="M${padL} ${Y(m.ground)} H${X(L)}" stroke="#93a9b8" stroke-width="1.5" stroke-dasharray="7 4"/>`;
      o += `<text x="${X(L) - 4}" y="${Y(m.ground) - 5}" font-size="11" text-anchor="end" fill="#6f8797">snow ${lvl(m.ground)}</text>`;
    }
    const shellPath = ({ sh, poly, near }, fill, op) => `<path d="${poly.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join(' ')}Z" fill="${fill}" stroke="${INK2}" stroke-width="${near <= 0 ? 1.6 : 0.8}" opacity="${op}"><title>${esc(sh.label)}</title></path>`;
    for (const f of shells) o += shellPath(f, '#fff', f.near <= 0 ? 0.9 : 0.5);
    for (const sh of m.shells || []) if (sh.shape === 'globe') { const [u, beyond] = proj(sh.centre[0], sh.centre[2]), r2 = sh.radius ** 2 - (beyond < 0 ? beyond ** 2 : 0); if (r2 > 0) o += `<circle cx="${X(u)}" cy="${Y(sh.centre[1])}" r="${Math.sqrt(r2) * s}" fill="${GLASS}" fill-opacity=".1" stroke="${INK2}" stroke-width="1.2"/>`; }
    for (const { S, poly } of far) o += `<path d="${poly.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)} ${Y(p[1]).toFixed(1)}`).join(' ')}Z" fill="${mix(fillOf(S), PAPER, 0.45)}" stroke="${FAINT}" stroke-width=".8"><title>${esc(S.label)} (beyond the cut)</title></path>`;
    const stLabels = [];
    for (const st of m.structures) {
      const P3 = st.shape === 'boom' ? Array.from({ length: 41 }, (_, i) => st.from.map((v, j) => v + (st.to[j] - v) * i / 40)) : st.path;
      const c = P3.map((p) => [...proj(p[0], p[2]), p[1]]), near = c.some((p) => Math.abs(p[1]) <= st.thickness / 2 + 0.1) && st.shape !== 'disc';
      if (st.shape === 'sphere') {
        const [u, beyond, y] = c[0], r = st.radius;
        if (beyond > -r) o += `<circle cx="${X(u)}" cy="${Y(y)}" r="${r * s}" fill="${LANDMARK}" fill-opacity="${Math.abs(beyond) < r ? 0.28 : 0.14}" stroke="${LANDMARK}" stroke-opacity=".6"><title>${esc(st.label)}</title></circle>`;
        if (beyond > -r && u > 0 && u < L) stLabels.push(`<text x="${X(u)}" y="${Math.max(padT + 12, Y(y + r) - 5)}" font-size="11" font-style="italic" font-weight="600" text-anchor="middle" fill="${LANDMARK}" stroke="${PAPER}" stroke-width="3" paint-order="stroke">${esc(st.label)}</text>`);
        continue;
      }
      let d = '', on = false, top = null;
      for (const [u, beyond, y] of c) {   // what stands in front of the cut is left out
        const show = st.shape === 'disc' || beyond >= -st.thickness / 2 - 0.1;
        if (show) { d += `${on ? 'L' : 'M'}${X(u).toFixed(1)} ${Y(y).toFixed(1)} `; if (u > 0 && u < L && y < ymax - 14 / s && (!top || y > top[1])) top = [u, y]; }
        on = show;
      }
      if (!d) continue;
      o += `<path d="${d}" fill="none" stroke="${LANDMARK}" stroke-width="${Math.max(1.6, st.thickness * s)}" stroke-opacity="${near ? 0.5 : 0.28}" stroke-linejoin="round"><title>${esc(st.label)}</title></path>`;
      if (top) stLabels.push(`<text x="${X(top[0])}" y="${Y(top[1]) - Math.max(1, st.thickness * s / 2) - 5}" font-size="11" font-style="italic" font-weight="600" text-anchor="middle" fill="${LANDMARK}" stroke="${PAPER}" stroke-width="3" paint-order="stroke">${esc(st.label)}</text>`);
    }
    // landmarks beyond (faint) then cut
    for (const { lm, u, beyond, half } of lms) {
      const x0 = X(u - half), x1 = X(u + half);
      o += beyond > 0 ? `<rect x="${x0}" y="${Y(lm.level + lm.h)}" width="${Math.max(2, x1 - x0)}" height="${lm.h * s}" fill="none" stroke="${LANDMARK}" stroke-dasharray="4 3" opacity=".6"/>`
        : `<rect x="${x0}" y="${Y(lm.level + lm.h)}" width="${Math.max(2, x1 - x0)}" height="${lm.h * s}" fill="${LANDMARK}" opacity=".9"/>`;
      o += `<text x="${x1 + 4}" y="${Y(lm.level + lm.h) + 11}" font-size="11" fill="${LANDMARK}">${esc(lm.label)}${beyond > 0 ? ` (${Math.round(beyond)} m beyond)` : ''}</text>`;
    }
    cuts.sort((a, b) => depth(a.s, sp) - depth(b.s, sp) || (a.s.kind === 'outdoor' ? -1 : 0));
    const labelBoxes = [];
    for (const { s: sp_, u0, u1 } of cuts) {
      const S = sp_, x0 = X(u0), x1 = X(u1);
      const top = isStair(S) ? Math.max(S.level, S.top) + S.h : S.level + S.h;
      if (S.kind === 'outdoor') {
        o += `<path d="M${x0} ${Y(S.level)} H${x1}" stroke="#93a9b8" stroke-width="2"/>`;
      } else if (S.kind === 'deck') {
        o += `<rect x="${x0}" y="${Y(S.level)}" width="${x1 - x0}" height="${0.22 * s}" fill="${INK2}"/>`;
      } else if (S.slope) {   // a sloping passage: floor and ceiling run parallel
        const [ya, yb] = [u0, u1].map((u) => floorAtS(S, ax + ux * u, az + uz * u)), band = (e0, e1, fill, op) => `<path d="M${x0} ${Y(ya + e0)} L${x1} ${Y(yb + e0)} L${x1} ${Y(yb + e1)} L${x0} ${Y(ya + e1)}Z" fill="${fill}" opacity="${op}"/>`;
        o += band(0, S.h, fillOf(S), S.walls === 'full' ? 0.85 : 0.35) + band(-0.3, 0, INK2, 1) + (S.walls === 'full' ? band(S.h, S.h + 0.14, INK2, 1) : '');
      } else {
        const globe = S.shell && (m.shells || []).find((sh) => sh.id === S.shell && sh.shape === 'globe');   // the air of a room in a globe stops at the glass
        if (globe) { const [u, b] = proj(globe.centre[0], globe.centre[2]), cid = `globe-${si}-${S.id}`; o += `<clipPath id="${cid}"><circle cx="${X(u)}" cy="${Y(globe.centre[1])}" r="${Math.sqrt(Math.max(0, globe.radius ** 2 - b * b)) * s}"/></clipPath>`; o += `<g clip-path="url(#${cid})">`; }
        o += `<rect x="${x0}" y="${Y(top)}" width="${x1 - x0}" height="${(top - Math.min(S.level, S.top ?? S.level)) * s}" fill="${fillOf(S)}" opacity="${depth(S, sp) ? 0.55 : 0.85}"/>`;
        if (globe) o += '</g>';
        if (S.walls === 'full' && !globe) o += `<rect x="${x0}" y="${Y(top) - 0.14 * s}" width="${x1 - x0}" height="${0.14 * s}" fill="${INK2}"/>`;
      }
      if (S.slope) { /* drawn above */ } else if (isStair(S)) {
        const n = 24, pts = [];
        for (let i = 0; i <= n; i++) { const u = u0 + (u1 - u0) * i / n; pts.push([X(u), Y(floorAtS(S, ax + ux * u, az + uz * u))]); }
        const base = Y(Math.min(S.level, S.top) - 0.15);
        o += `<path d="M${pts[0][0]} ${base} ${pts.map((p) => `L${p[0]} ${p[1]}`).join(' ')} L${pts[n][0]} ${base}Z" fill="${INK2}" opacity=".8"/>`;
      } else if (S.kind !== 'outdoor' && S.kind !== 'deck') {
        o += `<rect x="${x0}" y="${Y(S.level)}" width="${x1 - x0}" height="${0.15 * s}" fill="${INK2}"/>`;
      }
      // walls where the cut crosses this space's sides: use the real wall pieces, so doors and windows show
      for (const [u, px, pz] of [[u0, ax + ux * u0, az + uz * u0], [u1, ax + ux * u1, az + uz * u1]]) {
        if (S.quads) {
          const t = (w) => ((px - w.a[0]) * (w.b[0] - w.a[0]) + (pz - w.a[1]) * (w.b[1] - w.a[1])) / w.hi, off = (w) => Math.abs((px - w.a[0]) * w.n[0] + (pz - w.a[1]) * w.n[1]);
          const w = m.walls.find((w) => w.space === S.id && off(w) < 0.03 && t(w) > -0.01 && t(w) < w.hi + 0.01);
          if (!w) continue;
          const th = Math.max(2, w.t * s), xx = X(u) + (u === u0 ? -th : 0);
          for (const p of w.pieces) if (t(w) >= p[0] - 0.01 && t(w) <= p[1] + 0.01) o += `<rect x="${xx}" y="${Y(p[3])}" width="${w.rail ? 1.5 : th}" height="${(p[3] - p[2]) * s}" fill="${INK}"/>`;
          for (const l of m.links) if (l.g && l.kind === 'window' && l.cuts.some((c) => c[0] === S.id && c[1] === w.side) && Math.hypot(px - l.g.p[0], pz - l.g.p[1]) <= l.w / 2 + l.g.gap + 0.02) o += `<rect x="${X(u) - 1}" y="${Y(l.y1)}" width="2.5" height="${(l.y1 - l.y0) * s}" fill="${GLASS}"/>`;
          continue;
        }
        const d = { N: Math.abs(pz - S.z0), S: Math.abs(pz - S.z1), W: Math.abs(px - S.x0), E: Math.abs(px - S.x1) };
        const side = Object.keys(d).sort((a, b) => d[a] - d[b])[0];
        if (d[side] > 0.02) continue;
        const w = m.walls.find((w) => w.space === S.id && w.side === side);
        const along = side === 'N' || side === 'S' ? px : pz;
        if (w) {
          const t = Math.max(2, w.t * s), xx = X(u) + (u === u0 ? -t : 0);
          for (const p of w.pieces) if (along >= p[0] - 1e-3 && along <= p[1] + 1e-3) o += `<rect x="${xx}" y="${Y(p[3])}" width="${w.rail ? 1.5 : t}" height="${(p[3] - p[2]) * s}" fill="${INK}"/>`;
        }
        for (const l of m.links) if (l.kind === 'window' && !l.g && l.cuts.some((c) => c[0] === S.id && c[1] === side) && along >= l.u0 && along <= l.u1) o += `<rect x="${X(u) - 1}" y="${Y(l.y1)}" width="2.5" height="${(l.y1 - l.y0) * s}" fill="${GLASS}"/>`;
      }
      // label and figure
      const ly = isStair(S) ? (S.level + S.top) / 2 + 1.2 : S.level + Math.min(S.kind === 'outdoor' ? 2 : S.h, 3) * 0.62;
      const txt = S.label, sub = S.kind === 'outdoor' || S.kind === 'deck' ? lvl(S.level) : isStair(S) ? `${lvl(S.level)} → ${lvl(S.top)}` : `${lvl(S.level)} · h ${f1(S.h)}`;
      const bw = Math.max(tw(txt, 11.5, 650), tw(sub, 10.5)) + 6, cx = (x0 + x1) / 2;
      const r = [cx - bw / 2, Y(ly) - 12, cx + bw / 2, Y(ly) + 14];
      if (bw < x1 - x0 + (isStair(S) ? 30 : 0) && !labelBoxes.some((q) => r[0] < q[2] && r[2] > q[0] && r[1] < q[3] && r[3] > q[1])) {
        labelBoxes.push(r);
        o += `<text x="${cx}" y="${Y(ly)}" font-size="11.5" font-weight="650" text-anchor="middle" fill="${INK}" stroke="${PAPER}" stroke-width="3" paint-order="stroke">${esc(txt)}</text><text x="${cx}" y="${Y(ly) + 12}" font-size="10.5" text-anchor="middle" fill="${MUTED}" stroke="${PAPER}" stroke-width="3" paint-order="stroke">${sub}</text>`;
      }
      if (!isStair(S) && u1 - u0 > 2.2 && (S.kind !== 'corridor' || u1 - u0 > 6)) {
        const fx = X(u0 + 0.8);
        const inBlock = (m.blocks || []).some((b) => { const c = b.quad ? clipSpace(ax, az, bx, bz, { quads: [b.quad] })[0] : clipSeg(ax, az, bx, bz, b); return c && fx + 8 > X(c[0] * L) && fx - 8 < X(c[1] * L) && b.y1 > S.level && b.y0 < S.level + 1.75; });
        if (!inBlock && !labelBoxes.some((q) => fx + 10 > q[0] && fx - 10 < q[2] && Y(S.level + 1.75) < q[3] && Y(S.level) > q[1])) o += figureSVG(fx, Y(S.level), s);
      }
    }
    // blocks the cut passes through
    for (const b of m.blocks || []) {
      const c = b.quad ? clipSpace(ax, az, bx, bz, { quads: [b.quad] })[0] : clipSeg(ax, az, bx, bz, b);
      if (!c) continue;
      const bx0 = X(c[0] * L), bx1 = X(c[1] * L);
      o += `<rect x="${bx0}" y="${Y(b.y1)}" width="${Math.max(1.5, bx1 - bx0)}" height="${(b.y1 - b.y0) * s}" fill="${BLOCKC}" stroke="${BLOCKS}" stroke-width=".8"><title>${esc(b.label || b.id)} ${f1(b.x1 - b.x0)} × ${f1(b.z1 - b.z0)} × ${f2(b.h)} m</title></rect>`;
      const lw = tw(b.label, 10.5, 600) + 6;
      if (b.label && lw < bx1 - bx0 && b.h * s > 14) o += `<text x="${(bx0 + bx1) / 2}" y="${Y(b.y1) + 12}" font-size="10.5" font-weight="600" text-anchor="middle" fill="#3f3a32">${esc(b.label)}</text>`;
    }
    o += stLabels.join('');
    // car lines between spots near this cut
    for (const c of m.cars) {
      if (c.around) { const d = Array.from({ length: 25 }, (_, i) => { const r = rideAt(c, ...c.spots, i / 24), e = proj(r[0], r[2]); return `${i ? 'L' : 'M'}${X(e[0]).toFixed(1)} ${Y(r[1] + 1).toFixed(1)}`; }).join(' '); o += `<path d="${d}" fill="none" stroke="${ROUTE}" stroke-width="1.6" stroke-dasharray="1.5 5" stroke-linecap="round" opacity=".75"><title>${esc(c.label)}, ${secs(c.time)}</title></path>`; continue; }
      const [a, b] = c.spots.map((p) => [...proj(p[0], p[2]), p[1]]);
      if (Math.abs(a[1]) > 8 || Math.abs(b[1]) > 8) continue;
      o += `<g><title>${esc(c.label)}, ${secs(c.time)}</title><path d="M${X(a[0])} ${Y(a[2] + 1)} L${X(b[0])} ${Y(b[2] + 1)}" stroke="${ROUTE}" stroke-width="2" stroke-dasharray="1.5 5" stroke-linecap="round"/></g>`;
    }
    if (big || sec.height) o += `<rect width="${padL}" height="${H}" fill="${PAPER}"/><rect x="${X(L)}" width="${Math.max(padR, W - X(L)) + 400}" height="${H}" fill="${PAPER}"/><rect width="${W}" height="${padT}" fill="${PAPER}"/><rect y="${H - padB}" width="${W}" height="${padB}" fill="${PAPER}"/>`;
    // level ticks on the left, ruler at the bottom
    const lv = [...new Set(cuts.flatMap(({ s }) => spaceLevels(s)).concat(m.ground ?? []).map((v) => +v.toFixed(2)))].sort((a, b) => a - b);
    let lastY = 1e9;
    for (const l of lv.reverse()) { const y = Y(l); if (Math.abs(y - lastY) < 12) continue; lastY = y; o += `<path d="M${padL - 6} ${y} H${padL}" stroke="${INK2}"/><text x="${padL - 9}" y="${y + 4}" font-size="10.5" text-anchor="end" fill="${MUTED}">${lvl(l)}</text>`; }
    const rstep = s * 5 >= 40 ? 5 : s >= 3.6 ? 10 : 20;
    o += `<path d="M${padL} ${H - padB + 8} H${X(L)}" stroke="${FAINT}"/>`;
    for (let u = 0; u <= L + 1e-6; u += 1) { const major = Math.round(u) % rstep === 0; if (!major && s < 10) continue; o += `<path d="M${X(u)} ${H - padB + 8} V${H - padB + (major ? 14 : 11)}" stroke="${FAINT}"/>`; if (major) o += `<text x="${X(u)}" y="${H - padB + 26}" font-size="10" text-anchor="middle" fill="${MUTED}">${u} m</text>`; }
    o += `<text x="${padL}" y="${padT + 2}" font-size="13" font-weight="700" fill="#7a5a8c" dy="8">${esc(sec.name)}</text><text x="${X(L)}" y="${padT + 2}" font-size="13" font-weight="700" fill="#7a5a8c" dy="8" text-anchor="end">${esc(sec.name)}′</text>`;
    o += '</svg>';
    const div = el('div', { class: 'section' });
    div.append(el('div', { class: 'head' }, `<b>Section ${esc(sec.name)}</b><span>${esc(sec.label || '')}${sec.label ? ' · ' : ''}looking ${looking} · ${f1(L)} m · figure 1.75 m${W > avail ? ' · scroll sideways' : ''}</span>`));
    const sc = el('div', { class: 'scroll' }, o);
    div.append(sc);
    list.append(div);
    if (keep[si]) sc.scrollLeft = keep[si];
  });
}

// ------------------------------------------------------------------ walk (three.js)
const walk = { built: null, keys: new Set(), yaw: 0, pitch: 0, x: 0, z: 0, feet: 0, vy: 0, camY: 0, auto: null, mul: 1, lastMouse: -1e9, ceilings: true, labels: true, beatShown: -1 };
const canvas = $('#walkBox canvas.gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: FRAME });
renderer.setPixelRatio(FRAME ? 1 : Math.min(2, window.devicePixelRatio || 1));
const scene = new THREE.Scene();
const SKY = new THREE.Color('#dde4ea');
scene.background = SKY;
scene.fog = new THREE.Fog(SKY, 60, 320);
const camera = new THREE.PerspectiveCamera(60, 16 / 9, 0.05, 900);
camera.rotation.order = 'YXZ';
scene.add(new THREE.HemisphereLight(0xffffff, 0xeae6df, 1.9));
const sun = new THREE.DirectionalLight(0xffffff, 1.1);
sun.position.set(-0.45, 1, -0.3);
scene.add(sun);
const fill = new THREE.DirectionalLight(0xffffff, 0.5);
fill.position.set(0.6, 0.4, 0.8);
scene.add(fill);
const bounce = new THREE.DirectionalLight(0xfff6ea, 0.9);   // light off the floor, so ceilings and gallery undersides are not muddy
bounce.position.set(0.2, -1, 0.35);
scene.add(bounce);

class Geo {
  constructor() { this.p = []; this.n = []; this.c = []; this.e = []; this.g = []; }
  tri(a, b, c, col, g = 0) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const L = Math.hypot(...n) || 1; n = n.map((x) => x / L);
    for (const p of [a, b, c]) { this.p.push(...p); this.n.push(...n); this.c.push(col.r, col.g, col.b); this.g.push(g); }
  }
  quad(a, b, c, d, col, edges = false, g = 0) { this.tri(a, b, c, col, g); this.tri(a, c, d, col, g); if (edges) this.e.push(...a, ...b, ...b, ...c, ...c, ...d, ...d, ...a); }
  box(x0, y0, z0, x1, y1, z1, col, edges = true, grid = false) {   // grid: the top face carries the 1 m measuring grid
    if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return;
    const P = (i) => [i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0];
    const faces = [[0, 4, 6, 2], [1, 3, 7, 5], [0, 1, 5, 4], [2, 6, 7, 3], [0, 2, 3, 1], [4, 5, 7, 6]];
    faces.forEach((f, i) => this.quad(P(f[0]), P(f[1]), P(f[2]), P(f[3]), col, false, grid && i === 3 ? 1 : 0));
    if (edges) for (const [a, b] of [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]]) this.e.push(...P(a), ...P(b));
  }
  prism(q, y0, y1, col, edges = 'all', grid = false) {   // a flat quad of floor plan [[x, z] × 4] pulled up from y0 to y1; edges: all | rim (its sides 0-1 and 2-3) | none
    const lo = q.map((p) => [p[0], y0, p[1]]), hi = q.map((p) => [p[0], y1, p[1]]);
    this.quad(...hi, col, false, grid ? 1 : 0); this.quad(...lo, col);
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4;
      this.quad(lo[i], lo[j], hi[j], hi[i], col);
      if (edges === 'all') this.e.push(...lo[i], ...hi[i]);
      if (edges === 'all' || (edges === 'rim' && i % 2 === 0)) this.e.push(...lo[i], ...lo[j], ...hi[i], ...hi[j]);
    }
  }
  mesh(mat) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.setAttribute('aGrid', new THREE.Float32BufferAttribute(this.g, 1));
    return new THREE.Mesh(g, mat);
  }
  lines(mat) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.e, 3)); return new THREE.LineSegments(g, mat); }
}
// Faces flagged by the aGrid attribute (floors) get a 1 m measuring grid, a stronger line every 5 m, drawn in the shader from
// world x/z. Line width is one screen pixel (anti-aliased with fwidth) and each level fades out as its cells shrink to a few
// pixels, so it never shimmers at distance or at grazing angles. The polygon offset keeps the edge lines in front of faces.
const MAT = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
MAT.onBeforeCompile = (sh) => {
  sh.vertexShader = sh.vertexShader
    .replace('#include <common>', '#include <common>\nattribute float aGrid;\nvarying float vGrid;\nvarying vec3 vWorld;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nvGrid = aGrid;\nvWorld = (modelMatrix * vec4(position, 1.0)).xyz;');
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', '#include <common>\nvarying float vGrid;\nvarying vec3 vWorld;')
    .replace('#include <color_fragment>', `#include <color_fragment>
    {
      vec2 p = vWorld.xz, fw = max(fwidth(p), vec2(1e-5));
      float m = max(fw.x, fw.y);
      vec2 d1 = abs(fract(p + 0.5) - 0.5) / fw, d5 = abs(fract(p / 5.0 + 0.5) - 0.5) * 5.0 / fw;
      float l1 = (1.0 - min(min(d1.x, d1.y), 1.0)) * (1.0 - smoothstep(0.07, 0.2, m));
      float l5 = (1.0 - min(min(d5.x, d5.y), 1.0)) * (1.0 - smoothstep(0.3, 0.9, m));
      diffuseColor.rgb *= 1.0 - vGrid * max(l1 * 0.12, l5 * 0.24);
    }`);
};
const MAT_GROUND = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.FrontSide });
const MAT_GLASS = new THREE.MeshLambertMaterial({ color: 0xa9d0ea, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false });
const MAT_EDGE = new THREE.LineBasicMaterial({ color: 0x3a4048, transparent: true, opacity: 0.42 });
const C = (hex) => new THREE.Color(hex);

// Rings, discs and booms as surfaces; pieces that would come through a room are left out.
function structureGeo(geo, st, col) {
  const rooms = M().spaces.filter((s) => s.kind !== 'outdoor');
  const inside = ([x, y, z]) => rooms.some((s) => { if (!inShape(s, x, z, 0.12)) return false; const f = floorAtS(s, x, z); return y > f - 0.2 && y < f + s.h + 0.15; });
  const patch = (...q) => { const c = [0, 1, 2].map((i) => q.reduce((t, p) => t + p[i], 0) / 4); if (![c, ...q].some(inside)) geo.quad(...q, col); };
  const sweep = (nu, nv, at) => { for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) patch(at(i / nu, j / nv), at((i + 1) / nu, j / nv), at((i + 1) / nu, (j + 1) / nv), at(i / nu, (j + 1) / nv)); };
  const add = (o, ...vs) => o.map((v, i) => v + vs.reduce((t, [k, e]) => t + k * e[i], 0)), r = st.thickness / 2, TAU = 2 * Math.PI;
  if (st.shape === 'boom') {
    const d = new THREE.Vector3(...st.to).sub(new THREE.Vector3(...st.from)), L = d.length(); d.normalize();
    const a = new THREE.Vector3(0, 1, 0).cross(d); if (a.length() < 1e-3) a.set(1, 0, 0); a.normalize();
    const b = d.clone().cross(a).toArray(), A = a.toArray(), Dv = d.toArray();
    sweep(Math.max(1, Math.round(L / 2)), 12, (u, v) => add(st.from, [u * L, Dv], [r * Math.cos(v * TAU), A], [r * Math.sin(v * TAU), b]));
    return;
  }
  if (st.shape === 'ring' && st.section) {   // a flat band: four faces
    const [hr, ha] = st.section.map((v) => v / 2), h = st.heading * Math.PI / 180, tl = st.tilt * Math.PI / 180, e1 = [Math.sin(h), 0, -Math.cos(h)], e2 = [Math.cos(tl) * Math.cos(h), Math.sin(tl), Math.cos(tl) * Math.sin(h)];
    const e3 = new THREE.Vector3(...e1).cross(new THREE.Vector3(...e2)).toArray(), [a0, sw] = (st.arc || [0, 360]).map((v) => v * Math.PI / 180), nu = clamp(Math.round(st.radius * sw / 2), 8, 300);
    const at = (u, [a, b]) => add(st.centre, [(st.radius + a) * Math.cos(a0 + u * sw), e1], [(st.radius + a) * Math.sin(a0 + u * sw), e2], [b, e3]), K = [[-hr, -ha], [hr, -ha], [hr, ha], [-hr, ha]];
    for (let i = 0; i < nu; i++) for (let j = 0; j < 4; j++) { const q = [at(i / nu, K[j]), at((i + 1) / nu, K[j]), at((i + 1) / nu, K[(j + 1) % 4]), at(i / nu, K[(j + 1) % 4])]; geo.quad(...q, col); geo.e.push(...q[0], ...q[1]); }
    if (st.arc) for (const u of [0, 1]) geo.quad(...K.map((k) => at(u, k)), col, true);
    return;
  }
  if (st.shape === 'sphere') {
    const nu = clamp(Math.round(st.radius * 4), 24, 72);
    sweep(nu, nu / 2 | 0, (u, v) => add(st.centre, [st.radius * Math.sin(v * Math.PI) * Math.cos(u * TAU), [1, 0, 0]], [st.radius * Math.cos(v * Math.PI), [0, 1, 0]], [st.radius * Math.sin(v * Math.PI) * Math.sin(u * TAU), [0, 0, 1]]));
    return;
  }
  const h = st.heading * Math.PI / 180, tl = st.tilt * Math.PI / 180, e1 = [Math.sin(h), 0, -Math.cos(h)], e2 = [Math.cos(tl) * Math.cos(h), Math.sin(tl), Math.cos(tl) * Math.sin(h)];
  const e3 = new THREE.Vector3(...e1).cross(new THREE.Vector3(...e2)).toArray(), [a0, sw] = (st.arc || [0, 360]).map((v) => v * Math.PI / 180), nu = clamp(Math.round(st.radius * sw / 2), 16, 240);
  const at = (u, rad, up) => add(st.centre, [rad * Math.cos(a0 + u * sw), e1], [rad * Math.sin(a0 + u * sw), e2], [up, e3]);
  if (st.shape === 'ring') {
    sweep(nu, 14, (u, v) => at(u, st.radius + r * Math.cos(v * TAU), r * Math.sin(v * TAU)));
    if (st.arc) for (const u of [0, 1]) sweep(1, 14, (w, v) => at(u, st.radius + w * r * Math.cos(v * TAU), w * r * Math.sin(v * TAU)));   // cut ends
  }
  else {
    for (const up of [-r, r]) sweep(nu, 6, (u, v) => at(u, st.hole + (st.radius - st.hole) * v, up));
    for (const rad of st.hole ? [st.hole, st.radius] : [st.radius]) sweep(nu, 1, (u, v) => at(u, rad, -r + 2 * r * v));
  }
}

// The skin of a [[shell]]: a cylinder with its glazed slot and glass end, or a glazed lattice globe. Left open where a
// doorway or a neighbouring space comes through it.
function shellGeo(solid, glass, sh) {
  const m = M(), sp = byId(), out = C('#d9d6cc'), rib = C('#565d66'), TAU = 2 * Math.PI;
  const mine = (id) => id && sp[id].shell === sh.id, doors = m.links.filter((l) => l.g && l.kind !== 'window' && l.b && mine(l.a) !== mine(l.b));
  const through = doors.map((l) => sp[mine(l.a) ? l.b : l.a]);
  const open = (p) => doors.some((l) => { const r = [p[0] - l.g.p[0], p[2] - l.g.p[1]], u = r[0] * l.g.t[0] + r[1] * l.g.t[1], v = r[0] * l.g.n[0] + r[1] * l.g.n[1]; return Math.abs(u) < l.w / 2 && Math.abs(v) < 1.6 && p[1] > l.base - 0.1 && p[1] < l.base + 2.2; })
    || through.some((s) => { if (!inShape(s, p[0], p[2], 0.05)) return false; const f = floorAtS(s, p[0], p[2]); return p[1] > f - 0.1 && p[1] < f + s.h; });
  const skin = (q, pane) => { if (!open([0, 1, 2].map((i) => q.reduce((t, p) => t + p[i], 0) / 4))) (pane ? glass : solid).quad(...q, pane ? C('#ffffff') : out); };
  const bar = (a, b, w, d) => { const n = new THREE.Vector3(...d).normalize().multiplyScalar(w), t = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).cross(n).normalize().multiplyScalar(w / 2); if (open(a) || open(b)) return;
    const o = (p, i, j) => [p[0] + t.x * i - n.x * j, p[1] + t.y * i - n.y * j, p[2] + t.z * i - n.z * j]; solid.quad(o(a, 1, 0), o(b, 1, 0), o(b, -1, 0), o(a, -1, 0), rib); solid.quad(o(a, 0, 0), o(b, 0, 0), o(b, 0, 1), o(a, 0, 1), rib); };
  if (sh.shape === 'globe') {
    const nu = 32, nv = 16, c = sh.centre, at = (i, j) => { const a = i / nu * TAU, b = j / nv * Math.PI; return [c[0] + sh.radius * Math.sin(b) * Math.cos(a), c[1] + sh.radius * Math.cos(b), c[2] + sh.radius * Math.sin(b) * Math.sin(a)]; };
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
      const q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], d = q[0].map((v, k) => v - c[k]);
      skin(q, true); if (j) bar(q[0], q[1], 0.12, d); if (j > 0 && j < nv - 1) bar(...((i + j) % 2 ? [q[0], q[2]] : [q[1], q[3]]), 0.12, d); if (i % 2 === 0) bar(q[0], q[3], 0.16, d);
    }
    return;
  }
  const at = (s, r, t) => sh.from.map((v, i) => v + sh.axis[i] * s + r * (sh.e1[i] * Math.cos(t) + sh.e2[i] * Math.sin(t)));
  const ns = Math.round(sh.len / 0.4), nt = 72, hs = sh.slot ? sh.slot_width / 360 * Math.PI : -1, turn = (j) => ((j / nt + 0.5) % 1 - 0.5) * TAU;
  for (let i = 0; i < ns; i++) for (let j = 0; j < nt; j++) {
    const s0 = i / ns * sh.len, s1 = (i + 1) / ns * sh.len, a = turn(j), b = a + TAU / nt, mid = (a + b) / 2, sm = (s0 + s1) / 2;
    skin([at(s0, sh.radius, a), at(s1, sh.radius, a), at(s1, sh.radius, b), at(s0, sh.radius, b)], Math.abs(mid) < hs && sm > sh.slot_from && sm < sh.slot_to);
  }
  if (sh.slot) {   // glazing bars, slanted like the lattice
    const step = 2;
    for (let s = sh.slot_from; s < sh.slot_to - 0.1; s += step) for (let k = 0; k < 4; k++) {
      const a = (k / 4 * 2 - 1) * hs, b = ((k + 1) / 4 * 2 - 1) * hs, e = Math.min(step, sh.slot_to - s), d = at(0, 1, (a + b) / 2).map((v, i) => v - sh.from[i]);
      bar(at(s, sh.radius, a), at(s, sh.radius, b), 0.14, d); bar(at(s + (k % 2 ? e : 0), sh.radius, a), at(s + (k % 2 ? 0 : e), sh.radius, b), 0.09, d);
    }
    for (const a of [-hs, 0, hs]) for (let s = sh.slot_from; s < sh.slot_to - 0.1; s += 2) bar(at(s, sh.radius, a), at(Math.min(s + 2, sh.slot_to), sh.radius, a), 0.14, at(0, 1, a).map((v, i) => v - sh.from[i]));
  }
  for (const end of ['from', 'to']) {
    const s = end === 'from' ? 0 : sh.len, pane = sh.glass === end, R = sh.radius, nr = 10;
    for (let j = 0; j < nt; j += 2) for (let i = 0; i < nr; i++) { const r0 = R * i / nr, r1 = R * (i + 1) / nr, a = j / nt * TAU, b = (j + 2) / nt * TAU; skin([at(s, r0, a), at(s, r1, a), at(s, r1, b), at(s, r0, b)], pane && i < nr - 1); }
    if (pane) for (let j = 0; j < 12; j++) { const a = j / 12 * TAU, b = (j + 1) / 12 * TAU; bar(at(s, R * 0.9, a), at(s, R * 0.45, a), 0.14, sh.axis); bar(at(s, R * 0.45, a), at(s, R * 0.45, b), 0.14, sh.axis); bar(at(s, R * 0.45, a), at(s, R * 0.9, b), 0.1, sh.axis); }
  }
}

function buildWalk() {
  const m = M(), sp = byId();
  if (walk.built) { scene.remove(walk.built); walk.built.traverse((o) => o.geometry && o.geometry.dispose()); }
  const reach = Math.max(53, ...m.structures.map((st) => st.radius || 0));   // a very large place needs thinner haze
  scene.fog.near = Math.max(60, reach * 1.2); scene.fog.far = reach * 6; camera.far = Math.max(900, reach * 8); camera.updateProjectionMatrix();
  const root = new THREE.Group(), solid = new Geo(), ceil = new Geo(), glass = new Geo(), ground = new Geo();
  const wallCol = {}, floorCol = {};
  for (const s of m.spaces) {
    const base = s.kind === 'outdoor' ? '#f3f5f7' : levelColor(spaceLevel(s));
    wallCol[s.id] = C(s.kind === 'outdoor' ? '#eef1f3' : mix(base, '#f3f1ec', s.kind === 'corridor' ? 0.8 : 0.72));
    floorCol[s.id] = C(s.kind === 'outdoor' ? '#f4f6f8' : mix(base, s.kind === 'deck' ? '#ebe8e2' : '#b9b2a6', s.kind === 'deck' ? 0.86 : 0.78));
  }
  // floors
  for (const s of m.spaces) {
    const fc = floorCol[s.id];
    if (s.quads) {
      if (s.slope) {   // open treads: a turned stair may climb far above anything under it
        const { p, q } = s.slope, run = Math.hypot(q[0] - p[0], q[1] - p[1]), hw = (s.rise === 'N' || s.rise === 'S' ? s.w : s.d) / 2, vx = -(q[1] - p[1]) / run * hw, vz = (q[0] - p[0]) / run * hw;
        const n = Math.max(2, Math.round(Math.abs(s.top - s.level) / 0.175)), ramp = s.kind === 'ramp';
        if (ramp) {
          const c = [[p[0] - vx, s.level, p[1] - vz], [p[0] + vx, s.level, p[1] + vz], [q[0] + vx, s.top, q[1] + vz], [q[0] - vx, s.top, q[1] - vz]];
          solid.quad(...c, fc, true, 1); solid.quad(...c.map(([x, y, z]) => [x, y - 0.12, z]), fc, true);
        } else for (let i = 0; i < n; i++) {
          const a = lerp2(p, q, i / n), b = lerp2(p, q, (i + 1) / n), h = Math.max(floorAtS(s, ...a), floorAtS(s, ...b));
          solid.prism([[a[0] - vx, a[1] - vz], [a[0] + vx, a[1] + vz], [b[0] + vx, b[1] + vz], [b[0] - vx, b[1] - vz]], h - 0.3, h, i % 2 ? fc : C(mix('#' + fc.getHexString(), '#ffffff', 0.12)));
        }
      } else for (const q of s.quads) solid.prism(s.shell ? [q[1], q[2], q[3], q[0]] : q, s.level - (s.kind === 'deck' ? 0.25 : 0.12), s.level, fc, s.arc || s.shell ? 'rim' : 'all', true);
      if ((s.walls === 'full' || s.walls === 'glass') && hasCeiling(s) && !s.shell) for (const q of s.slope ? [] : s.quads) ceil.prism(q, s.level + s.h, s.level + s.h + 0.1, C('#f6f4f0'), s.arc ? 'rim' : 'all');
      if ((s.walls === 'full' || s.walls === 'glass') && s.slope) {
        const q = s.quads[0].map((p) => [p[0], floorAtS(s, ...p) + s.h, p[1]]);
        ceil.quad(...q, C('#f6f4f0'), true);
      }
      continue;
    }
    if (isStair(s)) {
      const along = s.rise === 'N' || s.rise === 'S', run = along ? s.d : s.w, dh = s.top - s.level, n = Math.max(2, Math.round(Math.abs(dh) / 0.175));
      const lo = Math.min(s.level, s.top) - 0.12;
      for (let i = 0; i < n; i++) {
        // tread i from the low end
        const f0 = i / n, f1_ = (i + 1) / n, h = Math.min(s.level, s.top) + Math.abs(dh) * (i + 1) / n;
        const lowEnd = dh > 0 ? { E: 'W', W: 'E', N: 'S', S: 'N' }[s.rise] : s.rise; // side where the stair is lowest
        let a0, a1;
        if (lowEnd === 'W') { a0 = s.x0 + s.w * f0; a1 = s.x0 + s.w * f1_; }
        else if (lowEnd === 'E') { a0 = s.x1 - s.w * f1_; a1 = s.x1 - s.w * f0; }
        else if (lowEnd === 'N') { a0 = s.z0 + s.d * f0; a1 = s.z0 + s.d * f1_; }
        else { a0 = s.z1 - s.d * f1_; a1 = s.z1 - s.d * f0; }
        const col = i % 2 ? fc : C(mix('#' + fc.getHexString(), '#ffffff', 0.12));
        if (along) solid.box(s.x0, lo, a0, s.x1, h, a1, col); else solid.box(a0, lo, s.z0, a1, h, s.z1, col);   // treads: no grid, their own steps give scale
      }
    } else if (s.kind === 'outdoor') {
      solid.box(s.x0, s.level - 0.06, s.z0, s.x1, s.level, s.z1, fc, false, true);
    } else {
      solid.box(s.x0, s.level - (s.kind === 'deck' ? 0.25 : 0.12), s.z0, s.x1, s.level, s.z1, fc, true, true);
    }
    if (s.walls === 'full' && s.kind !== 'outdoor' && s.kind !== 'deck') {
      const top = isStair(s) ? Math.max(s.level, s.top) + s.h : s.level + s.h;
      ceil.box(s.x0 - 0.1, top, s.z0 - 0.1, s.x1 + 0.1, top + 0.1, s.z1 + 0.1, C('#f6f4f0'));
    }
  }
  for (const c of m.connectors) if (c.quad) solid.prism(c.quad, c.y - 0.12, c.y, C('#bdb6aa')); else solid.box(c.x0, c.y - 0.12, c.z0, c.x1, c.y, c.z1, C('#bdb6aa'));
  for (const sh of m.shells || []) shellGeo(solid, glass, sh);
  // walls from the resolved pieces
  const railCol = C('#59606a');
  for (const w of m.walls) {
    if (w.skin) continue;
    const s = sp[w.space], col = wallCol[s.id], t = w.t;
    if (w.a) {
      const at = (u, off = 0) => { const c = lerp2(w.a, w.b, u / w.hi); return [c[0] + w.n[0] * off, c[1] + w.n[1] * off]; };
      for (const p of w.pieces) {
        const a = at(p[0]), b = at(p[1]);
        if (w.rail) {   // glass balustrade with a handrail, following the floor
          const ya = s.slope ? floorAtS(s, ...a) : p[2], yb = s.slope ? floorAtS(s, ...b) : p[2], h = s.slope ? 1 : p[3] - p[2];
          glass.quad([a[0], ya, a[1]], [b[0], yb, b[1]], [b[0], yb + h, b[1]], [a[0], ya + h, a[1]], C('#ffffff'));
          solid.quad([a[0], ya + h - 0.05, a[1]], [b[0], yb + h - 0.05, b[1]], [b[0], yb + h, b[1]], [a[0], ya + h, a[1]], railCol);
        } else if (w.glass) {   // glazed: panes, a sill rail and a post at each end
          const ya = s.slope ? floorAtS(s, ...a) : p[2], yb = s.slope ? floorAtS(s, ...b) : p[2], h = p[3] - p[2], H = s.slope ? s.h : h;
          glass.quad([a[0], ya, a[1]], [b[0], yb, b[1]], [b[0], yb + H, b[1]], [a[0], ya + H, a[1]], C('#ffffff'));
          for (const [e0, e1] of [[0, 0.1], [0.9, 0.96], [H - 0.1, H]]) if (e1 <= H) solid.quad([a[0], ya + e0, a[1]], [b[0], yb + e0, b[1]], [b[0], yb + e1, b[1]], [a[0], ya + e1, a[1]], railCol);
          for (const [c, y] of [[a, ya], [b, yb]]) solid.prism([[c[0] - 0.04, c[1] - 0.04], [c[0] + 0.04, c[1] - 0.04], [c[0] + 0.04, c[1] + 0.04], [c[0] - 0.04, c[1] + 0.04]], y, y + H, railCol, 'none');
        } else solid.prism([a, b, at(p[1], t), at(p[0], t)], p[2], p[3], col, s.arc && (w.side === 'inner' || w.side === 'outer') ? 'rim' : 'all');
      }
      continue;
    }
    const sgn = { N: -1, S: 1, E: 1, W: -1 }[w.side];
    const f0 = Math.min(w.fixed, w.fixed + sgn * t), f1x = Math.max(w.fixed, w.fixed + sgn * t);
    const parallelStair = isStair(s) && !(w.side === s.rise || w.side === { N: 'S', S: 'N', E: 'W', W: 'E' }[s.rise]);
    if (w.rail && parallelStair) {
      // a sloped balustrade following the stair
      const n = 12;
      for (let i = 0; i < n; i++) {
        const ua = w.lo + (w.hi - w.lo) * i / n, ub = w.lo + (w.hi - w.lo) * (i + 1) / n;
        const [ax, az] = pt(w.axis, ua, w.fixed), [bx, bz] = pt(w.axis, ub, w.fixed);
        const ya = floorAtS(s, ax, az), yb = floorAtS(s, bx, bz);
        glass.quad([ax, ya, az], [bx, yb, bz], [bx, yb + 1, bz], [ax, ya + 1, az], C('#ffffff'));
        solid.quad([ax, ya + 0.96, az], [bx, yb + 0.96, bz], [bx, yb + 1.02, bz], [ax, ya + 1.02, az], railCol);   // sloped handrail
      }
      continue;
    }
    for (const p of w.pieces) {
      const ext = !w.rail && (w.side === 'N' || w.side === 'S') ? t : 0;
      const u0 = p[0] - (Math.abs(p[0] - w.lo) < 1e-3 ? ext : 0), u1 = p[1] + (Math.abs(p[1] - w.hi) < 1e-3 ? ext : 0);
      if (w.rail) {
        const [a0, b0] = w.axis === 'x' ? [[u0, w.fixed - 0.02], [u1, w.fixed + 0.02]] : [[w.fixed - 0.02, u0], [w.fixed + 0.02, u1]];
        if (w.axis === 'x') glass.quad([u0, p[2], w.fixed], [u1, p[2], w.fixed], [u1, p[3], w.fixed], [u0, p[3], w.fixed], C('#ffffff'));
        else glass.quad([w.fixed, p[2], u0], [w.fixed, p[2], u1], [w.fixed, p[3], u1], [w.fixed, p[3], u0], C('#ffffff'));
        solid.box(a0[0] - 0.005, p[3] - 0.05, a0[1] - 0.005, b0[0] + 0.005, p[3], b0[1] + 0.005, railCol, false);
      } else if (w.axis === 'x') solid.box(u0, p[2], f0, u1, p[3], f1x, col);
      else solid.box(f0, p[2], u0, f1x, p[3], u1, col);
    }
  }
  // openings: door frames, glass, reveals across wall gaps
  const frameCol = C('#6a7079');
  for (const l of m.links) {
    if (l.g) {
      const B = (u0, u1, y0, y1, v0, v1, col) => solid.prism([gatePt(l.g, u0, v0), gatePt(l.g, u1, v0), gatePt(l.g, u1, v1), gatePt(l.g, u0, v1)], y0, y1, col, 'none');
      const hw = l.w / 2, adj = l.mode === 'adjacent', v0 = adj ? -0.02 : 0, v1 = adj ? l.g.gap + 0.02 : 0.1;
      if (l.kind === 'door') { B(-hw + 0.003, -hw + 0.05, l.base, l.y1 - 0.003, v0, v1, frameCol); B(hw - 0.05, hw - 0.003, l.base, l.y1 - 0.003, v0, v1, frameCol); B(-hw + 0.003, hw - 0.003, l.y1 - 0.05, l.y1 - 0.003, v0, v1, frameCol); }
      if (l.kind === 'window') {
        const [a, b] = [gatePt(l.g, -hw, (v0 + v1) / 2), gatePt(l.g, hw, (v0 + v1) / 2)];
        glass.quad([a[0], l.y0, a[1]], [b[0], l.y0, b[1]], [b[0], l.y1, b[1]], [a[0], l.y1, a[1]], C('#ffffff'));
        B(-hw + 0.003, hw - 0.003, l.y0 + 0.003, l.y0 + 0.04, v0, v1, frameCol);
      }
      if (adj && l.g.gap > 0.205) {   // close the cavity between the two walls round the opening
        const a = sp[l.a], b = sp[l.b], head = (s) => Math.max(s.level, l.base) + s.h;   // at the top of a stair, count from there
        const top = Math.min(head(a), head(b)), col = wallCol[a.id], e0 = 0.1, e1 = l.g.gap - 0.1;
        B(-hw - 0.1, -hw, l.base, top, e0, e1, col); B(hw, hw + 0.1, l.base, top, e0, e1, col);
        if (l.kind !== 'open') B(-hw, hw, l.y1, top, e0, e1, col);
        if (l.kind === 'window') B(-hw, hw, l.base, l.y0, e0, e1, col);
      }
      continue;
    }
    // frames stand 2 cm proud of both wall faces (no z-fighting with the walls they sit in)
    const f0 = Math.min(l.line_a, l.line_b) - (l.mode === 'adjacent' ? 0.02 : 0.08), f1x = Math.max(l.line_a, l.line_b) + (l.mode === 'adjacent' ? 0.02 : 0.08);
    const sgnA = { N: -1, S: 1, E: 1, W: -1 }[l.side];
    let g0 = f0, g1 = f1x;
    if (l.mode === 'outside') { g0 = Math.min(l.line_a, l.line_a + sgnA * 0.1); g1 = Math.max(l.line_a, l.line_a + sgnA * 0.1); }
    const B = (a0, y0, a1, y1, col) => (l.axis === 'x' ? solid.box(a0, y0, g0, a1, y1, g1, col, false) : solid.box(g0, y0, a0, g1, y1, a1, col, false));
    if (l.kind === 'door') {
      // inside the opening, a hair off the wall ends so no face is shared with them
      B(l.u0 + 0.003, l.base, l.u0 + 0.05, l.y1 - 0.003, frameCol); B(l.u1 - 0.05, l.base, l.u1 - 0.003, l.y1 - 0.003, frameCol); B(l.u0 + 0.003, l.y1 - 0.05, l.u1 - 0.003, l.y1 - 0.003, frameCol);
    }
    if (l.kind === 'window') {
      const mid = (g0 + g1) / 2;
      if (l.axis === 'x') glass.quad([l.u0, l.y0, mid], [l.u1, l.y0, mid], [l.u1, l.y1, mid], [l.u0, l.y1, mid], C('#ffffff'));
      else glass.quad([mid, l.y0, l.u0], [mid, l.y0, l.u1], [mid, l.y1, l.u1], [mid, l.y1, l.u0], C('#ffffff'));
      B(l.u0 + 0.003, l.y0 + 0.003, l.u1 - 0.003, l.y0 + 0.04, frameCol);
    }
    if (l.mode === 'adjacent' && Math.abs(l.line_b - l.line_a) > 0.21) {
      // close the cavity between the two walls (each wall is at most 0.1 m thick) around the opening
      const a = sp[l.a], b = sp[l.b], topW = Math.min(a.level + a.h, b.level + b.h), col = wallCol[a.id];
      const lo = Math.min(l.line_a, l.line_b) + 0.1, hi = Math.max(l.line_a, l.line_b) - 0.1;
      const R = (a0, y0, a1, y1) => (l.axis === 'x' ? solid.box(a0, y0, lo, a1, y1, hi, col, false) : solid.box(lo, y0, a0, hi, y1, a1, col, false));
      R(l.u0 - 0.1, l.base, l.u0, topW); R(l.u1, l.base, l.u1 + 0.1, topW);
      if (l.kind !== 'open') R(l.u0, l.y1, l.u1, topW);
      if (l.kind === 'window') R(l.u0, l.base, l.u1, l.y0);
    }
  }
  // blocks: plain boxes in a neutral tone, edged like the walls
  const blockCol = C(BLOCKC);
  for (const b of m.blocks || []) if (b.quad) solid.prism(b.quad, b.y0, b.y1, blockCol); else solid.box(b.x0, b.y0, b.z0, b.x1, b.y1, b.z1, blockCol);
  for (const st of m.structures) structureGeo(solid, st, C(st.section ? '#4a4d55' : '#8d959e'));
  // car stops: a disc on the floor
  for (const c of m.cars) for (const [x, y, z] of c.spots) {
    const d = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.03, 32), new THREE.MeshLambertMaterial({ color: ROUTE }));
    d.position.set(x, y + 0.015, z); root.add(d);
  }
  // landmarks
  for (const lm of m.landmarks) {
    const mesh = lm.shape === 'box' ? new THREE.Mesh(new THREE.BoxGeometry(lm.w, lm.h, lm.d), new THREE.MeshLambertMaterial({ color: LANDMARK }))
      : new THREE.Mesh(new THREE.CylinderGeometry(lm.r, lm.r, lm.h, 24), new THREE.MeshLambertMaterial({ color: LANDMARK }));
    mesh.position.set(lm.at[0], lm.level + lm.h / 2, lm.at[1]);
    root.add(mesh);
  }
  // 1.75 m figures
  const body = new THREE.CylinderGeometry(0.17, 0.13, 1.5, 12), head = new THREE.SphereGeometry(0.115, 16, 12), fmat = new THREE.MeshLambertMaterial({ color: 0xb8664a });
  for (const [x, y, z] of FRAME ? [] : m.figures) {   // no people in paint-over frames
    const b = new THREE.Mesh(body, fmat); b.position.set(x, y + 0.75, z); root.add(b);
    const h = new THREE.Mesh(head, fmat); h.position.set(x, y + 1.75 - 0.115, z); root.add(h);
  }
  // snow field with holes where buildings come up through it
  if (m.ground !== null && m.ground !== undefined) {
    const gy = m.ground, b = m.bounds, mg = 12, x0 = Math.floor(b[0] - mg), x1 = Math.ceil(b[2] + mg), z0 = Math.floor(b[1] - mg), z1 = Math.ceil(b[3] + mg), gc = C('#f2f5f8');
    const holes = m.spaces.filter((s) => (isStair(s) ? Math.max(s.level, s.top) + s.h : s.level + Math.max(s.h, 0.1)) > gy + 0.02 && (s.kind !== 'outdoor' || Math.abs(s.level - gy) < 0.05))
      .map((s) => (s.quads ? { shape: s, x0: s.x0 - 0.4, x1: s.x1 + 0.4, z0: s.z0 - 0.4, z1: s.z1 + 0.4 } : { x0: s.x0 - 0.11, x1: s.x1 + 0.11, z0: s.z0 - 0.11, z1: s.z1 + 0.11 }));
    const step = 0.5;   // a shaped space's hole follows its outline to half a cell
    for (let z = z0; z < z1; z += step) {
      let runStart = null;
      for (let x = x0; x <= x1; x += step) {
        const free = x < x1 && !holes.some((h) => x < h.x1 && x + step > h.x0 && z < h.z1 && z + step > h.z0 && (!h.shape || inShape(h.shape, x + step / 2, z + step / 2, 0.4)));
        if (free && runStart === null) runStart = x;
        if (!free && runStart !== null) { ground.quad([runStart, gy, z], [runStart, gy, z + step], [x, gy, z + step], [x, gy, z], gc); runStart = null; }
      }
    }
    const F = 600;
    ground.quad([x0 - F, gy, z0 - F], [x0 - F, gy, z1 + F], [x0, gy, z1 + F], [x0, gy, z0 - F], gc);
    ground.quad([x1, gy, z0 - F], [x1, gy, z1 + F], [x1 + F, gy, z1 + F], [x1 + F, gy, z0 - F], gc);
    ground.quad([x0, gy, z0 - F], [x0, gy, z0], [x1, gy, z0], [x1, gy, z0 - F], gc);
    ground.quad([x0, gy, z1], [x0, gy, z1 + F], [x1, gy, z1 + F], [x1, gy, z1], gc);
  }
  const solidMesh = solid.mesh(MAT);
  walk.solidMesh = solidMesh;
  root.add(solidMesh, solid.lines(MAT_EDGE), ground.mesh(MAT_GROUND));
  const cm = ceil.mesh(MAT), cl = ceil.lines(MAT_EDGE);
  cm.name = 'ceilings'; cl.name = 'ceilings';
  root.add(cm, cl);
  const gm = glass.mesh(MAT_GLASS); gm.renderOrder = 2; root.add(gm);
  scene.add(root);
  walk.built = root;
  walk.ceilMeshes = [cm, cl];
  walk.ceilMeshes.forEach((o) => { o.visible = walk.ceilings; });
  walk.solids = m.solids.map((s) => ({ ax: s.a[0], az: s.a[1], bx: s.b[0], bz: s.b[1], y0: s.y0, y1: s.y1,
    minx: Math.min(s.a[0], s.b[0]) - 0.3, maxx: Math.max(s.a[0], s.b[0]) + 0.3, minz: Math.min(s.a[1], s.b[1]) - 0.3, maxz: Math.max(s.a[1], s.b[1]) + 0.3 }));
}

function floorAt(x, z, feet) {
  let best = null;
  for (const s of M().spaces) if (inShape(s, x, z)) { const h = floorAtS(s, x, z); if (h <= feet + 0.45 && (best === null || h > best)) best = h; }
  for (const c of M().connectors) if (inShape(c, x, z, 0.02)) { if (c.y <= feet + 0.45 && (best === null || c.y > best)) best = c.y; }
  return best;
}
function collide(px, pz, feet) {
  const lo = feet + 0.3, hi = feet + 1.7, R = 0.25;
  for (let it = 0; it < 3; it++) {
    for (const s of walk.solids) {
      if (px < s.minx || px > s.maxx || pz < s.minz || pz > s.maxz || s.y1 <= lo || s.y0 >= hi) continue;
      const dx = s.bx - s.ax, dz = s.bz - s.az, L2 = dx * dx + dz * dz;
      const t = L2 ? clamp(((px - s.ax) * dx + (pz - s.az) * dz) / L2, 0, 1) : 0;
      const cx = s.ax + dx * t, cz = s.az + dz * t;
      let ex = px - cx, ez = pz - cz, d = Math.hypot(ex, ez);
      if (d < R) { if (d < 1e-6) { ex = -dz; ez = dx; d = Math.hypot(ex, ez) || 1; } px = cx + ex / d * R; pz = cz + ez / d * R; }
    }
  }
  return [px, pz];
}
function currentSpace() {
  const sp = byId();
  const c = M().spaces.filter((s) => inShape(s, walk.x, walk.z, 0.05) && Math.abs(floorAtS(s, walk.x, walk.z) - walk.feet) < 0.6);
  c.sort((a, b) => depth(b, sp) - depth(a, sp) || areaOf(a) - areaOf(b));
  return c[0] || null;
}
function setView(v) {
  walk.x = v.pos[0]; walk.z = v.pos[2]; walk.feet = v.pos[1] - M().eye; walk.camY = v.pos[1]; walk.vy = 0;
  const dx = v.look[0] - v.pos[0], dy = v.look[1] - v.pos[1], dz = v.look[2] - v.pos[2];
  walk.yaw = Math.atan2(-dx, -dz); walk.pitch = Math.atan2(dy, Math.hypot(dx, dz));
}
// Where the route is at time t. During a ride it waits at the stop it leaves from; `from` keeps a look-ahead on this side of one.
function pathAt(t, from = t) {
  const P = M().route.pts;
  if (t <= 0) return P[0];
  for (let i = 1; i < P.length; i++) {
    if (P[i].ride !== undefined && P[i].t > from && P[i - 1].t <= t) {
      const a = P[i - 1], b = P[i], f = (t - a.t) / (b.t - a.t || 1);
      if (!b.around || from !== t) return { ...a, ride: b };
      const e = f * f * (3 - 2 * f), [x, y, z] = rideAt(b, [a.x, a.y, a.z], [b.x, b.y, b.z], e);
      return { ...a, x, y, z, ride: b, riding: true };
    }
    if (P[i].t >= t) {
      const a = P[i - 1], b = P[i], f = b.t === a.t ? 0 : (t - a.t) / (b.t - a.t);
      return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, z: a.z + (b.z - a.z) * f, step: b.step };
    }
  }
  return P[P.length - 1];
}
// A point of a ride, f of the way from p to q: a straight line, or round the point `around` (a car that follows a loop),
// by way of `over` when half a turn could go either way.
function rideAt(r0, p, q, f) {
  const c = r0.around;
  if (c && r0.over) return f < 0.5 ? rideAt({ around: c }, p, r0.over, f * 2) : rideAt({ around: c }, r0.over, q, f * 2 - 1);
  if (!c) return p.map((v, i) => v + (q[i] - v) * f);
  const a = p.map((v, i) => v - c[i]), b = q.map((v, i) => v - c[i]), ra = Math.hypot(...a), rb = Math.hypot(...b);
  const w = Math.acos(clamp(a.reduce((t, v, i) => t + v * b[i], 0) / ra / rb, -1, 1)), s = Math.sin(w) || 1, r = ra + (rb - ra) * f;
  return a.map((v, i) => c[i] + r * (Math.sin((1 - f) * w) * v / ra + Math.sin(f * w) * b[i] / rb) / s);
}
// The car stop the walker stands on, as { car, to: the far stop, name: where it goes }.
function carHere() {
  let best = null;
  for (const c of M().cars) c.spots.forEach((p, i) => {
    const d = Math.hypot(p[0] - walk.x, p[2] - walk.z);
    if (Math.abs(p[1] - walk.feet) < 1 && d < 1.5 && (!best || d < best.d)) best = { d, car: c, to: c.spots[1 - i], name: byId()[i ? c.a : c.b].label };
  });
  return best;
}
function rideCar() {
  const r = carHere();
  if (!r) return false;
  walk.auto = null; walk.vy = 0;
  [walk.x, walk.feet, walk.z] = r.to; walk.camY = walk.feet + M().eye;
  return true;
}
function angDiff(a, b) { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }

function stepWalk(dt) {  // eslint-disable-line no-param-reassign
  const m = M();
  if (walk.auto && walk.auto.playing) {
    const A = walk.auto;
    A.t = Math.min(m.route.time, A.t + dt * walk.mul);
    const p = pathAt(A.t), ahead = pathAt(A.t + 2.2 / m.speed, A.t);
    walk.x = p.x; walk.z = p.z; walk.feet = p.y;
    const hx = ahead.x - p.x, hz = ahead.z - p.z;
    if (performance.now() - walk.lastMouse > 2500 && Math.hypot(hx, hz) > 0.05) {
      const k = 1 - Math.exp(-dt * 3.2 * Math.sqrt(walk.mul));
      walk.yaw += angDiff(walk.yaw, Math.atan2(-hx, -hz)) * k;
      walk.pitch += (Math.atan2(ahead.y - p.y, 2.2) * 0.6 - walk.pitch) * k;
    }
    m.beats.forEach((b, i) => { if (A.t >= b.t && A.last < b.t) showBeat(i); });
    A.last = A.t;
    if (A.t >= m.route.time) { A.playing = false; walkUI(); }
  } else {
    dt = Math.min(dt, 0.12);
    const k = walk.keys, fwd = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    const side = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0);
    if (fwd || side) {
      const sp = m.speed * (k.has('ShiftLeft') || k.has('ShiftRight') ? 2.2 : 1);
      const L = Math.hypot(fwd, side), sy = Math.sin(walk.yaw), cy = Math.cos(walk.yaw);
      const mx = (-sy * fwd + cy * side) / L * sp * dt, mz = (-cy * fwd - sy * side) / L * sp * dt;
      const n = Math.max(1, Math.ceil(Math.hypot(mx, mz) / 0.08));
      for (let i = 0; i < n; i++) {
        for (const [ox, oz] of [[mx / n, mz / n], [mx / n, 0], [0, mz / n]]) {
          const [nx, nz] = collide(walk.x + ox, walk.z + oz, walk.feet);
          const h = floorAt(nx, nz, walk.feet);
          if (h !== null) { walk.x = nx; walk.z = nz; if (h > walk.feet) walk.feet = h; break; }
        }
      }
    }
    const h = floorAt(walk.x, walk.z, walk.feet);
    if (h !== null && h < walk.feet - 0.005) { walk.vy -= 9.8 * dt; walk.feet = Math.max(h, walk.feet + walk.vy * dt); } else walk.vy = 0;
  }
  const target = walk.feet + m.eye;
  walk.camY += (target - walk.camY) * (1 - Math.exp(-dt * 14));
  if (Math.abs(target - walk.camY) > 1.5) walk.camY = target;
  camera.position.set(walk.x, walk.camY, walk.z);
  camera.rotation.set(walk.pitch, walk.yaw, 0);
}

let beatTimer = 0;
function showBeat(i) {
  const b = M().beats[i], e = $('#hudBeat');
  e.innerHTML = `<b>${i + 1}</b>&nbsp; ${esc(b.text)}`;
  e.style.opacity = 1;
  clearTimeout(beatTimer);
  beatTimer = setTimeout(() => { e.style.opacity = 0; }, 5000);
}

function hud() {
  const m = M(), s = currentSpace();
  $('#hudSpace').innerHTML = s ? `<b>${esc(s.label)}</b> <span class="m">${kindWord(s)} · ${sizeText(s)}${hasCeiling(s) ? `, ${f1(s.h)} m high` : ''} · ${levelText(s)}</span>${s.purpose ? `<div class="m">${esc(s.purpose)}</div>` : ''}` : '<span class="m">between spaces</span>';
  const car = walk.auto ? null : carHere();
  if (car) $('#hudSpace').innerHTML += `<div class="m"><b>press E</b>: ${esc(car.car.label)} to ${esc(car.name)}, ${secs(car.car.time)}</div>`;
  const ck = $('#hudClock');
  if (walk.auto) {
    const st = m.route.steps[Math.min(m.route.steps.length - 1, pathAt(walk.auto.t).step ?? 0)], ride = pathAt(walk.auto.t).ride;
    ck.style.display = 'block';
    ck.innerHTML = `<b>${clock(walk.auto.t)}</b> / ${clock(m.route.time)}${walk.mul !== 1 ? ` · ${walk.mul}×` : ''}<br><span style="opacity:.75">${walk.auto.t >= m.route.time ? 'arrived' : ride ? `${esc(ride.label)}, ${Math.ceil(ride.t - walk.auto.t)} s to go` : esc(byId()[st.space].label)}</span>`;
  } else ck.style.display = 'none';
  // labels at the openings of the current space, and landmarks
  const box = $('#labels');
  let html = '';
  if (walk.labels && !FRAME) {
    const Wd = canvas.clientWidth, Hd = canvas.clientHeight, sp = byId();
    const put = (x, y, z, text, cls = '') => {
      const v = new THREE.Vector3(x, y, z).project(camera);
      if (v.z > 1 || v.z < -1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.05) return;
      html += `<div class="${cls}" style="left:${(v.x + 1) / 2 * Wd}px;top:${(1 - v.y) / 2 * Hd}px">${esc(text)}</div>`;
    };
    if (s) for (const l of m.links) {
      if (l.kind === 'window' || (l.a !== s.id && l.b !== s.id) || !l.b) continue;
      const other = sp[l.a === s.id ? l.b : l.a], [x, z] = l.g ? gatePt(l.g, 0, l.g.gap / 2) : pt(l.axis, l.c, (l.line_a + l.line_b) / 2);
      if (Math.hypot(x - walk.x, z - walk.z) > 30) continue;
      put(x, Math.min(l.y1, l.base + 2.1) + 0.35, z, `→ ${other.label}`);
    }
    if (s) for (const c of m.cars) c.spots.forEach((p, i) => {
      if (![c.a, c.b].includes(s.id) || Math.abs(p[1] - walk.feet) > 1 || Math.hypot(p[0] - walk.x, p[2] - walk.z) > 30) return;
      put(p[0], p[1] + 1.1, p[2], `${c.label} → ${sp[i ? c.a : c.b].label}, ${secs(c.time)}`);
    });
    for (const lm of m.landmarks) {   // only when it can be seen from here
      const top = new THREE.Vector3(lm.at[0], lm.level + lm.h * 0.8, lm.at[1]), dir = top.clone().sub(camera.position), dist = dir.length();
      ray.set(camera.position, dir.normalize()); ray.far = dist - 0.5;
      if (!ray.intersectObject(walk.solidMesh, false).length) put(lm.at[0], lm.level + lm.h + 0.6, lm.at[1], lm.label, 'lm');
    }
  }
  box.innerHTML = html;
  drawMini(s);
}

const ray = new THREE.Raycaster();
function drawMini(cur) {
  const mc = $('#mini'), g = mc.getContext('2d'), m = M(), S = mc.width, k = S / 32;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, S, S);
  g.save();
  g.translate(S / 2 - walk.x * k, S / 2 - walk.z * k);
  for (const s of [...m.spaces].sort((a, b) => a.level - b.level)) {
    const here = spaceLevels(s).some((l) => Math.abs(l - walk.feet) < 0.8) || (isStair(s) && walk.feet >= Math.min(s.level, s.top) - 0.1 && walk.feet <= Math.max(s.level, s.top) + 0.1);
    g.globalAlpha = here ? 1 : 0.3;
    g.fillStyle = fillOf(s);
    g.beginPath(); outline(s).forEach(([x, z], i) => (i ? g.lineTo(x * k, z * k) : g.moveTo(x * k, z * k))); g.closePath();
    g.fill();
    g.strokeStyle = s === cur ? INK : 'rgba(40,44,50,.45)';
    g.lineWidth = s === cur ? 4 : 1.5;
    g.stroke();
  }
  g.globalAlpha = 0.8;
  g.strokeStyle = ROUTE; g.lineWidth = 2.5; g.setLineDash([6, 5]);
  g.beginPath(); m.route.pts.forEach((p, i) => (i && p.ride === undefined ? g.lineTo(p.x * k, p.z * k) : g.moveTo(p.x * k, p.z * k))); g.stroke();
  g.setLineDash([]);
  g.restore();
  g.globalAlpha = 1;
  g.translate(S / 2, S / 2); g.rotate(-walk.yaw);
  g.fillStyle = INK; g.beginPath(); g.moveTo(0, -16); g.lineTo(10, 12); g.lineTo(0, 6); g.lineTo(-10, 12); g.closePath(); g.fill();
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = MUTED; g.font = `600 22px ${FONT}`; g.fillText('N', S - 30, 30);
}

function resizeWalk() {
  const box = $('#walkBox');
  // frames: an exact size from the URL (headless --window-size is the outer window, not the viewport)
  const W = FRAME ? +(Q.get('w') || window.innerWidth) : box.clientWidth;
  const H = FRAME ? +(Q.get('h') || window.innerHeight) : Math.round(Math.min(W * 9 / 16, window.innerHeight * 0.78));
  if (FRAME) canvas.style.width = W + 'px';
  renderer.setSize(W, H, false);
  canvas.style.height = H + 'px';
  camera.aspect = W / H;
  camera.updateProjectionMatrix();
}

function walkUI() {
  const m = M(), bar = $('#walkBar');
  bar.innerHTML = '';
  const playing = walk.auto && walk.auto.playing;
  const b = el('button', { class: 'btn primary' + (playing ? ' on' : '') }, playing ? '❚❚ Pause' : walk.auto && walk.auto.t > 0 && walk.auto.t < m.route.time ? '▶ Resume the route' : '▶ Walk the route');
  b.onclick = () => {
    if (!walk.auto || walk.auto.t >= m.route.time) walk.auto = { t: 0, last: -1, playing: true };
    else walk.auto.playing = !walk.auto.playing;
    walk.lastMouse = -1e9;
    walkUI();
    $('#walkBox').focus();
  };
  bar.append(b);
  const sel = el('select', { class: 'btn', title: 'route walk speed' }, [1, 2, 4].map((v) => `<option value="${v}" ${v === walk.mul ? 'selected' : ''}>${v === 1 ? 'real time' : v + '× faster'}</option>`).join(''));
  sel.onchange = () => { walk.mul = +sel.value; };
  bar.append(sel);
  if (walk.auto) { const r = el('button', { class: 'btn' }, 'Stop'); r.onclick = () => { walk.auto = null; walkUI(); }; bar.append(r); }
  bar.append(el('span', { class: 'spacer' }));
  const tog = (label, key, fn) => {
    const l = el('label', { class: 'tog' }, `<input type="checkbox" ${walk[key] ? 'checked' : ''}> ${label}`);
    l.querySelector('input').onchange = (e) => { walk[key] = e.target.checked; fn && fn(); };
    bar.append(l);
  };
  tog('ceilings', 'ceilings', () => walk.ceilMeshes.forEach((o) => { o.visible = walk.ceilings; }));
  tog('labels', 'labels');
  const jumps = $('#jumps');
  jumps.innerHTML = '<span class="hint" style="align-self:center;margin-right:4px">Jump to</span>';
  for (const v of m.views) {
    const s = v.space ? byId()[v.space] : null;
    const c = el('button', { class: 'chip' }, (s ? `<i style="background:${strongOf(s)}"></i>` : '◎ ') + esc(v.label));
    c.onclick = () => { walk.auto = null; setView(v); walkUI(); $('#walkBox').focus(); };
    jumps.append(c);
  }
}

(function walkEvents() {
  const box = $('#walkBox');
  let dragLook = null;
  canvas.addEventListener('click', () => { if (document.pointerLockElement !== canvas && canvas.requestPointerLock) { try { const r = canvas.requestPointerLock(); if (r && r.catch) r.catch(() => {}); } catch (e) { /* drag to look instead */ } } box.focus(); });
  canvas.addEventListener('pointerdown', (e) => { if (document.pointerLockElement !== canvas) dragLook = { x: e.clientX, y: e.clientY }; });
  window.addEventListener('pointerup', () => { dragLook = null; });
  const look = (dx, dy) => { walk.yaw -= dx * 0.0024; walk.pitch = clamp(walk.pitch - dy * 0.0024, -1.45, 1.45); walk.lastMouse = performance.now(); };
  document.addEventListener('mousemove', (e) => {
    if (document.pointerLockElement === canvas) look(e.movementX, e.movementY);
    else if (dragLook) { look(e.clientX - dragLook.x, e.clientY - dragLook.y); dragLook.x = e.clientX; dragLook.y = e.clientY; }
  });
  const active = () => document.pointerLockElement === canvas || document.activeElement === box;
  const KEYS = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ShiftLeft', 'ShiftRight'];
  window.addEventListener('keydown', (e) => {
    if (active() && e.code === 'KeyE' && !e.repeat && rideCar()) { e.preventDefault(); walkUI(); return; }
    if (!active() || !KEYS.includes(e.code)) return;
    e.preventDefault();
    walk.keys.add(e.code);
    if (walk.auto && !e.code.startsWith('Shift')) { walk.auto = null; walkUI(); }
  });
  window.addEventListener('keyup', (e) => walk.keys.delete(e.code));
  window.addEventListener('blur', () => walk.keys.clear());
  box.addEventListener('blur', () => { if (document.pointerLockElement !== canvas) walk.keys.clear(); });
})();

let last = performance.now(), hudTick = 0, visible = true;
new IntersectionObserver((es) => { visible = es[0].isIntersecting; }).observe($('#walkBox'));
function loop(now) {
  const dt = Math.min(0.5, (now - last) / 1000);   // the route clock follows real time even on a slow GPU
  last = now;
  if (visible || FRAME || (walk.auto && walk.auto.playing)) {
    stepWalk(dt);
    renderer.render(scene, camera);
    if (!FRAME && (hudTick += dt) > 0.1) { hudTick = 0; hud(); }
  }
  requestAnimationFrame(loop);
}

// ------------------------------------------------------------------ boot
function startView() {
  const m = M(), want = Q.get('view');
  const cam = Q.get('cam');
  if (cam) {
    const [x, y, z, yaw, pitch] = cam.split(',').map(Number);
    walk.x = x; walk.z = z; walk.camY = y; walk.feet = y - m.eye; walk.yaw = (yaw || 0) * Math.PI / 180; walk.pitch = (pitch || 0) * Math.PI / 180;
    return;
  }
  const v = m.views.find((v) => v.name === want) || m.views.find((v) => v.name === `space:${want}`) || m.views[0];
  setView(v);
}
function renderAll(keepWalk) {
  renderHeader();
  if (!FRAME) { renderArt(); artEmpty(); renderRoute(); planUI(); renderPlan(); renderSections(); renderRooms(); }
  buildWalk();
  if (!keepWalk || floorAt(walk.x, walk.z, walk.feet + 0.5) === null) startView();
  walkUI();
}
function switchAlt(i) {
  if (i === ai) return;
  const old = M().bounds;
  ai = i;
  const b = M().bounds;
  if (Math.abs(old[0] - b[0]) + Math.abs(old[2] - b[2]) + Math.abs(old[1] - b[1]) + Math.abs(old[3] - b[3]) > 20) plan.fitted = false;
  walk.auto = null;
  const u = new URL(location.href);
  u.searchParams.set('alt', i);
  history.replaceState(null, '', u);
  renderAll(true);
}
if (FRAME) document.body.classList.add('frame');
resizeWalk();
renderAll(false);
if (Q.get('view') && !FRAME) setTimeout(() => $('#walk').scrollIntoView(), 50);
let rz = 0;
window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { resizeWalk(); if (!FRAME) { plan.fitted = false; renderRoute(); renderPlan(); renderSections(); } }, 120); });
if (FRAME) { stepWalk(0.016); stepWalk(1); renderer.render(scene, camera); }
window.__designWalk = walk;   // for headless checks
window.__designReady = true;
window.__design = { walk, stepWalk, floorAt, setView, rideCar, M, renderer, scene, camera };   // for headless checks
requestAnimationFrame(loop);
