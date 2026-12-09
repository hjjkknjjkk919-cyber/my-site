/* lanes 9x16 — drawing helpers: neon stick figures, faces, crowd, punch text, particles. World units; camera applied outside. */
'use strict';

function seg(a, b, w, c) { ctx.lineWidth = w; ctx.strokeStyle = c; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
function glow(c, blur, a = 0.7) { ctx.shadowColor = rgba(c, a); ctx.shadowBlur = blur; }
function noGlow() { ctx.shadowBlur = 0; ctx.shadowColor = 'rgba(0,0,0,0)'; }
function spr(img, x, y, size, a) { ctx.globalAlpha = a; ctx.drawImage(img, x - size, y - size, size * 2, size * 2); }
function txt(s, x, y, font, color, spacing) {
  ctx.font = font; ctx.letterSpacing = spacing || '0px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = color; ctx.fillText(s, x + (spacing ? parseFloat(spacing) / 2 : 0), y);
  ctx.letterSpacing = '0px';
}


function contactShadow(x, w, y, a = 1) {
  const g = ctx.createRadialGradient(x, y, 2, x, y, w);
  g.addColorStop(0, `rgba(0,0,0,${0.75 * a})`); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.14); ctx.translate(-x, -y);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, w, 0, Math.PI * 2); ctx.fill(); ctx.restore();
}

function headRoll(R) { const hl = R.S(vadd(R.headL, R.hl)), hc = R.S(R.headL); return Math.atan2(hl[1] - hc[1], hl[0] - hc[0]); }
function drawEye(R, sg, style, col, blink) {
  const C = R.C, r = C.R, a = 0.5;
  const dir = vadd(vmul(R.hf, Math.cos(a)), vmul(R.hl, sg * Math.sin(a)));
  const facing = -dir[0] * R.syw + dir[2] * R.cyw;
  if (facing < 0.12) return;
  const p = R.S(vadd(vadd(R.headL, vmul(dir, r * 0.8)), vmul(R.hu, -r * 0.06)));
  const s = R.s, sq = clamp(facing * 1.15, 0.35, 1);
  let w = 4.4, h = 2.6, tilt = 0, shape = 'poly';
  if (style === 'angry') { w = 4.8; h = 2.6; tilt = -sg * 0.42; }
  else if (style === 'scream') { w = 5.2; h = 3.4; tilt = -sg * 0.55; }
  else if (style === 'flat') { w = 5.4; h = 1.5; }
  else if (style === 'sad') { w = 4.4; h = 2.4; tilt = sg * 0.32; }
  else if (style === 'slit') { w = 5.8; h = 1.3; tilt = -sg * 0.45; }
  else if (style === 'dull') { w = 4.2; h = 1.15; tilt = sg * 0.12; }
  else if (style === 'wide') shape = 'circle';
  else if (style === 'laugh') shape = 'chev';
  else if (style === 'dot') shape = 'dot';
  h *= 1 - 0.85 * blink;
  ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(headRoll(R)); ctx.scale(s * sq, s);
  ctx.fillStyle = col; ctx.strokeStyle = col;
  if (shape === 'poly') {
    ctx.rotate(tilt);
    ctx.beginPath();
    ctx.moveTo(-sg * w / 2, -h / 2); ctx.lineTo(sg * w / 2, -h / 2 + (style === 'flat' || style === 'dull' ? 0 : h * 0.25));
    ctx.lineTo(sg * w / 2, h / 2); ctx.lineTo(-sg * w / 2 + sg * 0.8, h / 2); ctx.closePath(); ctx.fill();
  } else if (shape === 'circle') { ctx.beginPath(); ctx.arc(0, 0, 2.5, 0, Math.PI * 2); ctx.fill(); }
  else if (shape === 'dot') { ctx.beginPath(); ctx.arc(0, 0, 1.4, 0, Math.PI * 2); ctx.fill(); }
  else { ctx.lineWidth = 1.3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-2.2, 1); ctx.lineTo(0, -1.2); ctx.lineTo(2.2, 1); ctx.stroke(); }
  ctx.restore();
}

