/** 5 MINDS · EP 03 — лестница и физичная походка.
 * Ступни ставятся ТОЧНО на проступи (IK двух костей, колено сгибается только вперёд, стопа плоская на ступени),
 * опорная стопа не скользит, перенос веса: таз поднимается ПОСЛЕ постановки ноги, лёгкая просадка в колене при приёме веса.
 * Маховая нога: подъём носка над ребром ступени → вынос → постановка с пятки. Руки — противофаза ногам с запаздыванием.
 * Риг — вложенные <g> с поворотами в суставах (бедро → колено → голеностоп, плечо → локоть), голова внутри корпуса. */
import React from "react";
import { random } from "remotion";
import { C, FONT, Limb, R, clamp, lerp, mixHex } from "../mindset/kit";
import { sm } from "./core";

/* ───────── геометрия: 10 маршей × 10 этажей, зигзаг; площадка k на высоте −FH·k ───────── */
export const SC = 0.95;
export const RUN = 160, LAND = 32, FH = 140, NST = 6, SW = RUN / NST, SH = FH / NST, TH = 20, PATH = RUN + LAND, NFL = 10;
export const yL = (k: number) => -FH * k;
export const dirOf = (k: number) => (k % 2 === 0 ? 1 : -1);
export const sx0 = (k: number) => (k % 2 === 0 ? 0 : RUN);
export const SOLE = (R.SW / 2) * SC; // лодыжка над проступью на полтолщины линии — подошва ровно на ступени
const deg = (r: number) => (r * 180) / Math.PI, rad = (d: number) => (d * Math.PI) / 180;
/** Этаж по точке на марше k. */
export const floorAt = (k: number, x: number) => clamp(10 * k + (10 * (dirOf(k) * (x - sx0(k)) + LAND / 2)) / PATH, 0, 100);
/** Высота проступи под точкой x на марше k (точный профиль ступеней). */
export const treadY = (k: number, x: number) => {
  const xr = dirOf(k) * (x - sx0(k));
  if (xr < 0) return yL(k);
  return yL(k) - Math.min(NST, Math.floor(xr / SW) + 1) * SH;
};

/* ───────── опоры маршрута: проступи 1–6 и площадка каждого марша ───────── */
export type Place = { x: number; y: number; k: number; i: number; dir: number };
export const PLACES: Place[] = (() => {
  const out: Place[] = [{ x: -24, y: 0, k: 0, i: 0, dir: 1 }, { x: -8, y: 0, k: 0, i: 0, dir: 1 }];
  for (let k = 0; k < NFL; k++) {
    const d = dirOf(k), x0 = sx0(k), y0 = yL(k);
    for (let i = 1; i <= NST; i++) out.push({ x: x0 + d * (i - 0.55) * SW, y: y0 - i * SH, k, i, dir: d });
    out.push({ x: x0 + d * (RUN + 15), y: yL(k + 1), k, i: 7, dir: d });
  }
  const top = out[out.length - 1];
  out.push({ x: top.x - 30, y: top.y, k: NFL - 1, i: 8, dir: -1 }, { x: top.x - 58, y: top.y, k: NFL - 1, i: 9, dir: -1 });
  return out;
})();
/** Набор опор под походку: stride(k) — через сколько ступеней шаг на марше k (1 — каждая, 2 — через одну, 3 — через две). */
export const holdsFor = (stride: (k: number) => number, upto = 999): Place[] =>
  PLACES.filter((p, n) => n < 2 || (p.i === 7 ? true : p.i >= 8 ? true : p.i % stride(p.k) === 0 || p.i === NST)).filter((_, n) => n <= upto);

