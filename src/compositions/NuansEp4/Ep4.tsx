import React from "react";
import { AbsoluteFill, Easing, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { MONT } from "../../pelmeni/kit";
import { Demon, DemonHand, Human, type P2 } from "../NuansEp3/body";
import { Cart, Mop } from "../NuansEp3/props";
import { Otmorozok } from "./Otm";
import { ArcticFrostVFX } from "../NuansEp3/vfx";
import { Aisle2D, BACK, Checkout2D, EYES, FLOOR, Grill2D, Info2D, InfoDesk, SnowFreezer, WC2D } from "./Scenes2D";
import VO from "./vo.json";

/* ══ СЕРИЯ 4 «День 1. Смена в гипермаркете» — стиль серии 3: чистый 2D, риг AnatomicalRig2D, пол y=1430, мягкие наезды камеры ══ */
type V = { id: string; who: string; dur: number; text: string; env: number[] };
const VOL = VO as V[];
// пауза ПЕРЕД репликой (с): действия, звуки, переходы
const PRE: Record<number, number> = { 1: 0.25, 4: 0.45, 6: 0.25, 8: 0.05, 10: 0.5, 12: 0.35, 13: 0.4, 14: 0.15, 15: 0.15, 16: 0.6, 21: 0.8, 24: 0.45, 25: 0.3 };
const START: number[] = (() => {
  let t = 0.25;
  return VOL.map((l, i) => {
    t += i === 0 ? 0 : Math.max(PRE[i] ?? 0, VOL[i - 1].who !== l.who ? 0.32 : 0.14);
    const s = t;
    t += l.dur;
    return s;
  });
})();
const END_VO = START[VOL.length - 1] + VOL[VOL.length - 1].dur;
const TAIL = 2.6;
export const EP4_FRAMES = Math.ceil((END_VO + TAIL) * 30);
const S = (i: number) => START[i];
const E = (i: number) => START[i] + VOL[i].dur;

const EIO = Easing.inOut(Easing.cubic);
const ei = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { easing: EIO, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
/** мировая точка → локальные координаты персонажа (стопы в 0,0, +X вперёд) */
const loc = (wx: number, wy: number, X: number, s: number, flip = false): P2 => [((wx - X) / s) * (flip ? -1 : 1), (wy - FLOOR) / s];

/* ── планы: локация + камера (зум, центр) «от» → «до», мягкий наезд easeInOut ── */
type Cam = { z: number; cx: number; cy: number };
type Shot = { at: number; loc: string; from: Cam; to: Cam };
const SHOTS: Shot[] = [
  { at: 0, loc: "hook", from: { z: 1.3, cx: 640, cy: 1160 }, to: { z: 1.2, cx: 620, cy: 1140 } },
  { at: S(1) - 0.3, loc: "side", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.06, cx: 540, cy: 1000 } },
  { at: S(3) - 0.15, loc: "top", from: { z: 1.3, cx: 610, cy: 1170 }, to: { z: 1.42, cx: 600, cy: 1170 } },
  { at: S(6) - 0.3, loc: "drag", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.08, cx: 520, cy: 1010 } },
  { at: S(10) - 0.7, loc: "phone", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.04, cx: 540, cy: 960 } },
  { at: S(11) - 0.15, loc: "palm", from: { z: 1.08, cx: 560, cy: 1060 }, to: { z: 1.16, cx: 560, cy: 1080 } },
  { at: S(12) - 0.45, loc: "grill", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.08, cx: 580, cy: 1000 } },
  { at: S(13) - 0.55, loc: "pa", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.12, cx: 540, cy: 1000 } },
  { at: S(14) - 0.25, loc: "cart", from: { z: 1.12, cx: 560, cy: 1130 }, to: { z: 1.2, cx: 560, cy: 1140 } },
  { at: S(15) - 0.2, loc: "dimaCU", from: { z: 1.5, cx: 540, cy: 1080 }, to: { z: 1.58, cx: 540, cy: 1070 } },
  { at: S(16) - 0.9, loc: "wc", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.06, cx: 560, cy: 990 } },
  { at: S(21) - 1.0, loc: "midnight", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.2, cx: 540, cy: 1060 } },
  { at: S(24) - 0.6, loc: "phone2", from: { z: 1.0, cx: 540, cy: 960 }, to: { z: 1.04, cx: 540, cy: 960 } },
  { at: S(25) - 0.35, loc: "outro", from: { z: 1.3, cx: 700, cy: 1140 }, to: { z: 1.4, cx: 720, cy: 1120 } },
];

