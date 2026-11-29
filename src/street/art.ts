// @ts-nocheck
// Векторная графика серии «Асфальт» (общая с street/sheet.html): риги персонажей и фоны.

// ---------- палитра ----------
const C = {
  night:'#14161a', night2:'#1d2128', smog:'#3a3530', lamp:'#e8a24a', chalk:'#e6e1d3',
  skin:'#c9a58a', skinSh:'#a8836a', line:'#1a1612',
};
let rs = 7; const rnd = () => (rs = (rs * 16807) % 2147483647) / 2147483647;
let uid = 0; const id = p => p + (uid++);

// ---------- кисти (сэндвич: ладонь → предмет → фаланги) ----------
function hand(x, y, type, skin, item = '') {
  const sh = C.skinSh;
  const palm = `<ellipse cx="${x}" cy="${y + 8}" rx="17" ry="19" fill="${skin}"/>`;
  let fingers = '', thumb = '';
  if (type === 'open') { // веер из своих костяшек, основания под ладонью
    fingers = `<path d="M${x-12} ${y+16} L${x-17} ${y+40} M${x-4} ${y+20} L${x-5} ${y+46} M${x+5} ${y+20} L${x+7} ${y+45} M${x+13} ${y+16} L${x+19} ${y+38}" stroke="${skin}" stroke-width="8" stroke-linecap="round" fill="none"/>`;
    thumb = `<path d="M${x+15} ${y+2} L${x+27} ${y+16}" stroke="${skin}" stroke-width="9" stroke-linecap="round"/>`;
  } else if (type === 'fist' || type === 'grip') { // согнутые фаланги поверх предмета
    fingers = `<path d="M${x-13} ${y+12} q-4 14 4 20 M${x-4} ${y+14} q-3 15 5 20 M${x+5} ${y+14} q-2 14 5 18 M${x+13} ${y+12} q0 12 4 15" stroke="${sh}" stroke-width="9" stroke-linecap="round" fill="none"/>
      <path d="M${x-13} ${y+12} q-4 14 4 20 M${x-4} ${y+14} q-3 15 5 20 M${x+5} ${y+14} q-2 14 5 18 M${x+13} ${y+12} q0 12 4 15" stroke="${skin}" stroke-width="6.5" stroke-linecap="round" fill="none"/>`;
    thumb = `<path d="M${x-16} ${y+4} L${x-19} ${y+20}" stroke="${skin}" stroke-width="9" stroke-linecap="round"/>`;
  } else if (type === 'point') {
    fingers = `<path d="M${x} ${y+18} L${x} ${y+56}" stroke="${skin}" stroke-width="8.5" stroke-linecap="round"/>
      <path d="M${x+9} ${y+16} q4 12 -2 16 M${x+16} ${y+12} q4 10 -1 13 M${x-9} ${y+16} q-4 10 1 13" stroke="${sh}" stroke-width="8" stroke-linecap="round" fill="none"/>`;
    thumb = `<path d="M${x-16} ${y+4} L${x-22} ${y+16}" stroke="${skin}" stroke-width="9" stroke-linecap="round"/>`;
  }
  return palm + item + fingers + thumb;
}
function gira(x, y) { // висит в кулаке: ручка под фалангами, ядро ниже
  return `<path d="M${x-24} ${y+66} C${x-30} ${y+2} ${x+30} ${y+2} ${x+24} ${y+66}" stroke="#2a2a2c" stroke-width="13" fill="none"/>
    <path d="M${x-48} ${y+108} a52 50 0 1 0 104 -4 a52 44 0 0 0 -104 4z" fill="#3a3a3f"/>
    <ellipse cx="${x-12}" cy="${y+94}" rx="16" ry="9" fill="#4a4a50" opacity=".6"/>
    <text x="${x+4}" y="${y+128}" font-size="20" fill="#55555a" text-anchor="middle" font-family="sans-serif" font-weight="700">16</text>`;
}

