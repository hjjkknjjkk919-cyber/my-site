// NOCTURNAL EDITORIAL & KINTSUGI — prototipo interactivo de 3 escenas.
// Tema: «La psicología de las personas que siempre son "las fuertes"».
// Sin contornos (stroke="none" en todo): formas planas, luz de borde (rim) por filtro SVG,
// grano feTurbulence, UI de vidrio, tipografía cinética palabra por palabra.
import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";

/* ───────── paleta ───────── */
const C = {
  ink: "#12141D", night: "#1D1B29", indigo: "#2A2F45", rose: "#C9828E",
  terra: "#D97B66", cream: "#F4EFEA", gold: "#F3B34C",
  coldRim: "#C9D6FF", warmRim: "#FFC27A",
  skin: "#C98E80", skinSh: "#8E5B5A", skinDk: "#4E3340",
  hair: "#231A24", hairHi: "#3E2C38",
  knit: "#8C5A68", knitSh: "#6A4050", knitHi: "#A9707E",
  sil: "#17161F", silHi: "#211F2C",
};
const SERIF = "'Fraunces', 'Cormorant Garamond', Georgia, serif";
const SANS = "'Inter', 'Manrope', system-ui, sans-serif";
const W = 1600, H = 900;

const SCENES = [
  { id: "s1", title: "La que siempre contesta", cam: "closeup_3_4 → over_shoulder", dur: 10 },
  { id: "s2", title: "Atlas: escudo y flor", cam: "atlas_metaphor", dur: 9.5 },
  { id: "s3", title: "La ventana", cam: "window_silhouette", dur: 9.5 },
];

/* ───────── utilidades ───────── */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const seg = (t, a, b) => ease(clamp((t - a) / (b - a)));
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const lerp = (a, b, p) => a + (b - a) * p;

// cápsula rellena entre dos articulaciones (mangas, piernas) — sin trazo
function capsule(x1, y1, x2, y2, r1, r2) {
  const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  return `M${x1 + nx * r1},${y1 + ny * r1} L${x2 + nx * r2},${y2 + ny * r2} A${r2},${r2} 0 0 0 ${x2 - nx * r2},${y2 - ny * r2} L${x1 - nx * r1},${y1 - ny * r1} A${r1},${r1} 0 0 0 ${x1 + nx * r1},${y1 + ny * r1} Z`;
}
// mechón afilado (relleno): raíz ancha → punta
function strand(x0, y0, x1, y1, cx, cy, w) {
  return `M${x0 - w},${y0} Q${cx - w * 0.6},${cy} ${x1},${y1} Q${cx + w * 0.6},${cy} ${x0 + w},${y0} Z`;
}
// párpado/ojo almendrado
function almond(x, y, w, h) {
  return `M${x - w / 2},${y} C${x - w / 4},${y - h} ${x + w / 4},${y - h} ${x + w / 2},${y} C${x + w / 4},${y + h * 0.75} ${x - w / 4},${y + h * 0.75} ${x - w / 2},${y} Z`;
}
// grieta kintsugi como polígono relleno (zigzag con grosor)
function crack(points, w) {
  const top = [], bot = [];
  points.forEach(([x, y], i) => {
    const k = 1 - Math.abs(i / (points.length - 1) - 0.5) * 1.2; // más gruesa al centro
    top.push(`${x},${y - w * k}`); bot.unshift(`${x + w * 0.3},${y + w * k}`);
  });
  return `M${top.join(" L")} L${bot.join(" L")} Z`;
}
const blinkAt = (t, period = 3.7, off = 0) => {
  const ph = ((t + off) % period) / period;
  return ph > 0.955 ? 1 - Math.abs((ph - 0.977) / 0.022) : 0; // 0 abierto → 1 cerrado
};

/* ───────── definiciones SVG compartidas ───────── */
function Defs() {
  const rim = (id, color, dx, dy, op = 0.95) => (
    <filter id={id} x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
      <feOffset in="SourceAlpha" dx={dx} dy={dy} result="off" />
      <feComposite in="SourceAlpha" in2="off" operator="out" result="edge" />
      <feGaussianBlur in="edge" stdDeviation="2.4" result="edgeB" />
      <feFlood floodColor={color} floodOpacity={op} />
      <feComposite in2="edgeB" operator="in" result="rim" />
      <feComposite in="rim" in2="SourceAlpha" operator="in" result="rimIn" />
      <feGaussianBlur in="rimIn" stdDeviation="10" result="bloomB" />
      <feComponentTransfer in="bloomB" result="bloom"><feFuncA type="linear" slope="0.35" /></feComponentTransfer>
      <feMerge><feMergeNode in="SourceGraphic" /><feMergeNode in="bloom" /><feMergeNode in="rimIn" /></feMerge>
    </filter>
  );
  return (
    <defs>
      {rim("rimCold", C.coldRim, 8, 4, 0.7)}
      {rim("rimColdBack", C.coldRim, -7, -5, 0.6)}
      {rim("rimWarm", C.warmRim, -9, 2, 0.8)}
      <filter id="goldGlow" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur in="SourceGraphic" stdDeviation="6" result="b1" />
        <feGaussianBlur in="SourceGraphic" stdDeviation="16" result="b2" />
        <feMerge><feMergeNode in="b2" /><feMergeNode in="b1" /><feMergeNode in="SourceGraphic" /></feMerge>
      </filter>
      <filter id="fgBlur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4" /></filter>
      <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18" /></filter>
      <filter id="soft6"><feGaussianBlur stdDeviation="6" /></filter>
      <radialGradient id="phoneLight" cx="50%" cy="50%" r="50%">
        <stop offset="0" stopColor="#B9C8FF" stopOpacity="0.55" />
        <stop offset="1" stopColor="#B9C8FF" stopOpacity="0" />
      </radialGradient>
      <radialGradient id="amber" cx="50%" cy="50%" r="50%">
        <stop offset="0" stopColor={C.warmRim} stopOpacity="0.5" />
        <stop offset="1" stopColor={C.terra} stopOpacity="0" />
      </radialGradient>
      <radialGradient id="sphere" cx="38%" cy="34%" r="70%">
        <stop offset="0" stopColor="#3A4160" />
        <stop offset="0.35" stopColor="#151826" />
        <stop offset="1" stopColor="#07080D" />
      </radialGradient>
      <radialGradient id="shell" cx="50%" cy="45%" r="60%">
        <stop offset="0" stopColor={C.cream} stopOpacity="0.02" />
        <stop offset="0.7" stopColor={C.cream} stopOpacity="0.07" />
        <stop offset="1" stopColor={C.cream} stopOpacity="0.2" />
      </radialGradient>
      <linearGradient id="screen" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#3B4468" /><stop offset="1" stopColor="#1E2234" />
      </linearGradient>
      <linearGradient id="beam" x1="1" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={C.warmRim} stopOpacity="0.28" />
        <stop offset="1" stopColor={C.terra} stopOpacity="0" />
      </linearGradient>
      <linearGradient id="beamCold" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor="#8FA3E0" stopOpacity="0.16" />
        <stop offset="1" stopColor="#8FA3E0" stopOpacity="0" />
      </linearGradient>
      <linearGradient id="petal" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#E7A9B2" /><stop offset="1" stopColor={C.rose} />
      </linearGradient>
      <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
        <rect width="40" height="1" fill={C.cream} /><rect width="1" height="40" fill={C.cream} />
      </pattern>
    </defs>
  );
}