/* ───────── расписание шагов: каденс (шаг/с) по ключам → время каждого шага; масштаб под «дойти до опоры N к моменту T» ───────── */
export type Gait = {
  H: Place[]; T: number[]; turnStep: boolean[];
  hip: number; lift: number; swing: [number, number]; bound: number; lean: number; arm: number; elbow: number;
  turn: [number, number]; // разворот на площадке: [длительность в шагах, когда начинается перенос стопы]
  par: number; // чётность ног: при стыковке сегментов походки та же нога остаётся «ближней»
};
export const makeGait = (H: Place[], t0: number, cad: (t: number) => number, nEnd: number, tEnd: number, o: Partial<Gait> = {}): Gait => {
  const turnStep = H.map((p, j) => j > 0 && p.k !== H[j - 1].k && H[j - 1].i === 7);
  const T: number[] = [t0, t0];
  const tw = o.turn?.[0] ?? 1.7;
  for (let j = 2; j < H.length; j++) T.push(T[j - 1] + (turnStep[j] ? tw : 1) / cad(T[j - 1]));
  const k = (tEnd - t0) / (T[nEnd] - t0);
  return { H, T: T.map((t) => t0 + (t - t0) * k), turnStep, hip: 0.8, lift: 14, swing: [0.06, 0.7], bound: 0, lean: 9, arm: 16, elbow: 18, turn: [1.7, 0.42], par: 0, ...o };
};
/** Индекс шага j и фаза u ∈ [0,1] на время t (шаг j = нога переносится на H[j]). */
export const stepAt = (g: Gait, t: number) => {
  const n = g.T.length;
  if (t <= g.T[1]) return { j: 2, u: 0, done: false, pre: true };
  for (let j = 2; j < n; j++) if (t < g.T[j]) return { j, u: (t - g.T[j - 1]) / (g.T[j] - g.T[j - 1]), done: false, pre: false };
  return { j: n - 1, u: 1, done: true, pre: false };
};

/* ───────── IK двух костей (бедро 50, голень 50): цель стопы относительно таза → [бедро, колено] ───────── */
export const ik = (dx: number, dy: number): Limb => {
  const d = clamp(Math.hypot(dx, dy), 6, 99.4), phi = deg(Math.atan2(dx, dy)), a = deg(Math.acos(d / 100));
  return [phi + a, 2 * a];
};