function drawMouth(R, open, col) {
  if (open < 0.05) return;
  const r = R.C.R, facing = -R.hf[0] * R.syw + R.hf[2] * R.cyw;
  if (facing < -0.15) return;
  const p = R.S(vadd(vadd(R.headL, vmul(R.hf, r * 0.74)), vmul(R.hu, -r * 0.44)));
  const s = R.s, sq = clamp(facing * 1.2 + 0.3, 0.4, 1), w = 2.6 + 1.6 * open, h = 0.8 + 5 * open;
  ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(headRoll(R)); ctx.scale(s * sq, s);
  ctx.fillStyle = '#050507'; ctx.strokeStyle = col; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.ellipse(0, h * 0.22, w, h / 2, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();
}

function drawHead(R, col, gl, P) {
  const r = R.C.R * R.s, h = R.head;
  ctx.beginPath(); ctx.arc(h[0], h[1], r, 0, Math.PI * 2);
  ctx.fillStyle = '#0B0B0E'; ctx.fill();
  glow(col, 14 * gl, 0.85); ctx.lineWidth = 2.5; ctx.strokeStyle = rgba(col, 1); ctx.stroke(); noGlow();
  const ec = rgba(mixc(col, '#FFFFFF', P.eyes === 'dull' ? 0.05 : 0.45), P.eyes === 'dull' ? 0.7 : 1);
  if (gl > 0.05) glow(col, 6 * gl, 0.9);
  for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, ec, P.blink);
  noGlow();
  drawMouth(R, P.mouth, rgba(col, 0.9));
}

function torsoPoly(R, padTop, padBot, fillTop, fillBot) {
  const tc = [(R.sh[0][0] + R.sh[1][0]) / 2, (R.sh[0][1] + R.sh[1][1]) / 2];
  const bc = [(R.hp[0][0] + R.hp[1][0]) / 2, (R.hp[0][1] + R.hp[1][1]) / 2];
  let ux = tc[0] - bc[0], uy = tc[1] - bc[1]; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
  const nx = -uy, ny = ux;
  const wt = Math.max(Math.hypot(R.sh[1][0] - R.sh[0][0], R.sh[1][1] - R.sh[0][1]) / 2, 7.5 * R.s) + padTop;
  const wb = Math.max(Math.hypot(R.hp[1][0] - R.hp[0][0], R.hp[1][1] - R.hp[0][1]) / 2, 6 * R.s) + padBot;
  const wm = lerp(wt, wb, 0.72) * 0.94, mc = [lerp(tc[0], bc[0], 0.62), lerp(tc[1], bc[1], 0.62)];
  const top = [tc[0] + ux * 2.5, tc[1] + uy * 2.5];
  ctx.beginPath();
  ctx.moveTo(top[0] - nx * wt, top[1] - ny * wt);
  ctx.lineTo(top[0] + nx * wt, top[1] + ny * wt);
  ctx.quadraticCurveTo(mc[0] + nx * wm, mc[1] + ny * wm, bc[0] + nx * wb, bc[1] + ny * wb);
  ctx.lineTo(bc[0] - nx * wb, bc[1] - ny * wb);
  ctx.quadraticCurveTo(mc[0] - nx * wm, mc[1] - ny * wm, top[0] - nx * wt, top[1] - ny * wt);
  ctx.closePath();
  const g = ctx.createLinearGradient(top[0], top[1], bc[0], bc[1]);
  g.addColorStop(0, fillTop); g.addColorStop(1, fillBot);
  ctx.fillStyle = g;
  return { tc, bc, ux, uy, nx, ny, wt };
}

function bicep(R, k, w, amt, col) {
  const a = R.sh[k], b = R.el[k], hd = R.hand[k];
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l;
  let nx = -uy, ny = ux;
  const side = (hd[0] - b[0]) * nx + (hd[1] - b[1]) * ny;
  if (Math.abs(side) < 2) { const out = k ? 1 : -1; if (nx * out < 0) { nx = -nx; ny = -ny; } } else if (side < 0) { nx = -nx; ny = -ny; }
  const cx = a[0] + dx * 0.55 + nx * w * 0.3 * amt, cy = a[1] + dy * 0.55 + ny * w * 0.3 * amt;
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(cx, cy, l * 0.3, w * (0.5 + 0.34 * amt), Math.atan2(uy, ux), 0, Math.PI * 2); ctx.fill();
}

