/* Trip radar: full-page (4x6) Scriptable widget. The phone holds only a small loader (Trip Radar.js); this file, the pins, the plan and the
   map tiles all come from GitHub, so a push here updates the widget. Pins and plan are read straight out of index.html (Seoul) and shanghai.js.
   core() is plain JavaScript with no Scriptable in it, so it can be tested on a computer. */
const SITE = "https://pdf-file0.github.io/seoul-trckr-2026/";

/* ================= core: draws the still picture ================= */
function core({ art, tiles, pins, plan, stations, city, pos, fixT, estimated, now, filter, size = [338, 550], lift }) {
  const S = 3, [W, H] = size, BW = W * S, BH = H * S, buf = new Uint8Array(BW * BH), pal = [], pi = {};
  const C = hex => { if (hex in pi) return pi[hex]; pal.push(hex); return pi[hex] = pal.length - 1; };
  const box = (x, y, w, h, c) => { let x0 = Math.max(clip[0], Math.round(x * S)), x1 = Math.min(clip[2], Math.round((x + w) * S)), y0 = Math.max(clip[1], Math.round(y * S)), y1 = Math.min(clip[3], Math.round((y + h) * S)); const k = C(c); if (x1 > x0) for (let j = y0; j < y1; j++) buf.fill(k, j * BW + x0, j * BW + x1); };
  let clip = [0, 0, BW, BH];
  const M = art.meta[city], TZ = city === "sh" ? 8 : 9, HR = 36e5;
  const proj = (la, ln) => [(ln - M.lng0) * M.kx, (M.lat0 - la) * M.ky];
  const lt = t => new Date(t + TZ * HR), p2 = n => (n < 10 ? "0" : "") + n, hm = t => p2(lt(t).getUTCHours()) + ":" + p2(lt(t).getUTCMinutes());
  const MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(" "), dk = t => lt(t).toISOString().slice(0, 10);
  const COMP = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"], dir = (a, b) => COMP[Math.round(((Math.atan2(b[0] - a[0], a[1] - b[1]) * 180 / Math.PI + 360) % 360) / 45) % 8];
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), fmtD = d => d < 1000 ? Math.round(d / 10) * 10 + " M" : (d / 1000).toFixed(d < 1e4 ? 1 : 0) + " KM";

  /* text */
  const clean = s => String(s).replace(/[’‘]/g, "'").replace(/\u2013/g, "-").replace(/[^\x20-\x7e·…°₩é—×©]+/g, "").replace(/\(\s*\)/g, "").replace(/^[\s,.]+/, "").replace(/· , /g, "· ");
  const tw = (s, f) => { let w = 0; for (const ch of clean(s)) { const g = art.FT[f][ch]; if (g) w += g[0]; } return w / S; };
  const cut = (s, f, max) => { s = clean(s); if (tw(s, f) <= max) return s; while (s && tw(s + "…", f) > max) s = s.slice(0, -1); return s.trimEnd() + "…"; };
  const text = (s, x, y, f, col, edge) => { // x,y is the top left, in points
    s = clean(s); const X = Math.round(x * S), Y = Math.round(y * S) - 4, run = (px, k, g) => { for (let i = 1; i < g.length; i += 3) for (let q = -px; q <= px; q++) { const j = Y + g[i] + q; if (j < clip[1] || j >= clip[3]) continue; const a = Math.max(clip[0], cx + g[i + 1] - px), b = Math.min(clip[2], cx + g[i + 1] + g[i + 2] + px); if (b > a) buf.fill(k, j * BW + a, j * BW + b); } };
    let cx; for (const pass of edge ? [1, 0] : [0]) { cx = X; const k = C(pass ? edge : col); for (const ch of s) { const g = art.FT[f][ch]; if (!g) continue; run(pass ? 4 : 0, k, g); cx += g[0]; } }
  };
  const FH = { v15: 15, v17: 17, v20: 20, p6: 6, p8: 8 };
  const right = (s, x, y, f, col, edge) => text(s, x - tw(s, f), y, f, col, edge);
  const spr = (rows, colors, x, y, u) => { for (let j = 0; j < rows.length; j++) for (let i = 0; i < rows[j].length; i++) { const c = colors[rows[j][i]]; if (c) box(x + i * u, y + j * u, u, u, c); } };

  const INK = "#050b1c", NAVY = "#0b1838", LINE = "#2b5d9e", CREAM = "#fff4d6", MUT = "#8fb0de", YEL = "#ffd23f", CY = "#6fe0ff", GRN = "#5cff9d", PINK = "#ff3d6e", EDGE = "#040915";
  const frame = (x, y, w, h, fill) => { box(x, y, w, h, LINE); box(x + 2, y + 2, w - 4, h - 4, fill); };
  const badge = (cat, x, y, u, ring) => { // 14x16 pin, tip at the bottom
    const col = (art.CAT[cat] || art.CAT.plan)[1], rim = ring || "#0a0f22";
    for (let j = 0; j < 14; j++) for (let i = 0; i < 14; i++) { const r = Math.hypot(i - 6.5, j - 6.5); if (r <= 6.9) box(x + i * u, y + j * u, u, u, r > 5.7 ? rim : col); }
    box(x + 6 * u, y + 14 * u, 2 * u, u, rim); box(x + 7 * u, y + 15 * u, u, u, rim); spr(art.ICON[cat] || art.ICON.plan, { x: "#0a0f22", w: "#ffffff" }, x + 3 * u, y + 3 * u, u);
  };

  /* what counts for each filter: FOOD, CAFE, DESSERT, or everything you could go to */
  const ALL = ["food", "cafe", "sweet", "card", "skin", "shoe", "fit", "brand", "spa", "nature", "fun", "ice", "club"], cats = filter === "all" ? ALL : [filter];
  const P = pins.map(a => { const q = proj(a[4], a[5]); return { id: a[0], cat: a[1], n: a[2], note: a[3], la: a[4], ln: a[5], q: a[6], x: q[0], y: q[1] }; }), byId = Object.fromEntries(P.map(p => [p.id, p]));
  const cur = plan.find(e => e.s <= now && now < e.e && byId[e.p]), next = plan.find(e => e.s > now && byId[e.p]);
  let me = pos ? proj(pos[0], pos[1]) : null, guess = estimated;
  if (!me) { const e = cur || [...plan].reverse().find(e => e.e <= now && now - e.e < 4 * HR && byId[e.p]), p = e ? byId[e.p] : byId.home || P[0]; me = [p.x, p.y]; guess = true; }
  const near = P.filter(p => cats.includes(p.cat)).map(p => ({ p, d: dist(me, [p.x, p.y]) })).sort((a, b) => a.d - b.d);

  box(0, 0, W, H, INK);
  /* header */
  text(city === "sh" ? "SHANGHAI" : "SEOUL", 28, 14, "p8", "#8fd3ff");
  const day = MON[lt(now).getUTCMonth()] + " " + lt(now).getUTCDate(); box(W - 142, 9, 132, 20, "#1b3b2a"); box(W - 140, 11, 128, 16, "#020812"); text(day, W - 135, 15, "p8", GRN);
  /* plan banner */
  frame(10, 36, W - 20, 46, NAVY); const tgt = cur || (next && next.s - now < 6 * HR ? next : null), tag = cur ? "NOW" : tgt ? "NEXT" : "FREE", tc = cur ? [PINK, "#ffffff"] : tgt ? [YEL, "#2a1800"] : [GRN, "#002a14"];
  box(12, 38, 52, 42, tc[0]); text(tag, 38 - tw(tag, "p8") / 2, 55, "p8", tc[1]);
  let title = "FREE ROAM", meta = "PICKS BELOW"; const q = tgt && byId[tgt.p], td = q ? dist(me, [q.x, q.y]) : 0;
  if (cur) { title = cur.l; meta = "UNTIL " + hm(cur.e) + (next && next.s - cur.e < 4 * HR ? " · THEN " + byId[next.p].n : ""); }
  else if (tgt) { title = tgt.l; meta = hm(tgt.s) + (td > 60 ? " · " + fmtD(td) + " " + dir(me, [q.x, q.y]) : " · YOU ARE HERE"); }
  else if (next) meta = "NEXT PLAN " + MON[lt(next.s).getUTCMonth()] + " " + lt(next.s).getUTCDate() + " " + hm(next.s);
  text(cut(title.toUpperCase(), "v20", W - 86), 71, 40, "v20", CREAM); text(cut(meta, "v17", W - 86), 71, 61, "v17", CY);

  /* map: tiles of 192 art pixels, 10 m each, drawn 2 points wide */
  const mx = 10, my = 88, mw = (W - 20) & ~1, mh = (H - 224) & ~1, AW = mw / 2, AH = mh / 2, ox = Math.round(me[0] / 10) - Math.floor(AW / 2), oy = Math.round(me[1] / 10) - Math.floor(AH / 2), labels = [];
  const tp = art.meta.pal.map(c => C("#" + c.map(v => v.toString(16).padStart(2, "0")).join("")));
  clip = [mx * S, my * S, (mx + mw) * S, (my + mh) * S]; box(mx, my, mw, mh, "#12264e");
  for (const [key, t] of Object.entries(tiles)) { if (!t) continue; const [tx, ty] = key.split("_").map(Number), nl = t.indexOf("\n"), code = t.slice(0, nl); let i = 0, n = 0;
    while (i < code.length) { const c = tp[code.charCodeAt(i++) - 97]; let k = 0; while (i < code.length && code.charCodeAt(i) < 58) k = k * 10 + code.charCodeAt(i++) - 48; k = k || 1;
      while (k) { const col = n % 192, row = (n / 192) | 0, len = Math.min(k, 192 - col), ax = tx * 192 + col - ox, ay = ty * 192 + row - oy;
        if (ay >= 0 && ay < AH) { const a = Math.max(0, ax), b = Math.min(AW, ax + len); if (b > a) for (let j = 0; j < 2 * S; j++) { const o = ((my + ay * 2) * S + j) * BW + mx * S; buf.fill(c, o + a * 2 * S, o + b * 2 * S); } }
        n += len; k -= len; } }
    labels.push(...JSON.parse(t.slice(nl + 1))); }
  const at = (x, y) => [mx + (x / 10 - ox) * 2, my + (y / 10 - oy) * 2], seen = (p, m) => p[0] > mx - m && p[0] < mx + mw + m && p[1] > my - m && p[1] < my + mh + m;
  const you = at(me[0], me[1]), taken = [[mx, my, 84, 132], [mx + mw - 114, my, 114, 126], [mx, my + mh - 22, 96, 22], [you[0] - 20, you[1] - 24, 40, 52]], Q = [];
  const lab = (pri, s, x, y, f, col) => Q.push([pri, s, x, y, f, col]);
  const seenR = new Set();
  for (const [k, n, x, y, e] of labels.sort((a, b) => dist(me, [a[2], a[3]]) - dist(me, [b[2], b[3]]))) { const s = at(x, y); if (!seen(s, 10)) continue;
    if (k[0] === "r") { if (k === "r4" || seenR.has(n)) continue; seenR.add(n); lab({ 0: 7.2, 1: 7.3, 2: 7.7, 3: 8.6 }[k[1]], n, s[0], s[1] - 7, "v15", { 0: "#e9c48e", 1: "#cfe3fb", 2: "#b4d0f2", 3: "#9dbde6" }[k[1]]); }
    else if (k === "p") lab(7.6, n, s[0], s[1] - 7, "v15", "#7fe0b4"); else if (k === "u") lab(7.6, n, s[0], s[1] - 7, "v15", "#c3b8f5");
    else if (k === "s") { box(s[0] - 6, s[1] - 6, 12, 12, EDGE); box(s[0] - 4, s[1] - 4, 8, 8, CREAM); box(s[0] - 2, s[1] - 2, 4, 4, "#2f63b8"); lab(5.5, n + (e ? " " + e : ""), s[0], s[1] + 7, "v15", "#cfe6ff"); }
    else if (k === "l") { const R = art.LSP[e]; for (let j = 0; j < 12; j++) for (let i = 0; i < 12; i++) if ((R[j][i] || ".") !== ".") box(s[0] - 14 + i * 2, s[1] - 18 + j * 2, 6, 6, EDGE); spr(R, art.LCOL, s[0] - 12, s[1] - 16, 2); lab(4.5, n, s[0], s[1] + 11, "v15", "#ffe9b0"); } }
  /* pins: the closest ones get a full badge, crowded ones shrink to a dot */
  const used = [[you[0], you[1]]], show = P.filter(p => cats.includes(p.cat) || p.cat === "stay" || p.cat === "school" || p === q).map(p => ({ p, d: dist(me, [p.x, p.y]), s: at(p.x, p.y) })).filter(o => seen(o.s, 12)).sort((a, b) => (b.p === q) - (a.p === q) || a.d - b.d);
  for (const o of show) { o.dot = used.some(u => Math.abs(u[0] - o.s[0]) < 24 && Math.abs(u[1] - o.s[1]) < 28); if (!o.dot) used.push(o.s); }
  for (const o of show.reverse()) { const [x, y] = o.s, c = art.CAT[o.p.cat][1]; if (o.dot) { box(x - 4, y - 4, 8, 8, EDGE); box(x - 2, y - 2, 4, 4, c); lab(7.5, o.p.n, x, y + 6, "v15", "#cfe0f5"); } else { badge(o.p.cat, x - 14, y - 32, 2, o.p === q ? "#ffffff" : null); lab(o.p === q ? 1 : 3 + o.d / 5000, o.p.n, x, y + 2, "v17", o.p === q ? YEL : CREAM); } }
  /* you */
  const h = lt(now).getUTCHours(), ac = q ? art.AVCAT[q.cat] : null, late = h >= 22 || h < 5, pool = art.AVPOOL[ac === "food" ? (h >= 20 || h < 5 ? "supper" : "food") : ac || (late ? "night" : h < 10 ? "breakfast" : h < 14 || (h > 16 && h < 20) ? "food" : h < 17 ? "cafe" : "supper")], ak = pool[Math.floor(now / 9e5) % pool.length], A = art.AVS[ak];
  spr(A.r, art.AVP, you[0] - 18, you[1] - 20, 3); const eye = (i, j, a, b) => box(you[0] - 18 + (A.fx + i) * 3, you[1] - 20 + (A.fy + j) * 3, a * 3, b * 3, "#1a0f24"); eye(0, 0, 1, 2); eye(3, 0, 1, 2); eye(1, 2, 2, 1);
  const yl = guess ? "YOU (PLAN)" : "YOU"; text(yl, you[0] - tw(yl, "p6") / 2, you[1] + 19, "p6", "#ff9ab4", EDGE);
  /* labels, most important first, none on top of another, kept inside the map */
  Q.sort((a, b) => a[0] - b[0]);
  for (const [, s0, x, y, f, col] of Q) { const s = cut(s0, f, 150), w = tw(s, f), hh = FH[f]; if (x < mx - 6 || x > mx + mw + 6) continue; const X = Math.max(mx + 3, Math.min(mx + mw - w - 3, x - w / 2)), b = [X - 2, y, w + 4, hh]; if (y < my + 2 || y + hh > my + mh - 2 || taken.some(t => b[0] < t[0] + t[2] && b[0] + b[2] > t[0] && b[1] < t[1] + t[3] && b[1] + b[3] > t[1])) continue; taken.push(b); text(s, X, y, f, col, EDGE); }
  /* off-screen target: arrow on the edge */
  if (q && td > 60) { const s = at(q.x, q.y); if (!seen(s, -8)) { const cx = mx + mw / 2, cy = my + mh / 2, dx = s[0] - cx, dy = s[1] - cy, m = Math.min((mw / 2 - 18) / Math.abs(dx || 1e-6), (mh / 2 - 22) / Math.abs(dy || 1e-6)); let ex = cx + dx * m, ey = cy + dy * m; if (ex > mx + mw - 120 && ey < my + 136) { if (Math.abs(dx) * mh > Math.abs(dy) * mw) ey = my + 144; else ex = mx + mw - 128; } if (ex < mx + 96 && ey < my + 142) { if (Math.abs(dx) * mh > Math.abs(dy) * mw) ey = my + 150; else ex = mx + 104; }
    const a = Math.atan2(dy, dx); for (const [pad, c] of [[2, EDGE], [0, YEL]]) for (let u = -9; u <= 9; u++) for (let v = -9; v <= 9; v++) { const r = u * Math.cos(a) + v * Math.sin(a), n = Math.abs(-u * Math.sin(a) + v * Math.cos(a)); if (r > -7 - pad && r < 7 + pad && n < (7 + pad - r) * .55 + pad * .4) box(ex + u, ey + v, 1, 1, c); }
    const l = fmtD(td); text(l, Math.max(mx + 4, Math.min(mx + mw - tw(l, "p6") - 4, ex - tw(l, "p6") / 2)), ey + (ey > cy ? -18 : 12), "p6", YEL, EDGE); } }
  /* filter buttons */
  for (const [i, c, l] of [[0, "food", "FOOD"], [1, "cafe", "CAFE"], [2, "sweet", "DESSERT"]]) { const y = my + 6 + i * 42, on = filter === c; box(mx + 6, y, 74, 36, on ? "#ffc27a" : "#23467e"); box(mx + 8, y + 2, 72, 34, on ? "#b85300" : "#23467e"); box(mx + 8, y + 2, 70, 32, on ? "#ff8a1f" : "#0d2148"); badge(c, mx + 10, y + 7, 1.5); if (l.length > 4) text(l, mx + 35, y + 15, "p6", on ? "#2a1200" : MUT); else text(l, mx + 38, y + 14, "p8", on ? "#2a1200" : MUT); }
  /* radar: still part; the sweep is the motion font on top. North is up, a widget cannot read the compass */
  const rx = mx + mw - 110, ry = my + 6, N = 52, c0 = 26, RR = 24, R = 1500;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const r = Math.hypot(i + .5 - c0, j + .5 - c0); if (r > RR + 1) continue; let c = r > RR ? "#8fd3ff" : "#06142e"; box(rx + i * 2, ry + j * 2, 2, 2, c); }
  /* lift: rings and blips go on a see-through picture of their own, so the smooth sweep can move underneath them */
  const LW = 104 * S, L0 = Math.round(ry * S) * BW + Math.round(rx * S), plain = lift ? new Uint8Array(LW * LW) : null; if (lift) for (let j = 0; j < LW; j++) plain.set(buf.subarray(L0 + j * BW, L0 + j * BW + LW), j * LW);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const r = Math.hypot(i + .5 - c0, j + .5 - c0); if (r <= RR && (Math.abs(r - RR * 2 / 3) < .5 || Math.abs(r - RR / 3) < .5)) box(rx + i * 2, ry + j * 2, 2, 2, "#1d4a86"); }
  for (let i = 3; i < RR; i += 2) for (const [a, b] of [[0, -i], [0, i], [-i, 0], [i, 0]]) box(rx + (c0 + a) * 2, ry + (c0 + b) * 2, 2, 2, "#163a6c");
  const blip = (p, d, c, z) => { const a = Math.atan2(p.y - me[1], p.x - me[0]), k = Math.min(d, R) / R * (RR - 2), x = Math.round(c0 + Math.cos(a) * k - z / 2), y = Math.round(c0 + Math.sin(a) * k - z / 2); box(rx + x * 2 - 2, ry + y * 2 - 2, z * 2 + 4, z * 2 + 4, EDGE); box(rx + x * 2, ry + y * 2, z * 2, z * 2, c); };
  near.filter(o => o.d < R && o.d > 1).slice(0, 30).reverse().forEach((o, i, a) => blip(o.p, o.d, art.CAT[o.p.cat][1], i >= a.length - 3 ? 3 : 2)); if (q && td > 60) blip(q, td, YEL, 3);
  box(rx + 48, ry + 2, 8, 8, EDGE); box(rx + 50, ry + 4, 4, 4, "#ff6f93"); box(rx + 50, ry + 50, 4, 4, PINK);
  let over = null; if (lift) { over = new Uint8Array(LW * LW); for (let j = 0; j < LW; j++) for (let i = 0; i < LW; i++) { const o = L0 + j * BW + i, p = j * LW + i; over[p] = buf[o] === plain[p] ? 255 : buf[o]; buf[o] = plain[p]; } }
  right("1.5 KM · N UP", mx + mw - 6, ry + 109, "p6", CY, EDGE);
  /* when the position was taken */
  const st = fixT ? (guess && pos ? "LAST FIX " : "YOU, ") + hm(fixT) : "NO LOCATION"; const sw = tw(st, "p6") + 12; box(mx + 4, my + mh - 18, sw, 14, "#23467e"); box(mx + 5, my + mh - 17, sw - 2, 12, "#020812"); text(st, mx + 10, my + mh - 14, "p6", !fixT || guess ? YEL : GRN);
  text("© OSM", mx + mw - tw("© OSM", "v15") - 4, my + mh - 15, "v15", "#7f9fcc", EDGE);
  clip = [0, 0, BW, BH];
  /* nearest three */
  const ny = my + mh + 6; frame(10, ny, W - 20, 122, NAVY); const top = near.slice(0, 3);
  top.forEach((o, i) => { const y = ny + 1 + i * 40; if (i) for (let x = 14; x < W - 14; x += 4) box(x, y, 2, 2, "#1e3c70"); badge(o.p.cat, 17, y + 9, 1.5); const d = fmtD(o.d); right(d, W - 16, y + 9, "p8", YEL); right(dir(me, [o.p.x, o.p.y]), W - 16, y + 23, "p8", YEL); text(cut(o.p.n, "v20", W - 134), 45, y + 3, "v20", CREAM); text(cut(art.CAT[o.p.cat][0] + " · " + o.p.note, "v15", W - 124), 45, y + 23, "v15", MUT); });
  if (!top.length) text("Nothing here for this filter yet.", 24, ny + 52, "v17", MUT);
  return { buf, pal, w: BW, h: BH, over: over && { buf: over, pal, w: LW, h: LW, clear: 255 }, top: top.map(o => o.p), target: q, nextChange: Math.min(cur ? cur.e : Infinity, next ? next.s : Infinity), palN: pal.length };
}
/* 8-bit PNG, written straight from the dots. The picture is big flat blocks, so matching the dot to the left and the row above is enough: about 100 KB
   instead of 1.7 MB, which matters because iOS stops a widget that uses more than about 30 MB. Returns base64. */