/* ───────── поза рига ───────── */
export type Wear3 = "crown" | "cap" | "band" | null;
export type RP = {
  x: number; y: number; face: number; rot: number; lean: number; head: number;
  legN: Limb; legF: Limb; ankN: number; ankF: number; armN: Limb; armF: Limb;
};
const sup = (g: Gait, j: number) => {
  const a = g.H[Math.max(0, j - 1)], b = g.H[j], hh = g.hip * 100 * SC;
  return { x: 0.42 * a.x + 0.58 * b.x, y: 0.4 * a.y + 0.6 * b.y - SOLE - hh };
};
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) => 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
/** Таз: сплайн по точкам опоры (скорость непрерывна), подъём запаздывает на четверть шага — сначала нога, потом вес. */
const pelvis = (g: Gait, j: number, u: number) => {
  const n = g.H.length - 1, S = (q: number) => sup(g, clamp(q, 1, n));
  const P = (q: number, w: number) => { const a = S(q - 1), b = S(q), c = S(q + 1), d = S(q + 2); return { x: cr(a.x, b.x, c.x, d.x, w), y: cr(a.y, b.y, c.y, d.y, w) }; };
  const px = P(j - 1, u).x;
  const uy = u - 0.28, py = uy >= 0 ? P(j - 1, uy).y : P(j - 2, uy + 1).y;
  const dip = 2.6 * Math.sin(Math.PI * clamp((u - g.swing[1]) / (1 - g.swing[1]), 0, 1));
  const bnd = g.bound * Math.sin(Math.PI * clamp((u - 0.18) / 0.62, 0, 1));
  return { x: px, y: py + dip - bnd };
};
/** Положение ступни f (0/1) на шаге j, фаза u: стоит или переносится по дуге через ребро ступени. */
const footAt = (g: Gait, j: number, u: number, turnK: number) => {
  const sw = g.turnStep[j] ? [lerp(g.swing[0], g.turn[1], turnK), 0.92] : g.swing;
  const A = g.H[Math.max(0, j - 2)], B = g.H[j], st = g.H[j - 1];
  const v = clamp((u - sw[0]) / (sw[1] - sw[0]), 0, 1);
  const x = lerp(A.x, B.x, sm(clamp((v - 0.1) / 0.85, 0, 1))); // сначала стопа поднимается над ребром, потом идёт вперёд
  const rise = B.y < A.y ? 1 - Math.pow(1 - clamp(v * 1.35, 0, 1), 2) : sm(v);
  let y = lerp(A.y, B.y, rise) - g.lift * Math.sin(Math.PI * v) - SOLE;
  // зазор над рёбрами ступеней: носок (на 12 впереди лодыжки) должен быть выше ребра, к которому подходит;
  // требуемая высота нарастает плавной рампой перед каждым ребром — без рывка и без «носка в подступёнке»
  if (!g.turnStep[j] && v > 0 && v < 1 && B.k === A.k) {
    const d = dirOf(B.k), xt = d * (x + d * 12 * SC - sx0(B.k)), CL = 4 + 7 * sm(clamp(v / 0.22, 0, 1)), RMP = 12;
    let env = yL(B.k);
    for (let i = 1; i <= Math.min(NST, B.i); i++) env -= SH * clamp((xt - (i - 1) * SW + 2 + RMP) / RMP, 0, 1);
    const lim = env - SOLE - CL * Math.sin(Math.PI * v), h = clamp(0.5 + (lim - y) / 12, 0, 1);
    y = lerp(y, lerp(lim, y, h) - 6 * h * (1 - h), sm(clamp(v / 0.15, 0, 1))); // мягкий минимум (выше из двух), вводится плавно
  }
  const toe = u < sw[0] ? 26 * sm(u / Math.max(sw[0], 1e-3)) : v < 0.3 ? 26 * sm(1 - v / 0.3) : v > 0.82 && v < 1 ? -10 * Math.sin(Math.PI * (v - 0.82) / 0.18) : 0;
  // отрыв с носка: стопа поворачивается вокруг носка (подушечки), а не вокруг лодыжки — носок не уходит в ступень
  const tr = rad(Math.max(0, toe)), dir = B.x >= A.x ? 1 : -1;
  const px = dir * 12 * SC * (1 - Math.cos(tr)), py = -12 * SC * Math.sin(tr);
  // в полёте голеностоп «заперт»: стопа держит угол к голени (висит носком вниз под коленом), а не к горизонту
  const rel = sm(clamp(v / 0.22, 0, 1)) * (1 - sm(clamp((v - 0.66) / 0.22, 0, 1)));
  return { swing: { x: x + px, y: y + py, toe, rel, moving: v > 0 && v < 1 }, stand: { x: st.x, y: st.y - SOLE, toe: 0, rel: 0 } };
};

