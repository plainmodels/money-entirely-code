/* me02 scenes, added to the Money, Entirely engine (render.py appends <episode>/scenes.js after engine.js).
   All drawn in code: boxes, arrows, stacked slices, balance-sheet bars, a dated timeline. No images. */

/* a chain of labelled links, two rows; labels can stay blank, or fill in at given fractions of the beat */
S.chain = (t, d, p) => {
  const n = p.links.length, per = Math.ceil(n / 2), lw = 300, lh = 150, gx = 46, x0 = (W - (per * lw + (per - 1) * gx)) / 2, ys = [300, 600];
  if (p.head) { ctx.globalAlpha = fadeIn(t, 0.05); text(p.head, W / 2, 190, { px: 52, serif: true, align: "center", color: C.gold }); ctx.globalAlpha = 1; }
  p.links.forEach((l, i) => {
    const row = Math.floor(i / per), col = i % per, x = x0 + col * (lw + gx), y = ys[row];
    const a = fadeIn(t, p.blank ? 0.2 + i * 0.12 : d * (p.at ? p.at[i] : 0.05 + i * 0.07), 0.5); if (a <= 0) return;
    ctx.globalAlpha = a;
    if (i < n - 1) { const nx = (i + 1) % per === 0 ? null : x + lw; if (nx) { ctx.fillStyle = C.gold; ctx.fillRect(nx, y + lh / 2 - 4, gx, 8); } }
    const hot = (p.hot ?? -1) === i;
    rect(x, y, lw, lh, hot ? C.paper : "rgba(243,237,218,0.08)", 70, C.gold, hot ? 5 : 3);
    text(String(i + 1), x + 46, y + lh / 2 + 14, { px: 40, serif: true, align: "center", color: hot ? C.pRed : C.gold });
    if (!p.blank && l) { const s = Array.isArray(l) ? l : [l]; s.forEach((q, k) => text(q, x + 92, y + lh / 2 + 12 - (s.length - 1) * 19 + k * 38, { px: fitPx(q, 32, lw - 120, { weight: 700 }), weight: 700, color: hot ? C.pInk : C.ink })); }
    ctx.globalAlpha = 1; });
  if (n > per) { const x = x0 + (per - 1) * (lw + gx) + lw / 2; ctx.globalAlpha = fadeIn(t, p.blank ? 0.2 + per * 0.12 : d * (p.at ? p.at[per] : 0.4), 0.5);
    line([[x, ys[0] + lh], [x, ys[0] + lh + 30], [x0 + lw / 2, ys[1] - 30], [x0 + lw / 2, ys[1]]], C.gold, 6); ctx.globalAlpha = 1; }
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.6, 0.5); text(p.foot, W / 2, 900, { px: 34, align: "center", color: C.dim }); ctx.globalAlpha = 1; }
};