function png({ buf, pal, w, h, clear }) {
  const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", T = new Uint32Array(256); for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? c >>> 1 ^ 0xedb88320 : c >>> 1; T[i] = c >>> 0; }
  let o = new Uint8Array(1 << 17), n = 0, bits = 0, bn = 0; const put = v => { if (n === o.length) { const q = new Uint8Array(n * 2); q.set(o); o = q; } o[n++] = v; }, u32 = v => { put(v >>> 24); put(v >>> 16 & 255); put(v >>> 8 & 255); put(v & 255); };
  const chunk = (name, body) => { const at = n; u32(0); const s = n; for (const ch of name) put(ch.charCodeAt(0)); body(); const len = n - s - 4; let c = 0xffffffff; for (let i = s; i < n; i++) c = T[(c ^ o[i]) & 255] ^ c >>> 8; u32((c ^ 0xffffffff) >>> 0); o[at] = len >>> 24; o[at + 1] = len >>> 16; o[at + 2] = len >>> 8; o[at + 3] = len; };
  const lo = (v, k) => { bits |= v << bn; bn += k; while (bn >= 8) { put(bits & 255); bits >>>= 8; bn -= 8; } }, hi = (v, k) => { let r = 0; for (let i = 0; i < k; i++) { r = r << 1 | v & 1; v >>= 1; } lo(r, k); };
  const sym = v => v < 144 ? hi(48 + v, 8) : v < 256 ? hi(400 + v - 144, 9) : v < 280 ? hi(v - 256, 7) : hi(192 + v - 280, 8);
  const LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0], DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049];
  const LC = new Uint8Array(259); for (let i = 0, k = 0; i < 259; i++) { while (k < 28 && LB[k + 1] <= i) k++; LC[i] = k; }
  const match = (len, d) => { const k = LC[len]; sym(257 + k); lo(len - LB[k], LE[k]); let c = DB.length - 1; while (DB[c] > d) c--; hi(c, 5); lo(d - DB[c], c < 4 ? 0 : (c >> 1) - 1); };
  for (const v of [137, 80, 78, 71, 13, 10, 26, 10]) put(v);
  chunk("IHDR", () => { u32(w); u32(h); put(8); put(3); put(0); put(0); put(0); });
  chunk("PLTE", () => (clear ? [...pal, ...Array(clear + 1 - pal.length).fill("#000000")] : pal).forEach(c => { const v = parseInt(c.slice(1), 16); put(v >> 16); put(v >> 8 & 255); put(v & 255); }));
  if (clear) chunk("tRNS", () => { for (let i = 0; i < clear; i++) put(255); put(0); });
  chunk("IDAT", () => { put(0x78); put(1); lo(1, 1); lo(1, 2); let a = 1, b = 0;
    for (let y = 0; y < h; y++) { const r = y * w; let m = 0; b += a; /* the filter byte, 0 */ for (let x = 0; x < w; x++) { a += buf[r + x]; b += a; if (++m === 3000) { a %= 65521; b %= 65521; m = 0; } } a %= 65521; b %= 65521;
      sym(0); let x = 0; while (x < w) { let l1 = 0, l2 = 0; const mx = Math.min(258, w - x), p = r + x; if (x) while (l1 < mx && buf[p + l1] === buf[p - 1]) l1++; if (y) while (l2 < mx && buf[p + l2] === buf[p + l2 - w]) l2++; if (l2 >= 3 && l2 >= l1) { match(l2, w + 1); x += l2; } else if (l1 >= 3) { match(l1, 1); x += l1; } else { sym(buf[p]); x++; } } }
    sym(256); if (bn) lo(0, 8 - bn); u32((b * 65536 + a) >>> 0); });
  chunk("IEND", () => {});
  let s = ""; for (let i = 0; i < n; i += 3) { const v = o[i] << 16 | (i + 1 < n ? o[i + 1] : 0) << 8 | (i + 2 < n ? o[i + 2] : 0); s += A[v >> 18] + A[v >> 12 & 63] + (i + 1 < n ? A[v >> 6 & 63] : "=") + (i + 2 < n ? A[v & 63] : "="); } return s;
}
/* pins and plan, read out of the app's own code */
function readData(html, js) {
  const SHD = new Function(js + ";return SHD")(), i = html.indexOf("const PL=["), PL = new Function(html.slice(i, html.indexOf("\n];", i) + 3) + ";return PL")();
  const a = html.indexOf("const H=3600e3"), b = html.indexOf("})();", html.indexOf("(function buildPlan(){")) + 5, EV = new Function("SH", "SHD", html.slice(a, b) + ";return EV"), pick = e => e.map(x => ({ s: x.s, e: x.e, p: x.p, l: x.l }));
  return { kr: { pins: PL, plan: pick(EV(false, SHD)) }, sh: { pins: SHD.pl, plan: pick(EV(true, SHD)) } };
}
if (typeof module !== "undefined") module.exports = { core, png, readData };

