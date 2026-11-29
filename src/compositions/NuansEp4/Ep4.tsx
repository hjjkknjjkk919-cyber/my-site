import React from "react";
import { AbsoluteFill, Easing, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import { MONT } from "../../pelmeni/kit";
import { Demon, DemonHand, Human } from "../NuansEp3/body";
import { Cart, Mop } from "../NuansEp3/props";
import { ArcticFrostVFX } from "../NuansEp3/vfx";
import { FREEZER, INFO, project, WC, World3D, type Cam } from "./World3D";
import VO from "./vo.json";

/* ══ СЕРИЯ 4 «День 1. Смена в гипермаркете» — «3D плоский»: мир Three.js (двухтоновый toon, без теней/тумана) + 2D-риг серии 3 поверх,
   герои стоят на полу мира (проекция той же камерой), двигаются сменой поз на словах; смена локации — рывок/наезд камеры ══ */
type V = { id: string; who: string; dur: number; text: string; env: number[] };
const VOL = VO as V[];
const W = 1080;
const H = 1920;
// пауза ПЕРЕД репликой (с): действия, звуки, переходы между локациями
const PRE: Record<number, number> = { 1: 0.35, 4: 0.6, 6: 0.3, 8: 0.1, 10: 0.7, 12: 0.45, 13: 0.55, 14: 0.25, 15: 0.2, 16: 0.9, 21: 1.0, 24: 0.6, 25: 0.35 };
const START: number[] = (() => {
  let t = 0.25;
  return VOL.map((l, i) => {
    t += i === 0 ? 0 : PRE[i] ?? 0.16;
    const s = t;
    t += l.dur;
    return s;
  });
})();
const END_VO = START[VOL.length - 1] + VOL[VOL.length - 1].dur;
const TAIL = 3.2;
export const EP4_FRAMES = Math.ceil((END_VO + TAIL) * 30);
const S = (i: number) => START[i];
const E = (i: number) => START[i] + VOL[i].dur;

const EIO = Easing.inOut(Easing.cubic);
const ei = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { easing: EIO, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
const lerp3 = (a: [number, number, number], b: [number, number, number], k: number): [number, number, number] => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const add = (a: [number, number, number], b: [number, number, number]): [number, number, number] => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

/* ── планы: [начало (индекс реплики), локация, камера «от» → «до»] ── */
type Shot = { at: number; loc: string; from: Cam; to: Cam; jolt?: boolean };
const F = FREEZER;
const SHOTS: Shot[] = [
  // 0 крюк: снизу от пола, Дима крупно, за ним морозилка с глазами; медленный наезд
  { at: 0, loc: "hook", from: { pos: [1.5, 0.4, 1.6], look: [-0.3, 1.05, -4], fov: 50 }, to: { pos: [1.25, 0.5, 0.5], look: [-0.3, 1.05, -4], fov: 47 } },
  // 1–2 сбоку: рука Снегурочки тащит мясо, Нюанс слева, Дима справа
  { at: S(1) - 0.3, loc: "side", from: { pos: [1.5, 1.5, 0.2], look: [-0.2, 0.9, -4.2], fov: 46 }, to: { pos: [1.3, 1.4, -0.6], look: [-0.2, 0.9, -4.2], fov: 46 }, jolt: true },
  // 3–5 сверху 3/4: рука на крышке, стук изнутри
  { at: S(3) - 0.15, loc: "top", from: { pos: [2.2, 3.6, 0.4], look: [0, 0.7, -4], fov: 44 }, to: { pos: [1.7, 3.2, -0.6], look: [0, 0.7, -4], fov: 44 }, jolt: true },
  // 6–9 низко сбоку: Отморозок тащит ларь, ларь не едет
  { at: S(6) - 0.3, loc: "drag", from: { pos: [1.1, 0.45, 0.2], look: [-0.4, 1.0, -4.2], fov: 50 }, to: { pos: [0.9, 0.5, -0.6], look: [-0.4, 1.0, -4.2], fov: 50 }, jolt: true },
  // 10 касса сверху + телефон с Валерой
  { at: S(10) - 0.7, loc: "phone", from: { pos: [10.4, 3.6, 8.6], look: [7.5, 0.9, 3.6], fov: 46 }, to: { pos: [9.8, 3.1, 7.6], look: [7.5, 0.9, 3.6], fov: 44 }, jolt: true },
  // 11 обратно к ларю: ладонь Снегурочки «зарплату»
  { at: S(11) - 0.15, loc: "palm", from: { pos: [1.4, 1.6, 0.4], look: [0, 0.95, -4], fov: 46 }, to: { pos: [1.2, 1.55, -0.4], look: [0, 0.95, -4], fov: 46 }, jolt: true },
  // 12 рывок к грилю: куры в инее
  { at: S(12) - 0.45, loc: "grill", from: { pos: [-3.6, 1.6, -4.4], look: [-7.2, 1.0, -9.8], fov: 46 }, to: { pos: [-4.1, 1.55, -5.0], look: [-7.2, 1.0, -9.8], fov: 46 }, jolt: true },
  // 13 с высоты вдоль прохода: мама у инфостойки с микрофоном
  { at: S(13) - 0.55, loc: "pa", from: { pos: [0, 3.8, -14], look: [0, 1.1, -24], fov: 42 }, to: { pos: [0, 3.3, -16.2], look: [0, 1.1, -24], fov: 42 }, jolt: true },
  // 14 Нюанс за тележкой
  { at: S(14) - 0.25, loc: "cart", from: { pos: [1.2, 1.1, -7.2], look: [-0.2, 0.75, -11], fov: 46 }, to: { pos: [1.0, 1.0, -7.8], look: [-0.2, 0.75, -11], fov: 46 } },
  // 15 Дима крупно
  { at: S(15) - 0.2, loc: "dimaCU", from: { pos: [1.4, 1.4, -5.9], look: [0.6, 1.0, -9.6], fov: 42 }, to: { pos: [1.3, 1.4, -6.3], look: [0.6, 1.0, -9.6], fov: 42 } },
  // 16–20 туалет: кабинка, Шрам сидит, Дима и Отморозок у двери
  { at: S(16) - 0.9, loc: "wc", from: { pos: [9.3, 1.7, -8.4], look: [9.4, 0.95, -14.6], fov: 50 }, to: { pos: [9.35, 1.6, -9.2], look: [9.4, 0.95, -14.6], fov: 50 }, jolt: true },
  // 21–23 полночь у ларя: свет гаснет, иней, глаза больше
  { at: S(21) - 1.0, loc: "midnight", from: { pos: [0, 1.5, 0.4], look: [0, 1.0, -4], fov: 46 }, to: { pos: [0, 1.35, -1.2], look: [0, 1.0, -4], fov: 42 }, jolt: true },
  // 24 касса: Валера снова звонит
  { at: S(24) - 0.6, loc: "phone2", from: { pos: [9.8, 3.1, 7.6], look: [7.5, 0.9, 3.6], fov: 44 }, to: { pos: [9.4, 2.8, 6.9], look: [7.5, 0.9, 3.6], fov: 42 }, jolt: true },
  // 25 Дима в камеру
  { at: S(25) - 0.35, loc: "outro", from: { pos: [1.2, 1.4, 0.5], look: [0.9, 1.0, -3], fov: 44 }, to: { pos: [1.1, 1.4, -0.3], look: [0.9, 1.0, -3], fov: 44 }, jolt: true },
];

const KEY = /^(морозилк|смен|график|совест|гаранти|покойник|пельмен|курица|гриль|шрам|туалет|полночь|запомн|списк|отзыв|звёзд|торт|ультиматум)/i;
const COLORS: Record<string, string> = { dima: "#ffffff", valera: "#33b5ff", otm: "#9fdcff", nuance: "#ffb347", mama: "#ff7ab8", shram: "#c9e07a", snow: "#bfe6ff" };
// рост героя в метрах / высота рига в единицах рига → масштаб s = k · (м/ед)
const UNIT = { dima: 1.6 / 800, shram: 1.72 / 800, nuance: 2.05 / 1336, otm: 1.45 / 1030, mama: 1.9 / 1300 };

export const NuansEp4 = () => {
  const f = useCurrentFrame();
  const t = f / 30;

  /* ── план и камера ── */
  let si = 0;
  while (si < SHOTS.length - 1 && t >= SHOTS[si + 1].at) si++;
  const sh = SHOTS[si];
  const tEnd = si < SHOTS.length - 1 ? SHOTS[si + 1].at : END_VO + TAIL;
  const k = 0 * ei(t, sh.at, tEnd); // фон статичен внутри плана: движение камеры только рывком на смене локации
  let cam: Cam = { pos: lerp3(sh.from.pos, sh.to.pos, k), look: lerp3(sh.from.look, sh.to.look, k), fov: sh.from.fov + (sh.to.fov - sh.from.fov) * k };
  // рывок при смене локации: камера влетает на 0.7 м вперёд и тормозит за 0.35 с
  if (sh.jolt) {
    const j = Math.max(0, 1 - (t - sh.at) / 0.35);
    const dir = [cam.look[0] - cam.pos[0], cam.look[1] - cam.pos[1], cam.look[2] - cam.pos[2]];
    const n = Math.hypot(dir[0], dir[1], dir[2]);
    cam = { ...cam, pos: add(cam.pos, [(-dir[0] / n) * 0.7 * j * j, (-dir[1] / n) * 0.7 * j * j, (-dir[2] / n) * 0.7 * j * j]) };
  }
  // тряска: стук изнутри, рывок ларя, «сорок кило»
  const shakeAt = (at: number, dur = 0.5, amp = 0.05) => (t >= at && t < at + dur ? amp * (1 - (t - at) / dur) : 0);
  const shake = shakeAt(S(4) - 0.5, 0.9, 0.05) + shakeAt(S(6) + 0.4, 1.6, 0.03) + shakeAt(S(8), 0.4, 0.06) + shakeAt(END_VO + 0.3, 0.6, 0.05);
  if (shake > 0) cam = { ...cam, pos: add(cam.pos, [shake * Math.sin(f * 7.3), shake * Math.cos(f * 5.1), 0]) };
  const P = (p: [number, number, number]) => project(cam, p, W, H);

  /* ── голос: огибающая для губ ── */
  const amp: Record<string, number> = {};
  VOL.forEach((l, i) => {
    if (t >= START[i] && t < START[i] + l.dur) amp[l.who] = l.env[Math.floor((t - START[i]) * 30)] ?? 0;
  });
  const A = (w: string) => amp[w] ?? 0;
  const talking = (tt: number) => VOL.some((l, i) => tt > START[i] - 0.05 && tt < START[i] + l.dur + 0.05);
  const now = VOL.findIndex((l, i) => t >= START[i] - 0.05 && t < START[i] + l.dur + 0.15);

  /* ── состояние мира ── */
  const lampsOff = ei(t, S(21) - 0.9, S(21) - 0.3);
  const frost = sh.loc === "midnight" ? 0.5 + 0.5 * ei(t, S(21), E(21)) : sh.loc === "grill" ? ei(t, S(12) - 0.2, S(12) + 0.4) : sh.loc === "side" || sh.loc === "top" ? 0.35 : 0.25;
  const flicker = sh.loc === "hook" || sh.loc === "pa" ? 1 : 0;
  const knock = t > S(4) - 0.55 && t < S(4) + 0.2 ? Math.abs(Math.sin((t - S(4) + 0.55) * 13)) : 0;

  /* ── 2D-герои: точка на полу мира → экран ── */
  type Actor = { z: number; node: React.ReactNode };
  const actors: Actor[] = [];
  const put = (wp: [number, number, number], node: (x: number, y: number, kk: number) => React.ReactNode) => {
    const p = P(wp);
    if (p.z < 0.3) return;
    actors.push({ z: p.z, node: node(p.x, p.y, p.k) });
  };
  const dima = (wp: [number, number, number], flip: boolean, pose: Record<string, unknown> = {}) =>
    put(wp, (x, y, kk) => <Human kind="dima" x={x} y={y} s={kk * UNIT.dima} t={t} flip={flip} pose={{ wL: [-62, -300], wR: [62, -300], lid: 0.62, look: 0.2, ...pose } as never} amp={A("dima")} />);
  const NUANCE_VEST = (
    <g>
      <path d="M-100 -960 L-50 -980 L-40 -600 L-110 -580 Z M100 -960 L50 -980 L40 -600 L110 -580 Z" fill="#ff8c1a" stroke="#1d1a1c" strokeWidth={3} />
      <path d="M-106 -700 L-46 -712 M106 -700 L46 -712" stroke="#e8e8e8" strokeWidth={10} />
    </g>
  );
  const nuance = (wp: [number, number, number], flip: boolean, pose: Record<string, unknown> = {}, cower = 0) =>
    put(wp, (x, y, kk) => <Demon kind="nuance" x={x} y={y} s={kk * UNIT.nuance} t={t} flip={flip} pose={pose as never} amp={A("nuance")} cower={cower} ph={0.7} extra={NUANCE_VEST} />);
  const OTM_COAT = (
    <g>
      <path d="M-150 -330 C-172 -500 -170 -690 -136 -752 C-96 -790 96 -790 136 -752 C170 -690 172 -500 150 -330 Z" fill="#2b4a7a" stroke="#1d1a1c" strokeWidth={3} />
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M-150 ${-420 - i * 90} Q0 ${-398 - i * 90} 150 ${-420 - i * 90}`} stroke="#1e3558" strokeWidth={6} fill="none" />)}
      <path d="M0 -770 V-334" stroke="#c9ced6" strokeWidth={6} />
      <rect x={-120} y={-640} width={104} height={36} rx={6} fill="#fff" stroke="#1d1a1c" strokeWidth={3} />
      <text x={-68} y={-614} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={21} fill="#1e5bd8">СТАЖЁР</text>
    </g>
  );
  const otm = (wp: [number, number, number], flip: boolean, pose: Record<string, unknown> = {}) =>
    put(wp, (x, y, kk) => <Demon kind="otm" x={x} y={y} s={kk * UNIT.otm} t={t} flip={flip} coat pose={pose as never} amp={A("otm")} extra={OTM_COAT} />);

  // глаза Снегурочки под стеклом и ледяная рука
  const eyesK = sh.loc === "hook" || sh.loc === "side" || sh.loc === "top" || sh.loc === "palm" || sh.loc === "midnight" || sh.loc === "drag" ? 1 : 0;
  const eyeBig = sh.loc === "midnight" ? 1 + 0.6 * ei(t, S(21), E(21)) : 1;
  const blink = (t % 3.4) < 0.12 ? 0.15 : 1;
  const lid = P([F[0], 0.99, F[2]]);
  const iceHand = (() => {
    // рука растёт из крышки: в плане «side» хватает мясо, в «palm» — ладонь вверх
    if (sh.loc === "side") {
      const up = ei(t, S(1) - 0.3, S(1) + 0.3) * (1 - ei(t, E(2) - 0.2, E(2) + 0.3));
      return { up, open: false, tray: true };
    }
    if (sh.loc === "palm") return { up: ei(t, S(11) - 0.1, S(11) + 0.5), open: true, tray: false };
    return null;
  })();

  /* ── МАССОВКА: живые покупатели и охранник в мире зала (видны во всех планах, где попадают в кадр) ── */
  const crowdOn = t < S(21) - 1.0; // к полуночи зал пустеет, остаётся охранник
  const tri = (x: number) => { const m = ((x % 2) + 2) % 2; return m < 1 ? m : 2 - m; };
  const human = (kind: "guard" | "shopperW" | "shopperM" | "rich", wp: [number, number, number], face: [number, number], pose: Record<string, unknown>, ph: number, extra?: React.ReactNode) => {
    const a = P(wp);
    const b = P([wp[0] + face[0] * 0.3, wp[1], wp[2] + face[1] * 0.3]);
    put(wp, (x, y, kk) => <Human kind={kind} x={x} y={y} s={kk * (kind === "rich" ? 1.72 / 800 : 1.66 / 800)} t={t} flip={b.x < a.x} pose={pose as never} ph={ph} extra={extra} />);
  };
  const walker = (kind: "guard" | "shopperW" | "shopperM" | "rich", p0: [number, number, number], p1: [number, number, number], v: number, ph: number, item?: React.ReactNode) => {
    const L = Math.hypot(p1[0] - p0[0], p1[2] - p0[2]);
    const u = (t * v) / L + ph;
    const q = tri(u);
    const dir = ((((u % 2) + 2) % 2) < 1 ? 1 : -1);
    const wp = lerp3(p0, p1, q);
    const g = (t * v) / 0.62 * Math.PI; // фаза шага от пройденного пути
    const sx = 58;
    const pose = {
      aL: [-4 + sx * Math.sin(g), -26 - 38 * Math.max(0, Math.cos(g))],
      aR: [4 - sx * Math.sin(g), -26 - 38 * Math.max(0, -Math.cos(g))],
      wL: item ? [96, -330] : [-40 - 50 * Math.sin(g), -300],
      wR: item ? [100, -326] : [40 + 50 * Math.sin(g), -300],
      itemR: item,
      head: 2 * Math.sin(g * 0.5),
    };
    human(kind, wp, [(p1[0] - p0[0]) / L * dir, (p1[2] - p0[2]) / L * dir], pose, ph * 3);
  };
  const browser = (kind: "shopperW" | "shopperM" | "rich", wp: [number, number, number], face: [number, number], ph: number) => {
    // стоит у ларя: тянется к товару, крутит головой, переминается
    const c = (t * 0.45 + ph) % 1;
    const reach = c < 0.25 ? Math.sin((c / 0.25) * Math.PI) : 0;
    const look = Math.sin(t * 0.9 + ph * 5);
    human(kind, wp, face, { wR: [70 + 90 * reach, -300 - 150 * reach], wL: [-60, -300], head: 6 * look + 10 * reach, look: 0.4 * look, aL: [-30 + 6 * Math.sin(t * 0.7 + ph), -26], aR: [30, -26] }, ph * 2);
  };
  if (crowdOn) {
    browser("shopperW", [-1.45, 0, -12.2], [-1, 0], 0.1);
    browser("shopperM", [1.5, 0, -15.6], [1, 0], 0.55);
    browser("rich", [-1.4, 0, -18.4], [-1, 0], 0.8);
    walker("shopperM", [-5.8, 0, -25.6], [5.8, 0, -25.6], 0.7, 0.3, <g transform="translate(-10 0) scale(0.45)"><Cart /></g>);
    walker("shopperW", [-10, 0, -12.4], [-5.7, 0, -12.4], 0.55, 0.0);
    walker("shopperM", [4.2, 0, 6.6], [10.5, 0, 6.6], 0.6, 0.5, <g transform="translate(-10 0) scale(0.45)"><Cart /></g>);
  }
  walker("guard", [-6, 0, -26.6], [6, 0, -26.6], 0.5, 0.65, <g transform="rotate(90)"><rect x={-8} y={-30} width={16} height={34} rx={3} fill="#222" /></g>);

  /* ── расстановка по планам (позы меняются на словах) ── */
  const loc = sh.loc;
  const sw = Math.sin(t * 1.8);
  if (loc === "hook") {
    dima([1.0, 0, -1.3], true, { look: t > 2.4 ? -0.2 : 0.25, head: 2, wL: [-62, -300], wR: [40, -420] });
  }
  if (loc === "side") {
    const scared = t > S(1) ? 1 : 0;
    nuance([-1.2, 0, -2.9], false, scared ? { wL: [-160, -1150], wR: [140, -1180], head: -8, mouth: 1 } : { wR: [110 + sw * 30, -600], wL: [60 + sw * 30, -480], itemR: <Mop len={384} t={t} />, head: 8, guilty: 0.5 }, scared * 0.4);
    dima([1.25, 0, -3.6], true, { look: t > S(2) ? 0.4 : 0.1, head: t > S(2) ? 4 : 0 });
  }
  if (loc === "top") {
    const onLid = t > S(3) && t < S(4) - 0.6;
    dima([0.6, 0, -2.9], true, { wR: onLid ? [150, -420] : [62, -300], look: 0.4, head: 6 });
    nuance([-1.3, 0, -2.2], false, { wL: [-150, -1200], wR: [130, -1220], head: -6, mouth: t > S(4) && t < E(4) ? 1 : 0 }, t > S(4) - 0.5 ? 0.6 : 0.2);
  }
  if (loc === "drag") {
    const pull = t > S(6) ? Math.sin((t - S(6)) * 9) * 18 : 0;
    otm([-1.25, 0, -4.1], false, { wL: [150 + pull, -560], wR: [190 + pull, -600], lean: t > S(6) && t < S(8) ? -8 : 0, head: t > S(8) ? 10 : -4 });
    dima([1.35, 0, -2.4], true, { look: 0.3, head: t > S(7) ? 4 : 0 });
  }
  if (loc === "palm" || loc === "midnight") {
    const mid = loc === "midnight";
    nuance([-1.35, 0, -2.6], false, mid && t > S(22) ? { wL: [-170, -1150], wR: [160, -1170], head: -8, mouth: 1 } : { head: 6, guilty: 0.6 }, mid ? 0.5 : 0.1);
    dima([1.15, 0, -3.0], true, { look: mid ? 0.5 : 0.3, head: 2 });
  }
  if (loc === "grill") {
    dima([-5.9, 0, -8.2], false, { look: -0.4, head: -2, wR: [120, -380] });
  }
  if (loc === "pa") {
    put([INFO[0] + 0.2, 0, INFO[2] + 0.7], (x, y, kk) => (
      <Demon kind="mama" x={x} y={y} s={kk * UNIT.mama} t={t} pose={{ wR: [80, -1010], itemR: <g><rect x={-6} y={-60} width={12} height={60} fill="#222" /><circle cx={0} cy={-66} r={14} fill="#555" stroke="#1d1a1c" strokeWidth={3} /></g>, wL: [70, -620], head: -6 } as never} amp={A("mama")} ph={2.1} />
    ));
    nuance([-0.9, 0, -21.2], false, { head: 8, guilty: 1 }, 0.3);
    dima([0.9, 0, -21.0], true, { look: 0.2 });
  }
  if (loc === "cart") {
    put([0.3, 0, -10.6], (x, y, kk) => <g transform={`translate(${x - 140 * kk * (1 / 300)} ${y}) scale(${kk / 300})`}><Cart /></g>);
    nuance([-0.7, 0, -11.1], false, { head: 12, guilty: 1, wL: [-90, -760], wR: [120, -760] }, 0.85);
  }
  if (loc === "dimaCU") {
    dima([0.6, 0, -9.6], true, { look: -0.15, head: 0 });
  }
  if (loc === "wc") {
    const shramTalk = A("shram") > 0.02;
    put([WC[0], 0.0, WC[2] - 0.55], (x, y, kk) => (
      <Human kind="shram" x={x} y={y} s={kk * UNIT.shram} t={t} flip sit={1} pose={{ wL: shramTalk ? [70, -560] : [90, -300], wR: [120, -300], lid: 0.7, look: 0.1, head: shramTalk ? -4 : 6 } as never} amp={A("shram")} />
    ));
    dima([WC[0] + 1.25, 0, WC[2] + 1.9], true, { look: t > S(17) && t < E(17) ? -0.5 : 0.3, head: 0 });
    otm([WC[0] - 1.3, 0, WC[2] + 1.6], false, { head: 4, wL: [-170, -430], wR: [150, -470] });
  }
  if (loc === "outro") {
    dima([0.9, 0, -3], true, { look: -0.05, head: 0, wR: [70, -330] });
  }

  /* ── субтитры: по 1–3 слова, ключевые жёлтым ── */
  const sub = (() => {
    if (now < 0) return null;
    const l = VOL[now];
    const words = l.text.split(/\s+/);
    const chunks: string[][] = [];
    words.forEach((w) => {
      const c = chunks[chunks.length - 1];
      if (c && c.length < 3 && (c.join(" ") + " " + w).length <= 16) c.push(w);
      else chunks.push([w]);
    });
    const j = Math.min(chunks.length - 1, Math.max(0, Math.floor(((t - START[now]) / l.dur) * chunks.length)));
    return { words: chunks[j], who: l.who };
  })();

  /* ── часы и плашки ── */
  const clockMin = t < S(21) - 1 ? 22 * 60 + 14 + Math.floor((t / (S(21) - 1)) * 100) : t < S(25) ? 23 * 60 + 58 : 24 * 60;
  const hh = Math.floor(clockMin / 60) % 24;
  const mm = clockMin % 60;
  const day2 = t > END_VO + 0.3;
  const fade = ei(t, END_VO + 0.2, END_VO + 0.9);
  const phone = loc === "phone" || loc === "phone2";
  const ring = phone ? Math.sin(t * 40) * 4 * (1 - ei(t, sh.at + 0.5, sh.at + 0.9)) : 0;

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={W} height={H} dpr={1} gl={{ antialias: true, preserveDrawingBuffer: true }}>
        <World3D cam={cam} t={t} lampsOff={lampsOff} frost={frost} flicker={flicker} />
      </ThreeCanvas>
      <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
        <defs>
          <filter id="e4glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation={6} /></filter>
        </defs>
        {/* глаза Снегурочки под стеклом крышки */}
        {eyesK > 0 && lid.z > 0.3 && (
          <g transform={`translate(${lid.x} ${lid.y - lid.k * 0.02})`} opacity={(sh.loc === "midnight" ? 1 : 0.9) * (sh.loc === "drag" && t > S(8) ? 1 : 1)}>
            <ellipse cx={0} cy={lid.k * 0.02} rx={lid.k * 0.42 * eyeBig} ry={lid.k * 0.12 * eyeBig} fill="#0b1d2c" opacity={0.75} />
            {[-1, 1].map((d) => (
              <g key={d} transform={`rotate(${d * -12} ${d * lid.k * 0.17} 0)`}>
                <ellipse cx={d * lid.k * 0.17} cy={0} rx={lid.k * 0.15 * eyeBig} ry={lid.k * 0.06 * eyeBig * blink} fill="#8fe6ff" filter="url(#e4glow)" />
                <ellipse cx={d * lid.k * 0.17} cy={0} rx={lid.k * 0.1 * eyeBig} ry={lid.k * 0.038 * eyeBig * blink} fill="#f2fdff" />
                <ellipse cx={d * lid.k * 0.17} cy={0} rx={lid.k * 0.012 * eyeBig} ry={lid.k * 0.034 * eyeBig * blink} fill="#0b1d2c" />
              </g>
            ))}
          </g>
        )}
        {/* ледяная рука Снегурочки (без когтей: длинные тонкие пальцы со скруглёнными кончиками) */}
        {iceHand && iceHand.up > 0.01 && (() => {
          const base = P([F[0] + (sh.loc === "side" ? 0 : 0.1), 0.98, F[2] + (sh.loc === "side" ? 0.15 : 0.2)]);
          const len = base.k * 0.75 * iceHand.up;
          const tipY = base.y - len;
          const sc = base.k * 0.0065;
          return (
            <g>
              <path d={`M${base.x - sc * 11} ${base.y} C${base.x - sc * 13} ${base.y - len * 0.5} ${base.x - sc * 10} ${tipY + sc * 10} ${base.x - sc * 9} ${tipY} L${base.x + sc * 9} ${tipY} C${base.x + sc * 10} ${tipY + sc * 10} ${base.x + sc * 13} ${base.y - len * 0.5} ${base.x + sc * 11} ${base.y} Z`} fill="#bfe6ff" stroke="#1d1a1c" strokeWidth={3} />
              <g transform={`translate(${base.x} ${tipY}) rotate(180) scale(${sc})`}>
                <DemonHand world={180} color="#bfe6ff" grip={!iceHand.open} item={iceHand.tray ? <g><rect x={-34} y={0} width={68} height={40} rx={5} fill="#e9eef0" stroke="#1d1a1c" strokeWidth={3} /><rect x={-26} y={6} width={52} height={28} rx={4} fill="#c0504d" /></g> : undefined} />
              </g>
              <ellipse cx={base.x} cy={base.y} rx={sc * 26} ry={sc * 6} fill="#eaf6ff" opacity={0.8} />
            </g>
          );
        })()}
        {/* герои, дальние первыми */}
        {actors.sort((a, b) => b.z - a.z).map((a, i) => <g key={i}>{a.node}</g>)}
        {/* иней и дыхание в полночь */}
        <ArcticFrostVFX k={sh.loc === "midnight" ? ei(t, S(21) - 0.5, S(21) + 1) : 0} t={t} />
      </svg>

      {/* телефон: Валера Перекуп на вызове */}
      {phone && (
        <div style={{ position: "absolute", left: 300, top: 360, width: 480, height: 820, transform: `rotate(${ring}deg)`, borderRadius: 56, background: "#15181e", border: "10px solid #2b2f38", boxShadow: "0 30px 60px rgba(0,0,0,.6)", overflow: "hidden" }}>
          <svg viewBox="0 0 460 800" width={460} height={800} style={{ position: "absolute", left: 0, top: 0 }}>
            <rect x={0} y={0} width={460} height={800} fill="#2a3a52" />
            <circle cx={230} cy={330} r={170} fill="#344a68" />
            <Human kind="valera" x={230} y={1190} s={1.12} t={t} flip pose={{ wR: [70, -560], wL: [-70, -300], look: 0.2, head: -4 } as never} amp={A("valera")} ph={1.3} />
          </svg>
          <div style={{ position: "absolute", left: 0, right: 0, top: 46, textAlign: "center", fontFamily: MONT, fontWeight: 900, fontSize: 34, color: "#fff" }}>ВАЛЕРА ПЕРЕКУП</div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 92, textAlign: "center", fontFamily: MONT, fontWeight: 700, fontSize: 24, color: "#9fdcff" }}>вызов…</div>
          <div style={{ position: "absolute", left: 70, bottom: 50, width: 96, height: 96, borderRadius: 48, background: "#e63946" }} />
          <div style={{ position: "absolute", right: 70, bottom: 50, width: 96, height: 96, borderRadius: 48, background: "#2ecc71" }} />
        </div>
      )}

      {/* плашка дня и часы — всегда в углу */}
      <div style={{ position: "absolute", right: 40, top: 70, textAlign: "right", fontFamily: MONT, fontWeight: 900, lineHeight: 1.05 }}>
        <div style={{ fontSize: 46, color: "#ffd166", background: "rgba(10,10,14,.78)", padding: "6px 16px", borderRadius: 12, border: "3px solid #ffd166" }}>{day2 ? "ДЕНЬ 2 — ?" : "ДЕНЬ 1"}</div>
        {!day2 && <div style={{ marginTop: 10, fontSize: 40, color: hh === 23 && mm >= 58 ? "#ff6b6b" : "#e8eef5", background: "rgba(10,10,14,.7)", display: "inline-block", padding: "4px 14px", borderRadius: 10 }}>{String(hh).padStart(2, "0")}:{String(mm).padStart(2, "0")}</div>}
      </div>
      {/* название серии в начале */}
      {t < 3 && (
        <div style={{ position: "absolute", left: 40, top: 70, opacity: 1 - ei(t, 2.4, 3), fontFamily: MONT, fontWeight: 900, fontSize: 38, color: "#fff", background: "rgba(10,10,14,.82)", border: "4px solid #ffd166", borderRadius: 14, padding: "8px 18px" }}>НЮАНС · СЕРИЯ 4</div>
      )}
      {/* субтитры */}
      {sub && !day2 && (
        <div style={{ position: "absolute", left: 60, width: 960, top: 1360, display: "flex", flexWrap: "wrap", justifyContent: "center", fontFamily: MONT, fontWeight: 900, fontSize: 70, lineHeight: 1.08, textTransform: "uppercase", WebkitTextStroke: "13px #000", paintOrder: "stroke fill" }}>
          {sub.words.map((w, i) => (
            <span key={i} style={{ color: KEY.test(w.replace(/[«»"!?,.:—…-]/g, "")) ? "#ffd166" : COLORS[sub.who] ?? "#fff", margin: "0 0.22em" }}>{w}</span>
          ))}
        </div>
      )}
      {/* концовка: затемнение, «ДЕНЬ 2», вопрос для комментов */}
      {fade > 0 && <AbsoluteFill style={{ background: `rgba(0,0,0,${0.94 * fade})` }} />}
      {day2 && (
        <div style={{ position: "absolute", left: 60, width: 960, top: 760, textAlign: "center", fontFamily: MONT, fontWeight: 900, opacity: fade }}>
          <div style={{ fontSize: 96, color: "#ffd166" }}>ДЕНЬ 2</div>
          <div style={{ marginTop: 30, fontSize: 50, color: "#fff", lineHeight: 1.15 }}>Снегурочка или Валера — кто страшнее?</div>
          <div style={{ marginTop: 18, fontSize: 64, color: "#9fdcff" }}>1 или 2?</div>
        </div>
      )}
      <AbsoluteFill style={{ background: "radial-gradient(85% 70% at 50% 45%, rgba(0,0,0,0) 62%, rgba(0,0,0,.45) 100%)", pointerEvents: "none" }} />

      {/* звук: голоса 0 dB; фон зала ~−19 dB под голосом; эффекты с дакингом */}
      <Audio src={staticFile("audio/ep4/sfx_amb.mp3")} loop volume={0.11} />
      {([
        ["freezer", S(1) - 0.3],
        ["knock", S(4) - 0.55],
        ["scrape", S(6) + 0.3],
        ["phone", S(10) - 0.7],
        ["chicken", S(12) - 0.3],
        ["pa", S(13) - 0.55],
        ["toilet", S(16) - 0.85],
        ["frost", S(21) - 0.9],
        ["phone", S(24) - 0.6],
        ["sting", END_VO + 0.25],
      ] as [string, number][]).map(([n, at], i) => (
        <Sequence key={`${n}${i}`} from={Math.max(0, Math.round(at * 30))} layout="none">
          <Audio src={staticFile(`audio/ep4/sfx_${n}.mp3`)} volume={(fr) => (talking(fr / 30 + at) ? 0.35 : 0.7)} />
        </Sequence>
      ))}
      {SHOTS.filter((s) => s.jolt).map((s, i) => (
        <Sequence key={`wh${i}`} from={Math.max(0, Math.round((s.at - 0.05) * 30))} durationInFrames={15} layout="none">
          <Audio src={staticFile("audio/ep4/layers/swish.mp3")} volume={0.18} />
        </Sequence>
      ))}
      {VOL.map((l, i) => (
        <Sequence key={l.id} from={Math.round(START[i] * 30)} layout="none">
          <Audio src={staticFile(`audio/ep4/${l.id}.mp3`)} volume={1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