/* little drawn glyphs used inside pipeline cards */
function glyph(kind, cx, cy, s, col) {
  ctx.save(); ctx.fillStyle = col; ctx.strokeStyle = col; ctx.lineWidth = 3;
  const house = (x, y, k) => { ctx.beginPath(); ctx.moveTo(x - 14 * k, y); ctx.lineTo(x, y - 13 * k); ctx.lineTo(x + 14 * k, y); ctx.closePath(); ctx.fill(); ctx.fillRect(x - 10 * k, y, 20 * k, 14 * k); };
  if (kind === "houses") { for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) house(cx - 60 * s + c * 40 * s, cy - 8 * s + r * 36 * s, s); }
  if (kind === "pool") { ctx.beginPath(); ctx.ellipse(cx, cy + 4, 80 * s, 44 * s, 0, 0, 7); ctx.globalAlpha = 0.18; ctx.fill(); ctx.globalAlpha = 1; ctx.stroke(); for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) house(cx - 45 * s + c * 30 * s, cy - 6 * s + r * 26 * s, 0.7 * s); }
  if (kind === "slices") { const cs = [C.pRed, "#c9822f", C.pGreen]; for (let k = 0; k < 3; k++) { ctx.fillStyle = cs[k]; ctx.fillRect(cx - 70 * s, cy + 40 * s - (k + 1) * 26 * s, 140 * s, 22 * s); } }
  if (kind === "bank") { ctx.beginPath(); ctx.moveTo(cx - 70 * s, cy - 18 * s); ctx.lineTo(cx, cy - 48 * s); ctx.lineTo(cx + 70 * s, cy - 18 * s); ctx.closePath(); ctx.fill();
    for (let k = 0; k < 5; k++) ctx.fillRect(cx - 60 * s + k * 28 * s, cy - 12 * s, 12 * s, 46 * s); ctx.fillRect(cx - 74 * s, cy + 36 * s, 148 * s, 10 * s); }
  if (kind === "globe") { ctx.beginPath(); ctx.arc(cx, cy, 44 * s, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.ellipse(cx, cy, 18 * s, 44 * s, 0, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.moveTo(cx - 44 * s, cy); ctx.lineTo(cx + 44 * s, cy); ctx.stroke(); }
  if (kind === "fund") { ctx.font = `700 ${70 * s}px ${SERIF}`; ctx.textAlign = "center"; ctx.fillText("$1", cx, cy + 24 * s); }
  if (kind === "paper") { for (let k = 0; k < 3; k++) { ctx.strokeRect(cx - 50 * s + k * 12 * s, cy - 40 * s + k * 10 * s, 80 * s, 64 * s); } }
  ctx.restore();
}
/* boxes joined by arrows. p.nodes: [{x, y, w, label, sub, glyph, col, at}], p.arrows: [[from, to, label, at]] */
S.pipeline = (t, d, p) => {
  if (p.head) { ctx.globalAlpha = fadeIn(t, 0.05); text(p.head, W / 2, 150, { px: 46, serif: true, align: "center", color: C.gold }); ctx.globalAlpha = 1; }
  const N = p.nodes, nh = p.nh || 250, mid = (n) => [n.x + (n.w || 280) / 2, n.y + nh / 2];
  (p.arrows || []).forEach(([a, b, lab, at]) => { const g = ease(prog(t, d * at, d * at + 0.7)); if (g <= 0) return; const A = N[a], B = N[b];
    const [ax, ay] = mid(A), [bx, by] = mid(B), horiz = Math.abs(bx - ax) > Math.abs(by - ay);
    const x1 = horiz ? A.x + (bx > ax ? (A.w || 280) : 0) : ax, y1 = horiz ? ay : A.y + (by > ay ? nh : 0), x2 = horiz ? B.x + (bx > ax ? 0 : (B.w || 280)) : bx, y2 = horiz ? by : B.y + (by > ay ? 0 : nh);
    const xe = lerp(x1, x2, g), ye = lerp(y1, y2, g); line([[x1, y1], [xe, ye]], p.arrowCol || C.gold, 7);
    if (g > 0.95) { const an = Math.atan2(y2 - y1, x2 - x1); ctx.fillStyle = p.arrowCol || C.gold; ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(x2 - 28 * Math.cos(an - 0.45), y2 - 28 * Math.sin(an - 0.45)); ctx.lineTo(x2 - 28 * Math.cos(an + 0.45), y2 - 28 * Math.sin(an + 0.45)); ctx.fill();
      if (lab) { ctx.save(); ctx.shadowColor = "rgba(0,0,0,0.9)"; ctx.shadowBlur = 8; text(lab, (x1 + x2) / 2, horiz ? (y1 + y2) / 2 - 22 : (y1 + y2) / 2, { px: 27, weight: 700, align: "center", color: C.ink }); ctx.restore(); } } });
  N.forEach((n, i) => { const a = fadeIn(t, d * (n.at ?? 0.05 + i * 0.12), 0.5); if (a <= 0) return; const w = n.w || 280; ctx.globalAlpha = a;
    paper(n.x, n.y + (1 - a) * 16, w, nh, null, { plain: true }); if (n.hot) rect(n.x, n.y + (1 - a) * 16, w, nh, null, 6, C.pRed, 5);
    if (n.glyph) glyph(n.glyph, n.x + w / 2, n.y + nh * 0.32, n.gs || 1, n.col || C.pGreen);
    const lp = fitPx(n.label, 38, w - 30, { serif: true }); text(n.label, n.x + w / 2, n.y + nh - (n.sub ? 62 : 36), { px: lp, serif: true, align: "center", color: n.col || C.pInk });
    if (n.sub) text(n.sub, n.x + w / 2, n.y + nh - 24, { px: fitPx(n.sub, 26, w - 24, { weight: 700 }), weight: 700, align: "center", color: C.pDim });
    ctx.globalAlpha = 1; });
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * (p.footAt || 0.7), 0.5); (Array.isArray(p.foot) ? p.foot : [p.foot]).forEach((f, i) => text(f, W / 2, (p.footY || 930) + i * 50, { px: fitPx(f, 38, W - 200, { serif: !i }), serif: !i, align: "center", color: i ? C.dim : C.gold })); ctx.globalAlpha = 1; }
};