/* ================= Scriptable ================= */
if (typeof ListWidget !== "undefined") await (async () => {
  const fm = FileManager.local(), dir = fm.joinPath(fm.documentsDirectory(), "trip-radar"); if (!fm.fileExists(dir)) fm.createDirectory(dir, true);
  const path = n => fm.joinPath(dir, n.replace(/\//g, "-")), read = (n, d) => { try { return fm.fileExists(path(n)) ? fm.readString(path(n)) : d; } catch (e) { return d; } }, readJ = (n, d) => { try { return JSON.parse(read(n)); } catch (e) { return d; } }, write = (n, s) => fm.writeString(path(n), s);
  let stamp = "", fresh = ""; const get = async (n, t = 10) => { const r = new Request(SITE + n + "?v=" + encodeURIComponent(fresh || Date.now())); /* the ?v= gets past the 10-minute cache */ r.timeoutInterval = t; const s = await r.loadString(); if (r.response.statusCode !== 200) throw new Error(n + " " + r.response.statusCode); return s; };
  const soon = (p, ms) => Promise.race([p, new Promise((_, no) => Timer.schedule(ms, false, () => no(new Error("slow"))))]);
  const st = readJ("state.json", { filter: "all" }), act = args.widgetAction;
  if (act && ["food", "cafe", "sweet"].includes(act.id)) { st.filter = st.filter === act.id ? "all" : act.id; write("state.json", JSON.stringify(st)); }

  /* what happened on the last run, step by step, in the Scriptable folder: the last line is where it stopped */
  const T0 = Date.now(), steps = [new Date().toISOString() + " " + (config.runsInWidget ? "widget " + config.widgetFamily : "app") + (act ? " tap " + act.id : "")], logTo = (() => { try { const c = FileManager.iCloud(); return [c, c.joinPath(c.documentsDirectory(), config.runsInWidget ? "trip-radar-log.txt" : "trip-radar-log-app.txt")]; } catch (e) { return null; } })();
  const step = s => { steps.push(((Date.now() - T0) / 1000).toFixed(1) + "s " + s); try { logTo && logTo[0].writeString(logTo[1], steps.join("\n")); } catch (e) {} };
  step("start" + (args.widgetParameter ? " " + args.widgetParameter : ""));

  /* a new push changes the page's date; then everything saved is read again */
  stamp = read("stamp.txt", ""); fresh = stamp;
  try { const r = new Request(SITE + "index.html?t=" + Math.floor(Date.now() / 6e4)); r.method = "HEAD"; r.timeoutInterval = 6; await r.load(); fresh = String(r.response.headers["Last-Modified"] || r.response.headers["last-modified"] || stamp); } catch (e) {}
  if (fresh !== stamp || !read("art.json")) { try { const [h, j, a] = await Promise.all([get("index.html", 20), get("shanghai.js", 20), get("w/art.json", 20)]), d = readData(h, j); write("data.json", JSON.stringify(d)); write("art.json", a); for (const f of fm.listContents(dir)) if (/^w-(kr|sh)-/.test(f)) fm.remove(fm.joinPath(dir, f)); write("stamp.txt", fresh); } catch (e) { console.warn("kept the saved copy: " + e); } }
  const art = readJ("art.json"), data = readJ("data.json"); if (!art || !data) { const w = new ListWidget(); w.addText("Trip radar needs a connection the first time."); Script.setWidget(w); if (config.runsInApp) await w.presentMedium(); return; }

  step("data ready");
  /* where you are: a new fix, else the last one */
  let last = readJ("fix.json", null), isNew = false;
  try { Location.setAccuracyToHundredMeters(); const l = await soon(Location.current(), 9000); last = { la: l.latitude, ln: l.longitude, t: Date.now() }; isNew = true; write("fix.json", JSON.stringify(last)); } catch (e) { console.warn("location: " + e); }
  step("location " + (isNew ? "new" : last ? "old" : "none"));
  const inCity = l => l && (l.la > 33 && l.la < 38.7 && l.ln > 124.5 && l.ln < 132 ? "kr" : l.la > 30.6 && l.la < 31.9 && l.ln > 120.8 && l.ln < 122.2 ? "sh" : null), use = last && Date.now() - last.t < 3 * 36e5 ? last : null, now = Date.now();
  const city = inCity(use) || (now > Date.UTC(2026, 11, 31, 8, 40) && now < Date.UTC(2027, 0, 3, 8, 0) ? "sh" : "kr"), pos = inCity(use) === city ? [use.la, use.ln] : null, D = data[city], M = art.meta[city];

  /* map tiles around you, kept on the phone once loaded */
  const tilesFor = async (la, ln) => { const x = (ln - M.lng0) * M.kx / 10, y = (M.lat0 - la) * M.ky / 10, T = {}, jobs = []; for (let i = Math.floor((x - 92) / 192); i <= Math.floor((x + 92) / 192); i++) for (let j = Math.floor((y - 88) / 192); j <= Math.floor((y + 88) / 192); j++) { const k = i + "_" + j, n = `w/${city}/${k}.txt`, c = read(n); if (c) T[k] = c; else if (i >= M.range[0] && i <= M.range[2] && j >= M.range[1] && j <= M.range[3]) jobs.push(get(n).then(s => { write(n, s); T[k] = s; }).catch(() => {})); } await Promise.all(jobs); return T; };
  const p0 = D.pins.find(p => p[0] === "home"), here = pos || (() => { const e = D.plan.find(e => e.s <= now && now < e.e) || [...D.plan].reverse().find(e => e.e <= now && now - e.e < 4 * 36e5), p = (e && D.pins.find(p => p[0] === e.p)) || p0; return [p[4], p[5]]; })();
  /* the size of a 4x6 widget in points. 393 wide (iPhone 15) is measured with large icons on; with normal icons it is 338x550: type that into the widget's Parameter field */
  const scr = Math.min(Device.screenSize().width, Device.screenSize().height), given = /^(\d{3})x(\d{3})$/.exec(args.widgetParameter || ""), nk = ({ 375: 329, 390: 338, 402: 345, 414: 360, 420: 353, 428: 364, 430: 364, 440: 372 }[scr] || 338) / 338;
  const size = given ? [+given[1], +given[2]] : scr === 393 ? [355, 541] : [Math.round(338 * nk), Math.round(550 * nk)], [W, H] = size, mh = (H - 224) & ~1, mw = (W - 20) & ~1;
  const tiles = await tilesFor(here[0], here[1]); step("tiles " + Object.keys(tiles).length);
  const has = n => { try { const pic = f => { const c = new DrawContext(); c.size = new Size(24, 24); c.opaque = true; c.setFillColor(new Color("#808080")); c.fillRect(new Rect(0, 0, 24, 24)); c.setFont(new Font(f, 20)); c.setTextColor(new Color("#ffffff")); c.drawTextInRect("8", new Rect(0, 0, 24, 24)); return Data.fromPNG(c.getImage()).toBase64String(); }; return pic(n) !== pic("NoSuchFontHere"); } catch (e) { return false; } };
  const smooth = has("TripRadarS00") && has("TripRadarE19"); /* the 20 frames a second fonts (profile of Dec 31); without them the older one-a-second fonts are used */
  const pic = core({ art, tiles, pins: D.pins, plan: D.plan, city, pos, fixT: pos && use.t, estimated: pos && !isNew && now - use.t > 20 * 6e4, now, filter: st.filter, size, lift: smooth });

  step("drawn"); const pic64 = png(pic), over64 = pic.over && png(pic.over); pic.buf = null; pic.over = null; step("png " + pic64.length);
  const w = new ListWidget(); w.setPadding(0, 0, 0, 0); w.spacing = 0; w.url = SITE; w.backgroundColor = new Color("#050b1c");
  w.refreshAfterDate = new Date(Math.max(now + 6e4, Math.min(now + 10 * 6e4, pic.nextChange + 1000)));
  w.backgroundImage = Image.fromData(Data.fromBase64String(pic64));
  /* clear pieces laid over the picture, by position */
  const k = 1, sz = (a, b) => new Size(a, b), tap = new Color("#ffffff", .01);
  step("image set"); const live = smooth || has("TripRadarSweep"), minute = Math.floor(now / 6e4) * 6e4;
  const col = (p, a, b) => { const s = p.addStack(); s.layoutVertically(); s.size = sz(a, b); s.spacing = 0; return s; }, rowS = (p, a, b) => { const s = p.addStack(); s.layoutHorizontally(); s.topAlignContent(); s.size = sz(a, b); s.spacing = 0; return s; };
  const anim = (s, font, cell, color, alpha) => { if (!live) return; const d = s.addDate(new Date(minute)); d.applyTimerStyle(); d.leftAlignText(); d.lineLimit = 1; d.font = new Font(font, cell * 100 * k); d.textColor = new Color(color, alpha); };
  /* N timers on top of each other, each started 1/N of a second later: together they give N frames a second. Negative spacing is what stacks them */
  const pile = (box, a) => { box.layoutHorizontally(); box.topAlignContent(); box.spacing = -a; return () => { const c = box.addStack(); c.size = sz(a, a); c.spacing = 0; return c; }; };
  const layers = (next, name, N, cell, color, alpha) => { for (let k = 0; k < N; k++) { const d = next().addDate(new Date(minute - 6e4 + k * 1000 / N)); d.applyTimerStyle(); d.leftAlignText(); d.lineLimit = 1; d.font = new Font("TripRadar" + name + (k < 10 ? "0" : "") + k, cell * 100); d.textColor = new Color(color, alpha); } };
  const root = col(w, W, H);
  const r1 = rowS(root, W, 36); r1.addSpacer(14 * k); const c1 = col(r1, 8, 36); c1.addSpacer(14 * k); const led = rowS(c1, 8, 8); if (live) anim(led, "TripRadarLed", 2, "#ff3d6e", 1); else { led.backgroundColor = new Color("#ff3d6e"); led.addSpacer(); } c1.addSpacer();
  r1.addSpacer(W - 103); const c2 = col(r1, 70, 36); c2.addSpacer(14 * k); const tm = rowS(c2, 70, 12), z = (city === "sh" ? 8 : 9) * 36e5, dayMs = 864e5, mid = Math.floor((now + z) / dayMs) * dayMs - z,
    clock = tm.addDate(new Date(now - mid < 36e5 ? mid - dayMs : mid)); /* a timer that started at midnight is a clock that ticks by itself. In the first hour it counts from the day before (24:05:10), else iOS would drop the hour */ clock.applyTimerStyle(); clock.leftAlignText(); clock.font = live ? new Font("PressStart2P-Regular", 8 * k) : Font.boldMonospacedSystemFont(10 * k); clock.textColor = new Color("#5cff9d"); clock.lineLimit = 1; clock.minimumScaleFactor = .5; tm.addSpacer(); c2.addSpacer(); r1.addSpacer();
  rowS(root, W, 52).addSpacer();
  const map = rowS(root, W, mh), a = col(map, 90, mh); a.addSpacer(6 * k);
  for (const [id, name] of [["food", "Food"], ["cafe", "Cafes"], ["sweet", "Desserts"]]) { const r = rowS(a, 90, 36); r.addSpacer(16 * k); const b = r.addStack(); b.size = sz(74, 36); b.backgroundColor = tap; b.addSpacer(); if (b.setAction) b.setAction(st.filter === id ? "Show everything" : "Show " + name, { id }); a.addSpacer(6 * k); } a.addSpacer();
  const m = col(map, mw - 190, mh); m.addSpacer(mh / 2 - 44); const pr = rowS(m, mw - 190, 88); pr.addSpacer(mw / 2 - 124); { const pb = rowS(pr, 88, 88); if (smooth) layers(pile(pb, 88), "P", 8, 2, "#ff3d6e", .85); else anim(pb, "TripRadarPulse", 2, "#ff3d6e", .85); } pr.addSpacer(); m.addSpacer();
  const c = col(map, W - mw + 100, mh); c.addSpacer(6 * k); const rd = rowS(c, 104, 104); rd.backgroundColor = tap; if (smooth) { const next = pile(rd, 104); layers(next, "S", 20, 2, "#3aa171", 1); layers(next, "E", 20, 2, "#06142e", 1); const o = next().addImage(Image.fromData(Data.fromBase64String(over64))); o.imageSize = sz(104, 104); } else if (live) anim(rd, "TripRadarSweep", 2, "#5cff9d", .6); else rd.addSpacer(); if (rd.setAction) rd.setAction("Update my position", { id: "radar" }); c.addSpacer();
  rowS(root, W, 6).addSpacer();
  /* China shifts map positions by about 500 m (GCJ-02). Amap's route links take only its own positions, so ours are converted first */
  const gcj=(la,ln)=>{const P=Math.PI,x=ln-105,y=la-35,S=Math.sin,w=t=>(20*S(6*x*P)+20*S(2*x*P))*2/3+(20*S(t*P)+40*S(t/3*P))*2/3;let a=-100+2*x+3*y+.2*y*y+.1*x*y+.2*Math.sqrt(Math.abs(x))+w(y)+(160*S(y/12*P)+320*S(y*P/30))*2/3,b=300+x+2*y+.1*x*x+.1*x*y+.1*Math.sqrt(Math.abs(x))+w(x)+(150*S(x/12*P)+300*S(x/30*P))*2/3;const r=la/180*P,m=1-.00669342162296594323*S(r)**2,s=Math.sqrt(m);return [la+a*180/(6378245*(1-.00669342162296594323)/(m*s)*P),ln+b*180/(6378245/s*Math.cos(r)*P)].map(v=>+v.toFixed(6))};
  const go = p => city === "sh" ? (g => `https://uri.amap.com/navigation?to=${g[1]},${g[0]},${encodeURIComponent(p.q || p.n)}&mode=walk&coordinate=gaode&callnative=1&src=triptrkr`)(gcj(p.la, p.ln)) : `nmap://route/walk?dlat=${p.la}&dlng=${p.ln}&dname=${encodeURIComponent(p.n)}&appname=seoulwintermap`;
  /* a see-through picture takes the taps; a stack with only a colour lets them fall through to the widget's own link */
  const clear = (() => { const c = new DrawContext(); c.size = new Size(W, 40); c.opaque = false; c.respectScreenScale = false; c.setFillColor(new Color("#ffffff", .01)); c.fillRect(new Rect(0, 0, W, 40)); return c.getImage(); })();
  for (let i = 0; i < 3; i++) { const r = rowS(root, W, 40); const t = pic.top[i]; if (!t) { r.addSpacer(); continue; } const m = r.addImage(clear); m.imageSize = sz(W, 40); m.applyFillingContentMode(); m.url = go(t); r.url = go(t); } root.addSpacer();
  step("laid out, motion fonts " + (smooth ? "smooth" : live ? "on" : "missing")); Script.setWidget(w); step("done"); if (config.runsInApp) { if (w.presentExtraLargePortrait) await w.presentExtraLargePortrait(); else await w.presentLarge(); }
})();