/** Сырой кадр походки: шаг, фаза, стопы и таз с ограничением «нога дотягивается до опоры». */
const rawAt = (g: Gait, t: number) => {
  const { j, u, done } = stepAt(g, t);
  const sj = done ? g.H.length - 1 : j, uu = done ? 1 : u;
  const turnK = g.turnStep[sj] ? clamp(u / 0.4, 0, 1) : 1;
  const p = pelvis(g, sj, uu), ft = footAt(g, sj, uu, turnK);
  const reach = 98 * SC;
  for (const f of [ft.stand, ft.swing]) {
    const dx = f.x - p.x, dy = f.y - p.y;
    if (Math.hypot(dx, dy) > reach && Math.abs(dx) < reach) p.y = f.y - Math.sqrt(reach * reach - dx * dx);
  }
  return { sj, u, done, turnK, p, ft };
};
/** Полная поза ходьбы/бега по лестнице на время t. */
export const walkPose = (g: Gait, t: number, o: { lean?: number; head?: number; trem?: number } = {}): RP & { floor: number; moving: boolean } => {
  const { sj, u, done, turnK, ft } = rawAt(g, t);
  // таз по высоте: «максимум по окну» (не выше, чем позволяет любая опора рядом по времени) + сглаживание —
  // вес переносится плавно, без щелчка в момент отрыва стопы
  const DT = 1 / 30, ys = Array.from({ length: 11 }, (_, i) => rawAt(g, t + (i - 5) * DT).p.y);
  let ysum = 0;
  for (let a = 0; a < 5; a++) ysum += Math.max(...ys.slice(a + 1, a + 6 + 0)) * [0.1, 0.2, 0.4, 0.2, 0.1][a];
  const p = { x: rawAt(g, t).p.x, y: ysum };
  const k0 = g.H[sj - 1].k;
  const fc = g.turnStep[sj] ? Math.cos(Math.PI * sm(turnK)) * dirOf(k0) : g.H[sj].dir;
  // разворот без «сплющивания»: тело симметрично, поэтому меняем сторону мгновенно в момент, когда
  // наклон и мах рук гаснут до нуля (|fc| → 0) — разворот читается как поворот на месте, без палки-линии
  const sgn = fc >= 0 ? 1 : -1, face = sgn, tw = Math.min(1, Math.abs(fc) * 1.6);
  // какая нога ближняя: правая (1) при взгляде вправо; переносится нога (sj % 2)
  const mv = (sj + g.par) % 2, nearIdx = sgn > 0 ? 1 : 0;
  const fMove = ft.swing, fStand = ft.stand;
  const leg = (f: { x: number; y: number; toe: number; rel: number }) => {
    // стопа в воздухе не подтягивается к тазу ближе, чем позволяет колено (сгиб ≤ 146°)
    let dx = ((f.x - p.x) * sgn) / SC, dy = (f.y - p.y) / SC;
    const d = Math.hypot(dx, dy), dmin = 100 * Math.cos(rad(73));
    if (d < dmin && d > 1e-3) { dx *= dmin / d; dy *= dmin / d; }
    const l = ik(dx, dy);
    return { l, ank: lerp(l[0] - l[1] + f.toe, 14, f.rel) };
  };
  const LM = leg(fMove), LS = leg(fStand);
  const near = mv === nearIdx ? LM : LS, far = mv === nearIdx ? LS : LM;
  // руки — противофаза бёдрам, с запаздыванием (follow-through)
  const ph = (near.l[0] - far.l[0]) / 60;
  const q = clamp(ph * 1.2, -1.15, 1.15);
  const arm = (s: number): Limb => [(-s * g.arm * q) * tw + 4, clamp(g.elbow * (0.5 + 0.5 * tw) - s * q * 14 * tw, 8, 112)];
  const lean = ((o.lean ?? g.lean) + 3.6 * Math.sin(Math.PI * 2 * (u + 0.15)) * (g.bound > 0 ? 1.6 : 1)) * (0.25 + 0.75 * tw);
  return {
    x: p.x, y: p.y, face, rot: 0, lean, head: (o.head ?? 6) - 0.35 * (lean - g.lean) + 3 * Math.sin(Math.PI * 2 * (u + 0.42)) * tw,
    legN: near.l, legF: far.l, ankN: near.ank, ankF: far.ank, armN: arm(1), armF: arm(-1),
    floor: floorAt(g.H[sj].k, p.x), moving: !done,
  };
};

/** Индекс места (марш k, ступень i; 7 — площадка, 8/9 — верхняя площадка) в PLACES. */
export const pIdx = (k: number, i: number) => (i >= 8 ? 2 + 7 * NFL + (i - 8) : k < 0 ? Math.max(0, i) : 2 + 7 * k + (i - 1));
export const P = (k: number, i: number) => PLACES[pIdx(k, i)];
/** IK руки: кисть в точку (hx, hy) мира; плечо считается от таза и наклона корпуса. Локоть сгибается только вперёд. */
export const armIk = (px: number, py: number, sgn: number, lean: number, hx: number, hy: number): Limb => {
  const sx = px + sgn * SC * SHY * Math.sin(rad(lean)), sy = py - SC * SHY * Math.cos(rad(lean));
  const dx = ((hx - sx) * sgn) / SC, dy = (hy - sy) / SC;
  const D = clamp(Math.hypot(dx, dy), 4, R.UA + R.FA - 0.5), phi = deg(Math.atan2(dx, dy));
  const g = deg(Math.acos(clamp((R.UA * R.UA + R.FA * R.FA - D * D) / (2 * R.UA * R.FA), -1, 1)));
  const b = deg(Math.acos(clamp((R.UA * R.UA + D * D - R.FA * R.FA) / (2 * R.UA * D), -1, 1)));
  return [phi - b + lean, 180 - g];
};
/** Прямая кинематика ноги: колено и голеностоп в мире, угол стопы к горизонту. */
export const legFK = (p: { x: number; y: number; face: number }, l: Limb, ank: number) => {
  const kx = R.TH * Math.sin(rad(l[0])), ky = R.TH * Math.cos(rad(l[0]));
  const ax = kx + R.SH * Math.sin(rad(l[0] - l[1])), ay = ky + R.SH * Math.cos(rad(l[0] - l[1]));
  return { kx: p.x + p.face * SC * kx, ky: p.y + SC * ky, ax: p.x + p.face * SC * ax, ay: p.y + SC * ay, foot: -l[0] + l[1] + ank };
};
/** Центр головы в мире. */
export const headW = (p: RP) => {
  const h = rad(p.head), l = rad(p.lean), x = 28 * Math.sin(h), y = -R.TO - 28 * Math.cos(h);
  return { x: p.x + p.face * SC * (x * Math.cos(l) - y * Math.sin(l)), y: p.y + SC * (x * Math.sin(l) + y * Math.cos(l)) };
};
/** Этаж по шагу походки: монотонно между опорами. */
export const gaitFloor = (g: Gait, t: number) => {
  const { j, u, done } = stepAt(g, t), f = (q: Place) => floorAt(q.k, q.x);
  if (done) return f(g.H[g.H.length - 1]);
  return lerp(f(g.H[j - 1]), f(g.H[j]), sm(u));
};