/* stacked slices with a rising loss level. p.stacks: [{title, sub, x, slices: [{name, a, b, col}], loss: [[at, L], ...]}] */
S.tranches = (t, d, p) => {
  if (p.head) { ctx.globalAlpha = fadeIn(t, 0.05); text(p.head, W / 2, 140, { px: 44, serif: true, align: "center", color: C.gold }); ctx.globalAlpha = 1; }
  const top = 230, hgt = 620, sw = p.sw || 330;
  p.stacks.forEach((s, si) => { const a = fadeIn(t, d * (s.at || 0.02 + si * 0.15), 0.5); if (a <= 0) return; ctx.globalAlpha = a; const x = s.x;
    // loss level: piecewise steps, each easing in over 0.9 s
    let L = 0; (s.loss || []).forEach(([at, v], k) => { const prevV = k ? s.loss[k - 1][1] : 0; const g = ease(prog(t, d * at, d * at + 0.9)); if (g > 0) L = lerp(prevV, v, g); });
    const Y = (pct) => top + hgt - (pct / 100) * hgt;
    text(s.title, x + sw / 2, top - 40, { px: fitPx(s.title, 40, sw + 220, { serif: true }), serif: true, align: "center", color: C.ink });
    s.slices.forEach((sl) => { const y0 = Y(sl.b), y1 = Y(sl.a); rect(x, y0, sw, y1 - y0 - 3, sl.col, 3);
      const lost = Math.max(0, Math.min(1, (L - sl.a) / (sl.b - sl.a))) * 100;
      const cy = (y0 + y1) / 2, small = y1 - y0 < 70;
      text(sl.name, x + sw + 26, cy + (small ? 10 : -6), { px: 30, weight: 700, color: C.ink });
      if (!small || s.lossLabels) text(lost > 0.05 ? `loses ${Math.round(lost)}%` : "no loss", x + sw + 26 + (small ? measure(sl.name, 30, false, 700) + 24 : 0), cy + (small ? 10 : 30), { px: 30, weight: 700, color: lost > 0.05 ? C.red : C.mint });
      text(sl.range || `${sl.a}–${sl.b}%`, x + sw / 2, cy + 11, { px: y1 - y0 < 40 ? 20 : 28, weight: 700, align: "center", color: "rgba(255,255,255,0.85)" }); });
    if (L > 0.01) { const yl = Y(L); ctx.save(); ctx.beginPath(); ctx.rect(x, yl, sw, top + hgt - yl); ctx.clip(); ctx.fillStyle = "rgba(20,8,6,0.55)"; ctx.fillRect(x, yl, sw, top + hgt - yl);
      ctx.strokeStyle = "rgba(239,122,98,0.9)"; ctx.lineWidth = 3; for (let k = -hgt; k < sw + hgt; k += 22) { ctx.beginPath(); ctx.moveTo(x + k, top + hgt); ctx.lineTo(x + k + hgt, top + hgt - hgt); ctx.stroke(); } ctx.restore();
      line([[x - 16, yl], [x + sw + 6, yl]], C.red, 5); text(`${s.lossName || "losses"}: ${L.toFixed(0)}%`, x - 24, yl + 10, { px: 30, weight: 700, align: "right", color: C.red }); }
    if (s.sub) text(s.sub, x + sw / 2, top + hgt + 56, { px: fitPx(s.sub, 28, sw + 260), weight: 700, align: "center", color: C.dim });
    ctx.globalAlpha = 1; });
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * (p.footAt || 0.6), 0.5); text(p.foot, W / 2, 1010, { px: 30, align: "center", color: C.dim }); ctx.globalAlpha = 1; }
};

