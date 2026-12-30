// フレーム番号だけで絵が決まる（壁時計・Math.random は不使用）
const TAU = Math.PI * 2;
const cl = x => x < 0 ? 0 : x > 1 ? 1 : x;
const seg = (f, a, b) => cl((f - a) / (b - a));
const lerp = (a, b, t) => a + (b - a) * t;
const outExpo = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
const outCubic = x => 1 - Math.pow(1 - x, 3);
const inCubic = x => x * x * x;
const morphEase = x => x < .35 ? .5 * Math.pow(x / .35, 3) : 1 - .5 * Math.pow(1 - (x - .35) / .65, 3.4);
function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

let W, H, U, mode, T, L, cv, g, blo, bg, noise, sprites, N = 3000, R, shapes, links, LAY;

function layout() {
  mode = W > H * 1.2 ? 'landscape' : H > W * 1.2 ? 'portrait' : 'square';
  U = Math.min(W, H) / 1080;
  LAY = {
    landscape: { x: .085 * W, head: 158 * U, sub: 42 * U, eb: 40 * U, yHead: .555 * H, ax: .70 * W, ay: .45 * H, s: 285 * U, fin: 138 * U, finY: .30 * H },
    portrait: { x: .085 * W, head: 164 * U, sub: 47 * U, eb: 46 * U, yHead: .745 * H, ax: .5 * W, ay: .36 * H, s: 325 * U, fin: 130 * U, finY: .30 * H },
    square: { x: .085 * W, head: 132 * U, sub: 40 * U, eb: 38 * U, yHead: .855 * H, ax: .5 * W, ay: .335 * H, s: 232 * U, fin: 122 * U, finY: .205 * H }
  }[mode];
}

const mix = (h, t, k) => '#' + [1, 3, 5].map(i => Math.round(lerp(parseInt(h.substr(i, 2), 16), parseInt(t.substr(i, 2), 16), k)).toString(16).padStart(2, '0')).join('');
function sprite(col) { // 左上から光が当たる小さな玉
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  const r = x.createRadialGradient(24, 22, 1, 32, 32, 29); r.addColorStop(0, mix(col, '#ffffff', .82)); r.addColorStop(.28, mix(col, '#ffffff', .25)); r.addColorStop(.7, col); r.addColorStop(1, mix(col, '#000000', .28));
  x.fillStyle = r; x.beginPath(); x.arc(32, 32, 29, 0, TAU); x.fill(); return c;
}