/* ───────── отрисовка рига (свечение — подложкой линий, без фильтров) ───────── */
type Pass = { color: string; sw: number; op: number; main: boolean };
const HC = -R.TO - R.NK - R.HR + 2;
const Gear3: React.FC<{ w: Wear3; back: boolean }> = ({ w, back }) => {
  if (w === "band" && back) return <path d={`M -18 ${HC - 8} Q -40 ${HC - 6} -52 ${HC + 6} M -18 ${HC - 6} Q -36 ${HC + 4} -44 ${HC + 18}`} fill="none" stroke={C.red} strokeWidth={6} strokeLinecap="round" />;
  if (w === "band" && !back) return <path d={`M -21 ${HC - 6} Q 0 ${HC - 13} 21 ${HC - 8}`} fill="none" stroke={C.red} strokeWidth={8} strokeLinecap="round" />;
  if (w === "crown" && !back) return <path d={`M -17 ${HC - 13} L -20 ${HC - 35} L -9 ${HC - 24} L 0 ${HC - 40} L 9 ${HC - 24} L 20 ${HC - 35} L 17 ${HC - 13} Z`} fill="#f5c542" stroke="#7a5a12" strokeWidth={2.5} strokeLinejoin="round" />;
  if (w === "cap" && !back) return (
    <g fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round"><path d={`M -23 ${HC - 2} A 23 23 0 0 1 23 ${HC - 4} Z`} /><path d={`M 16 ${HC - 5} L 44 ${HC - 1} L 42 ${HC + 3} L 16 ${HC + 1} Z`} /></g>
  );
  return null;
};
/* Анатомические формы вместо «палок»: каждый сегмент — залитая капсула с сужением и мышцей
 * (бедро толще у таза, икра сзади голени, бицепс, предплечье к запястью), сустав — диск того же радиуса.
 * Сегмент заканчивается РОВНО в центре сустава — на сгибе ничего не торчит; голень прячется в стопу, предплечье — в кисть. */