/* ───────── capas comunes ───────── */
function Dust({ t, n = 34, box = [0, 0, W, H], color = C.cream, seed = 1, op = 0.5 }) {
  const [x0, y0, w, h] = box;
  return (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const r = rnd(i * 7 + seed);
        const x = x0 + ((rnd(i + seed) * w + t * (6 + r * 10)) % w);
        const y = y0 + ((rnd(i * 3 + seed) * h - t * (4 + r * 8) + h * 10) % h);
        const tw = 0.4 + 0.6 * Math.abs(Math.sin(t * (0.6 + r) + i));
        return <circle key={i} cx={x} cy={y} r={0.8 + r * 2.2} fill={color} opacity={op * tw * (0.3 + r * 0.7)} />;
      })}
    </g>
  );
}

function Parallax({ depth, cam, children }) {
  const { x, y, push } = cam;
  const s = 1 + push * depth * 0.5;
  return (
    <g transform={`translate(${W / 2 + x * depth} ${H / 2 + y * depth}) scale(${s}) translate(${-W / 2} ${-H / 2})`}>
      {children}
    </g>
  );
}

/* ═════════ PERSONAJE: 4 ángulos de cámara ═════════ */

// cabeza 3/4 (mira hacia su teléfono, abajo-izquierda). Ojos dentro de clipPath.
function HeadCloseup({ t, look = [-6, 6], fear = 0 }) {
  const b = blinkAt(t, 3.6, 0.3);
  const sway = Math.sin(t * 1.3) * 3;
  const eyes = [[-112, -10, 36, 17], [-28, -10, 52, 21]];
  return (
    <g>
      {/* pelo trasero + moño */}
      <path d="M-150,-40 C-165,-150 -60,-205 35,-195 C140,-185 182,-95 166,10 C156,85 124,126 92,136 L104,40 C112,-40 62,-112 -8,-116 C-80,-119 -130,-92 -150,-40 Z" fill={C.hair} />
      <g transform={`rotate(${sway * 0.4} 95 -150)`}>
        <ellipse cx="96" cy="-188" rx="66" ry="58" fill={C.hair} />
        <path d="M60,-215 C90,-250 140,-232 150,-196 C130,-220 96,-226 60,-215 Z" fill={C.hairHi} />
        <path d={strand(140, -170, 196, -128, 176, -160, 5)} fill={C.hair} />
        <path d={strand(118, -236, 150, -272, 140, -258, 4)} fill={C.hair} />
      </g>
      {/* cuello */}
      <path d="M-46,110 C-40,150 -44,200 -58,240 L66,250 C52,210 46,160 52,112 Z" fill={C.skinSh} />
      <path d="M-46,120 C-10,150 30,148 52,120 L52,150 C24,170 -18,168 -46,148 Z" fill={C.skinDk} opacity="0.3" />
      {/* cara */}
      <path d="M-20,-150 C-100,-150 -150,-92 -150,-12 C-150,40 -140,72 -120,100 C-100,130 -70,150 -40,150 C-10,150 30,130 60,100 C90,70 110,20 110,-30 C110,-110 50,-150 -20,-150 Z" fill={C.skin} />
      {/* sombra del lado opuesto a la luz del teléfono */}
      <path d="M40,-140 C95,-120 115,-60 110,-20 C105,40 80,88 40,122 C70,60 76,-40 40,-140 Z" fill={C.skinSh} opacity="0.75" />
      <ellipse cx="90" cy="6" rx="18" ry="30" fill={C.skinSh} />
      <ellipse cx="-104" cy="40" rx="22" ry="12" fill={C.rose} opacity="0.35" />
      <ellipse cx="-6" cy="44" rx="30" ry="14" fill={C.rose} opacity="0.3" />
      {/* ojos: blanco + iris + párpado recortados por clipPath */}
      {eyes.map(([x, y, w, h], i) => (
        <g key={i}>
          <clipPath id={`eyeC${i}`}><path d={almond(x, y, w, h)} /></clipPath>
          <path d={almond(x, y, w, h)} fill="#EADFD8" />
          <g clipPath={`url(#eyeC${i})`}>
            <circle cx={x + look[0]} cy={y + look[1]} r={h * 0.62 * (1 - fear * 0.2)} fill="#3A2630" />
            <circle cx={x + look[0]} cy={y + look[1]} r={h * 0.26 * (1 - fear * 0.4)} fill="#120C10" />
            <circle cx={x + look[0] - 3} cy={y + look[1] - 4} r="2.6" fill={C.cream} />
            {/* párpado superior: baja con el parpadeo y con el cansancio */}
            <rect x={x - w} y={y - h * 1.2} width={w * 2} height={h * (0.55 + b * 1.4)} fill={C.skinSh} />
          </g>
          {/* pestañas: media luna rellena */}
          <path d={`M${x - w / 2 - 3},${y + 1} C${x - w / 4},${y - h * (1.05 - b * 0.9)} ${x + w / 4},${y - h * (1.05 - b * 0.9)} ${x + w / 2 + 4},${y - 2} C${x + w / 4},${y - h * (0.8 - b * 0.9)} ${x - w / 4},${y - h * (0.8 - b * 0.9)} ${x - w / 2 - 3},${y + 1} Z`} fill={C.hair} />
        </g>
      ))}
      {/* cejas tristes (interior arriba) */}
      <path d="M-128,-44 C-118,-56 -100,-58 -90,-52 C-104,-50 -116,-46 -128,-40 Z" fill={C.hair} />
      <path d="M-52,-56 C-34,-60 -6,-56 8,-44 C-10,-50 -34,-50 -50,-46 Z" fill={C.hair} />
      {/* nariz y boca */}
      <path d="M-78,4 C-82,26 -92,42 -84,50 C-76,54 -66,50 -62,46 C-72,46 -78,40 -72,28 Z" fill={C.skinSh} />
      <path d="M-82,88 C-70,84 -48,84 -36,90 C-50,96 -70,96 -82,88 Z" fill="#7E4450" />
      {/* flequillo, línea del pelo y mechones sueltos con vaivén */}
      <path d="M-150,-40 C-150,-120 -80,-160 0,-155 C60,-150 100,-118 112,-70 C80,-110 30,-124 -20,-112 C-60,-104 -100,-82 -150,-40 Z" fill={C.hair} />
      <path d="M-60,-128 C-20,-140 30,-136 70,-112 C30,-124 -10,-124 -60,-128 Z" fill={C.hairHi} opacity="0.8" />
      <g transform={`rotate(${sway} -138 -60)`}><path d={strand(-138, -60, -160, 70, -168, 0, 6)} fill={C.hair} /></g>
      <g transform={`rotate(${-sway * 0.8} -40 -112)`}><path d={strand(-40, -112, -70, -10, -78, -70, 4)} fill={C.hair} /></g>
      <g transform={`rotate(${sway * 0.6} 96 -40)`}><path d={strand(96, -40, 122, 110, 128, 30, 5)} fill={C.hair} /></g>
    </g>
  );
}