// ---------- кости: плечо → предплечье → кисть ----------
function arm(sx, sy, side, a1, a2, o) {
  const L1 = o.L1 || 150, L2 = o.L2 || 135, w = o.w || 46;
  const s = side;
  let stripe = o.stripe ? `<line x1="${sx + 18 * s}" y1="${sy + 4}" x2="${sx + 18 * s}" y2="${sy + L1}" stroke="${o.stripe}" stroke-width="5"/>` : '';
  let stripe2 = o.stripe ? `<line x1="${sx + 16 * s}" y1="${sy + L1}" x2="${sx + 15 * s}" y2="${sy + L1 + L2 - 14}" stroke="${o.stripe}" stroke-width="5"/>` : '';
  const ex = sx, ey = sy + L1, hx = sx, hy = ey + L2;
  const h = o.hand === 'pocket' ? '' : hand(hx, hy - 6, o.hand, o.skin, o.item ? o.item(hx, hy - 6) : '');
  return `<g transform="rotate(${a1 * s} ${sx} ${sy})">
    <line x1="${sx}" y1="${sy}" x2="${ex}" y2="${ey + 6}" stroke="${o.c}" stroke-width="${w}" stroke-linecap="round"/>${stripe}
    <g transform="rotate(${a2 * s} ${ex} ${ey})">
      <line x1="${ex}" y1="${ey}" x2="${hx}" y2="${hy - 14}" stroke="${o.c2 || o.c}" stroke-width="${w - 4}" stroke-linecap="round"/>${stripe2}
      <line x1="${hx - 18}" y1="${hy - 18}" x2="${hx + 18}" y2="${hy - 18}" stroke="${o.cuff || o.c}" stroke-width="10" stroke-linecap="round"/>
      ${h}
    </g></g>`;
}
// ---------- кости: бедро → голень → стопа (колено только вперёд) ----------
function leg(hx, hy, side, a1, a2, o) {
  const L1 = 205, L2 = 190, s = side;
  const kx = hx, ky = hy + L1, ax = hx, ay = ky + L2;
  const st = o.stripe ? `<line x1="${hx + 26 * s}" y1="${hy + 10}" x2="${kx + 26 * s}" y2="${ky}" stroke="${o.stripe}" stroke-width="5"/><line x1="${hx + 17 * s}" y1="${hy + 10}" x2="${kx + 17 * s}" y2="${ky}" stroke="${o.stripe}" stroke-width="5"/>` : '';
  const st2 = o.stripe ? `<line x1="${kx + 25 * s}" y1="${ky}" x2="${ax + 24 * s}" y2="${ay - 16}" stroke="${o.stripe}" stroke-width="5"/><line x1="${kx + 16 * s}" y1="${ky}" x2="${ax + 15 * s}" y2="${ay - 16}" stroke="${o.stripe}" stroke-width="5"/>` : '';
  return `<g transform="rotate(${a1 * s} ${hx} ${hy})">
    <line x1="${hx}" y1="${hy}" x2="${kx}" y2="${ky + 6}" stroke="${o.c}" stroke-width="${o.w || 62}" stroke-linecap="round"/>${st}
    <g transform="rotate(${a2 * s} ${kx} ${ky})">
      <line x1="${kx}" y1="${ky}" x2="${ax}" y2="${ay - 10}" stroke="${o.c}" stroke-width="${(o.w || 62) - 6}" stroke-linecap="round"/>${st2}
      <path d="M${ax - 30} ${ay - 18} q0 -14 22 -14 h${12} q${34 * s > 0 ? 34 : 34} 4 ${40} 22 v8 h-${74} z" transform="${s < 0 ? `translate(${2 * ax} 0) scale(-1 1)` : ''}" fill="${o.shoe}"/>
      <rect x="${ax - 34}" y="${ay}" width="80" height="10" rx="4" fill="${o.sole}" transform="${s < 0 ? `translate(${2 * ax} 0) scale(-1 1)` : ''}"/>
    </g></g>`;
}

// ---------- голова: шея → голова, глаза в clipPath ----------
function head(cx, cy, o) {
  const r = o.r || 74, eid = id('eye'), sk = o.skin || C.skin;
  const ey = cy + (o.eyeY || 4), ex = o.eyeDX || 28, ew = o.eyeW || 15, eh = o.eyeH || 10;
  const clip = `<clipPath id="${eid}L"><ellipse cx="${cx - ex}" cy="${ey}" rx="${ew}" ry="${eh}"/></clipPath><clipPath id="${eid}R"><ellipse cx="${cx + ex}" cy="${ey}" rx="${ew}" ry="${eh}"/></clipPath>`;
  const lid = o.lid || 0.35, look = o.look || 0, pr = o.pupil || 6;
  const eye = (x, side) => `<g clip-path="url(#${eid}${side})">
      <ellipse cx="${x}" cy="${ey}" rx="${ew}" ry="${eh}" fill="#ece6da"/>
      <circle cx="${x + look}" cy="${ey + 1}" r="${pr}" fill="#1b1714"/>
      <circle cx="${x + look + 2}" cy="${ey - 1.5}" r="1.6" fill="#fff"/>
      <rect x="${x - ew - 2}" y="${ey - eh - 2}" width="${ew * 2 + 4}" height="${eh * 2 * lid + 2}" fill="${sk}"/>
      <line x1="${x - ew - 2}" y1="${ey - eh + eh * 2 * lid}" x2="${x + ew + 2}" y2="${ey - eh + eh * 2 * lid}" stroke="${C.line}" stroke-width="3"/>
    </g>`;
  const brows = (o.brow || [-4, 4]).map((t, i) => {
    const x = i ? cx + ex : cx - ex;
    return `<line x1="${x - 16}" y1="${ey - 20 + (i ? -t : t)}" x2="${x + 16}" y2="${ey - 20 + (i ? t : -t)}" stroke="${o.browC || '#3a2c22'}" stroke-width="6" stroke-linecap="round"/>`;
  }).join('');
  return `<defs>${clip}</defs>
    <ellipse cx="${cx - r + 4}" cy="${cy + 8}" rx="11" ry="16" fill="${C.skinSh}"/><ellipse cx="${cx + r - 4}" cy="${cy + 8}" rx="11" ry="16" fill="${C.skinSh}"/>
    <path d="M${cx - r} ${cy - 10} Q${cx - r} ${cy + r * 1.05} ${cx} ${cy + r * 1.08} Q${cx + r} ${cy + r * 1.05} ${cx + r} ${cy - 10} Q${cx + r} ${cy - r} ${cx} ${cy - r} Q${cx - r} ${cy - r} ${cx - r} ${cy - 10}z" fill="${sk}"/>
    ${o.hair || ''}
    ${eye(cx - ex, 'L')}${eye(cx + ex, 'R')}${brows}
    <path d="M${cx + 2} ${ey + 6} q8 16 -4 22" stroke="${C.skinSh}" stroke-width="5" fill="none" stroke-linecap="round"/>
    ${o.mouth || `<path d="M${cx - 16} ${cy + 46} q16 ${o.smile || -2} 32 0" stroke="#5a3428" stroke-width="5" fill="none" stroke-linecap="round"/>`}
    ${o.extra || ''}${o.hat || ''}`;
}
// кепка-«аэродром»: огромная плоская тулья + короткий козырёк
function aero(cx, cy, r, col, dark) {
  return `<ellipse cx="${cx + 6}" cy="${cy - r * 0.62}" rx="${r * 1.62}" ry="${r * 0.5}" fill="${dark}"/>
    <ellipse cx="${cx + 6}" cy="${cy - r * 0.72}" rx="${r * 1.56}" ry="${r * 0.42}" fill="${col}"/>
    <path d="M${cx - r * 1.2} ${cy - r * 0.62} q${r * 1.2} ${r * 0.28} ${r * 2.5} 0" stroke="${dark}" stroke-width="4" fill="none" opacity=".7"/>
    <circle cx="${cx + 6}" cy="${cy - r * 0.8}" r="5" fill="${dark}"/>
    <path d="M${cx - r * 0.75} ${cy - r * 0.42} Q${cx} ${cy - r * 0.18} ${cx + r * 0.8} ${cy - r * 0.42} L${cx + r * 0.6} ${cy - r * 0.3} Q${cx} ${cy - r * 0.08} ${cx - r * 0.55} ${cy - r * 0.3}z" fill="${dark}"/>`;
}
// шапка-«петушок»: вязаный колпак в полоску + помпон
function petushok(cx, cy, r) {
  const b = cy - r * 0.35;
  return `<path d="M${cx - r * 1.02} ${b} Q${cx - r * 0.9} ${cy - r * 1.4} ${cx + r * 0.2} ${cy - r * 1.75} Q${cx + r * 0.9} ${cy - r * 1.9} ${cx + r * 1.15} ${cy - r * 1.55} Q${cx + r * 1.1} ${cy - r * 0.9} ${cx + r * 1.02} ${b}z" fill="#8a3a36"/>
    <path d="M${cx - r * 0.98} ${b - 34} Q${cx} ${b - 56} ${cx + r * 1.04} ${b - 34} M${cx - r * 0.8} ${b - 80} Q${cx} ${b - 100} ${cx + r * 1.0} ${b - 82}" stroke="#cfc4ab" stroke-width="13" fill="none"/>
    <rect x="${cx - r * 1.06}" y="${b - 14}" width="${r * 2.12}" height="26" rx="10" fill="#6e2c2a"/>
    <circle cx="${cx + r * 1.2}" cy="${cy - r * 1.55}" r="20" fill="#cfc4ab"/>`;
}