function build() {
  const r = rng(T.seed); R = new Float32Array(N * 6); for (let i = 0; i < N * 6; i++) R[i] = r();
  const mk = fn => { const a = new Float32Array(N * 3); for (let i = 0; i < N; i++) { const p = fn(i, R[i * 6], R[i * 6 + 1], R[i * 6 + 2], R[i * 6 + 3]); a[i * 3] = p[0]; a[i * 3 + 1] = p[1]; a[i * 3 + 2] = p[2]; } return a; };
  const wide = mode === 'landscape' ? [7.4, 4.4] : mode === 'portrait' ? [4.0, 7.0] : [5.2, 5.2];
  const chaos = mk((i, a, b, c) => [(a - .5) * wide[0], (b - .5) * wide[1], (c - .5) * 3.4]);
  const sph = mk((i, a, b, c, d) => { const y = 1 - 2 * (i + .5) / N, q = Math.sqrt(1 - y * y), th = i * 2.399963, k = i < 130 ? 1.2 : 1.12 + (a - .5) * .12; return [Math.cos(th) * q * k, y * k, Math.sin(th) * q * k]; });
  // 130個のノードは球面全体に均等配置
  for (let i = 0; i < 130; i++) { const y = 1 - 2 * (i + .5) / 130, q = Math.sqrt(1 - y * y), th = i * 2.399963; sph[i * 3] = Math.cos(th) * q * 1.18; sph[i * 3 + 1] = y * 1.18; sph[i * 3 + 2] = Math.sin(th) * q * 1.18; }
  const mag = mk((i, a, b, c, d) => {
    if (a < .60) { const t = b * TAU, p = c * TAU, k = .09 * Math.sqrt(d); const rr = .74 + Math.cos(p) * k; return [Math.cos(t) * rr - .2, Math.sin(t) * rr - .2, Math.sin(p) * k]; }
    if (a < .86) { const t = lerp(.60, 1.12, b), p = c * TAU, k = .105 * Math.sqrt(d), n = Math.cos(p) * k * .7071; return [t - .2 + n + .0, t - .2 - n, Math.sin(p) * k]; }
    const t = b * TAU, k = .6 * Math.sqrt(c); return [Math.cos(t) * k - .2, Math.sin(t) * k - .2, (d - .5) * .1];
  });
  const bub = mk((i, a, b, c, d) => {
    const w = 1.22, h = .86, q = .26; let x, y;
    if (a < .1) { const s = b < .5 ? [[-.62, h], [-.80, h + .42]] : [[-.80, h + .42], [-.22, h]]; const t = (b * 2) % 1; x = lerp(s[0][0], s[1][0], t); y = lerp(s[0][1], s[1][1], t); }
    else {
      const A = 2 * (w - q), B = 2 * (h - q), C = q * Math.PI / 2, P = 2 * (A + B) + 4 * C; let s = b * P;
      const arcs = [[w - q, -h + q, -Math.PI / 2], [w - q, h - q, 0], [-w + q, h - q, Math.PI / 2], [-w + q, -h + q, Math.PI]];
      const lin = [[-w + q, -h, 1, 0, A], [w, -h + q, 0, 1, B], [w - q, h, -1, 0, A], [-w, h - q, 0, -1, B]];
      for (let k = 0; k < 4; k++) { if (s < lin[k][4]) { x = lin[k][0] + lin[k][2] * s; y = lin[k][1] + lin[k][3] * s; break; } s -= lin[k][4]; if (s < C || k === 3) { const an = arcs[k][2] + s / q; x = arcs[k][0] + Math.cos(an) * q; y = arcs[k][1] + Math.sin(an) * q; break; } s -= C; }
      if (y > h - .02 && x > -.60 && x < -.24) x = x < -.42 ? -.62 : -.22;
    }
    const p = c * TAU, k = .052 * Math.sqrt(d); return [x + Math.cos(p) * k, y + Math.sin(p) * k - .1, Math.sin(p * 3) * k];
  });
  shapes = { chaos, sph, mag, bub };
  links = []; for (let i = 0; i < 130; i++) { const ds = []; for (let j = 0; j < 130; j++) if (j !== i) { const dx = sph[i * 3] - sph[j * 3], dy = sph[i * 3 + 1] - sph[j * 3 + 1], dz = sph[i * 3 + 2] - sph[j * 3 + 2]; ds.push([dx * dx + dy * dy + dz * dz, j]); } ds.sort((a, b) => a[0] - b[0]); for (let k = 0; k < 4; k++) if (ds[k][1] > i || k < 2) links.push([i, ds[k][1], R[i * 6 + 4]]); }
}