// torso del primer plano 3/4 con pliegues del suéter oversize
function SweaterFront() {
  return (
    <g>
      <path d="M-300,470 C-300,330 -220,232 -80,212 L-40,206 C0,226 40,228 80,210 L110,214 C220,236 300,330 320,470 Z" fill={C.knit} />
      <path d="M-60,210 C-20,246 50,248 96,212 L110,232 C60,276 -20,274 -76,230 Z" fill={C.knitSh} />
      <path d="M-200,300 C-176,360 -170,420 -176,470 L-150,470 C-150,410 -160,350 -200,300 Z" fill={C.knitSh} />
      <path d="M150,290 C130,350 128,410 138,470 L170,470 C160,410 160,350 150,290 Z" fill={C.knitSh} />
      <path d="M-40,300 C-30,360 -10,400 30,430 C0,400 -20,360 -40,300 Z" fill={C.knitSh} opacity="0.8" />
      <path d="M-250,320 C-230,280 -190,252 -150,240 C-200,268 -230,300 -250,320 Z" fill={C.knitHi} opacity="0.7" />
    </g>
  );
}

// ángulo closeup_3_4: cabeza → cuello → torso anidados, respiración y vaivén
function Closeup({ t, glow }) {
  const br = Math.sin(t * 1.7);
  return (
    <g transform="translate(830 470) scale(1.22)">
      <g filter="url(#rimCold)">
        <g transform={`translate(0 ${br * 2}) scale(1 ${1 + br * 0.008})`} style={{ transformOrigin: "0px 470px" }}>
          <SweaterFront />
          <g transform={`rotate(${Math.sin(t * 0.7) * 1.2 - 4} 0 200)`}>
            <g transform="translate(0 -14)"><HeadCloseup t={t} /></g>
          </g>
        </g>
      </g>
      {/* luz del teléfono desde abajo-izquierda */}
      <ellipse cx="-220" cy="300" rx="260" ry="200" fill="url(#phoneLight)" opacity={0.65 * glow} style={{ mixBlendMode: "screen" }} />
    </g>
  );
}

// ángulo over_shoulder: nuca, moño, hombro y brazo con teléfono (agarre sándwich)
function OverShoulder({ t, crackP, crackPulse }) {
  const br = Math.sin(t * 1.7);
  const sway = Math.sin(t * 1.3) * 3;
  const sh = [760, 770], el = [835, 1010], wr = [990, 700];
  const aSh = -4 + br * 0.6, aEl = 0, aWr = -6 + Math.sin(t * 0.9) * 1.2;
  return (
    <g>
      <g filter="url(#rimColdBack)">
        <g transform={`translate(0 ${br * 2.5})`}>
          {/* suéter de espalda */}
          <path d="M80,1000 C90,800 210,650 360,620 L520,600 C640,610 760,660 820,760 L880,1000 Z" fill={C.knit} />
          <path d="M300,640 C260,720 240,840 250,1000 L280,1000 C276,850 290,730 330,640 Z" fill={C.knitSh} />
          <path d="M600,630 C630,700 640,820 630,1000 L600,1000 C612,830 600,720 580,640 Z" fill={C.knitSh} />
          <path d="M360,620 C420,660 520,664 590,616 L600,640 C520,700 410,694 346,646 Z" fill={C.knitSh} />
          {/* cuello (en sombra) */}
          <path d="M370,560 C380,600 376,620 366,640 L576,636 C560,612 556,590 566,556 Z" fill={C.skinDk} />
          {/* cabeza de espaldas */}
          <g transform={`rotate(${Math.sin(t * 0.6) * 1.5} 470 560)`}>
            <path d="M260,380 C240,220 350,130 470,130 C600,130 690,230 676,380 C668,470 610,560 470,570 C340,570 272,480 260,380 Z" fill={C.hair} />
            {[[330, 520, 430, 190, 360, 330], [410, 560, 460, 180, 420, 360], [520, 560, 480, 180, 520, 360], [610, 520, 500, 190, 590, 330]].map((s, i) => (
              <path key={i} d={strand(s[0], s[1], s[2], s[3], s[4], s[5], 10)} fill={C.hairHi} opacity="0.55" />
            ))}
            <ellipse cx="672" cy="392" rx="20" ry="36" fill={C.skinDk} />
            {/* moño despeinado */}
            <g transform={`rotate(${sway * 0.5} 470 150)`}>
              <ellipse cx="470" cy="118" rx="92" ry="76" fill={C.hair} />
              <path d="M400,96 C430,40 520,40 552,96 C520,70 440,70 400,96 Z" fill={C.hairHi} />
              <path d={strand(530, 80, 600, 30, 580, 50, 6)} fill={C.hair} />
              <path d={strand(420, 70, 380, 20, 390, 50, 5)} fill={C.hair} />
            </g>
            <g transform={`rotate(${sway} 650 300)`}><path d={strand(650, 300, 690, 520, 700, 420, 8)} fill={C.hair} /></g>
            <g transform={`rotate(${-sway} 290 320)`}><path d={strand(290, 320, 262, 520, 250, 420, 7)} fill={C.hair} /></g>
          </g>
          {/* brazo: hombro → antebrazo → mano (huesos anidados) */}
          <g transform={`rotate(${aSh} ${sh[0]} ${sh[1]})`}>
            <path d={capsule(sh[0], sh[1], el[0], el[1], 70, 62)} fill={C.knit} />
            <g transform={`rotate(${aEl} ${el[0]} ${el[1]})`}>
              <path d={capsule(el[0], el[1], wr[0], wr[1], 62, 50)} fill={C.knitHi} />
              <path d={capsule(el[0] + 20, el[1] - 40, wr[0] - 10, wr[1] + 30, 8, 6)} fill={C.knitSh} opacity="0.7" />
              <g transform={`rotate(${aWr} ${wr[0]} ${wr[1]})`}>
                {/* 1) palma (detrás) */}
                <ellipse cx={wr[0] + 8} cy={wr[1] - 40} rx="52" ry="62" fill={C.skinSh} />
                {/* 2) teléfono (en medio) */}
                <g transform={`rotate(-6 ${wr[0] + 40} ${wr[1] - 170})`}>
                  <rect x={wr[0] - 65} y={wr[1] - 390} width="210" height="410" rx="30" fill="#0B0C12" />
                  <rect x={wr[0] - 56} y={wr[1] - 381} width="192" height="392" rx="24" fill="url(#screen)" />
                  {[0, 1, 2, 3].map((i) => (
                    <rect key={i} x={wr[0] - 40 + (i % 2 ? 50 : 0)} y={wr[1] - 340 + i * 58} width={i % 2 ? 120 : 140} height="40" rx="14" fill={C.cream} opacity="0.16" />
                  ))}
                  <rect x={wr[0] - 20} y={wr[1] - 100} width={160 * crackP + 40} height="42" rx="16" fill={C.rose} opacity="0.55" />
                </g>
                {/* 3) dedos delante: pulgar al costado + yemas del otro lado */}
                <path d={`M${wr[0] - 52},${wr[1] - 18} C${wr[0] - 70},${wr[1] - 70} ${wr[0] - 66},${wr[1] - 120} ${wr[0] - 46},${wr[1] - 146} C${wr[0] - 30},${wr[1] - 156} ${wr[0] - 18},${wr[1] - 140} ${wr[0] - 26},${wr[1] - 118} C${wr[0] - 36},${wr[1] - 80} ${wr[0] - 30},${wr[1] - 44} ${wr[0] - 6},${wr[1] - 8} Z
                  M${wr[0] + 128},${wr[1] - 150} c18,-4 26,10 18,24 c-6,10 -14,12 -20,10 Z
                  M${wr[0] + 126},${wr[1] - 108} c18,-4 26,10 18,24 c-6,10 -14,12 -20,10 Z
                  M${wr[0] + 122},${wr[1] - 66} c16,-4 24,10 16,22 c-6,9 -12,11 -18,9 Z`} fill={C.skin} />
              </g>
            </g>
          </g>
        </g>
      </g>
      {/* grieta dorada sobre el hombro, revelada por máscara */}
      <mask id="crackMask1"><circle cx="600" cy="640" r={crackP * 420} fill="#fff" /></mask>
      <g mask="url(#crackMask1)" filter="url(#goldGlow)" opacity={0.75 + crackPulse * 0.25}>
        <path d={crack([[600, 640], [560, 668], [572, 700], [520, 740], [498, 790], [456, 820], [430, 880], [390, 930]], 5)} fill={C.gold} />
        <path d={crack([[520, 740], [470, 742], [430, 770]], 3)} fill={C.gold} />
      </g>
      {/* resplandor del teléfono */}
      <ellipse cx="1050" cy="520" rx="420" ry="330" fill="url(#phoneLight)" style={{ mixBlendMode: "screen" }} />
    </g>
  );
}