// ---------- персонаж ----------
const mix = (d, o) => ({ ...d, ...o, head: { ...d.head, ...(o.head || {}) }, leg: { ...d.leg, ...(o.leg || {}) },
  armOpt: o.armOpt ? (side) => ({ ...d.armOpt(side), ...o.armOpt(side) }) : d.armOpt });
function person(P) {
  const s = P.top, d = P.topDark;
  const torso = P.torso || `<path d="M-88 -712 Q0 -735 88 -712 L74 -440 Q0 -425 -74 -440z" fill="${s}"/>
    <path d="M-76 -470 Q0 -455 76 -470 L74 -432 Q0 -418 -74 -432z" fill="${d}"/>
    <line x1="0" y1="-722" x2="0" y2="-440" stroke="${d}" stroke-width="4"/>
    <path d="M-34 -726 L0 -690 L34 -726" stroke="${d}" stroke-width="12" fill="none" stroke-linejoin="round"/>`;
  const pocket = x => `<path d="M${x - 34} -490 L${x + 34} -490 L${x + 30} -438 L${x - 30} -438z" fill="${s}"/><line x1="${x - 34}" y1="-490" x2="${x + 34}" y2="-490" stroke="${d}" stroke-width="6" stroke-linecap="round"/>`;
  const pk = (P.pockets || []).map(pocket).join('');
  const neck = `<g><rect x="-22" y="-760" width="44" height="50" fill="${C.skinSh}"/>
    <g transform="rotate(${P.headTilt || 0} 0 -735)">${head(0, -820, P.head)}</g></g>`;
  return `<g transform="translate(${P.x} ${P.y}) scale(${(P.flip ? -1 : 1) * (P.scale || 1)} ${P.scale || 1})">
    <ellipse cx="0" cy="12" rx="150" ry="22" fill="#000" opacity=".35"/>
    <g transform="translate(0 ${-(P.lift?.[0] || 0)})">${leg(-34, -440, -1, P.legs?.[0] ?? 3, P.legs?.[1] ?? 0, P.leg)}</g>
    <g transform="translate(0 ${-(P.lift?.[1] || 0)})">${leg(34, -440, 1, P.legs?.[2] ?? 3, P.legs?.[3] ?? 0, P.leg)}</g>
    <rect x="-22" y="-760" width="44" height="50" fill="${C.skinSh}"/>
    ${torso}
    ${arm(-86, -700, -1, P.armL[0], P.armL[1], P.armOpt('L'))}
    ${arm(86, -700, 1, P.armR[0], P.armR[1], P.armOpt('R'))}
    ${pk}${P.chest || ''}
    <g transform="rotate(${P.headTilt || 0} 0 -735)">${head(0, -820, P.head)}</g>
  </g>`;
}