/** где голова говорящего на каждом плане (мировые координаты) — цель мини-наезда */
const SPK: Record<string, Record<string, [number, number]>> = {
  hook: { dima: [820, 815] },
  side: { nuance: [200, 642], dima: [880, 815] },
  top: { dima: [800, 815], nuance: [300, 642] },
  drag: { otm: [270, 781], dima: [880, 815] },
  palm: { dima: [880, 815], nuance: [210, 642] },
  grill: { dima: [940, 815] },
  pa: { mama: [540, 706] },
  cart: { nuance: [600, 642] },
  dimaCU: { dima: [540, 815] },
  wc: { shram: [720, 944], otm: [240, 781], dima: [420, 815] },
  midnight: { snow: [540, 1192], nuance: [210, 642], dima: [880, 815] },
  outro: { dima: [800, 815] },
};
/** крики/угрозы — полная ярость */
const RAGE = new Set([6, 13, 16, 21]);
/** ключевые позы рук на репликах (локальные координаты рига), смена за 15 кадров */
type G2 = { wL?: P2; wR?: P2 };
/* правило рук фронтального рига: сгибается только «внешняя» рука (wL — локоть уходит наружу), передняя (wR) — почти прямая или висит.
   Так предплечье никогда не ложится поперёк живота и рука не выглядит растущей с чужого бока. */
const H: Record<string, G2> = { palm: { wL: [-150, -430] }, shrug: { wL: [-150, -440], wR: [200, -360] }, point: { wR: [300, -470] }, cross: { wL: [-110, -350] }, hip: { wL: [-110, -350] } };
const NG: Record<string, G2> = { cover: { wL: [-60, -1250], wR: [150, -1560] }, shrug: { wL: [-260, -800], wR: [560, -700] } };
const OG: Record<string, G2> = { fist: { wR: [150, -1110] }, point: { wR: [440, -700] }, hip: { wL: [-150, -460], wR: [130, -410] } };
const SG: Record<string, G2> = { point: { wL: [-160, -600] }, palm: { wR: [220, -420] } };
const GEST: Record<number, G2> = { 0: H.palm, 1: NG.cover, 2: H.shrug, 3: H.point, 4: NG.cover, 5: H.cross, 6: OG.fist, 7: H.palm, 8: OG.point, 9: H.cross, 11: H.shrug, 12: H.palm, 14: NG.shrug, 15: H.hip, 16: SG.point, 17: H.palm, 18: OG.hip, 19: SG.palm, 20: H.point, 22: NG.cover, 23: H.palm, 25: H.point };
const mix2 = (a: P2, b: P2, k: number): P2 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
const MAT = /(хул|хуй|хуе|ёб|еб[аи]|бля|сук|пизд|нахуй|охуен)/i;
const KEY = /^(морозилк|смен|график|совест|гаранти|покойник|пельмен|курица|гриль|шрам|туалет|полночь|запомн|списк|отзыв|звёзд|торт|ультиматум)/i;
const COLORS: Record<string, string> = { dima: "#ffffff", valera: "#33b5ff", otm: "#9fdcff", nuance: "#ffb347", mama: "#ff7ab8", shram: "#c9e07a", snow: "#bfe6ff" };
const DS = 0.92;
const NS = 0.7;
const OS = 0.75;
const MS = 0.68;
const CS = 0.4; // массовка на заднем ряду

const NUANCE_VEST = (
  <g>
    <path d="M-100 -960 L-50 -980 L-40 -600 L-110 -580 Z M100 -960 L50 -980 L40 -600 L110 -580 Z" fill="#ff8c1a" stroke="#1d1a1c" strokeWidth={3} />
    <path d="M-106 -700 L-46 -712 M106 -700 L46 -712" stroke="#e8e8e8" strokeWidth={10} />
  </g>
);
const MIC = (
  <g>
    <rect x={-6} y={-60} width={12} height={60} fill="#222" />
    <circle cx={0} cy={-66} r={14} fill="#555" stroke="#1d1a1c" strokeWidth={3} />
  </g>
);

const shotIdx = (t: number) => {
  let si = 0;
  while (si < SHOTS.length - 1 && t >= SHOTS[si + 1].at) si++;
  return si;
};
/** склейка: мягкий cross-dissolve 9 кадров (новый план проявляется поверх старого) */
const DIS = 0.3;
export const NuansEp4 = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const si = shotIdx(t);
  const mixK = si > 0 && t - SHOTS[si].at < DIS ? ei(t, SHOTS[si].at, SHOTS[si].at + DIS) : 1;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {mixK < 1 && (
        <AbsoluteFill>
          <Scene f={f} si={si - 1} part="world" />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ opacity: mixK }}>
        <Scene f={f} si={si} part="world" />
      </AbsoluteFill>
      <Scene f={f} si={si} part="ui" />
    </AbsoluteFill>
  );
};