// ángulo atlas_metaphor: armadura translúcida (fuera) + flor frágil (dentro)
function Atlas({ t, lt }) {
  const br = Math.sin(t * 1.5);
  const show = seg(lt, 0, 1.2);
  const crP = seg(lt, 1.2, 3.2);
  const pulse = 0.6 + 0.4 * Math.sin(t * 2.4);
  const bust = "M560,920 C560,720 640,600 724,572 L762,556 C760,520 756,500 752,470 C700,446 676,390 676,320 C676,220 732,160 800,160 C868,160 924,220 924,320 C924,390 900,446 848,470 C844,500 840,520 838,556 L876,572 C960,600 1040,720 1040,920 Z";
  const petals = 6;
  const fl = 1 + br * 0.03;
  return (
    <g opacity={show}>
      {/* interior: silueta suave color rosa empolvado */}
      <g transform={`translate(800 600) scale(0.86) translate(-800 -600)`}>
        <path d={bust} fill={C.rose} opacity="0.13" />
      </g>
      {/* hilo dorado de pensamientos: puntos que fluyen de la cabeza a la flor */}
      {Array.from({ length: 26 }, (_, i) => {
        const u = ((i / 26 + t * 0.07) % 1);
        const x = 800 + Math.sin(u * Math.PI * 2.2) * 60 * (1 - u * 0.4);
        const y = 300 + u * 330;
        return <circle key={i} cx={x} cy={y} r={2 + 2.5 * Math.sin(u * Math.PI)} fill={C.gold} opacity={seg(lt, 1.5, 2.5) * (0.35 + 0.65 * Math.sin(u * Math.PI))} filter="url(#soft6)" />;
      })}
      {/* flor minimalista (en lugar de cerebro) */}
      <g transform={`translate(800 650) rotate(${Math.sin(t * 0.8) * 3}) scale(${fl})`}>
        <path d="M-3,0 C-10,-40 6,-70 0,-110 L6,-110 C12,-70 -4,-40 4,0 Z" fill="#6E8A6A" />
        <path d="M0,-50 C-30,-70 -52,-60 -60,-44 C-40,-40 -20,-44 0,-50 Z" fill="#7E9A78" />
        <path d="M2,-70 C30,-92 52,-84 58,-68 C40,-64 20,-66 2,-70 Z" fill="#6E8A6A" />
        <g transform="translate(0 -128)">
          {Array.from({ length: petals }, (_, i) => (
            <ellipse key={i} cx="0" cy="-24" rx="15" ry="27" fill="url(#petal)" opacity="0.92" transform={`rotate(${(360 / petals) * i + Math.sin(t) * 4})`} />
          ))}
          <circle r="11" fill={C.gold} filter="url(#goldGlow)" opacity={0.8 + 0.2 * pulse} />
        </g>
      </g>
      {/* armadura translúcida (cristal sin contorno: degradado radial) */}
      <g transform={`translate(0 ${br * 2})`}>
        <path d={bust} fill="url(#shell)" />
        <path d={bust} fill={C.indigo} opacity="0.22" />
        <path d="M700,240 C720,196 760,176 800,174 C760,196 730,226 716,276 Z" fill={C.cream} opacity="0.18" />
        <path d="M600,760 C620,690 660,640 712,610 C680,660 650,710 630,780 Z" fill={C.cream} opacity="0.12" />
        {/* moño y mechones de la armadura */}
        <ellipse cx="800" cy="146" rx="58" ry="46" fill={C.cream} opacity="0.1" />
        <g transform={`rotate(${Math.sin(t * 1.2) * 3} 690 300)`}><path d={strand(690, 300, 680, 430, 672, 370, 5)} fill={C.cream} opacity="0.16" /></g>
        <g transform={`rotate(${-Math.sin(t * 1.2) * 3} 910 300)`}><path d={strand(910, 300, 922, 420, 930, 360, 5)} fill={C.cream} opacity="0.16" /></g>
        {/* grietas kintsugi */}
        <mask id="crackMask2"><rect x="0" y="0" width="1600" height={150 + crP * 800} fill="#fff" /></mask>
        <g mask="url(#crackMask2)" filter="url(#goldGlow)" opacity={0.65 + 0.35 * pulse}>
          <path d={crack([[720, 200], [744, 236], [732, 270], [760, 312], [748, 350]], 3.5)} fill={C.gold} />
          <path d={crack([[640, 640], [690, 668], [700, 712], [748, 736], [770, 790], [820, 812]], 4.5)} fill={C.gold} />
          <path d={crack([[960, 650], [930, 690], [944, 730], [900, 780]], 4)} fill={C.gold} />
          <path d={crack([[870, 586], [896, 612], [884, 640]], 3)} fill={C.gold} />
        </g>
      </g>
    </g>
  );
}