const hairShort = (cx, cy, r, col) => `<path d="M${cx - r} ${cy - 6} Q${cx - r - 4} ${cy - r - 10} ${cx} ${cy - r - 6} Q${cx + r + 4} ${cy - r - 10} ${cx + r} ${cy - 6} Q${cx + r * 0.6} ${cy - r * 0.55} ${cx} ${cy - r * 0.62} Q${cx - r * 0.6} ${cy - r * 0.55} ${cx - r} ${cy - 6}z" fill="${col}"/>`;

// Егор, 15: спортивка с лампасами, «аэродром», руки в карманах
const egor = (x, o = {}) => person(mix({
  x, y: 1300, scale: 1, top: '#2b3550', topDark: '#1e2640', pockets: [-52, 52],
  leg: { c: '#26304a', stripe: '#d9d6cc', shoe: '#2c2c30', sole: '#cfcac0' }, legs: [2, 0, 2, 0],
  armL: [-9, 35], armR: [-9, 35], armOpt: () => ({ c: '#2b3550', stripe: '#d9d6cc', cuff: '#1e2640', hand: 'pocket', L1: 148, L2: 118 }),
  head: { r: 74, lid: 0.42, look: 3, brow: [3, -2], hair: hairShort(0, -820, 74, '#4a3a2c'), mouth: `<path d="M-14 -772 L14 -774" stroke="#5a3428" stroke-width="5" stroke-linecap="round"/>`,
    hat: aero(0, -820, 74, '#4a423a', '#2e2924') },
}, o));
// Палыч: олимпийка, свисток, седые виски, гиря
const palych = (x, o = {}) => person(mix({
  x, y: 1300, scale: 1.05, top: '#5e2a2a', topDark: '#3e1b1b',
  torso: `<path d="M-96 -712 Q0 -735 96 -712 L80 -440 Q0 -424 -80 -440z" fill="#5e2a2a"/>
    <path d="M-92 -690 L92 -690" stroke="#d6cfc0" stroke-width="10"/>
    <path d="M-80 -470 Q0 -455 80 -470 L80 -432 Q0 -418 -80 -432z" fill="#3e1b1b"/>
    <line x1="0" y1="-725" x2="0" y2="-440" stroke="#3e1b1b" stroke-width="4"/>
    <path d="M-30 -728 L0 -712 L30 -728" stroke="#d6cfc0" stroke-width="10" fill="none"/>`,
  leg: { c: '#3d3f45', stripe: null, shoe: '#24221f', sole: '#5a5550', w: 64 }, legs: [4, 0, 4, 0],
  armL: [-6, 18], armR: [-5, 4],
  armOpt: side => side === 'L' ? { c: '#5e2a2a', stripe: '#d6cfc0', cuff: '#3e1b1b', hand: 'fist', skin: C.skin, w: 50 }
    : { c: '#5e2a2a', stripe: '#d6cfc0', cuff: '#3e1b1b', hand: 'grip', skin: C.skin, w: 50, item: gira },
  chest: `<path d="M-22 -722 Q-30 -640 -8 -604 M22 -722 Q30 -640 8 -604" stroke="#1a1a1a" stroke-width="3" fill="none"/>
    <rect x="-22" y="-610" width="44" height="18" rx="9" fill="#b9bcc2"/><circle cx="16" cy="-601" r="10" fill="#9a9da4"/>`,
  head: { r: 76, lid: 0.5, look: -2, brow: [-2, 2], browC: '#8a8580',
    hair: `${hairShort(0, -820, 76, '#3a3530')}<path d="M-78 -840 q-6 30 4 54 l12 -6 q-6 -22 0 -46z M78 -840 q6 30 -4 54 l-12 -6 q6 -22 0 -46z" fill="#cfcac2"/><path d="M-70 -842 Q0 -880 70 -842 L66 -860 Q0 -905 -66 -860z" fill="#bdb8b0"/>`,
    mouth: `<path d="M-18 -772 q18 -4 36 0" stroke="#5a3428" stroke-width="5" fill="none" stroke-linecap="round"/>`,
    extra: `<path d="M-60 -800 q10 6 20 0 M40 -800 q10 6 20 0 M-24 -862 q24 -6 48 0" stroke="${C.skinSh}" stroke-width="3" fill="none"/>
      <path d="M-50 -770 Q0 -730 50 -770 Q40 -738 0 -734 Q-40 -738 -50 -770z" fill="#8a8580" opacity=".35"/>` },
}, o));
// Шмель, 18: старший — кожанка, «аэродром», тычет пальцем
const shmel = (x, o = {}) => person(mix({
  x, y: 1300, scale: 1.08, top: '#2b2320', topDark: '#1a1513', pockets: [-52],
  torso: `<path d="M-96 -712 Q0 -735 96 -712 L82 -440 Q0 -426 -82 -440z" fill="#2b2320"/>
    <path d="M-40 -728 L-8 -560 L-26 -728z M40 -728 L8 -560 L26 -728z" fill="#3c312c"/>
    <path d="M-26 -728 L0 -600 L26 -728z" fill="#20283a"/>
    <path d="M-82 -470 Q0 -456 82 -470 L82 -432 Q0 -420 -82 -432z" fill="#1a1513"/>
    <path d="M30 -560 l40 4" stroke="#4a3e38" stroke-width="5"/>`,
  leg: { c: '#26304a', stripe: '#d9d6cc', shoe: '#1f1f22', sole: '#bfb9ae' }, legs: [6, 0, 6, 0],
  armL: [-9, 35], armR: [-50, -45],
  armOpt: side => side === 'L' ? { c: '#2b2320', cuff: '#1a1513', hand: 'pocket', L1: 148, L2: 118 }
    : { c: '#2b2320', cuff: '#1a1513', hand: 'point', skin: C.skin },
  head: { r: 74, lid: 0.45, look: 5, brow: [6, -6], hair: hairShort(0, -820, 74, '#2a221c'),
    mouth: `<path d="M-16 -774 q20 6 34 -8" stroke="#5a3428" stroke-width="5" fill="none" stroke-linecap="round"/><rect x="2" y="-776" width="8" height="7" fill="#c9a85a"/>`,
    extra: `<path d="M44 -806 l14 22" stroke="#9a6a58" stroke-width="4"/>`,
    hat: aero(0, -820, 74, '#3a3f44', '#24282c') },
  headTilt: -5,
}, o));
// Тёмка, 12: младший брат — куртка-«дутик», «петушок»
const temka = (x, o = {}) => person(mix({
  x, y: 1300, scale: 0.78, top: '#6f6236', topDark: '#4f4526',
  torso: `<path d="M-100 -712 Q0 -740 100 -712 L92 -440 Q0 -420 -92 -440z" fill="#6f6236"/>
    <path d="M-96 -640 Q0 -625 96 -640 M-94 -560 Q0 -545 94 -560" stroke="#4f4526" stroke-width="5" fill="none"/>
    <path d="M-92 -470 Q0 -455 92 -470 L92 -432 Q0 -418 -92 -432z" fill="#4f4526"/>
    <line x1="0" y1="-730" x2="0" y2="-440" stroke="#4f4526" stroke-width="4"/>`,
  leg: { c: '#3a3d4a', stripe: null, shoe: '#5a2f2a', sole: '#d0cabd', w: 58 }, legs: [8, 0, -4, 6],
  armL: [-22, -30], armR: [-14, -24],
  armOpt: () => ({ c: '#6f6236', cuff: '#4f4526', hand: 'open', skin: C.skin, w: 54 }),
  head: { r: 80, lid: 0.12, eyeH: 13, eyeW: 16, pupil: 7, look: 1, brow: [-5, 5], hair: '',
    mouth: `<path d="M-18 -776 q18 18 36 0z" fill="#5a3428"/>`,
    extra: `<g fill="#b07a62" opacity=".7"><circle cx="-40" cy="-796" r="3"/><circle cx="-30" cy="-790" r="3"/><circle cx="40" cy="-796" r="3"/><circle cx="30" cy="-790" r="3"/></g>`,
    hat: petushok(0, -820, 80) },
}, o));
// Заречные: силуэты в контровом свете фонаря
const zarech = x => {
  let g = '';
  [[-90, 0.86, '#0c0d10'], [70, 0.9, '#0c0d10'], [0, 1.02, '#121318']].forEach(([dx, sc, col]) => {
    g += `<g transform="translate(${x + dx} 1300) scale(${sc})">
      <ellipse cx="0" cy="12" rx="120" ry="18" fill="#000" opacity=".4"/>
      <path d="M-62 0 L-50 -440 L-90 -712 Q0 -740 90 -712 L50 -440 L62 0 L20 0 L0 -400 L-20 0z" fill="${col}"/>
      <path d="M-90 -712 L-118 -420 L-92 -414 L-64 -640z M90 -712 L118 -420 L92 -414 L64 -640z" fill="${col}"/>
      <rect x="-22" y="-760" width="44" height="50" fill="${col}"/>
      <ellipse cx="0" cy="-820" rx="72" ry="78" fill="${col}"/>
      <ellipse cx="6" cy="-870" rx="118" ry="34" fill="${col}"/>
      <path d="M90 -712 L50 -440 L62 0" stroke="${C.lamp}" stroke-width="5" fill="none" opacity=".55"/>
      <path d="M72 -820 a72 78 0 0 1 -20 54" stroke="${C.lamp}" stroke-width="5" fill="none" opacity=".55"/>
    </g>`;
  });
  return g;
};