const capsule = (y0: number, y1: number, w0: number, w1: number, bf = 0, bb = 0) => {
  const ym = (y0 + y1) / 2, wm = (w0 + w1) / 2;
  return `M ${w0} ${y0} Q ${wm + 2 * bf} ${ym} ${w1} ${y1} A ${w1} ${w1} 0 0 1 ${-w1} ${y1} Q ${-(wm + 2 * bb)} ${ym} ${-w0} ${y0} A ${w0} ${w0} 0 0 1 ${w0} ${y0} Z`;
};
const K0 = R.TH, A0 = R.TH + R.SH;
const THIGH = capsule(0, K0, 7.6, 5.4, 1.8, 0.9);
// голень: передний край (большеберцовая) почти прямой, сзади икра с максимумом в верхней трети
const SHIN = `M 5.4 ${K0} C 5.2 ${K0 + 18} 3.6 ${A0 - 16} 3.1 ${A0} A 3.1 3.1 0 0 1 -3.1 ${A0} C -3.6 ${A0 - 14} -8.6 ${K0 + 20} -5.4 ${K0} A 5.4 5.4 0 0 1 5.4 ${K0} Z`;
// стопа: пятка, подошва на y = +5 (= SOLE), носок; голеностоп (0,0) внутри формы
const FOOT = "M -3.4 -3.6 Q -7.8 -3 -7.4 1.6 Q -7 5 -3.2 5 L 12.2 5 Q 15.8 5 15.3 2.2 Q 14.6 -0.4 9.6 -1.4 L 3.2 -4.6 Q 0 -5.6 -3.4 -3.6 Z";
export const SHY = R.TO - 8;
const EY = -SHY + R.UA, HY = EY + R.FA;
const UPPER = capsule(-SHY, EY, 5.2, 4.1, 1.3, 0.5);
const FORE = capsule(EY, HY, 4.1, 2.9, 0.9, 0.3);
// корпус в профиль (лицо вправо): таз и ягодицы сзади, талия, грудь вперёд, плечо скруглено
const T = R.TO;
const TORSO = `M 8 4 C 7.2 -12 5.6 -22 6 -31 C 6.4 -43 9.6 -51 8.8 -${T - 12} Q 7.6 -${T - 1} 0 -${T + 1} Q -7.6 -${T - 1} -7.4 -${T - 12} C -7 -50 -5.4 -40 -5.8 -31 C -6.2 -19 -9 -9 -8.4 2 Q -8 10.5 0 10.5 Q 8.2 10.5 8 4 Z`;
const NECK = capsule(-T + 4, -T - R.NK - 2, 3.4, 3.2);
const Sh: React.FC<{ d: string; ps: Pass }> = ({ d, ps }) => {
  const g = (ps.sw - R.SW) / 2;
  return <path d={d} fill={ps.color} stroke={g > 0 ? ps.color : "none"} strokeWidth={g * 2} strokeLinejoin="round" />;
};
const Disc: React.FC<{ y: number; r: number; ps: Pass }> = ({ y, r, ps }) => <circle cx={0} cy={y} r={r + (ps.sw - R.SW) / 2} fill={ps.color} />;
const Leg3: React.FC<{ l: Limb; ank: number; ps: Pass; op: number }> = ({ l, ank, ps, op }) => (
  <g opacity={op} transform={`rotate(${-l[0]})`}>
    <Sh d={THIGH} ps={ps} />
    <g transform={`rotate(${clamp(l[1], 0, 150)} 0 ${K0})`}>
      <Disc y={K0} r={5.4} ps={ps} />
      <Sh d={SHIN} ps={ps} />
      <g transform={`translate(0 ${A0}) rotate(${ank})`}><Sh d={FOOT} ps={ps} /></g>
    </g>
  </g>
);
const Arm3: React.FC<{ l: Limb; ps: Pass; op: number }> = ({ l, ps, op }) => {
  const bend = clamp(l[1], 0, 115);
  return (
    <g opacity={op} transform={`rotate(${-l[0]} 0 ${-SHY})`}>
      <Disc y={-SHY} r={5.4} ps={ps} />
      <Sh d={UPPER} ps={ps} />
      <g transform={`rotate(${-bend} 0 ${EY})`}>
        <Disc y={EY} r={4.1} ps={ps} />
        <Sh d={FORE} ps={ps} />
        <g transform={`translate(0 ${HY})`}><ellipse cx={0.6} cy={3} rx={4.6 + (ps.sw - R.SW) / 2} ry={5.6 + (ps.sw - R.SW) / 2} fill={ps.color} /></g>
      </g>
    </g>
  );
};
const Bones3: React.FC<{ p: RP; ps: Pass; wear: Wear3 }> = ({ p, ps, wear }) => (
  <g opacity={ps.op}>
    <Leg3 l={p.legF} ank={p.ankF} ps={ps} op={0.62} />
    <g transform={`rotate(${p.lean})`}>
      <Arm3 l={p.armF} ps={ps} op={0.62} />
      <Sh d={TORSO} ps={ps} />
      <g transform={`rotate(${p.head} 0 ${-R.TO})`}>
        <Sh d={NECK} ps={ps} />
        {ps.main && <Gear3 w={wear} back />}
        <circle cx={0} cy={HC} r={R.HR + (ps.sw - R.SW) / 2} fill={ps.color} />
        {ps.main && <Gear3 w={wear} back={false} />}
      </g>
      <Arm3 l={p.armN} ps={ps} op={1} />
    </g>
    <Leg3 l={p.legN} ank={p.ankN} ps={ps} op={1} />
  </g>
);
/** Риг: x,y — таз; face — направление (дробное = разворот); rot — поворот всего тела вокруг таза. */
export const Rig: React.FC<{ p: RP; color: string; glow?: number; opacity?: number; wear?: Wear3; trem?: number; seed?: number }> = ({ p, color, glow = 1, opacity = 1, wear = null, trem = 0, seed = 0 }) => {
  let q = p;
  if (trem > 0) {
    const j = (k: string) => (random(`${k}${seed}`) - 0.5) * 2 * trem;
    q = { ...p, head: p.head + 1.5 * j("h"), lean: p.lean + 0.8 * j("l"), armN: [p.armN[0] + 2.2 * j("a"), p.armN[1] + 2.5 * j("b")], armF: [p.armF[0] + 2 * j("c"), p.armF[1] + 2 * j("d")] };
  }
  return (
    <g opacity={opacity} transform={`translate(${q.x} ${q.y}) rotate(${q.rot}) scale(${q.face * SC} ${SC})`}>
      {glow > 0 && <Bones3 p={q} wear={wear} ps={{ color: "#ffffff", sw: R.SW + 24, op: 0.035 * Math.min(glow, 1), main: false }} />}
      {glow > 0 && <Bones3 p={q} wear={wear} ps={{ color: "#ffffff", sw: R.SW + 12, op: 0.07 * Math.min(glow, 1), main: false }} />}
      {glow > 0 && <Bones3 p={q} wear={wear} ps={{ color, sw: R.SW + 16 * glow, op: 0.07, main: false }} />}
      {glow > 0 && <Bones3 p={q} wear={wear} ps={{ color, sw: R.SW + 7 * glow, op: 0.16, main: false }} />}
      <Bones3 p={q} wear={wear} ps={{ color, sw: R.SW, op: 1, main: true }} />
    </g>
  );
};