const Scene = ({ f, si, part }: { f: number; si: number; part: "world" | "ui" }) => {
  const t = f / 30;
  const sh = SHOTS[si];
  const tEnd = si < SHOTS.length - 1 ? SHOTS[si + 1].at : END_VO + TAIL;
  const k = ei(t, sh.at, tEnd);
  /* ActiveSpeakerCamera: на реплике камера за 12 кадров переводится на говорящего (pan+zoom), затем наезд 1.28→1.38 за 0.5 с;
     голова говорящего — на 40% высоты кадра (зона 32–50%), рога Нюанса не режутся */
  type CamT = { z: number; cx: number; cy: number };
  const base = (): CamT => ({ z: sh.from.z + (sh.to.z - sh.from.z) * k, cx: sh.from.cx + (sh.to.cx - sh.from.cx) * k, cy: sh.from.cy + (sh.to.cy - sh.from.cy) * k });
  const HEAD_Y = 0.4 * 1920;
  const keys: number[] = [];
  VOL.forEach((l, i) => {
    if (SPK[sh.loc]?.[l.who] && START[i] >= sh.at - 0.3 && START[i] < tEnd) keys.push(i);
  });
  const keyAt = (i: number) => Math.max(sh.at, START[i] - 0.15);
  const camOf = (i: number): CamT => {
    const [hx, hy] = SPK[sh.loc][VOL[i].who];
    const zz = 1.28 + 0.1 * ei(t, START[i], START[i] + 0.5);
    return { z: zz, cx: hx, cy: hy + (960 - HEAD_Y) / zz };
  };
  let kj = -1;
  keys.forEach((i, j) => {
    if (t >= keyAt(i)) kj = j;
  });
  let cam = base();
  if (kj >= 0) {
    const cur = camOf(keys[kj]);
    const prev = kj > 0 ? camOf(keys[kj - 1]) : base();
    const m = ei(t, keyAt(keys[kj]), keyAt(keys[kj]) + 0.4);
    cam = { z: prev.z + (cur.z - prev.z) * m, cx: prev.cx + (cur.cx - prev.cx) * m, cy: prev.cy + (cur.cy - prev.cy) * m };
  }
  const z = cam.z;
  const cx = Math.min(1080 - 540 / z, Math.max(540 / z, cam.cx));
  const cy = Math.min(1920 - 960 / z, Math.max(960 / z, cam.cy));
  const shakeOf = (at: number, dur = 0.5) => (t >= at && t < at + dur ? 9 * (1 - (t - at) / dur) : 0);
  const shk = shakeOf(S(4) - 0.55, 0.8) + shakeOf(S(6) + 0.4, 1.4) * 0.6 + shakeOf(S(8), 0.4) + shakeOf(END_VO + 0.25, 0.6);
  const shx = shk * Math.sin(f * 7.3);
  const shy = shk * Math.cos(f * 5.1);
  const layer = (depth: number) => `translate(${540 + shx * depth} ${960 + shy * depth}) scale(${z}) translate(${-(540 + (cx - 540) * depth)} ${-(960 + (cy - 960) * depth)})`;
  const L = sh.loc;

  /* ── голос: огибающая для губ ── */
  const amp: Record<string, number> = {};
  VOL.forEach((l, i) => {
    if (t >= START[i] && t < START[i] + l.dur) amp[l.who] = l.env[Math.floor((t - START[i]) * 30)] ?? 0;
  });
  const A = (w: string) => amp[w] ?? 0;
  const talking = (tt: number) => VOL.some((l, i) => tt > START[i] - 0.05 && tt < START[i] + l.dur + 0.05);
  const now = VOL.findIndex((l, i) => t >= START[i] - 0.05 && t < START[i] + l.dur + 0.15);

  /* ── состояние ── */
  const aisle = ["hook", "side", "top", "drag", "palm", "cart", "dimaCU", "midnight", "outro"].includes(L);
  const freezerOn = ["hook", "side", "top", "drag", "palm", "midnight", "outro"].includes(L);
  const lampsOff = L === "midnight" ? ei(t, S(21) - 0.9, S(21) - 0.3) : 0;
  const frost = L === "midnight" ? 0.5 + 0.5 * ei(t, S(21), E(21)) : L === "side" || L === "top" ? 0.4 : 0.25;
  const knock = t > S(4) - 0.55 && t < S(4) + 0.2 ? Math.abs(Math.sin((t - S(4) + 0.55) * 13)) : 0;
  const dragShake = L === "drag" && t > S(6) && t < S(8) ? 1 : 0;

  /* ── МАССОВКА: задний ряд, ходят вдоль ларей (профиль), покупатели тянутся к товару ── */
  const crowdOn = (aisle || L === "pa" || L === "phone" || L === "phone2") && L !== "midnight";
  const tri = (x: number) => {
    const m = ((x % 2) + 2) % 2;
    return m < 1 ? m : 2 - m;
  };
  const crowd: React.ReactNode[] = [];
  const walker = (kind: "guard" | "shopperW" | "shopperM" | "rich", x0: number, x1: number, v: number, ph: number, item?: React.ReactNode) => {
    const u = (t * v) / (x1 - x0) + ph;
    const x = x0 + (x1 - x0) * tri(u);
    const back = (((u % 2) + 2) % 2) >= 1;
    const g = ((t * v) / 70) * Math.PI;
    const pose = {
      aL: [-4 + 58 * Math.sin(g), -26 - 38 * Math.max(0, Math.cos(g))] as P2,
      aR: [4 - 58 * Math.sin(g), -26 - 38 * Math.max(0, -Math.cos(g))] as P2,
      wL: (item ? [96, -330] : [-40 - 50 * Math.sin(g), -300]) as P2,
      wR: (item ? [100, -326] : [40 + 50 * Math.sin(g), -300]) as P2,
      itemR: item,
      head: 2 * Math.sin(g * 0.5) - 8 * matNow,
      shock: matNow,
    };
    crowd.push(<Human key={`w${crowd.length}`} kind={kind} x={x} y={BACK} s={CS} t={t} flip={back} pose={pose} ph={ph * 3} />);
  };
  /* мат в эфире → массовка в шоке: замирает, глаза-блюдца, рот «О», голова к героям */
  const matNow = (() => {
    let v = 0;
    VOL.forEach((l, i) => {
      if (!MAT.test(l.text)) return;
      v = Math.max(v, ei(t, START[i] + 0.3, START[i] + 0.6) * (1 - ei(t, START[i] + l.dur + 0.4, START[i] + l.dur + 1.0)));
    });
    return v;
  })();
  const browser = (kind: "shopperW" | "shopperM" | "rich", x: number, flip: boolean, ph: number) => {
    const c = (t * 0.45 + ph) % 1;
    const reach = c < 0.25 ? Math.sin((c / 0.25) * Math.PI) : 0;
    const look = Math.sin(t * 0.9 + ph * 5);
    crowd.push(<Human key={`b${crowd.length}`} kind={kind} x={x} y={BACK} s={CS} t={t} flip={flip} pose={{ wR: matNow > 0.3 ? [72, -300] : [72 + 200 * reach, -300 - 120 * reach], wL: matNow > 0.3 ? [-140, -520] : [-60, -300], head: matNow > 0.3 ? -10 : 6 * look + 10 * reach, look: 0.4 * look, aL: [-30 + 6 * Math.sin(t * 0.7 + ph), -26], aR: [30, -26], shock: matNow }} ph={ph * 2} />);
  };
  if (crowdOn) {
    browser("shopperW", 120, false, 0.1);
    browser("rich", 960, true, 0.8);
    walker("shopperM", 200, 880, 60, 0.3, <g transform="translate(-10 0) scale(0.45)"><Cart /></g>);
    browser("shopperM", 700, false, 0.55);
    walker("shopperW", 120, 1000, 38, 0.15);
    walker("guard", 60, 1020, 45, 0.65);
  }

  /* ── ледяная рука Снегурочки из-под крышки (без когтей) ── */
  const iceHand = L === "side" ? { up: ei(t, S(1) - 0.3, S(1) + 0.3) * (1 - ei(t, E(2) - 0.2, E(2) + 0.3)), open: false, tray: true } : L === "palm" ? { up: ei(t, S(11) - 0.1, S(11) + 0.5), open: true, tray: false } : null;
  const eyeBig = L === "midnight" ? 1 + 0.6 * ei(t, S(21), E(21)) : 1;
  const blink = t % 3.4 < 0.12 ? 0.15 : 1;

  /* ── герои по планам (позы меняются на словах) ── */
  const heroes: React.ReactNode[] = [];
  /* гнев: раздражение на мат (start..end+0.35) и полная ярость на криках */
  const env = (i: number) => ei(t, START[i] - 0.08, START[i] + 0.2) * (1 - ei(t, START[i] + VOL[i].dur + 0.15, START[i] + VOL[i].dur + 0.35));
  const angerOf = (who: string) => {
    let irr = 0;
    let rage = 0;
    VOL.forEach((l, i) => {
      if (l.who !== who) return;
      if (RAGE.has(i)) rage = Math.max(rage, env(i));
      else if (MAT.test(l.text)) irr = Math.max(irr, env(i));
    });
    return { irr, rage };
  };
  const pulse = 0.8 + 0.2 * Math.sin(t * 8);
  /** контровый отблеск: мат — мягкий красный, ярость — пульсирующая алая аура, ореол и дрожь корпуса */
  const glow = (who: string, key: string, x: number, headY: number, node: (tr: number) => React.ReactNode) => {
    const a = angerOf(who);
    const fl = a.rage > 0.02 ? `drop-shadow(0 0 ${28 * pulse}px rgba(239,68,68,${(0.95 * a.rage).toFixed(3)}))` : a.irr > 0.02 ? `drop-shadow(0 0 14px rgba(239,68,68,${(0.55 * a.irr).toFixed(3)}))` : undefined;
    return (
      <g key={key} style={fl ? { filter: fl } : undefined}>
        {a.rage > 0.02 && <ellipse cx={x} cy={headY + 200} rx={300} ry={520} fill="url(#e4rage)" opacity={a.rage * pulse} />}
        {node(a.rage)}
      </g>
    );
  };
  const trem = (r: number) => (r > 0.02 ? 2.5 * r * Math.sin(t * 61) : 0);
  /** ключевые позы рук: плавный переход 15 кадров (easeInOut), внутри позы — только медленное дыхание */
  type PZ = Record<string, unknown> & { wL?: P2; wR?: P2; head?: number };
  const posed = (who: string, b: PZ, lock: ("wL" | "wR")[] = []): PZ => {
    const p: PZ = { ...b };
    VOL.forEach((l, i) => {
      if (l.who !== who || !GEST[i]) return;
      const g = ei(t, START[i] - 0.1, START[i] + 0.4) * (1 - ei(t, START[i] + l.dur + 0.2, START[i] + l.dur + 0.7));
      if (g <= 0) return;
      (["wL", "wR"] as const).forEach((kk) => {
        const tg = GEST[i][kk];
        const bb = p[kk];
        if (!tg || !bb || lock.includes(kk)) return;
        p[kk] = mix2(bb, tg, g);
      });
    });
    p.head = (b.head ?? 0) + 1.5 * Math.sin(t * 1.6);
    return p;
  };
  const legs = (g: number) => ({ aL: [-4 + 58 * Math.sin(g), -26 - 38 * Math.max(0, Math.cos(g))] as P2, aR: [4 - 58 * Math.sin(g), -26 - 38 * Math.max(0, -Math.cos(g))] as P2 });
  const dima = (x: number, flip: boolean, pose: Record<string, unknown> = {}, lock: ("wL" | "wR")[] = []) =>
    heroes.push(glow("dima", `d${heroes.length}`, x, 815, (r) => <Human kind="dima" x={x + trem(r)} y={FLOOR} s={DS} t={t} flip={flip} pose={posed("dima", { wL: [-62, -300], wR: [62, -300], lid: 0.36, look: 0.2, ...pose } as PZ, lock) as never} amp={A("dima")} anger={angerOf("dima")} />));
  const NREST: PZ = { wL: [-126, -434], wR: [126, -434] };
  const nuance = (x: number, flip: boolean, pose: Record<string, unknown> = {}, cower = 0) =>
    heroes.push(glow("nuance", `n${heroes.length}`, x, 642, (r) => <Demon kind="nuance" x={x + trem(r)} y={FLOOR} s={NS} t={t} flip={flip} pose={posed("nuance", { ...NREST, ...pose } as PZ) as never} amp={A("nuance")} cower={cower} ph={0.7} extra={NUANCE_VEST} anger={angerOf("nuance")} />));
  const otm = (x: number, flip: boolean, pose: Record<string, unknown> = {}, lock: ("wL" | "wR")[] = []) =>
    heroes.push(glow("otm", `o${heroes.length}`, x, 781, (r) => <Otmorozok x={x} y={FLOOR} s={OS} t={t} flip={flip} pose={posed("otm", { wL: [-122, -420], wR: [122, -420], ...pose } as PZ, lock) as never} amp={A("otm")} anger={angerOf("otm")} tremble={r} />));

  if (L === "hook") {
    const w = ei(t, 0, 1.5);
    dima(1180 - 360 * w, true, { look: t > 2.4 ? -0.2 : 0.25, head: 2, ...(w < 1 ? legs(t * 7) : {}) });
  }
  if (L === "side") {
    const sc = ei(t, S(1) - 0.3, S(1) + 0.2);
    nuance(200, false, { wL: mix2([60, -480], [-160, -1150], sc), wR: mix2([110, -600], [150, -1560], sc), itemR: sc < 0.5 ? <Mop len={384} t={t} /> : undefined, head: 8 - 16 * sc, guilty: 0.5 * (1 - sc), mouth: sc > 0.5 ? 1 : 0 }, 0.4 * sc);
    dima(880, true, { look: 0.1 + 0.3 * ei(t, S(2) - 0.3, S(2) + 0.2), head: 4 * ei(t, S(2) - 0.3, S(2) + 0.2) });
  }
  if (L === "top") {
    const lid = ei(t, S(3) - 0.2, S(3) + 0.3) * (1 - ei(t, S(4) - 0.9, S(4) - 0.4));
    dima(800, true, { wR: mix2([62, -300], loc(660, 1185, 800, DS, true), lid), look: 0.4, head: 6 }, lid > 0.02 ? ["wR"] : []);
    nuance(300, false, { wL: [-150, -1200], wR: [150, -1560], head: -6, mouth: t > S(4) && t < E(4) ? 1 : 0 }, 0.2 + 0.4 * ei(t, S(4) - 0.7, S(4) - 0.3));
  }
  if (L === "drag") {
    const pull = t > S(6) && t < S(8) ? Math.sin((t - S(6)) * 4) * 10 : 0;
    const run = ei(t, S(6) - 0.3, S(6) + 0.35);
    const ox = -180 + 450 * run;
    const edge = loc(378 + pull, 1300, ox, OS);
    otm(ox, false, { wL: edge, wR: [edge[0] + 10, edge[1] - 30], lean: -6 * ei(t, S(6), S(6) + 0.4) * (1 - ei(t, S(8), S(8) + 0.4)), head: -4 + 14 * ei(t, S(8) - 0.2, S(8) + 0.3), ...(run < 1 ? legs(t * 9) : {}) }, ["wL"]);
    dima(880, true, { look: 0.3, head: 4 * ei(t, S(7) - 0.3, S(7) + 0.2) });
  }
  if (L === "palm" || L === "midnight") {
    const mid = L === "midnight";
    const sc = mid ? ei(t, S(22) - 0.3, S(22) + 0.2) : 0;
    nuance(210, false, { wL: mix2([-126, -434], [-170, -1150], sc), wR: mix2([126, -434], [170, -1560], sc), head: 6 - 14 * sc, guilty: 0.6 * (1 - sc), mouth: sc > 0.5 ? 1 : 0 }, mid ? 0.5 : 0.1);
    dima(880, true, { look: mid ? 0.5 : 0.3, head: 2 });
  }
  if (L === "grill") dima(940, true, { look: 0.4, head: -2, wR: [150, -330] });
  if (L === "cart") nuance(600, false, { head: 12, guilty: 1, wL: [-200, -760] }, 0.85);
  if (L === "dimaCU") dima(540, true, { look: -0.15 });
  if (L === "wc") {
    heroes.push(glow("shram", "shram", 720, 944, (r) => <Human kind="shram" x={720 + trem(r)} y={FLOOR} s={DS} t={t} flip sit={1} pose={posed("shram", { wL: [-40, -250], wR: [160, -260], lid: 0.6, look: 0.1, head: 4 }) as never} amp={A("shram")} anger={angerOf("shram")} />));
    otm(240, false, { head: 4, wL: [-150, -460], wR: [130, -410] });
    dima(420, false, { look: 0.3 - 0.8 * ei(t, S(17) - 0.2, S(17) + 0.3) * (1 - ei(t, E(17), E(17) + 0.4)) });
  }
  if (L === "outro") dima(800, true, { look: -0.05, wR: [70, -330] });
  /* Морозилка в полночь: глаза наливаются алым */
  const snowRage = env(21);
  const rageAny = Math.max(...[...RAGE].map((i) => env(i)));

  /* ── субтитры: по 1–3 слова (≤13 символов), ключевые жёлтым ── */
  const sub = (() => {
    if (now < 0) return null;
    const l = VOL[now];
    const chunks: string[][] = [];
    l.text.split(/\s+/).forEach((w) => {
      const c = chunks[chunks.length - 1];
      if (c && c.length < 3 && (c.join(" ") + " " + w).length <= 13) c.push(w);
      else chunks.push([w]);
    });
    const j = Math.min(chunks.length - 1, Math.max(0, Math.floor(((t - START[now]) / l.dur) * chunks.length)));
    return { words: chunks[j], who: l.who };
  })();

  /* ── часы, плашки, телефон ── */
  const clockMin = t < S(21) - 1 ? 22 * 60 + 14 + Math.floor((t / (S(21) - 1)) * 100) : t < S(25) ? 23 * 60 + 58 : 24 * 60;
  const hh = Math.floor(clockMin / 60) % 24;
  const mm = clockMin % 60;
  const day2 = t > END_VO + 0.3;
  const fade = ei(t, END_VO + 0.2, END_VO + 0.9);
  const phone = L === "phone" || L === "phone2";
  const ring = phone ? Math.sin(t * 40) * 4 * (1 - ei(t, sh.at + 0.5, sh.at + 0.9)) : 0;

  const world = (
    <>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <defs>
          <filter id="e4glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation={6} /></filter>
          <radialGradient id="e4rage">
            <stop offset="0" stopColor="#ff2a2a" stopOpacity={0.55} />
            <stop offset="1" stopColor="#ff2a2a" stopOpacity={0} />
          </radialGradient>
        </defs>
        {/* задник (параллакс 0.85) */}
        <g transform={layer(0.85)}>
          {aisle && <Aisle2D t={t} lampsOff={lampsOff} flicker={L === "hook" ? 1 : 0} />}
          {phone && <Checkout2D t={t} />}
          {L === "grill" && <Grill2D t={t} frost={ei(t, S(12) - 0.2, S(12) + 0.4)} />}
          {L === "pa" && <Info2D t={t} />}
          {L === "wc" && <WC2D t={t} />}
        </g>
        {/* массовка заднего ряда (параллакс 0.92) */}
        <g transform={layer(0.92)}>{crowd}</g>
        {/* передний план: морозилка, тележка, мама, герои (параллакс 1.0) */}
        <g transform={layer(1)}>
          {freezerOn && (
            <g style={snowRage > 0.02 ? { filter: `drop-shadow(0 0 ${28 * pulse}px rgba(239,68,68,${(0.95 * snowRage).toFixed(3)}))` } : undefined}>
              <SnowFreezer t={t} frost={frost} lift={knock} shake={dragShake} />
              {/* тёмный силуэт и глаза Снегурочки под стеклом */}
              <g transform={`translate(${EYES[0]} ${EYES[1] - knock * 14})`}>
                <ellipse cx={0} cy={4} rx={120 * eyeBig} ry={22 * eyeBig} fill="#0b1d2c" opacity={0.7} />
                {[-1, 1].map((d) => (
                  <g key={d} transform={`rotate(${d * -12} ${d * 46} 0)`}>
                    <ellipse cx={d * 46} cy={0} rx={34 * eyeBig} ry={12 * eyeBig * blink} fill={snowRage > 0.4 ? "#ff3030" : "#8fe6ff"} filter="url(#e4glow)" />
                    <ellipse cx={d * 46} cy={0} rx={24 * eyeBig} ry={8 * eyeBig * blink} fill={snowRage > 0.4 ? "#ffd6d6" : "#f2fdff"} />
                    <ellipse cx={d * 46} cy={0} rx={3.5 * eyeBig} ry={7.5 * eyeBig * blink} fill="#0b1d2c" />
                  </g>
                ))}
              </g>
            </g>
          )}
          {iceHand && iceHand.up > 0.01 && (() => {
            const len = 300 * iceHand.up;
            const bx = 560;
            const by = 1195;
            const tipY = by - len;
            return (
              <g>
                <path d={`M${bx - 20} ${by} C${bx - 24} ${by - len * 0.5} ${bx - 18} ${tipY + 16} ${bx - 15} ${tipY} L${bx + 15} ${tipY} C${bx + 18} ${tipY + 16} ${bx + 24} ${by - len * 0.5} ${bx + 20} ${by} Z`} fill="#bfe6ff" stroke="#1d1a1c" strokeWidth={3} />
                <g transform={`translate(${bx} ${tipY}) rotate(180) scale(1.7)`}>
                  <DemonHand world={180} color="#bfe6ff" grip={!iceHand.open} item={iceHand.tray ? <g><rect x={-34} y={0} width={68} height={40} rx={5} fill="#e9eef0" stroke="#1d1a1c" strokeWidth={3} /><rect x={-26} y={6} width={52} height={28} rx={4} fill="#c0504d" /></g> : undefined} />
                </g>
                <ellipse cx={bx} cy={by} rx={46} ry={10} fill="#eaf6ff" opacity={0.8} />
              </g>
            );
          })()}
          {L === "pa" && glow("mama", "mama", 540, 706, (r) => <Demon kind="mama" x={540 + trem(r)} y={FLOOR} s={MS} t={t} pose={{ wL: [-230, -470], itemL: MIC, wR: [126, -420], head: -6 + 1.5 * Math.sin(t * 1.6) } as never} amp={A("mama")} ph={2.1} anger={angerOf("mama")} />)}
          {L === "pa" && <InfoDesk />}
          {heroes}
          {L === "cart" && <g transform={`translate(380 ${FLOOR}) scale(1.5)`}><Cart /></g>}
        </g>
        {/* иней в полночь */}
        <ArcticFrostVFX k={L === "midnight" ? ei(t, S(21) - 0.5, S(21) + 1) : 0} t={t} />
      </svg>
      {/* телефон: Валера Перекуп на вызове */}
      {phone && (
        <div style={{ position: "absolute", left: 300, top: 360, width: 480, height: 820, transform: `rotate(${ring}deg)`, borderRadius: 56, background: "#15181e", border: "10px solid #2b2f38", boxShadow: "0 30px 60px rgba(0,0,0,.6)", overflow: "hidden" }}>
          <svg viewBox="0 0 460 800" width={460} height={800} style={{ position: "absolute", left: 0, top: 0 }}>
            <rect x={0} y={0} width={460} height={800} fill="#2a3a52" />
            <circle cx={230} cy={330} r={170} fill="#344a68" />
            <Human kind="valera" x={230} y={1190} s={1.12} t={t} flip pose={{ wL: [-40, -650], wR: [72, -300], look: 0.2, head: -4 }} amp={A("valera")} ph={1.3} />
          </svg>
          <div style={{ position: "absolute", left: 0, right: 0, top: 46, textAlign: "center", fontFamily: MONT, fontWeight: 900, fontSize: 34, color: "#fff" }}>ВАЛЕРА ПЕРЕКУП</div>
          <div style={{ position: "absolute", left: 0, right: 0, top: 92, textAlign: "center", fontFamily: MONT, fontWeight: 700, fontSize: 24, color: "#9fdcff" }}>вызов…</div>
          <div style={{ position: "absolute", left: 70, bottom: 50, width: 96, height: 96, borderRadius: 48, background: "#e63946" }} />
          <div style={{ position: "absolute", right: 70, bottom: 50, width: 96, height: 96, borderRadius: 48, background: "#2ecc71" }} />
        </div>
      )}

    </>
  );
  if (part === "world") return world;

  return (
    <>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        {/* зерно плёнки (меняется каждые 2 кадра) */}
        <filter id="e4grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={Math.floor(f / 2) % 9} /><feColorMatrix type="saturate" values="0" /></filter>
        {/* болотная гамма + зерно */}
        <rect width={1080} height={1920} fill="#7d8a4a" opacity={0.26} style={{ mixBlendMode: "multiply" }} />
        <rect width={1080} height={1920} fill="#0d1a10" opacity={0.12} />
        <rect width={1080} height={1920} filter="url(#e4grain)" opacity={0.2} style={{ mixBlendMode: "overlay" }} />
        {/* VHS: строки развёртки + бегущая полоса трекинга */}
        <pattern id="e4scan" width={4} height={4} patternUnits="userSpaceOnUse"><rect width={4} height={2} fill="#000" opacity={0.18} /></pattern>
        <rect width={1080} height={1920} fill="url(#e4scan)" />
        <rect x={0} y={((t * 260) % 2400) - 240} width={1080} height={26} fill="#e8f0d8" opacity={0.06} />
        <rect x={0} y={((t * 260) % 2400) - 228} width={1080} height={4} fill="#fff" opacity={0.12} />
      </svg>
      {/* плашка дня и часы */}
      <div style={{ position: "absolute", right: 40, top: 70, textAlign: "right", fontFamily: MONT, fontWeight: 900, lineHeight: 1.05 }}>
        <div style={{ fontSize: 46, color: "#ffd166", background: "rgba(10,10,14,.78)", padding: "6px 16px", borderRadius: 12, border: "3px solid #ffd166" }}>{day2 ? "ДЕНЬ 2 — ?" : "ДЕНЬ 1"}</div>
        {!day2 && <div style={{ marginTop: 10, fontSize: 40, color: hh === 23 && mm >= 58 ? "#ff6b6b" : "#e8eef5", background: "rgba(10,10,14,.7)", display: "inline-block", padding: "4px 14px", borderRadius: 10 }}>{String(hh).padStart(2, "0")}:{String(mm).padStart(2, "0")}</div>}
      </div>
      {t < 3 && <div style={{ position: "absolute", left: 40, top: 70, opacity: 1 - ei(t, 2.4, 3), fontFamily: MONT, fontWeight: 900, fontSize: 38, color: "#fff", background: "rgba(10,10,14,.82)", border: "4px solid #ffd166", borderRadius: 14, padding: "8px 18px" }}>НЮАНС · СЕРИЯ 4</div>}
      {/* субтитры */}
      {sub && !day2 && (
        <div style={{ position: "absolute", left: 110, width: 800, top: 1480, display: "flex", flexWrap: "wrap", justifyContent: "center", fontFamily: MONT, fontWeight: 900, fontSize: 66, lineHeight: 1.08, textTransform: "uppercase", WebkitTextStroke: "13px #000", paintOrder: "stroke fill" }}>
          {sub.words.map((w, i) => (
            <span key={i} style={{ color: MAT.test(w) ? "#ff4d4d" : KEY.test(w.replace(/[«»"!?,.:—…-]/g, "")) ? "#ffd166" : COLORS[sub.who] ?? "#fff", margin: "0 0.22em" }}>{w}</span>
          ))}
        </div>
      )}
      {/* концовка */}
      {fade > 0 && <AbsoluteFill style={{ background: `rgba(0,0,0,${0.94 * fade})` }} />}
      {day2 && (
        <div style={{ position: "absolute", left: 60, width: 960, top: 760, textAlign: "center", fontFamily: MONT, fontWeight: 900, opacity: fade }}>
          <div style={{ fontSize: 96, color: "#ffd166" }}>ДЕНЬ 2</div>
          <div style={{ marginTop: 30, fontSize: 50, color: "#fff", lineHeight: 1.15 }}>Снегурочка или Валера — кто страшнее?</div>
          <div style={{ marginTop: 18, fontSize: 64, color: "#9fdcff" }}>1 или 2?</div>
        </div>
      )}
      <AbsoluteFill style={{ background: "radial-gradient(85% 70% at 50% 45%, rgba(0,0,0,0) 50%, rgba(0,0,0,.72) 100%)", pointerEvents: "none" }} />
      {/* ярость: красная виньетка по краям */}
      {rageAny > 0.02 && <AbsoluteFill style={{ background: "radial-gradient(80% 65% at 50% 45%, rgba(0,0,0,0) 45%, rgba(220,20,20,.85) 100%)", opacity: rageAny * pulse, pointerEvents: "none" }} />}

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
        ["flies", S(16) - 0.6],
        ["frost", S(21) - 0.9],
        ["phone", S(24) - 0.6],
        ["sting", END_VO + 0.25],
        ...[...RAGE].map((i) => ["rage", S(i) + 0.05] as [string, number]),
      ] as [string, number][]).map(([n, at], i) => (
        <Sequence key={`${n}${i}`} from={Math.max(0, Math.round(at * 30))} layout="none">
          <Audio src={staticFile(`audio/ep4/sfx_${n}.mp3`)} volume={(fr) => (talking(fr / 30 + at) ? 0.35 : 0.7)} />
        </Sequence>
      ))}
      {VOL.map((l, i) => (
        <Sequence key={l.id} from={Math.round(START[i] * 30)} layout="none">
          <Audio src={staticFile(`audio/ep4/${l.id}.mp3`)} volume={1} />
        </Sequence>
      ))}
    </>
  );
};