// ---------- фоны (каждый 1080×1920) ----------
const defsCommon = `<defs>
  <filter id="chalk"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5"/><feComposite in2="n" operator="in" result="c"/><feMerge><feMergeNode in="c"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="vhs" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="1" seed="3"/><feColorMatrix values="0 0 0 0 .8  0 0 0 0 .8  0 0 0 0 .75  0 0 0 .5 0"/></filter>
  <filter id="blur8"><feGaussianBlur stdDeviation="8"/></filter>
  <filter id="blur30"><feGaussianBlur stdDeviation="30"/></filter>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity=".22"/></pattern>
  <radialGradient id="glow"><stop offset="0" stop-color="#f2b45a" stop-opacity=".55"/><stop offset=".5" stop-color="#e8a24a" stop-opacity=".16"/><stop offset="1" stop-color="#e8a24a" stop-opacity="0"/></radialGradient>
  <radialGradient id="vign" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101318"/><stop offset=".55" stop-color="#262428"/><stop offset="1" stop-color="#3b3129"/></linearGradient>
  <linearGradient id="fire" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b3129" stop-opacity="0"/><stop offset="1" stop-color="#b8582a" stop-opacity=".65"/></linearGradient>
</defs>`;
export const sky = (fire) => `<rect width="1080" height="1920" fill="url(#sky)"/>${fire ? `<rect y="300" width="1080" height="700" fill="url(#fire)"/>` : ''}`;
function khrush(x, y, w, h, lit = 0.12) {
  let s = `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#25272c"/><rect x="${x}" y="${y}" width="${w}" height="10" fill="#1b1d21"/>`;
  const fl = 5, cols = Math.floor(w / 46);
  for (let f = 0; f < fl; f++) for (let c = 0; c < cols; c++) {
    const wx = x + 14 + c * (w - 20) / cols, wy = y + 26 + f * (h - 36) / fl;
    const on = rnd() < lit;
    s += `<rect x="${wx}" y="${wy}" width="22" height="30" fill="${on ? '#d9963f' : '#16181c'}" opacity="${on ? .85 : 1}"/>`;
  }
  for (let c = 1; c < 4; c++) s += `<line x1="${x + c * w / 4}" y1="${y}" x2="${x + c * w / 4}" y2="${y + h}" stroke="#1d1f23" stroke-width="2"/>`;
  return s;
}
const pipes = (x, y) => `<rect x="${x}" y="${y}" width="34" height="420" fill="#1f2024"/><rect x="${x}" y="${y + 40}" width="34" height="14" fill="#5e2a26" opacity=".7"/>
  <rect x="${x + 70}" y="${y + 80}" width="28" height="340" fill="#1f2024"/>
  <g filter="url(#blur8)" opacity=".5"><ellipse cx="${x + 40}" cy="${y - 40}" rx="60" ry="40" fill="#5a5552"/><ellipse cx="${x + 110}" cy="${y - 90}" rx="90" ry="50" fill="#4a4644"/><ellipse cx="${x + 200}" cy="${y - 130}" rx="120" ry="55" fill="#3e3a38"/></g>`;