/* ───────── шахта лестницы ───────── */
const FP = Array.from({ length: NFL }, (_, k) => {
  const d = dirOf(k), x0 = sx0(k), y0 = yL(k);
  let s = `M ${x0 - d * LAND} ${y0} L ${x0} ${y0}`;
  for (let i = 1; i <= NST; i++) s += ` L ${x0 + d * (i - 1) * SW} ${y0 - i * SH} L ${x0 + d * i * SW} ${y0 - i * SH}`;
  return s;
});
const FB = FP.map((p, k) => { const d = dirOf(k), x0 = sx0(k), y0 = yL(k); return `${p} L ${x0 + d * RUN} ${y0 - FH + TH} L ${x0} ${y0 + TH} L ${x0 - d * LAND} ${y0 + TH} Z`; });
const RAIL = FP.map((_, k) => {
  const d = dirOf(k), x0 = sx0(k), y0 = yL(k), lp = x0 - d * (LAND - 4), ry = (xr: number) => y0 - SH - 70 - SH * (xr / SW);
  let s = `M ${lp} ${y0} L ${lp} ${y0 - 82} L ${x0 - d * 4} ${y0 - 82} L ${x0} ${ry(0)} L ${x0 + d * 5 * SW} ${ry(5 * SW)}`;
  for (const i of [1, 3, 5]) { const xr = (i - 0.5) * SW; s += ` M ${x0 + d * xr} ${y0 - i * SH} L ${x0 + d * xr} ${ry(xr)}`; }
  return s;
});
export const Shaft3: React.FC<{ ts: number; k0: number; k1: number; col: string; neon: number; lamp: number; flash: number; storm: number; mile?: number }> = ({ ts, k0, k1, col, neon, lamp, flash, storm, mile = -1 }) => {
  const glass = mixHex("#0b131e", "#c9dcff", flash * 0.9), js: number[] = [];
  for (let j = Math.max(0, k0); j <= Math.min(NFL, k1); j++) js.push(j);
  const ks = js.filter((k) => k < NFL), top = yL(NFL);
  return (
    <g>
      {k0 <= 0 && <rect x={-400} y={TH} width={800} height={700} fill="#07090d" />}
      {js.filter((j) => j >= 1 && j < NFL).map((j) => {
        const xw = j % 2 ? 45 : 115, yw = yL(j);
        return (
          <g key={`w${j}`}>
            <rect x={xw - 15} y={yw - 62} width={30} height={124} rx={3} fill={glass} stroke="#263040" strokeWidth={3} />
            <line x1={xw - 13} y1={yw} x2={xw + 13} y2={yw} stroke="#263040" strokeWidth={2.5} />
            {storm > 0.01
              ? [0, 1, 2, 3].map((r) => { const yy = ((ts * 520 + random(`rw${j}${r}`) * 104) % 104) - 58, x = xw - 9 + r * 6; return <line key={r} x1={x} y1={yw + yy} x2={x - 3} y2={yw + yy + 16} stroke="#9fb6d6" strokeWidth={1.6} opacity={0.5 * storm} />; })
              : [0, 1].map((r) => <circle key={r} cx={xw - 8 + 16 * random(`cl${j}${r}`)} cy={yw + 16 + 34 * random(`cy${j}${r}`)} r={1.7} fill="#ffd27a" opacity={0.55} />)}
          </g>
        );
      })}
      {js.map((j) => {
        const lx = j % 2 ? 176 : -16, ly = yL(j) - 200;
        return (
          <g key={`l${j}`}>
            {lamp > 0.02 && <circle cx={lx} cy={ly + 24} r={78} fill="url(#lampG)" opacity={0.38 * lamp} />}
            <rect x={lx - 12} y={ly - 3} width={24} height={6} rx={2} fill="#1f2632" />
            <line x1={lx - 9} y1={ly + 3} x2={lx + 9} y2={ly + 3} stroke="#e6eeff" strokeWidth={2.5} opacity={0.12 + 0.88 * lamp} />
          </g>
        );
      })}
      {js.map((j) => {
        const n = j === 0 ? 1 : 10 * j, right = j % 2 === 1, big = j === NFL;
        return <text key={`n${j}`} x={big ? 34 : right ? 188 : -28} y={yL(j) - (big ? 52 : 150)} textAnchor={right && !big ? "end" : "start"} fontFamily={FONT} fontWeight={700} fontSize={big ? 46 : 28} fill={big ? C.gold : col} opacity={big ? 0.95 : n === mile ? 0.95 : 0.4}>{n}</text>;
      })}
      {ks.map((k) => <path key={`b${k}`} d={FB[k]} fill="#111720" />)}
      {ks.map((k) => <path key={`r${k}`} d={RAIL[k]} fill="none" stroke="#2f3846" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" />)}
      {ks.map((k) => (
        <g key={`n${k}`}>
          <path d={FP[k]} fill="none" stroke={col} strokeWidth={9} strokeOpacity={0.14 * neon} strokeLinejoin="round" />
          <path d={FP[k]} fill="none" stroke={col} strokeWidth={2.6} strokeOpacity={0.25 + 0.7 * neon} strokeLinejoin="round" />
        </g>
      ))}
      {k1 >= NFL - 1 && (
        <g>
          <rect x={-330} y={top} width={330} height={TH} fill="#111720" />
          <line x1={-330} y1={top} x2={0} y2={top} stroke={col} strokeWidth={9} strokeOpacity={0.14 * neon} />
          <line x1={-330} y1={top} x2={0} y2={top} stroke={col} strokeWidth={2.6} strokeOpacity={0.25 + 0.7 * neon} />
          <rect x={-200} y={top - 180} width={60} height={180} fill="#0d1118" stroke="#2f3846" strokeWidth={3} />
          <rect x={-340} y={top - 330} width={700} height={42} fill="#0c1016" />
        </g>
      )}
    </g>
  );
};
export { lerp, rad };