function drawRage(R, t, amp, m, boost = 0) {
  const cx = (R.sc[0] + R.head[0]) / 2, cy = R.sc[1] * 0.6 + R.head[1] * 0.4, sz = 1 + 0.35 * m + 0.5 * boost;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let layer = 0; layer < 2; layer++) {
    const rx = (layer ? 44 : 36) * R.s * sz, ry = (layer ? 50 : 42) * R.s * sz, n = 30, flick = 0.65 + 0.35 * noise(t * 23 + layer * 9);
    ctx.beginPath();
    for (let j = 0; j < n; j++) {
      const a = (j / n) * Math.PI * 2, up = Math.max(0, -Math.sin(a));
      let k = 1 + 0.22 * noise(j * 1.7 + t * (9 + layer * 4)) + 0.55 * up * Math.max(0, noise(j * 3.1 + t * 14 + layer * 5));
      if (j % 2) k *= 0.8;
      const x = cx + Math.cos(a) * rx * k, y = cy + Math.sin(a) * ry * k * (1 + 0.35 * up);
      if (j) ctx.lineTo(x, y); else ctx.moveTo(x, y);
    }
    ctx.closePath();
    const g = ctx.createRadialGradient(cx, cy, 6, cx, cy, ry * 1.4);
    g.addColorStop(0, 'rgba(255,23,68,0)'); g.addColorStop(0.6, `rgba(255,23,68,${0.05 * amp * flick})`); g.addColorStop(1, `rgba(255,40,60,${0.2 * amp * flick})`);
    ctx.fillStyle = g; ctx.fill();
    glow(RED, 12, 0.8 * amp); ctx.lineWidth = layer ? 1.2 : 1.6; ctx.strokeStyle = `rgba(255,40,70,${(layer ? 0.3 : 0.55) * amp * flick})`; ctx.stroke(); noGlow();
  }
  ctx.restore();
}

function drawBully(P, R, body, dark) {
  const s = R.s, C = BULLY;
  contactShadow(R.pel[0], 30 * s, FLOOR + P.yo, 0.8);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let j = 0; j < 2; j++) { seg(R.hp[j], R.kn[j], C.thighW * s, dark); seg(R.kn[j], R.an[j], C.calfW * s, dark); seg(R.an[j], R.toe[j], 5 * s, '#26262E'); }
  torsoPoly(R, 4 * s, 4.5 * s, body, rgba(mixc(body, '#000000', 0.15), 1)); ctx.fill();
  ctx.lineWidth = 3 * s; ctx.strokeStyle = body; ctx.stroke();
  for (let j = 0; j < 2; j++) { seg(R.sh[j], R.el[j], C.armW * s, body); seg(R.el[j], R.hand[j], C.foreW * s, body); ctx.fillStyle = '#5A5A66'; ctx.beginPath(); ctx.arc(R.hand[j][0], R.hand[j][1], 3.4 * s, 0, Math.PI * 2); ctx.fill(); }
  const h = R.head, r = C.R * s;
  ctx.fillStyle = body; ctx.beginPath(); ctx.arc(h[0], h[1] - 1, r * 1.16, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 1; ctx.stroke();
  // the face opening shows only while the head turns toward the camera; from behind, the hood's seam
  const fa = clamp(0.5 + 2.5 * Math.cos(P.yaw + P.headYaw), 0, 1);
  if (fa < 1) { ctx.globalAlpha = 0.35 * (1 - fa); ctx.strokeStyle = mixc(body, '#000000', 0.45); ctx.lineWidth = 1.6 * s; ctx.beginPath(); ctx.moveTo(h[0], h[1] - r * 1.05); ctx.quadraticCurveTo(h[0] + r * 0.1, h[1], h[0], h[1] + r * 0.95); ctx.stroke(); ctx.globalAlpha = 1; }
  if (fa > 0) {
    ctx.globalAlpha = fa;
    const face = R.S(vadd(R.headL, R.hf)), fx = h[0] + (face[0] - h[0]) * r * 0.32 / s;
    ctx.fillStyle = '#1C1C23'; ctx.beginPath(); ctx.ellipse(clamp(fx, h[0] - r * 0.4, h[0] + r * 0.4), h[1] + 1.5 * s, r * 0.72, r * 0.8, 0, 0, Math.PI * 2); ctx.fill();
    for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, 'rgba(228,228,238,0.92)', 0);
    drawMouth(R, P.mouth, 'rgba(200,200,210,0.75)');
    ctx.globalAlpha = 1;
  }
}