const lampPost = (x, y, h, on = 1) => `<rect x="${x - 5}" y="${y - h}" width="10" height="${h}" fill="#151618"/><path d="M${x} ${y - h} q40 -20 80 0" stroke="#151618" stroke-width="8" fill="none"/>
  <path d="M${x + 62} ${y - h} h36 l-6 14 h-24z" fill="#1d1e21"/>
  ${on ? `<circle cx="${x + 80}" cy="${y - h + 18}" r="260" fill="url(#glow)" opacity="${on}"/><path d="M${x + 66} ${y - h + 14} L${x - 80} ${y} L${x + 240} ${y} L${x + 94} ${y - h + 14}z" fill="#e8a24a" opacity="${0.07 * on}"/><circle cx="${x + 80}" cy="${y - h + 16}" r="7" fill="#ffd28a"/>` : ''}`;
const plate = (t = '1988 · ЗАВОДСКОЙ') => `<g transform="translate(46 74)"><rect width="${t.length * 26 + 40}" height="64" fill="#0d0e10" opacity=".7"/><rect width="8" height="64" fill="#c8402e"/>
  <text x="26" y="44" font-family="DejaVu Sans Mono, monospace" font-size="36" font-weight="700" fill="#e9e3d2" letter-spacing="2">${t}</text></g>
  <text x="1034" y="122" text-anchor="end" font-family="DejaVu Sans Mono, monospace" font-size="34" fill="#e9e3d2" opacity=".8">▶ PLAY  СБ 16:52</text>`;
const vhs = `<rect width="1080" height="1920" filter="url(#vhs)" opacity=".28"/><rect width="1080" height="1920" fill="url(#scan)"/><rect width="1080" height="1920" fill="url(#vign)"/>
  <rect y="1650" width="1080" height="6" fill="#e9e3d2" opacity=".08"/><rect y="1662" width="1080" height="2" fill="#e9e3d2" opacity=".12"/>`;
const snow = (n = 140) => { let s = ''; for (let i = 0; i < n; i++) { const x = rnd() * 1080, y = rnd() * 1920; s += `<line x1="${x}" y1="${y}" x2="${x - 6}" y2="${y + 26}" stroke="#c9c4b8" stroke-width="2" opacity="${.15 + rnd() * .3}"/>`; } return s; };
const ground = (y, c = '#1c1d20', lx = 900) => { let s = `<rect y="${y}" width="1080" height="${1920 - y}" fill="${c}"/><rect y="${y}" width="1080" height="16" fill="#2a2a2d"/>`;
  for (let i = 0; i < 7; i++) { const py = y + 120 + rnd() * (1700 - y), px = rnd() * 1080, w = 120 + rnd() * 260; s += `<ellipse cx="${px}" cy="${py}" rx="${w}" ry="${w * .12}" fill="#2b2c30"/><ellipse cx="${px}" cy="${py}" rx="${w * .8}" ry="${w * .07}" fill="#e8a24a" opacity="${Math.max(0, .22 - Math.abs(px - lx) / 3000)}"/>`; }
  s += `<rect x="${lx - 30}" y="${y + 40}" width="60" height="${1500 - y}" fill="#e8a24a" opacity=".07" filter="url(#blur30)"/>`;
  for (let i = 0; i < 40; i++) s += `<ellipse cx="${rnd() * 1080}" cy="${y + 30 + rnd() * (1880 - y)}" rx="${10 + rnd() * 40}" ry="4" fill="#cfc8b6" opacity=".12"/>`;
  return s; };