// esferas oscuras (pensamientos/peso) — también se disuelven en partículas
function Spheres({ t, items, dissolve = () => 0 }) {
  return (
    <g>
      {items.map(([x, y, r], i) => {
        const d = dissolve(i);
        const fx = x + Math.sin(t * 0.7 + i * 1.7) * 10;
        const fy = y + Math.cos(t * 0.6 + i) * 12 - d * 40;
        return (
          <g key={i}>
            {d < 1 && (
              <g opacity={1 - d} transform={`translate(${fx} ${fy}) scale(${1 - d * 0.6})`}>
                <ellipse cx="0" cy={r * 1.15} rx={r * 0.8} ry={r * 0.18} fill="#000" opacity="0.25" filter="url(#soft6)" />
                <circle r={r} fill="url(#sphere)" />
                <ellipse cx={-r * 0.35} cy={-r * 0.42} rx={r * 0.28} ry={r * 0.16} fill={C.coldRim} opacity="0.18" />
              </g>
            )}
            {d > 0 && Array.from({ length: 16 }, (_, k) => {
              const a = rnd(i * 31 + k) * Math.PI * 2;
              const sp = 30 + rnd(k * 7 + i) * 110;
              const px = fx + Math.cos(a) * sp * d + d * 60;
              const py = fy + Math.sin(a) * sp * d * 0.6 - d * d * 160;
              const col = d < 0.25 ? "#3A4160" : C.gold;
              return <circle key={k} cx={px} cy={py} r={(1.5 + rnd(k + i) * 3) * (1 - d * 0.4)} fill={col} opacity={Math.sin(clamp(d) * Math.PI) * 0.9} filter={d > 0.25 ? "url(#soft6)" : undefined} />;
            })}
          </g>
        );
      })}
    </g>
  );
}

// ángulo window_silhouette: perfil sentada en la cama, luz ámbar de la ventana
function WindowSilhouette({ t, pulse }) {
  const br = Math.sin(t * 1.5);
  const sway = Math.sin(t * 1.2) * 2.5;
  const sh = [770, 490], el = [812, 612], wr = [896, 652];
  return (
    <g>
      <g filter="url(#rimWarm)">
        {/* piernas completas: muslo → rodilla → espinilla → pie (pierna trasera y delantera) */}
        <path d={capsule(712, 712, 920, 694, 46, 40)} fill="#121119" />
        <path d={capsule(920, 694, 944, 872, 34, 26)} fill="#121119" />
        <path d="M920,860 C950,852 996,860 1004,880 C990,892 940,892 918,884 Z" fill="#121119" />
        <path d={capsule(700, 720, 900, 712, 48, 42)} fill={C.sil} />
        <path d={capsule(900, 712, 916, 884, 36, 28)} fill={C.sil} />
        <path d="M892,872 C924,864 970,872 978,892 C964,904 912,904 890,896 Z" fill={C.sil} />
        <g transform={`translate(0 ${br * 2})`}>
          {/* torso con suéter oversize */}
          <path d="M760,452 C716,456 690,488 682,540 C672,610 676,670 690,730 L860,730 C890,690 884,610 868,552 C858,500 826,462 800,452 Z" fill={C.sil} />
          <path d="M700,560 C712,600 716,650 708,720 L724,720 C730,650 724,600 700,560 Z" fill={C.silHi} />
          <path d="M820,520 C838,560 846,610 840,660 C832,610 826,570 812,532 Z" fill={C.silHi} />
          {/* cuello → cabeza de perfil, mirando a la ventana */}
          <g transform={`rotate(${Math.sin(t * 0.5) * 1.5 - 3} 790 450)`}>
            <path d="M772,400 L780,456 L822,456 L822,404 Z" fill={C.sil} />
            <path d="M790,240 C735,240 705,285 712,335 C717,372 740,398 770,410 L826,412 C838,404 848,398 850,390 C853,383 848,378 854,374 C859,371 856,366 852,363 C858,360 860,354 856,350 C862,348 872,346 870,340 C866,330 860,322 858,312 C856,270 832,240 790,240 Z" fill={C.sil} />
            <path d="M712,330 C708,270 744,236 794,236 C836,236 860,268 860,300 C842,272 818,262 792,264 C752,268 726,294 712,330 Z" fill="#0E0D14" />
            <g transform={`rotate(${sway * 0.5} 740 250)`}>
              <ellipse cx="736" cy="246" rx="44" ry="38" fill="#0E0D14" />
              <path d={strand(716, 220, 690, 190, 700, 200, 4)} fill="#0E0D14" />
            </g>
            <g transform={`rotate(${sway} 776 300)`}><path d={strand(776, 300, 770, 430, 760, 370, 5)} fill="#0E0D14" /></g>
            <g transform={`rotate(${-sway} 844 290)`}><path d={strand(844, 290, 852, 380, 860, 336, 3)} fill="#0E0D14" /></g>
            {/* pestañas cerradas, recortadas en la cabeza */}
            <clipPath id="eyeSil"><ellipse cx="838" cy="322" rx="12" ry="7" /></clipPath>
            <g clipPath="url(#eyeSil)"><rect x="824" y="322" width="28" height="8" fill="#2E2433" /></g>
          </g>
          {/* brazo: hombro → antebrazo → mano sobre la rodilla */}
          <g transform={`rotate(${br * 0.6} ${sh[0]} ${sh[1]})`}>
            <path d={capsule(sh[0], sh[1], el[0], el[1], 34, 30)} fill="#1C1A26" />
            <g transform={`rotate(0 ${el[0]} ${el[1]})`}>
              <path d={capsule(el[0], el[1], wr[0], wr[1], 30, 24)} fill="#1C1A26" />
              <g transform={`rotate(4 ${wr[0]} ${wr[1]})`}>
                <ellipse cx={wr[0] + 24} cy={wr[1] + 6} rx="30" ry="20" fill={C.sil} />
                <path d={`M${wr[0] + 44},${wr[1] - 4} c14,2 22,10 20,18 c-10,2 -18,0 -22,-6 Z M${wr[0] + 40},${wr[1] + 12} c14,4 20,12 16,20 c-10,0 -16,-4 -20,-10 Z`} fill={C.sil} />
              </g>
            </g>
          </g>
        </g>
      </g>
      {/* kintsugi cálido en hombro, espalda y brazo: late */}
      <g filter="url(#goldGlow)" opacity={0.55 + 0.45 * pulse}>
        <path d={crack([[752, 468], [728, 500], [736, 540], [708, 590], [716, 640], [700, 700]], 3.5)} fill={C.gold} />
        <path d={crack([[786, 520], [800, 556], [794, 590]], 2.6)} fill={C.gold} />
        <path d={crack([[792, 418], [800, 440], [794, 456]], 2)} fill={C.gold} />
      </g>
    </g>
  );
}