/* a balance sheet as two bars: assets | debts + own money; optional fall in asset values that erases the equity */
S.balance = (t, d, p) => {
  paper(110, 120, 1700, 880, p.head);
  const base = 900, top = 250, k = (base - top) / p.assets, bw = 330, xa = 470, xb = 1010;
  const g = ease(prog(t, d * 0.05, d * 0.35)), drop = p.drop ? ease(prog(t, d * p.dropAt, d * p.dropAt + 1.2)) : 0;
  const aH = p.assets * k * g, lost = p.assets * (p.drop || 0) / 100 * drop * k;
  rect(xa, base - aH, bw, aH, C.pBlue, 3);
  if (lost > 0) { ctx.fillStyle = "rgba(184,57,44,0.85)"; ctx.fillRect(xa, base - aH, bw, lost); }
  text(p.aLabel, xa + bw / 2, base + 50, { px: 34, weight: 700, align: "center", color: C.pInk });
  text(p.aTxt, xa + bw / 2, base - aH / 2, { px: 44, serif: true, align: "center", color: C.paper });
  const dH = p.debt * k * g, eH = p.equity * k * g;
  rect(xb, base - dH, bw, dH, C.pGrey, 3); text(p.dLabel, xb + bw / 2, base + 50, { px: 34, weight: 700, align: "center", color: C.pInk });
  text(p.dTxt, xb + bw / 2, base - dH / 2, { px: 44, serif: true, align: "center", color: C.paper });
  const eAlive = 1 - drop;
  if (g > 0.2) { ctx.globalAlpha = Math.max(0.25, eAlive); rect(xb, base - dH - eH - 3, bw, eH, C.pGold, 2); ctx.globalAlpha = 1;
    const ly = base - dH - eH / 2; line([[xb + bw + 12, ly], [xb + bw + 70, ly]], C.pGold, 4);
    text(p.eTxt, xb + bw + 84, ly + 12, { px: 40, serif: true, color: C.pGold });
    if (drop > 0.6) { ctx.globalAlpha = ease(prog(drop, 0.6, 1)); line([[xb - 10, ly - 30], [xb + bw + 10, ly + 30]], C.pRed, 7); line([[xb - 10, ly + 30], [xb + bw + 10, ly - 30]], C.pRed, 7);
      text(p.dropTxt, xb + bw + 84, ly + 62, { px: 34, weight: 700, color: C.pRed }); ctx.globalAlpha = 1; } }
  if (p.drop && drop > 0) { ctx.globalAlpha = drop; text(`−${p.drop}%`, xa - 24, base - aH + lost / 2 + 14, { px: 40, serif: true, align: "right", color: C.pRed }); ctx.globalAlpha = 1; }
  if (p.big) { ctx.globalAlpha = fadeIn(t, d * (p.bigAt || 0.5), 0.5); text(p.big, 1780, p.bigY || 330, { px: 96, serif: true, align: "right", color: C.pRed }); if (p.bigSub) text(p.bigSub, 1780, (p.bigY || 330) + 50, { px: 30, weight: 700, align: "right", color: C.pRed }); ctx.globalAlpha = 1; }
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.6, 0.5); text(p.foot, 220, 975, { px: 25, color: C.pDim }); ctx.globalAlpha = 1; }
};

/* dated events down a rule. p.events: [{date, text: [lines], hot}]; p.shown: events already on screen; later ones reveal at p.at[i] */
S.timeline = (t, d, p) => {
  if (p.head) { ctx.globalAlpha = fadeIn(t, 0.05); text(p.head, 200, 170, { px: 50, serif: true, color: C.gold }); ctx.globalAlpha = 1; }
  const x = 560, y0 = p.y0 || 260, lh = p.lh || 128, n = p.events.length;
  ctx.fillStyle = "rgba(231,184,90,0.5)"; ctx.fillRect(x - 2, y0 - 20, 4, (n - 1) * lh + 40);
  p.events.forEach((e, i) => { const old = i < (p.shown || 0), a = old ? 1 : fadeIn(t, d * (p.at ? p.at[i - (p.shown || 0)] : 0.1), 0.5); if (a <= 0) return;
    const y = y0 + i * lh, cur = !old; ctx.globalAlpha = a * (old ? 0.55 : 1);
    ctx.beginPath(); ctx.arc(x, y, cur ? 17 : 12, 0, 7); ctx.fillStyle = e.hot ? C.red : C.gold; ctx.fill();
    text(e.date, x - 40, y + 13, { px: fitPx(e.date, 40, 340, { serif: true }), serif: true, align: "right", color: e.hot ? C.red : C.gold });
    (Array.isArray(e.text) ? e.text : [e.text]).forEach((s, k) => text(s, x + 44, y + 13 + k * 42, { px: k ? 30 : 38, weight: k ? 400 : 700, color: k ? C.dim : C.ink }));
    ctx.globalAlpha = 1; });
  if (p.foot) { ctx.globalAlpha = fadeIn(t, d * 0.6, 0.5); text(p.foot, 200, 1010, { px: 26, color: C.dim }); ctx.globalAlpha = 1; }
};