// 1. Гаражи с мелом
const bgGarages = (fire = false, t1708 = true) => (rs = 11 + 'bgGarages'.length * 97, '') + `${sky(fire)}${khrush(-40, 560, 520, 420)}${khrush(560, 600, 560, 380, .08)}${pipes(820, 360)}
  ${ground(1180, '#1c1d20', 940)}
  ${[0, 1, 2, 3].map(i => { const x = 20 + i * 262; return `<rect x="${x}" y="880" width="252" height="330" fill="#2e2f33"/><rect x="${x}" y="866" width="252" height="22" fill="#232427"/>
    <rect x="${x + 22}" y="930" width="100" height="272" fill="#3b3d42"/><rect x="${x + 130}" y="930" width="100" height="272" fill="#383a3f"/>
    <rect x="${x + 110}" y="1040" width="22" height="40" fill="#5a4a3a"/>`; }).join('')}
  <g filter="url(#chalk)" fill="none" stroke="${C.chalk}" stroke-width="7" stroke-linecap="round" opacity=".85">
    <path d="M330 960 l80 80 M410 960 l-80 80"/>
    <path d="M560 1150 h150 m-30 -24 l30 24 l-30 24"/>
  </g>
  <g filter="url(#chalk)" fill="${C.chalk}" font-family="DejaVu Sans, sans-serif" font-weight="700" opacity=".85">
    <text x="40" y="1120" font-size="62" transform="rotate(-4 40 1120)">ЗАВОДСКИЕ</text>
    ${t1708 ? '<text x="820" y="1010" font-size="78">17:08</text>' : ''}
    <text x="580" y="1110" font-size="34" opacity=".7">Тёмка + Ленка</text>
  </g>
  ${lampPost(860, 1200, 520)}`;
// 2. Остановка «Кольцо» — пустая
const bgStop = (fire = false) => (rs = 11 + 'bgStop'.length * 97, '') + `${sky()}${khrush(-60, 520, 600, 460, .18)}${khrush(600, 480, 560, 500, .1)}${pipes(60, 260)}
  ${ground(1100, '#1e1f22', 140)}
  <rect x="0" y="1320" width="1080" height="120" fill="#17181a"/>
  ${[1360, 1410].map(y => `<rect x="0" y="${y}" width="1080" height="10" fill="#6a6560"/><rect x="0" y="${y + 10}" width="1080" height="4" fill="#0e0e10"/>`).join('')}
  <rect x="150" y="760" width="700" height="34" fill="#4a4846"/><rect x="170" y="794" width="18" height="320" fill="#3a3836"/><rect x="812" y="794" width="18" height="320" fill="#3a3836"/>
  <rect x="190" y="800" width="620" height="230" fill="#2a2b2f"/>
  <g opacity=".5">${[0, 1, 2, 3, 4, 5].map(i => `<rect x="${200 + i * 102}" y="810" width="92" height="210" fill="${['#5a3a2e', '#3c4a52', '#6a5a3a', '#3c4a52', '#5a3a2e', '#4a523c'][i]}"/>`).join('')}</g>
  <rect x="250" y="1040" width="500" height="20" fill="#44403c"/><rect x="270" y="1060" width="14" height="50" fill="#33302c"/><rect x="716" y="1060" width="14" height="50" fill="#33302c"/>
  <rect x="880" y="700" width="10" height="420" fill="#2a2a2c"/><rect x="852" y="640" width="66" height="66" fill="#e6dfcc"/><text x="885" y="690" text-anchor="middle" font-size="50" font-weight="700" font-family="sans-serif" fill="#2a2a2c">Т</text>
  <text x="500" y="785" text-anchor="middle" font-size="22" font-family="DejaVu Sans, sans-serif" fill="#cfc8b6" letter-spacing="3">ОСТ. «КОЛЬЦО»</text>
  <path d="M600 1100 q20 -10 40 4 q-20 8 -40 -4z" fill="#cfc8b6" opacity=".6"/>
  ${lampPost(60, 1110, 560, .55)}`;