/* ═════════ fondos ═════════ */
function Bedroom({ t }) {
  return (
    <g>
      <rect width={W} height={H} fill={C.ink} />
      <rect width={W} height={H} fill={C.night} opacity="0.6" />
      {/* ventana lejana y luz inclinada fría sobre la pared */}
      <rect x="90" y="110" width="220" height="300" rx="6" fill={C.indigo} opacity="0.55" />
      <rect x="196" y="110" width="8" height="300" fill={C.ink} opacity="0.7" />
      <path d="M310,120 L760,300 L760,700 L310,420 Z" fill="url(#beamCold)" />
      <rect x="1180" y="250" width="300" height="10" rx="5" fill={C.indigo} />
      <rect x="1200" y="196" width="40" height="54" rx="4" fill="#232740" />
      <rect x="1250" y="214" width="70" height="36" rx="4" fill="#262A44" />
      <path d="M0,760 C300,720 700,730 1000,770 C1250,800 1450,790 1600,770 L1600,900 L0,900 Z" fill="#171621" />
    </g>
  );
}
function Graphite({ t, lt }) {
  return (
    <g>
      <rect width={W} height={H} fill="#191B24" />
      <rect width={W} height={H} fill="url(#grid)" opacity="0.08" />
      <circle cx="800" cy="470" r="380" fill={C.indigo} opacity="0.12" />
      <circle cx="800" cy="470" r="250" fill={C.indigo} opacity="0.1" />
      {/* reglas del atlas (rectángulos finos, sin trazo) */}
      <rect x="120" y="120" width="1" height="660" fill={C.cream} opacity="0.12" />
      <rect x="1480" y="120" width="1" height="660" fill={C.cream} opacity="0.12" />
      {Array.from({ length: 12 }, (_, i) => <rect key={i} x="112" y={130 + i * 55} width={i % 3 ? 8 : 16} height="1" fill={C.cream} opacity="0.2" />)}
    </g>
  );
}
function NightWindow({ t }) {
  const win = [1060, 110, 400, 520];
  return (
    <g>
      <rect width={W} height={H} fill={C.ink} />
      <rect width={W} height={H} fill={C.indigo} opacity="0.25" />
      <clipPath id="winClip"><rect x={win[0]} y={win[1]} width={win[2]} height={win[3]} /></clipPath>
      <rect x={win[0]} y={win[1]} width={win[2]} height={win[3]} fill="#2A2436" />
      <g clipPath="url(#winClip)">
        <rect x={win[0]} y={win[1] + 300} width={win[2]} height="240" fill={C.terra} opacity="0.35" filter="url(#soft)" />
        {Array.from({ length: 14 }, (_, i) => (
          <circle key={i} cx={win[0] + rnd(i) * win[2]} cy={win[1] + 260 + rnd(i * 3) * 240} r={6 + rnd(i * 5) * 16} fill={i % 3 ? C.warmRim : C.rose} opacity={0.25 + 0.2 * Math.sin(t + i)} filter="url(#soft6)" />
        ))}
        {/* lluvia */}
        {Array.from({ length: 70 }, (_, i) => {
          const sp = 380 + rnd(i) * 300;
          const y = win[1] + ((rnd(i * 9) * 700 + t * sp) % 700) - 80;
          return <rect key={i} x={win[0] + rnd(i * 2) * win[2]} y={y} width="1.6" height={18 + rnd(i * 4) * 26} rx="0.8" fill={C.cream} opacity={0.18 + rnd(i * 6) * 0.25} />;
        })}
      </g>
      {/* marco de ventana: rellenos */}
      <rect x={win[0] - 16} y={win[1] - 16} width={win[2] + 32} height="16" fill={C.night} />
      <rect x={win[0] - 16} y={win[1] + win[3]} width={win[2] + 32} height="22" fill={C.night} />
      <rect x={win[0] - 16} y={win[1]} width="16" height={win[3]} fill={C.night} />
      <rect x={win[0] + win[2]} y={win[1]} width="16" height={win[3]} fill={C.night} />
      <rect x={win[0] + win[2] / 2 - 6} y={win[1]} width="12" height={win[3]} fill={C.night} />
      {/* haz ámbar inclinado */}
      <path d={`M${win[0]},${win[1]} L${win[0] + win[2]},${win[1] + win[3]} L${win[0] - 200},900 L${win[0] - 820},900 Z`} fill="url(#beam)" style={{ mixBlendMode: "screen" }} />
      {/* cama */}
      <path d="M260,740 C420,700 900,700 1120,736 L1150,900 L240,900 Z" fill="#1A1824" />
      <path d="M300,760 C500,738 800,740 1080,770 C800,758 520,760 300,780 Z" fill="#24212F" />
      <rect x="240" y="560" width="70" height="250" rx="16" fill="#16151F" />
    </g>
  );
}