function drawShock(x, y, k, a) {
  if (k <= 0 || a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.globalAlpha = a;
  ctx.strokeStyle = '#F2F2F6'; ctx.lineWidth = 2.6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(0, 1); ctx.stroke(); ctx.fillStyle = '#F2F2F6'; ctx.beginPath(); ctx.arc(0, 6, 1.7, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

function punch(s, x, y, size, fill, k, opt = {}) {
  if (k <= 0.01) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(opt.rot || 0);
  const sc = lerp(opt.from || 1.6, 1, eout(k)); ctx.scale(sc, sc); ctx.globalAlpha = Math.min(1, k * 1.5) * (opt.alpha === undefined ? 1 : opt.alpha);
  ctx.font = `700 ${size}px Outfit`; ctx.letterSpacing = opt.sp || '0px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = size * 0.16; ctx.strokeText(s, 0, 0);
  glow(opt.glow || fill, size * 0.35, 0.9); ctx.fillStyle = fill; ctx.fillText(s, 0, 0); noGlow();
  if (opt.core) { ctx.globalAlpha *= 0.55; ctx.fillStyle = opt.core; ctx.fillText(s, 0, -size * 0.03); }
  ctx.letterSpacing = '0px';
  ctx.restore();
}

// neon stick figure (same look as the gym short): far limbs darker in side view, palms / held object / fingers sandwich
function drawFigure(P, R, opt = {}) {
  const C = R.C, s = R.s, col = toRgb(P.color), gl = P.glow, grip = opt.grip || [false, false];
  const dark = mixc(col, '#000000', 0.32), farC = mixc(col, '#000000', 0.5), m = C.m || 0, bul = C.bulge || 0;
  if (opt.shadowY !== undefined) {
    const ly = Math.abs(Math.sin(P.rot || 0)), fx = (R.an[0][0] + R.an[1][0]) / 2;
    contactShadow(lerp(fx, R.pel[0], ly), 60 * s * (1 + 0.9 * ly), opt.shadowY, opt.shadowA === undefined ? 1 : opt.shadowA);
  }
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const order = Math.abs(Math.sin(P.yaw)) > 0.5 ? (R.hp[0][2] < R.hp[1][2] ? [0, 1] : [1, 0]) : null;
  glow(col, 9 * gl, 0.55);
  const leg = (i, c) => { seg(R.hp[i], R.kn[i], C.thighW * s, c); seg(R.kn[i], R.an[i], C.calfW * s, c); seg(R.an[i], R.toe[i], 4.5 * s, c); };
  const arm = (i, c) => {
    seg(R.sh[i], R.el[i], C.armW * s, c);
    if (bul > 0) { bicep(R, i, C.armW * s, bul, c); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(R.sh[i][0], R.sh[i][1], C.armW * s * (0.62 + 0.25 * m), 0, Math.PI * 2); ctx.fill(); }
    seg(R.el[i], R.hand[i], C.foreW * s, c);
  };
  const torso = () => { torsoPoly(R, (C.chest || 1.5) * s, 1 * s, rgba(col, 1), rgba(dark, 1)); ctx.fill(); seg(R.sc, R.neck, (6 + 4 * m) * s, rgba(col, 1)); };
  if (order) {
    leg(order[0], rgba(farC, 1)); arm(order[0], rgba(farC, 1));
    torso();
    leg(order[1], rgba(col, 1)); arm(order[1], rgba(col, 1));
  } else { leg(0, rgba(col, 1)); leg(1, rgba(col, 1)); torso(); arm(0, rgba(col, 1)); arm(1, rgba(col, 1)); }
  noGlow();
  for (let i = 0; i < 2; i++) if (grip[i]) { ctx.fillStyle = rgba(mixc(col, '#000000', 0.45), 1); ctx.beginPath(); ctx.arc(R.hand[i][0], R.hand[i][1], C.fist * s * 0.95, 0, Math.PI * 2); ctx.fill(); }
  if (opt.held) opt.held();
  for (let i = 0; i < 2; i++) {
    const h = R.hand[i], f = C.fist * s, ic = order && i === order[0] ? farC : col;
    if (grip[i]) { // fingers wrap in front of the held object
      const a = opt.gripAng ? opt.gripAng[i] : 0;
      ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(a);
      ctx.strokeStyle = rgba(mixc(ic, '#FFFFFF', 0.15), 1); ctx.lineWidth = 3.6 * s;
      ctx.beginPath(); ctx.moveTo(-f * 0.85, -f * 0.2); ctx.quadraticCurveTo(0, -f * 1.05, f * 0.85, -f * 0.2); ctx.stroke(); ctx.restore();
    } else { ctx.fillStyle = rgba(ic, 1); ctx.beginPath(); ctx.arc(h[0], h[1], f * 0.85, 0, Math.PI * 2); ctx.fill(); }
  }
  if (opt.aura) opt.aura();
  drawHead(R, col, gl, P);
}