// 3. Улица и пути — две толпы
function crowd(cx, cy, n, sc, dir) {
  let s = '';
  for (let i = 0; i < n; i++) {
    const x = cx + (rnd() - .5) * 260 * sc, y = cy + (rnd() - .5) * 60 * sc, k = sc * (0.8 + rnd() * .3);
    s += `<g transform="translate(${x} ${y}) scale(${k})"><path d="M-22 0 L-18 -60 L-28 -110 Q0 -118 28 -110 L18 -60 L22 0z" fill="#0d0e11"/><circle cy="-128" r="18" fill="#0d0e11"/>${rnd() < .5 ? `<ellipse cy="-142" rx="30" ry="9" fill="#0d0e11"/>` : `<path d="M-16 -140 Q0 -170 18 -142z" fill="#0d0e11"/>`}<path d="M${dir * 26} -110 L${dir * 18} -60" stroke="${C.lamp}" stroke-width="2" opacity=".5"/></g>`;
  }
  return s;
}
const bgStreet = (noCrowd = false) => (rs = 11 + 'bgStreet'.length * 97, '') + `${sky()}${khrush(-80, 420, 460, 360, .1)}${khrush(700, 400, 460, 380, .12)}${pipes(420, 220)}
  <path d="M0 900 L1080 900 L1080 1920 L0 1920z" fill="#1d1e21"/>
  <path d="M470 900 L610 900 L1080 1920 L0 1920z" fill="#232427"/>
  ${[[500, 0], [530, 260], [550, 560], [580, 820]].map(([t, x]) => '').join('')}
  ${[-1, 1].map(s => [0, 28].map(o => `<line x1="${540 + s * (14 + o * .25)}" y1="900" x2="${540 + s * (120 + o * 4)}" y2="1920" stroke="#7a756e" stroke-width="${3 + o * .12}"/>`).join('')).join('')}
  ${[...Array(14)].map((_, i) => { const t = Math.pow(i / 14, 1.8), y = 900 + t * 1020, w = 30 + t * 520; return `<rect x="${540 - w / 2}" y="${y}" width="${w}" height="${3 + t * 14}" fill="#2e2c2a"/>`; }).join('')}
  ${lampPost(150, 1300, 600)}${lampPost(860, 1100, 380, .8)}
  ${noCrowd ? '' : crowd(200, 1380, 14, 1.3, 1) + crowd(880, 1300, 16, 1.2, -1)}
  `;
// 4. Трамвай перекрывает улицу
const bgTram = (fire = false) => (rs = 11 + 'bgTram'.length * 97, '') + `${sky()}${khrush(-40, 440, 560, 420, .12)}${khrush(560, 460, 560, 400, .14)}
  ${ground(1060)}
  <circle cx="540" cy="760" r="520" fill="url(#glow)" opacity=".8"/>
  <g transform="translate(-60 0)">
    <path d="M60 760 Q60 700 140 700 L1060 700 Q1140 700 1140 760 L1140 1260 L60 1260z" fill="#b5a689"/>
    <rect x="60" y="1040" width="1080" height="220" fill="#7a3328"/>
    <rect x="60" y="1030" width="1080" height="14" fill="#d8cbb0"/>
    ${[0, 1, 2, 3, 4, 5].map(i => `<rect x="${110 + i * 165}" y="760" width="140" height="230" rx="10" fill="#f0c070"/><rect x="${110 + i * 165}" y="760" width="140" height="230" rx="10" fill="url(#glow)"/>`).join('')}
    <rect x="610" y="1050" width="12" height="200" fill="#4a1d18"/>
    <path d="M520 700 L600 600 L680 700 M560 640 L640 640" stroke="#222" stroke-width="7" fill="none"/>
    <text x="1000" y="1150" font-size="70" font-family="DejaVu Sans, sans-serif" font-weight="700" fill="#e9dcc0">3</text>
    ${[200, 360, 840, 1000].map(x => `<circle cx="${x}" cy="1270" r="38" fill="#141416"/>`).join('')}
  </g>
  <g opacity=".35" stroke="#f2c070" stroke-width="5">${[...Array(10)].map((_, i) => `<line x1="${rnd() * 1080}" y1="${720 + rnd() * 520}" x2="${rnd() * 1080 + 220}" y2="${720 + rnd() * 520}"/>`).join('')}</g>
  <path d="M0 1300 L1080 1300 L1080 1920 L0 1920z" fill="#e8a24a" opacity=".06"/>
  `;
// 5. Подвал-качалка Палыча
const bgGym = (fire = false) => (rs = 11 + 'bgGym'.length * 97, '') + `${sky()}${khrush(-20, 200, 1120, 1000, .1)}
  ${ground(1240, '#1c1d20', 540)}
  <path d="M300 1240 L780 1240 L780 1560 L300 1560z" fill="#121315"/>
  ${[0, 1, 2, 3, 4].map(i => `<rect x="${330 + i * 8}" y="${1260 + i * 60}" width="${420 - i * 16}" height="20" fill="#3a3a3c"/>`).join('')}
  <rect x="420" y="1000" width="240" height="260" fill="#3a2a22"/><rect x="420" y="1000" width="240" height="260" fill="none" stroke="#1a1410" stroke-width="10"/>
  <text x="540" y="1090" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-weight="700" font-size="40" fill="#c9b48a" transform="rotate(-2 540 1090)">СПОРТЗАЛ</text>
  <circle cx="540" cy="960" r="14" fill="#ffd28a"/><circle cx="540" cy="960" r="300" fill="url(#glow)"/>
  <g filter="url(#chalk)" stroke="${C.chalk}" stroke-width="6" opacity=".8">${[0, 1, 2, 3].map(i => `<line x1="${700 + i * 22}" y1="1120" x2="${700 + i * 22}" y2="1190"/>`).join('')}<line x1="690" y1="1180" x2="790" y2="1130"/></g>
  <g transform="translate(330 1210)"><path d="M-30 30 a32 30 0 1 0 64 -2 a32 26 0 0 0 -64 2z" fill="#232326"/><path d="M-16 8 C-18 -16 18 -16 16 8" stroke="#2a2a2c" stroke-width="9" fill="none"/></g>
  `;


export const setSeed = (v) => { rs = v; };
export { C, rnd, hand, gira, arm, leg, head, aero, petushok, person, hairShort, egor, palych, shmel, temka, zarech,
  defsCommon, khrush, pipes, lampPost, plate, vhs, ground, crowd, bgGarages, bgStop, bgStreet, bgTram, bgGym };