/* ═════════ primer plano con desenfoque 4px ═════════ */
function Plant({ x, y, s = 1, flip = 1, t }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s * flip} ${s}) rotate(${Math.sin(t * 0.5) * 2})`} filter="url(#fgBlur)">
      <path d="M0,0 C40,-120 140,-200 260,-210 C210,-140 150,-60 40,10 Z" fill="#141A1A" />
      <path d="M30,20 C120,-40 230,-60 330,-30 C250,10 160,40 50,40 Z" fill="#101515" />
      <path d="M-20,10 C-10,-90 20,-170 80,-250 C90,-160 60,-60 0,20 Z" fill="#182020" />
    </g>
  );
}
function Cup({ x, y }) {
  return (
    <g transform={`translate(${x} ${y})`} filter="url(#fgBlur)">
      <path d="M0,0 L170,0 L156,190 C154,206 140,214 126,214 L44,214 C30,214 16,206 14,190 Z" fill="#0E0F15" />
      <path d="M168,40 C220,40 226,120 160,130 L162,110 C200,104 196,60 166,62 Z" fill="#0E0F15" />
      <rect x="0" y="-6" width="170" height="14" rx="7" fill="#1A1B25" />
    </g>
  );
}

/* ═════════ UI: vidrio y tipografía cinética (HTML encima del SVG) ═════════ */
const glass = {
  background: "rgba(255,255,255,0.06)", backdropFilter: "blur(12px)", WebkitBackdropFilter: "blur(12px)",
  border: "1px solid rgba(255,255,255,0.12)", borderRadius: 18, color: C.cream,
};
function Words({ text, t, start, x, y, size = 64, font = SERIF, stagger = 0.085, dur = 0.7, color = C.cream, weight = 400, width = 900, italic, gold }) {
  const words = text.split(" ");
  return (
    <div style={{ position: "absolute", left: x, top: y, width, fontFamily: font, fontSize: size, lineHeight: 1.08, color, fontWeight: weight, fontStyle: italic ? "italic" : "normal", letterSpacing: font === SERIF ? "-0.01em" : "0.01em" }}>
      {words.map((w, i) => {
        const p = ease(clamp((t - start - i * stagger) / dur));
        const isGold = gold && gold.includes(i);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: "0.25em", opacity: p, transform: `translateY(${(1 - p) * size * 0.42}px)`, filter: `blur(${(1 - p) * 10}px)`, color: isGold ? C.gold : undefined, textShadow: isGold ? `0 0 18px ${C.gold}88` : "none" }}>{w}</span>
        );
      })}
    </div>
  );
}
function Card({ t, start, x, y, from, text, w = 360, reply }) {
  const p = ease(clamp((t - start) / 0.6));
  const fl = Math.sin(t * 0.9 + x) * 4;
  return (
    <div style={{ ...glass, position: "absolute", left: x, top: y + fl, width: w, padding: "16px 20px", opacity: p, transform: `translateY(${(1 - p) * 26}px) scale(${0.96 + p * 0.04})`, filter: `blur(${(1 - p) * 8}px)`, fontFamily: SANS, ...(reply ? { background: "rgba(201,130,142,0.18)", border: "1px solid rgba(243,179,76,0.28)" } : {}) }}>
      <div style={{ fontSize: 15, letterSpacing: "0.08em", textTransform: "uppercase", opacity: 0.55, marginBottom: 6 }}>{from}</div>
      <div style={{ fontSize: 23, lineHeight: 1.3 }}>{text}</div>
    </div>
  );
}

/* ═════════ ESCENAS ═════════ */
function Scene1({ t, lt, cam }) {
  const cut = 3.4;
  const isClose = lt < cut;
  const crackP = seg(lt, 7.9, 9.1);
  const pulse = 0.5 + 0.5 * Math.sin(t * 3);
  const reply = "Todo bien, no te preocupes";
  const typed = reply.slice(0, Math.floor(clamp((lt - 6.7) / 1.1) * reply.length));
  const flick = 0.85 + 0.15 * Math.sin(t * 9) * Math.sin(t * 2.3);
  return (
    <>
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <Parallax depth={0.25} cam={cam}><Bedroom t={t} /></Parallax>
        <Parallax depth={0.6} cam={cam}>
          {isClose ? <Closeup t={t} glow={flick} /> : <OverShoulder t={t} crackP={crackP} crackPulse={pulse} />}
          <Dust t={t} n={30} box={[300, 100, 900, 600]} op={0.45} seed={3} />
        </Parallax>
        <Parallax depth={1.3} cam={cam}>
          <Plant x={-60} y={930} s={1.4} t={t} />
          {isClose && <Cup x={1320} y={700} />}
          <Dust t={t} n={10} box={[0, 0, W, H]} op={0.25} seed={9} />
        </Parallax>
        {/* corte con destello */}
        <rect width={W} height={H} fill={C.ink} opacity={Math.max(0, 1 - Math.abs(lt - cut) / 0.18)} />
      </svg>
      {isClose ? (
        <>
          <Words text="Contesta en dos minutos." t={lt} start={0.4} x={110} y={110} size={72} width={640} />
          <Words text="23:47 · cuatro chats sin leer" t={lt} start={1.5} x={114} y={290} size={24} font={SANS} color="rgba(244,239,234,0.62)" />
        </>
      ) : (
        <>
          <Card t={lt} start={3.8} x={1130} y={50} from="Caro" text="¿Me ayudas con la mudanza el sábado? Te debo una" />
          <Card t={lt} start={4.5} x={1180} y={178} from="Mamá" text="¿Le pasaste la plata a tu hermano?" w={330} />
          <Card t={lt} start={5.2} x={1150} y={306} from="Jefe" text="¿Puedes cubrir el turno de mañana?" />
          <Card t={lt} start={5.9} x={1190} y={434} from="Dani" text="Necesito hablar. ¿Tienes un rato?" w={320} />
          {lt > 6.5 && (
            <div style={{ ...glass, position: "absolute", left: 1140, top: 572, width: 360, padding: "16px 20px", fontFamily: SANS, background: "rgba(201,130,142,0.2)", border: "1px solid rgba(243,179,76,0.3)", opacity: seg(lt, 6.5, 6.9) }}>
              <div style={{ fontSize: 15, letterSpacing: "0.08em", textTransform: "uppercase", opacity: 0.55, marginBottom: 6 }}>Tú · a todos</div>
              <div style={{ fontSize: 25 }}>{typed}<span style={{ opacity: lt < 7.8 ? (Math.sin(t * 10) > 0 ? 1 : 0) : 0 }}>|</span></div>
              <div style={{ fontSize: 13, marginTop: 6, color: C.gold, opacity: seg(lt, 7.85, 8.1) }}>Enviado ✓✓</div>
            </div>
          )}
          <Words text="Ella siempre puede." t={lt} start={8.2} x={90} y={90} size={76} width={700} gold={[2]} />
          <Words text="Eso creen todos." t={lt} start={8.9} x={94} y={190} size={26} font={SANS} color="rgba(244,239,234,0.65)" />
        </>
      )}
    </>
  );
}

function Scene2({ t, lt, cam }) {
  const sph = [[600, 560, 44], [1000, 540, 56], [560, 420, 26], [1050, 400, 32], [690, 760, 22], [930, 770, 28]];
  const sphIn = (i) => seg(lt, 1 + i * 0.25, 1.8 + i * 0.25);
  const lineL = seg(lt, 2.2, 2.8), lineR = seg(lt, 3.4, 4);
  return (
    <>
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <Parallax depth={0.2} cam={cam}><Graphite t={t} lt={lt} /></Parallax>
        <Parallax depth={0.6} cam={cam}>
          <Atlas t={t} lt={lt} />
          <g>{sph.map((s, i) => <g key={i} opacity={sphIn(i)}><Spheres t={t} items={[s]} /></g>)}</g>
          {/* líneas guía de las anotaciones (rectángulos finos rellenos) */}
          <rect x={420} y={300} width={300 * lineL} height="1.5" fill={C.cream} opacity="0.35" />
          <circle cx="722" cy="301" r="4" fill={C.gold} opacity={lineL} />
          <rect x={800 + 0} y={650} width={380 * lineR} height="1.5" fill={C.cream} opacity="0.35" transform="translate(30 0)" />
          <circle cx="830" cy="651" r="4" fill={C.gold} opacity={lineR} />
        </Parallax>
        <Parallax depth={1.3} cam={cam}><Dust t={t} n={26} op={0.3} seed={5} /></Parallax>
      </svg>
      <Words text="Fig. 2 · Anatomía de la fuerte" t={lt} start={0.5} x={110} y={70} size={54} width={900} />
      <div style={{ ...glass, position: "absolute", left: 150, top: 250, width: 270, padding: "14px 18px", fontFamily: SANS, opacity: lineL, transform: `translateY(${(1 - lineL) * 12}px)` }}>
        <div style={{ fontSize: 13, letterSpacing: "0.12em", opacity: 0.55 }}>FUERA</div>
        <div style={{ fontFamily: SERIF, fontSize: 26, marginTop: 4 }}>Escudo: «yo puedo sola»</div>
      </div>
      <div style={{ ...glass, position: "absolute", left: 1215, top: 600, width: 270, padding: "14px 18px", fontFamily: SANS, opacity: lineR, transform: `translateY(${(1 - lineR) * 12}px)` }}>
        <div style={{ fontSize: 13, letterSpacing: "0.12em", opacity: 0.55 }}>DENTRO</div>
        <div style={{ fontFamily: SERIF, fontSize: 26, marginTop: 4 }}>Lo que no le cuenta a nadie</div>
      </div>
      <div style={{ position: "absolute", left: 110, bottom: 70, fontFamily: SANS, color: C.cream }}>
        <div style={{ width: 140 * seg(lt, 4.8, 5.4), height: 1, background: "rgba(244,239,234,0.35)", marginBottom: 14 }} />
        <Words text="Hiperindependencia · Mecanismo de defensa" t={lt} start={5} x={0} y={-6} size={22} font={SANS} stagger={0.06} color="rgba(244,239,234,0.8)" width={700} />
        <Words text="Aprendió pronto que pedir ayuda salía caro." t={lt} start={6.2} x={0} y={-60 - 30} size={34} font={SERIF} italic width={800} />
      </div>
    </>
  );
}

function Scene3({ t, lt, cam }) {
  const sph = [[640, 360, 40], [560, 470, 30], [900, 230, 34], [620, 250, 22], [980, 420, 26]];
  const dis = (i) => seg(lt, 2.4 + i * 0.55, 4.6 + i * 0.55);
  const pulse = clamp(0.25 + seg(lt, 3, 6) * 0.75) * (0.6 + 0.4 * Math.sin(t * 2.2));
  return (
    <>
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <Parallax depth={0.25} cam={cam}><NightWindow t={t} /></Parallax>
        <Parallax depth={0.6} cam={cam}>
          <WindowSilhouette t={t} pulse={pulse} />
          <Spheres t={t} items={sph} dissolve={dis} />
          <Dust t={t} n={40} box={[600, 200, 700, 650]} color={C.warmRim} op={0.5} seed={11} />
        </Parallax>
        <Parallax depth={1.3} cam={cam}>
          <Plant x={1640} y={940} s={1.5} flip={-1} t={t} />
          <Dust t={t} n={12} op={0.3} seed={13} color={C.warmRim} />
        </Parallax>
      </svg>
      <Words text="Hoy le contestó a Caro: «hoy no puedo»." t={lt} start={4.6} x={100} y={90} size={62} width={820} gold={[5, 6, 7]} />
      <Words text="Y nadie se fue." t={lt} start={6.6} x={104} y={260} size={28} font={SANS} color="rgba(244,239,234,0.7)" />
    </>
  );
}

/* ═════════ grano de película ═════════ */
function Grain({ t }) {
  const k = Math.floor(t * 12);
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", pointerEvents: "none", mixBlendMode: "overlay", opacity: 0.055 }}>
      <svg width={W * 2} height={H * 2} style={{ position: "absolute", left: -(rnd(k) * W), top: -(rnd(k + 5) * H) }}>
        <filter id="grainF"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width="100%" height="100%" filter="url(#grainF)" />
      </svg>
    </div>
  );
}

/* ═════════ APP: reloj rAF, autoplay, botones ═════════ */
function App() {
  const reduce = typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const [st, setSt] = useState({ scene: 0, lt: reduce ? SCENES[0].dur * 0.9 : 0, t: 0, playing: !reduce });
  const [scale, setScale] = useState(0.6);
  const wrap = useRef(null);
  const mouse = useRef({ x: 0, y: 0, sx: 0, sy: 0 });

  useEffect(() => {
    let raf, last = performance.now();
    const loop = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      const m = mouse.current; m.sx += (m.x - m.sx) * 0.05; m.sy += (m.y - m.sy) * 0.05;
      setSt((s) => {
        if (!s.playing) return { ...s, t: reduce ? s.t : s.t + dt };
        let lt = s.lt + dt, scene = s.scene;
        if (lt >= SCENES[scene].dur) { lt = 0; scene = (scene + 1) % SCENES.length; }
        return { ...s, lt, scene, t: s.t + dt };
      });
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    window.__seek = (scene, lt, t = lt) => setSt({ scene, lt, t, playing: false });
    return () => cancelAnimationFrame(raf);
  }, []);

  useEffect(() => {
    const el = wrap.current;
    const ro = new ResizeObserver(() => setScale(el.clientWidth / W));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const go = (i) => setSt((s) => ({ ...s, scene: i, lt: reduce ? SCENES[i].dur * 0.9 : 0 }));
  const S = st.scene, sc = SCENES[S];
  const m = mouse.current;
  const cam = {
    x: Math.sin(st.t * 0.21) * 10 + m.sx * -22,
    y: Math.cos(st.t * 0.17) * 6 + m.sy * -14,
    push: seg(st.lt, 0, sc.dur) * 0.06,
  };
  const fade = Math.min(seg(st.lt, 0, 0.55), 1 - seg(st.lt, sc.dur - 0.45, sc.dur));
  const props = { t: st.t, lt: st.lt, cam };

  return (
    <div className="shell">
      <div ref={wrap} className="frame" onPointerMove={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        mouse.current.x = ((e.clientX - r.left) / r.width) * 2 - 1;
        mouse.current.y = ((e.clientY - r.top) / r.height) * 2 - 1;
      }} onPointerLeave={() => { mouse.current.x = 0; mouse.current.y = 0; }}>
        <div className="stage" style={{ width: W, height: H, transform: `scale(${scale})` }}>
          <div style={{ position: "absolute", inset: 0, opacity: reduce ? 1 : fade }}>
            {S === 0 && <Scene1 {...props} />}
            {S === 1 && <Scene2 {...props} />}
            {S === 2 && <Scene3 {...props} />}
          </div>
          <div className="vignette" />
          <Grain t={st.t} />
          <div className="cam">{String(S + 1).padStart(2, "0")} · {sc.cam}</div>
        </div>
      </div>
      <div className="controls">
        <button className="g play" onClick={() => setSt((s) => ({ ...s, playing: !s.playing }))} aria-label={st.playing ? "Pausa" : "Reproducir"}>
          {st.playing ? "❚❚" : "▶"}
        </button>
        {SCENES.map((s, i) => (
          <button key={s.id} className={"g scene" + (i === S ? " on" : "")} onClick={() => go(i)}>
            <span className="n">{String(i + 1).padStart(2, "0")}</span>
            <span className="tt">{s.title}</span>
            <span className="bar"><span style={{ width: `${i === S ? (st.lt / s.dur) * 100 : i < S ? 100 : 0}%` }} /></span>
          </button>
        ))}
      </div>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