const arrowH = x => x < .28 ? .2 : x < .36 ? lerp(.2, .8, (x - .28) / .08) : .8 * Math.max(0, 1 - (x - .36) / .98);
const out = new Float32Array(4); // sx, sy, 遠近倍率, 不透明度
function shapeAt(k, i, f, o) {
  const j = i * 3; let x, y, z, yaw = 0, pit = 0, ax = LAY.ax, ay = LAY.ay, s = LAY.s, al = 1;
  const a = R[i * 6], b = R[i * 6 + 1], c = R[i * 6 + 2], d = R[i * 6 + 3], B = T.beats;
  if (k === 0) { x = shapes.chaos[j] + Math.sin(f * .021 + a * 9) * .16; y = shapes.chaos[j + 1] + Math.cos(f * .018 + b * 9) * .16; z = shapes.chaos[j + 2]; ax = W / 2; ay = H / 2; s = 330 * U; yaw = f * .003; al = .25 + .65 * c; }
  else if (k === 1) { x = shapes.sph[j]; y = shapes.sph[j + 1]; z = shapes.sph[j + 2]; yaw = f * .022; pit = .28; al = i < 130 ? 1 : .55; }
  else if (k === 2) { const e = outExpo(seg(f, B.found - 6, B.found + 46)); x = shapes.mag[j]; y = shapes.mag[j + 1]; z = shapes.mag[j + 2]; yaw = lerp(-1.5, .16, e) + .05 * Math.sin(f * .06); pit = .08; ay -= (mode === 'landscape' ? .12 : .26) * s; if (mode !== 'landscape') s *= .92; if (a >= .86) al = .45 + .4 * Math.sin(f * .2 + b * 20); }
  else if (k === 3) { const e = outExpo(seg(f, B.told - 6, B.told + 46)); x = shapes.bub[j]; y = shapes.bub[j + 1]; z = shapes.bub[j + 2]; yaw = lerp(1.3, -.12, e) * 1 + .03 * Math.sin(f * .06); }
  else if (k === 4) { const e = outExpo(seg(f, B.work - 6, B.work + 46)); const u = (a + f * .0075 * (.75 + .5 * c)) % 1; x = lerp(mode === 'landscape' ? -.98 : -1.42, 1.34, u); const v = 2 * b - 1; y = v * arrowH(x) - .16; z = (d - .5) * .22; yaw = lerp(-1.2, .14, e); pit = .06; al = Math.min(1, u * 7) * Math.min(1, (1 - u) * 14) * (.45 + .55 * Math.abs(v)); }
  else { const nx = 100, ix = i % nx, iz = (i / nx) | 0; x = (ix / (nx - 1) - .5) * (mode === 'landscape' ? 12 : 8); z = iz / 29 * 6 - 1.4; const w = f - B.final; y = .22 * Math.sin(x * 1.25 + w * .055 + z * .5) + .15 * Math.sin(z * 1.6 - w * .045) - .10 * Math.sin(x * 2.6 - w * .03); y += .82; ax = W / 2; ay = mode === 'landscape' ? .70 * H : mode === 'portrait' ? .72 * H : .745 * H; s = (mode === 'landscape' ? 300 : 330) * U; pit = -.06; al = lerp(1.2, .22, iz / 29); }
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pit), sp = Math.sin(pit);
  const x1 = x * cy + z * sy, z1 = -x * sy + z * cy, y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
  const p = 4.6 / Math.max(.6, 4.6 + z2); o[0] = ax + x1 * s * p; o[1] = ay + y1 * s * p; o[2] = p; o[3] = al * cl(p * p * .95);
}

// 変形の開始は拍の少し前。拍の直後に形が読める
const morphs = () => { const B = T.beats; return [[B.connect + 6, 12, 34], [B.found - 9, 8, 21], [B.told - 9, 8, 21], [B.work - 9, 8, 21], [B.final - 8, 4, 16]]; };
const A4 = new Float32Array(4), B4 = new Float32Array(4);
function particle(i, f, o) {
  const M = morphs(); let k = 0, e = 0;
  for (let m = 0; m < 5; m++) { const [st, dl, du] = M[m]; if (f >= st) { e = seg(f, st + R[i * 6 + 5] * dl, st + R[i * 6 + 5] * dl + du); k = m; } }
  if (f < M[0][0]) { shapeAt(0, i, f, o); return; }
  if (e >= 1) { shapeAt(k + 1, i, f, o); return; }
  const q = morphEase(e); shapeAt(k, i, f, A4); shapeAt(k + 1, i, f, B4);
  const sw = Math.sin(Math.PI * q) * LAY.s * .42 * (.4 + R[i * 6 + 2]), an = R[i * 6 + 3] * TAU + q * 1.6;
  o[0] = lerp(A4[0], B4[0], q) + Math.cos(an) * sw; o[1] = lerp(A4[1], B4[1], q) + Math.sin(an) * sw; o[2] = lerp(A4[2], B4[2], q); o[3] = lerp(A4[3], B4[3], q);
}

function font(sz, w = 900, fam) { g.font = `${w} ${sz}px "${fam || L.font}"`; }
// 文字送りマスク：1文字ずつ行枠の下から出て、上へ抜ける
function reveal(s, x, y, sz, w, col, fi, fo, o = {}) {
  if (f0 < fi || f0 > (fo ?? 1e9) + 16) return 0; font(sz, w, o.fam); const ls = o.ls || 0; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const ch = [...s]; let tw = 0; const ws = ch.map(c => { const m = g.measureText(c).width + ls; tw += m; return m; });
  let px = o.align === 'center' ? x - (tw - ls) / 2 : x; g.save(); g.beginPath(); g.rect(px - sz * .1, y - sz * 1.0, tw + sz * .3, sz * 1.3); g.clip(); g.fillStyle = col;
  ch.forEach((c, i) => { const st = o.st ?? 1.6, ein = outExpo(seg(f0, fi + i * st, fi + i * st + 20)), eo = fo == null ? 0 : inCubic(seg(f0, fo + i * .5, fo + i * .5 + 9)); g.globalAlpha = 1; if (ein > 0 && eo < 1) g.fillText(c, px, y + (1 - ein) * sz * 1.35 - eo * sz * 1.4); px += ws[i]; }); g.restore(); return tw;
}
function rr(x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
let f0 = 0;

function chip(txt, x, y, sz, a, tag) {
  font(sz, 700); const tw = g.measureText(txt).width; let gw = 0; if (tag) gw = g.measureText(tag).width + sz * .9;
  const w = tw + gw + sz * 1.3, h = sz * 1.95; g.save(); g.globalAlpha = a; g.fillStyle = L.chip || L.bg; rr(x - w / 2, y - h / 2, w, h, L.radius * U); g.fill(); g.strokeStyle = L.accent; g.lineWidth = 2.5 * U; g.stroke(); g.textBaseline = 'middle'; g.textAlign = 'left';
  let px = x - w / 2 + sz * .65; if (tag) { g.fillStyle = L.accent; const tg = g.measureText(tag).width + sz * .55; rr(px - sz * .3, y - sz * .66, tg, sz * 1.32, L.radius * .6 * U); g.fill(); g.fillStyle = L.onAccent || L.bg; g.fillText(tag, px - sz * .02, y + sz * .04); px += gw; }
  g.fillStyle = L.text; g.fillText(txt, px, y + sz * .04); g.restore(); return w;
}

function draw(f) {
  f0 = f; const B = T.beats, C = T.copy; g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.drawImage(bg, 0, 0);
  g.globalCompositeOperation = L.blend; const o = out;
  // つながる線
  const la = seg(f, 20, 40) * (1 - seg(f, B.found - 9, B.found + 1));
  if (la > 0) { g.strokeStyle = L.line; g.lineWidth = 1.8 * U; const P = []; for (let i = 0; i < 130; i++) { particle(i, f, o); P.push([o[0], o[1], o[3]]); }
    for (const [a, b, d] of links) { const p = outCubic(seg(f, 18 + d * 16, 32 + d * 16)); if (p <= 0) continue; g.globalAlpha = la * .75 * P[a][2] * P[b][2]; g.beginPath(); g.moveTo(P[a][0], P[a][1]); g.lineTo(lerp(P[a][0], P[b][0], p), lerp(P[a][1], P[b][1], p)); g.stroke(); } }
  const fade = seg(f, -18, 4); // 1コマ目から見せる（サムネイル対策）
  for (let i = 0; i < N; i++) { particle(i, f, o); if (o[0] < -30 || o[0] > W + 30 || o[1] < -30 || o[1] > H + 30) continue; const c = R[i * 6 + 4], q = R[i * 6 + 5], sz = (2.6 + 4.4 * R[i * 6 + 3] * R[i * 6 + 3] + (i < 130 ? 5 : i % 23 === 0 ? 6 * q : 0)) * 2 * U * o[2] * L.beadScale * (f > B.final - 8 ? .85 : 1); g.globalAlpha = cl(o[3] * L.particleAlpha * fade); g.drawImage(c < .60 ? sprites[0] : c < .95 ? sprites[1] : sprites[2], o[0] - sz / 2, o[1] - sz / 2, sz, sz); }
  g.globalAlpha = 1;
  if (L.bloom > 0) { const bw = blo.width, bh = blo.height, bx = blo.getContext('2d'); bx.globalCompositeOperation = 'source-over'; bx.filter = `blur(${7 * U}px)`; bx.drawImage(cv, 0, 0, bw, bh); bx.filter = 'none'; g.globalAlpha = L.bloom; g.globalCompositeOperation = 'screen'; g.drawImage(blo, 0, 0, W, H); g.globalAlpha = 1; }
  g.globalCompositeOperation = 'source-over';

  // ---- 文字（光の効果より後に描き、にじませない）----
  // 冒頭：材料の札が集まる
  C.inputs.forEach((t, i) => { const st = 2 + i * 3, a = outCubic(seg(f, st, st + 9)) * (1 - seg(f, 29, 36)); if (a <= 0) return; const p = mode === 'landscape' ? [[.50, .20], [.89, .33], [.55, .79]][i] : mode === 'portrait' ? [[.27, .14], [.74, .25], [.30, .55]][i] : [[.22, .12], [.79, .22], [.21, .58]][i]; const q = morphEase(seg(f, 24 + i * 2, 50)); chip(t, lerp(p[0] * W, LAY.ax, q), lerp(p[1] * H, LAY.ay, q), lerp(mode === 'portrait' ? 42 : 36, 14, q) * U, a); });
  reveal(C.connect, LAY.x, LAY.yHead, mode === 'square' ? 128 * U : mode === 'portrait' ? 138 * U : 122 * U, L.headWeight, L.text, 5, B.found - 9);
  // 3つの支援
  C.services.forEach((s, i) => {
    const st = [B.found, B.told, B.work][i], en = [B.told, B.work, B.final][i] - 9; if (f < st - 6 || f > en + 16) return;
    reveal(s.no, LAY.x, LAY.yHead - LAY.head * 1.22, LAY.eb, 500, L.accentText || L.accent, st - 2, en, { fam: L.mono });
    reveal(s.name, LAY.x + LAY.eb * 1.9, LAY.yHead - LAY.head * 1.22, LAY.eb, 700, L.accentText || L.accent, st - 1, en, { st: .8 });
    reveal(s.head, LAY.x, LAY.yHead, LAY.head, L.headWeight, L.text, st - 3, en, { st: 1.5 });
    reveal(s.sub, LAY.x, LAY.yHead + LAY.sub * 2.05, LAY.sub, 500, L.sub, st + 6, en, { st: .5 });
  });
  const ax = LAY.ax, ay = LAY.ay, s = LAY.s;
  { // 検索窓
    const a = outCubic(seg(f, B.found + 8, B.found + 18)) * (1 - seg(f, B.told - 10, B.told - 4)); if (a > 0) { const q = C.query, sz = (mode === 'portrait' ? 46 : 38) * U; font(sz, 700); const tw = g.measureText(q).width, w = tw + sz * 3, h = sz * 2.1, x = ax - w / 2, y = ay + s * (mode === 'landscape' ? 1.17 : 1.0); g.save(); g.globalAlpha = a; g.fillStyle = L.chip || L.bg; rr(x, y, w, h, L.radius * U); g.fill(); g.strokeStyle = L.accent; g.lineWidth = 3 * U; g.stroke(); g.beginPath(); g.arc(x + sz * 1.15, y + h * .46, sz * .3, 0, TAU); g.moveTo(x + sz * 1.37, y + h * .46 + sz * .22); g.lineTo(x + sz * 1.62, y + h * .46 + sz * .47); g.stroke(); const n = Math.floor(seg(f, B.found + 14, B.found + 32) * [...q].length); g.fillStyle = L.text; g.textBaseline = 'middle'; g.textAlign = 'left'; const sub = [...q].slice(0, n).join(''); g.fillText(sub, x + sz * 2, y + h * .52); if (n < [...q].length) { g.fillStyle = L.accent; g.fillRect(x + sz * 2.05 + g.measureText(sub).width, y + h * .25, 3 * U, h * .5); } g.restore(); }
  }
  { // 吹き出しの中：確認する3項目
    const outA = 1 - seg(f, B.work - 10, B.work - 4); const sz = s * .235; C.facts.forEach((t, i) => { const p = seg(f, B.told + 11 + i * 5, B.told + 21 + i * 5), a = outCubic(p) * outA; if (a <= 0) return; const y = ay - s * .1 + (i - 1) * s * .46, x = ax - s * .78; g.save(); g.globalAlpha = a; g.fillStyle = L.accent; g.beginPath(); g.arc(x, y, sz * .56, 0, TAU); g.fill(); g.strokeStyle = L.onAccent || L.bg; g.lineWidth = sz * .15; g.lineCap = g.lineJoin = 'round'; const c = seg(f, B.told + 15 + i * 5, B.told + 23 + i * 5); g.beginPath(); g.moveTo(x - sz * .25, y); const m = cl(c * 2.5); g.lineTo(x - sz * .25 + sz * .18 * m, y + sz * .19 * m); if (c > .4) { const n = (c - .4) / .6; g.lineTo(x - sz * .07 + sz * .33 * n, y + sz * .19 - sz * .4 * n); } g.stroke(); font(sz, 700); g.fillStyle = L.text; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillText(t, x + sz * .95 + (1 - outCubic(p)) * sz * .6, y + sz * .04); g.restore(); });
  }
  { // AIと人の分担
    const oa = 1 - seg(f, B.final - 11, B.final - 5), sz = (mode === 'landscape' ? 33 : mode === 'portrait' ? 38 : 34) * U; const dx = mode === 'landscape' ? .86 : mode === 'portrait' ? .74 : .98; C.flow.forEach(([k, t], i) => { const a = outCubic(seg(f, B.work + 12 + i * 8, B.work + 22 + i * 8)) * oa; if (a > 0) chip(t, ax + (mode === 'landscape' ? s * .1 : 0) + (i ? 1 : -1) * s * dx * (i ? .98 : 1.02), ay + s * 1.08, sz, a, k); });
  }
  // 結び
  const F = C.final[mode === 'landscape' ? 'landscape' : 'other'], z = LAY.fin, st = B.final; F.forEach((t, i) => reveal(t, W / 2, LAY.finY + i * z * 1.3, z, L.headWeight, L.text, st + 9 + i * 6, null, { align: 'center', st: 1.4 }));
  const by = LAY.finY + (F.length - 1) * z * 1.3; drawBrand(f, st + 34, by + z * (mode === 'landscape' ? 1.25 : 1.35)); wipe(f);
}
// 緑の円が矢印の先から広がって画面を覆い、中央から白く開く
function wipe(f) {
  const b = T.beats.final, D = Math.hypot(W, H); if (f < b - 13 || f > b + 17) return; g.save(); g.fillStyle = L.accent; g.beginPath();
  if (f < b) { const e = Math.pow(seg(f, b - 13, b), 2.6), x = LAY.ax + LAY.s * 1.1, y = LAY.ay - LAY.s * .16; g.arc(x, y, D * e, 0, TAU); g.fill(); }
  else { const e = outCubic(seg(f, b + 2, b + 17)); g.rect(0, 0, W, H); if (e > 0) g.arc(W / 2, H * .45, D * .56 * e, 0, TAU, true); g.fill('evenodd'); }
  g.restore();
}
let logo = null;
function drawBrand(f, fi, y) {
  const C = T.copy, k = mode === 'landscape' ? 1 : 1.12, a = outCubic(seg(f, fi - 4, fi + 12)); g.save(); g.fillStyle = L.accent; g.globalAlpha = a; g.fillRect(W / 2 - 60 * U * a, y - 58 * U * k, 120 * U * a, 3 * U); g.restore();
  if (logo) { const lh = L.logoH * U * k, lw = lh * logo.width / logo.height; g.save(); g.globalAlpha = a; g.drawImage(logo, W / 2 - lw / 2, y - lh * .22 + (1 - a) * 20 * U, lw, lh); g.restore(); }
  else reveal(C.company, W / 2, y + 42 * U * k, 50 * U * k, 700, L.text, fi, null, { align: 'center', st: .5 });
  reveal(C.place + '　' + C.url, W / 2, y + 124 * U * k, 34 * U * k, 500, L.sub, fi + 8, null, { align: 'center', st: .3 });
}

window.setup = async (w, h, tl, look, logoUrl) => {
  W = w; H = h; T = tl; L = look; cv = document.createElement('canvas'); cv.width = W; cv.height = H; g = cv.getContext('2d', { willReadFrequently: true });
  layout(); blo = document.createElement('canvas'); blo.width = W >> 2; blo.height = H >> 2; bg = document.createElement('canvas'); bg.width = W; bg.height = H; const b = bg.getContext('2d'); b.fillStyle = L.bg; b.fillRect(0, 0, W, H); const r = b.createRadialGradient(LAY.ax, LAY.ay, 0, LAY.ax, LAY.ay, Math.max(W, H) * .62); r.addColorStop(0, L.bgGlow); r.addColorStop(1, L.bg); b.fillStyle = r; b.fillRect(0, 0, W, H);
  sprites = [sprite(L.accent), sprite(L.accent2), sprite(L.spark)]; const all = JSON.stringify(T.copy) + '0123456789'; await Promise.all([500, 700, 900].map(k => document.fonts.load(`${k} 40px "${L.font}"`, all)).concat(document.fonts.load(`500 40px "${L.mono}"`, all)));
  if (logoUrl) { logo = new Image(); logo.src = logoUrl; await logo.decode(); } build();
  const m = rng(7); noise = new Float32Array(65536); for (let i = 0; i < 65536; i++) noise[i] = (m() + m() - 1) * 1.1; document.body.appendChild(cv);
  return [...document.fonts].filter(x => x.status === 'loaded').length;
};
window.still = f => { draw(f); };
window.frame = async f => {
  const S = T.subframes, n = W * H * 4, acc = new Float32Array(n); let im; for (let s = 0; s < S; s++) { draw(f + (s / S) * T.shutter); im = g.getImageData(0, 0, W, H); const d = im.data; for (let i = 0; i < n; i++) acc[i] += d[i]; }
  const d = im.data, r = rng(f * 7919 + 1); const ox = (r() * 65536) | 0; for (let i = 0, p = 0; i < n; i += 4, p++) { const q = noise[(ox + p * 31 + ((p / W) | 0) * 977) & 65535]; d[i] = acc[i] / S + q * L.noise + .5; d[i + 1] = acc[i + 1] / S + q * L.noise + .5; d[i + 2] = acc[i + 2] / S + q * L.noise + .5; d[i + 3] = 255; }
  g.putImageData(im, 0, 0); const bl = await new Promise(r => cv.toBlob(r, 'image/png')); const u = new Uint8Array(await bl.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s);
};
