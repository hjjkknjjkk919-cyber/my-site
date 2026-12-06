/** MINDSET-01 v2 «WHO NEVER STARTS?» — ZERO MUSIC, только фоли.
 * DISCIPLINE строит дом бросками по ОДНОМУ кирпичу (54: стены → крыша → труба → замковый), темп 0.85 → 0.5 → 0.30–0.24 с;
 * посадка «как удар киркой»: вспышка 2 кадра, 10 искр, squash 0.82/1.12 → spring, тряска ±4.5 px за 6 кадров.
 * OBSESSION: 49 циклов «рисует → рвёт лист → комкает → кидает за спину», куча растёт по одному шарику.
 * MOTIVATION: кресло, телефон (свет #60A5FA), DAY 25 телефон выскальзывает, DAY 26–30 спит. */
import React from "react";
import { random, spring } from "remotion";
import { Burst, C, Dust, FONT, FPS, Floor, LaneBg, P, Pose, Say, Stick, WALK, Zzz, clamp, cycle, drag, handPos, lerp, mixHex, onGround, prog, s, track } from "./kit";
import { Couch, G, Paper } from "./props";
import { Episode, LaneProps } from "./Mindset";

/* ───────── общее ───────── */
type K = [number, Pose];
/** Фаза цикла → поза по сплайну; хлёст броска — за счёт короткого отрезка COCK → RELEASE. */
const seg = (u: number, keys: K[]): Pose => track(u, keys);
/** Расписание циклов: nA по 0.85 с, nB по 0.5 с, nC с интервалом c0 → c1. */
const sched = (t0: number, nA: number, nB: number, nC: number, c0: number, c1: number) => {
  const st: number[] = [], per: number[] = [];
  let t = t0;
  for (let i = 0; i < nA + nB + nC; i++) {
    const iv = (i < nA ? 0.85 : i < nA + nB ? 0.5 : lerp(c0, c1, (i - nA - nB) / Math.max(1, nC - 1))) * FPS;
    st.push(t); per.push(iv); t += iv;
  }
  return { st, per };
};
const idxAt = (st: number[], f: number) => { for (let k = st.length - 1; k >= 0; k--) if (f >= st[k]) return k; return -1; };
const CShadow: React.FC<{ x: number; w: number; op?: number; y?: number }> = ({ x, w, op = 0.45, y = G }) => (
  <ellipse cx={x} cy={y + 2} rx={w / 2} ry={Math.max(4, w * 0.08)} fill="url(#csh)" opacity={op} />
);
const ShadowDefs: React.FC = () => (
  <defs><radialGradient id="csh"><stop offset="0" stopColor="#000" stopOpacity={1} /><stop offset="1" stopColor="#000" stopOpacity={0} /></radialGradient></defs>
);

/* ───────── DISCIPLINE: дом по одному кирпичу ───────── */
const HX0 = 590, BH = 20, HXD = 360;
type Slot = { x: number; y: number; w: number; roof: boolean };
const SLOTS: Slot[] = (() => {
  const out: Slot[] = [];
  const WL = 88, WR = 176;
  for (let r = 0; r < 6; r++) {
    const y = G - BH * (r + 1), b = r % 2 ? [0, 22, 66, 110, 154, 198, 242, 264] : [0, 44, 88, 132, 176, 220, 264];
    for (let k = 0; k < b.length - 1; k++) {
      let a = b[k], e = b[k + 1];
      if (r === 2 || r === 3) {
        if (a >= WL && e <= WR) continue;
        if (a < WL && e > WL) e = WL;
        if (a < WR && e > WR) a = WR;
      }
      out.push({ x: HX0 + a, y, w: e - a, roof: false });
    }
  }
  const row = (y: number, x0: number, n: number) => { for (let k = 0; k < n; k++) out.push({ x: HX0 + x0 + k * 44, y, w: 44, roof: true }); };
  row(G - BH * 7, -22, 7); row(G - BH * 8, 22, 5);
  out.push({ x: HX0 + 202, y: G - BH * 9, w: 34, roof: false }, { x: HX0 + 202, y: G - BH * 10, w: 34, roof: false }); // труба
  row(G - BH * 9, 66, 3); row(G - BH * 10, 110, 1); // замковый — последний
  return out;
})();
const NB = SLOTS.length;
const BR = sched(s(0.8), 8, 12, NB - 20, 0.3, 0.24); // первый удар ~1.1 с — хук без тишины
const REL = BR.st.map((t, i) => t + 0.4 * BR.per[i]);
const FLY = BR.per.map((p) => Math.max(6, 0.3 * p));
const LAND = REL.map((r, i) => r + FLY[i]);
const TWIN = Math.ceil(LAND[NB - 1]) + 3;
const WIN_K = SLOTS.reduce((m, sl, k) => (sl.y === G - BH * 4 ? k : m), 0);

/* дни: DAY 1–10 медленно, 11–20 быстрее, 21–30 каскад */
const A1 = BR.st[8], B1 = BR.st[20], C1 = LAND[NB - 1];
const dayF = (f: number) => f < BR.st[0] ? 1 : f < A1 ? 1 + (9 * (f - BR.st[0])) / (A1 - BR.st[0]) : f < B1 ? 10 + (10 * (f - A1)) / (B1 - A1) : f < C1 ? 20 + (10 * (f - B1)) / (C1 - B1) : 30;
const tDay = (d: number) => d <= 1 ? BR.st[0] : d <= 10 ? BR.st[0] + ((d - 1) / 9) * (A1 - BR.st[0]) : d <= 20 ? A1 + ((d - 10) / 10) * (B1 - A1) : B1 + ((d - 20) / 10) * (C1 - B1);

const READY: Pose = { lean: 4, head: -4, aF: [14, 24], aB: [-8, 20], lF: [10, 12], lB: [-8, 10] };
const PICK: Pose = { lean: 34, head: 16, aF: [-18, 8], aB: [30, 30], lF: [44, 74], lB: [-6, 52] };
const COCK: Pose = { lean: -12, head: -14, aF: [205, 72], aB: [70, 30], lF: [22, 14], lB: [-22, 16] };
const RELEASE: Pose = { lean: 14, head: -6, aF: [128, 8], aB: [-34, 24], lF: [26, 10], lB: [-26, 22] };
const FOLLOW: Pose = { lean: 20, head: 4, aF: [78, 22], aB: [-24, 24], lF: [22, 14], lB: [-20, 20] };
const ONEUP: Pose = { lean: -2, head: -12, aF: [168, 10], aB: [8, 14], lF: [5, 2], lB: [-5, 2] };
const THROW: K[] = [[0, READY], [0.12, PICK], [0.25, COCK], [0.4, RELEASE], [0.62, FOLLOW], [1, READY]];
const RH = handPos(RELEASE, HXD, onGround(RELEASE, G));

const BrickR: React.FC<{ sl: Slot; sx?: number; sy?: number; rim: string }> = ({ sl, sx = 1, sy = 1, rim }) => {
  const cx = sl.x + sl.w / 2, by = sl.y + BH;
  return (
    <g transform={`translate(${cx} ${by}) scale(${sx} ${sy}) translate(${-cx} ${-by})`}>
      <rect x={sl.x + 1} y={sl.y + 1} width={sl.w - 2} height={BH - 2} rx={2} fill={sl.roof ? "#2e1810" : "#3a2116"} stroke={sl.roof ? "#c46a3a" : "#d48a55"} strokeWidth={2.5} />
      <line x1={sl.x + 4} y1={sl.y + 3.5} x2={sl.x + sl.w - 4} y2={sl.y + 3.5} stroke={rim} strokeWidth={1.5} opacity={0.6} />
    </g>
  );
};
const FlyBrick: React.FC<{ x: number; y: number; w: number; a: number; op?: number }> = ({ x, y, w, a, op = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${a})`} opacity={op}>
    <rect x={-w / 2} y={-BH / 2} width={w} height={BH} rx={2} fill="#3a2116" stroke="#e39a62" strokeWidth={2.5} />
  </g>
);
/** Искры и пыль раствора от удара (age — кадры после посадки). */
const Sparks: React.FC<{ k: number; x: number; y: number; age: number }> = ({ k, x, y, age }) => (
  <g>
    {Array.from({ length: 10 }, (_, i) => {
      const a = ((-90 + (random(`sa${k}_${i}`) - 0.5) * 150) * Math.PI) / 180, v = 3 + random(`sv${k}_${i}`) * 5, g = 0.6;
      const px = (t: number) => x + Math.cos(a) * v * t, py = (t: number) => y + Math.sin(a) * v * t + 0.5 * g * t * t;
      const dust = i >= 7;
      return dust
        ? <circle key={i} cx={px(age * 0.6)} cy={py(age * 0.6)} r={2.2} fill="#9a8a78" opacity={0.6 * (1 - age / 14)} />
        : <line key={i} x1={px(age)} y1={py(age)} x2={px(Math.max(0, age - 1.3))} y2={py(Math.max(0, age - 1.3))} stroke="#FCD34D" strokeWidth={2.4} strokeLinecap="round" opacity={1 - age / 14} />;
    })}
  </g>
);

const END_D = BR.st[NB - 1] + BR.per[NB - 1];
const disAt = (f: number): Pose => {
  const i = idxAt(BR.st, f);
  if (i < 0) return track(f, [[0, P.lookUp], [s(0.4), P.lookUp], [BR.st[0], READY]]);
  if (f < END_D) return seg((f - BR.st[i]) / BR.per[i], THROW);
  return track(f, [[END_D, READY], [TWIN, P.lookUp], [TWIN + s(0.5), ONEUP]]);
};
const Discipline: React.FC<LaneProps> = ({ f }) => {
  const i = idxAt(BR.st, f), end = END_D;
  const u = i >= 0 && f < end ? (f - BR.st[i]) / BR.per[i] : -1;
  const inHand = u >= 0.12 && u < 0.4;
  const pose = drag(disAt, f, i >= 0 && f < end ? clamp(BR.per[i] / 22, 0.3, 1) : 1);
  // шлейф кисти на хлёсте (smear)
  const smear = u >= 0.27 && u < 0.52 ? Array.from({ length: 6 }, (_, j) => {
    const uj = Math.max(0.25, u - j * 0.035), pj = seg(uj, THROW);
    return handPos(pj, HXD, onGround(pj, G));
  }) : null;
  const placed = LAND.filter((l) => f >= l).length, p = placed / NB;
  const warm = mixHex("#F59E0B", "#FDE68A", p), lit = prog(f, TWIN - 2, TWIN + 8);
  // тряска от последних посадок
  let amp = 0, sk = 0;
  LAND.forEach((l, k) => { const a = f - l; if (a >= 0 && a < 6 && 4.5 * (1 - a / 6) > amp) { amp = 4.5 * (1 - a / 6); sk = k; } });
  const dx = amp * (f % 2 ? 1 : -1) * (0.6 + 0.4 * random(`shx${sk}`)), dy = amp * 0.55 * (f % 2 ? -1 : 1);
  const wx = HX0 + 132, wy = G - BH * 3;
  return (
    <>
      <LaneBg /><ShadowDefs />
      <defs>
        <radialGradient id="hglow"><stop offset="0" stopColor={warm} stopOpacity={0.9} /><stop offset="1" stopColor={warm} stopOpacity={0} /></radialGradient>
        <linearGradient id="ray" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#FEF08A" stopOpacity={0.55} /><stop offset="1" stopColor="#FEF08A" stopOpacity={0} /></linearGradient>
      </defs>
      <g transform={`translate(${dx} ${dy})`}>
        <Dust f={f} seed="d1d" color={p > 0.5 ? "#ffe2a0" : "#ffffff"} />
        <circle cx={wx} cy={230} r={330} fill="url(#hglow)" opacity={0.05 + 0.3 * p + 0.25 * lit} />
        <Floor />
        <CShadow x={HX0 + 132} w={340} op={0.2 + 0.25 * p} />
        <CShadow x={266} w={110} />
        <CShadow x={HXD} w={80} />
        {f >= LAND[WIN_K] && (
          <rect x={HX0 + 88} y={G - BH * 4} width={88} height={BH * 2} fill={lit > 0 ? "#FEF08A" : "#0b0e13"} stroke="#d48a55" strokeWidth={3}
            style={{ filter: lit > 0 ? `drop-shadow(0 0 ${30 * lit}px #FDE68A)` : undefined }} />
        )}
        {lit > 0 && (
          <g style={{ mixBlendMode: "screen" }} opacity={lit * (0.75 + 0.25 * Math.sin(f / 9))}>
            {[-176, -152, -128, -104, -76, -52, -28, -4].map((a, k) => (
              <polygon key={k} points={`0,-14 0,14 ${560},${70 + k * 6} ${560},${-70 - k * 6}`} fill="url(#ray)" transform={`translate(${wx} ${wy}) rotate(${a + 4 * Math.sin((f + k * 13) / 23)})`} />
            ))}
          </g>
        )}
        {SLOTS.map((sl, k) => {
          if (f < LAND[k]) return null;
          const age = f - LAND[k], sp = spring({ frame: age, fps: FPS, config: { damping: 14, stiffness: 260 } });
          return <BrickR key={k} sl={sl} rim={warm} sx={age < 8 ? lerp(1.12, 1, sp) : 1} sy={age < 8 ? lerp(0.82, 1, sp) : 1} />;
        })}
        {/* стопка слева от героя */}
        <BrickR sl={{ x: 222, y: G - BH, w: 44, roof: false }} rim={warm} /><BrickR sl={{ x: 266, y: G - BH, w: 44, roof: false }} rim={warm} />
        <BrickR sl={{ x: 244, y: G - 2 * BH, w: 44, roof: false }} rim={warm} />
        {lit > 0 && Array.from({ length: 6 }, (_, k) => {
          const t = ((f - TWIN + k * 11) % 66) / 66;
          return f - TWIN + k * 11 >= 0 ? <circle key={k} cx={HX0 + 219 + 10 * t + 6 * Math.sin(t * 6 + k)} cy={G - BH * 10 - 8 - 120 * t} r={8 + 22 * t} fill="#c9c2b6" opacity={0.32 * (1 - t)} /> : null;
        })}
        {smear && smear.slice(1).map((q, j) => (
          <line key={j} x1={smear[j].x} y1={smear[j].y} x2={q.x} y2={q.y} stroke="#fff3d6" strokeWidth={9 - j * 1.4} strokeLinecap="round" opacity={0.42 - j * 0.07} />
        ))}
        <Stick x={HXD} y={onGround(pose, G)} pose={pose} color={mixHex(C.white, "#fff6dd", p)} rim={warm} rimDir={1}
          holdF={inHand ? { node: <rect x={-22} y={-12} width={44} height={BH} rx={2} fill="#3a2116" stroke="#e39a62" strokeWidth={2.5} />, level: true } : undefined} />
        {SLOTS.map((sl, k) => {
          if (f < REL[k] || f >= LAND[k]) return null;
          const ex = sl.x + sl.w / 2, ey = sl.y + BH / 2, h = 60 + 0.12 * Math.abs(ex - RH.x);
          const at = (t: number) => ({ x: lerp(RH.x, ex, t), y: lerp(RH.y, ey, t) - 4 * h * t * (1 - t) });
          const t = (f - REL[k]) / FLY[k], q = at(t);
          return (
            <g key={k}>
              {[1, 2, 3].map((g) => { const tg = t - g * 0.14; if (tg < 0) return null; const qg = at(tg); return <FlyBrick key={g} x={qg.x} y={qg.y} w={sl.w} a={180 * tg} op={[0.35, 0.2, 0.1][g - 1]} />; })}
              <FlyBrick x={q.x} y={q.y} w={sl.w} a={180 * t} />
            </g>
          );
        })}
        {SLOTS.map((sl, k) => {
          const age = f - LAND[k];
          if (age < 0 || age >= 14) return null;
          const cx = sl.x + sl.w / 2, by = sl.y + BH;
          return (
            <g key={k}>
              {age < 2 && <ellipse cx={cx} cy={by - 2} rx={sl.w * 1.3} ry={16} fill="#FDE68A" opacity={age < 1 ? 0.45 : 0.2} />}
              {age < 2 && <ellipse cx={cx} cy={by - 2} rx={sl.w * 0.75} ry={7} fill="#FFFBEB" opacity={age < 1 ? 1 : 0.55} />}
              <Sparks k={k} x={cx} y={by - 4} age={age} />
            </g>
          );
        })}
        <Burst t={f - TWIN} x={wx} y={wy} />
        <Say f={f} a={s(0.2)} b={s(2.2)} x={HXD} y={112} text="JUST ^TWO^ MINUTES." />
        <Say f={f} a={s(7)} b={s(9)} x={HXD} y={112} text="UGLY IS ^FINE.^" />
        <Say f={f} a={s(12)} b={s(14)} x={HXD} y={112} text="ONE MORE ^BRICK.^" />
        <Say f={f} a={s(17)} b={s(19)} x={HXD} y={112} text="^SHOW UP.^" />
        <Say f={f} a={s(21)} b={s(22.8)} x={HXD} y={112} text="^AGAIN.^" />
      </g>
    </>
  );
};

/* ───────── OBSESSION: 49 черновиков ───────── */
const NO = 49, OX = 330, EX = 432;
const OB = sched(s(1.0), 8, 12, NO - 20, 0.3, 0.26);
const DRAW1: Pose = { lean: 8, head: 8, aF: [96, 34], aB: [24, 34], lF: [6, 4], lB: [-6, 4] };
const DRAW2: Pose = { lean: 8, head: 1, aF: [106, 54], aB: [24, 34], lF: [6, 4], lB: [-6, 4] };
const RIP: Pose = { lean: 3, head: -4, aF: [62, 12], aB: [22, 30], lF: [6, 4], lB: [-6, 4] };
const CRUMPLE: Pose = { lean: 6, head: 16, aF: [60, 108], aB: [54, 108], lF: [6, 4], lB: [-6, 4] };
const TOSS: Pose = { lean: -10, head: -12, aF: [200, 40], aB: [24, 30], lF: [10, 6], lB: [-10, 6] };
const OREL = OB.st.map((t, i) => t + 0.86 * OB.per[i]);
const OFLY = OB.per.map((p) => Math.max(8, 0.6 * p));
const OLAND = OREL.map((r, i) => r + OFLY[i]);
const TH = handPos(TOSS, OX, onGround(TOSS, G));
const heap = (k: number) => {
  const lv = random(`ph${k}`) * Math.min(1, (k + 4) / 50);
  return { x: 130 + (random(`px${k}`) - 0.5) * 190 * (1 - lv * 0.75), y: G - 11 - lv * 110 };
};
const SCRIB = ["M -26 -30 L 20 -26", "M -28 -14 Q -4 -22 24 -12", "M -24 2 L 10 6 L 26 -2", "M -20 18 Q 2 10 22 20", "M -10 -40 L 12 30"];

const END_O = OB.st[NO - 1] + OB.per[NO - 1];
const obsAt = (f: number): Pose => {
  const i = idxAt(OB.st, f);
  if (i < 0) return track(f, [[0, P.lookUp], [s(0.5), P.lookUp], [OB.st[0], DRAW1]]);
  if (f >= END_O) return cycle(f, [DRAW1, DRAW2], 5);
  const u = (f - OB.st[i]) / OB.per[i];
  return u < 0.55 ? cycle(f, [DRAW1, DRAW2], 6) : seg(u, [[0.55, DRAW1], [0.62, RIP], [0.74, CRUMPLE], [0.86, TOSS], [1, DRAW1]]);
};
const Obsession: React.FC<LaneProps> = ({ f }) => {
  const i = idxAt(OB.st, f), end = END_O;
  const pose = drag(obsAt, f, i >= 0 && f < end ? clamp(OB.per[i] / 22, 0.3, 1) : 1);
  let hold: React.ReactNode = null, u = 0;
  if (i >= 0 && f < end) {
    u = (f - OB.st[i]) / OB.per[i];
    if (u < 0.55) hold = <line x1={0} y1={0} x2={9} y2={-22} stroke="#F5C542" strokeWidth={4} strokeLinecap="round" />;
    if (u >= 0.62 && u < 0.74) hold = <rect x={-14} y={-4} width={28} height={34} fill="#ece6d8" stroke="#8d877a" strokeWidth={1.5} transform={`rotate(${-20 + 60 * (u - 0.62) / 0.12})`} />;
    if (u >= 0.74 && u < 0.86) hold = <g transform={`scale(${lerp(1.3, 0.9, (u - 0.74) / 0.12)})`}><Paper x={0} y={4} r={10} /></g>;
  }
  const drafts = clamp(OB.st.filter((t, k) => f >= t + 0.62 * OB.per[k]).length + 1, 1, NO);
  const landed = OLAND.filter((l) => f >= l).length;
  const lamp = mixHex("#FBBF24", "#F87171", prog(f, tDay(10), tDay(25)));
  const tint = mixHex(C.white, "#ff8a8a", prog(f, tDay(14), tDay(28)));
  const drawn = i >= 0 && f < end && u < 0.55 ? u / 0.55 : i >= 0 && u >= 0.55 ? 1 : 0;
  return (
    <>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="o1d" />
      <polygon points={`${EX - 6},158 ${EX + 18},158 ${EX + 200},${G} ${EX - 240},${G}`} fill={lamp} opacity={0.15} />
      <Floor />
      <CShadow x={130} w={220} op={0.2 + 0.25 * Math.min(1, landed / 30)} />
      <CShadow x={EX} w={100} /><CShadow x={OX} w={80} />
      {Array.from({ length: landed }, (_, k) => {
        const q = heap(k), age = f - OLAND[k], hop = age < 8 ? 4 * 12 * (age / 8) * (1 - age / 8) : 0;
        return <Paper key={k} x={q.x} y={q.y - hop} />;
      })}
      {/* мольберт с блокнотом и лампой-прищепкой */}
      <g stroke={C.line} strokeWidth={4} strokeLinecap="round" fill="none">
        <line x1={EX} y1={G} x2={EX} y2={172} opacity={0.5} />
        <line x1={EX - 36} y1={G} x2={EX - 6} y2={162} /><line x1={EX + 36} y1={G} x2={EX + 6} y2={162} />
        <line x1={EX - 46} y1={270} x2={EX + 46} y2={270} />
      </g>
      <g transform={`translate(${EX} 218)`}>
        <rect x={-42} y={-50} width={84} height={100} fill="#ece6d8" stroke="#8d877a" strokeWidth={2} />
        <text x={0} y={-34} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={14} fill="#7a2420">DRAFT #{drafts}</text>
        {SCRIB.map((d, k) => <path key={k} d={d} fill="none" stroke="#3b3b3b" strokeWidth={2} pathLength={1} strokeDasharray={1}
          strokeDashoffset={1 - clamp(drawn * SCRIB.length - k, 0, 1)} />)}
      </g>
      <g transform={`translate(${EX + 8} 150)`}>
        <polygon points="-16,0 16,0 9,-16 -9,-16" fill={lamp} stroke={C.line} strokeWidth={3} style={{ filter: `drop-shadow(0 0 14px ${lamp})` }} />
      </g>
      <Stick x={OX} y={onGround(pose, G)} pose={pose} color={tint} rim={lamp} rimDir={1} liveSpeed={1 + 2.5 * prog(f, tDay(8), tDay(26))} holdF={hold ? { node: hold, level: true } : undefined} />
      {OREL.map((r, k) => {
        if (f < r || f >= OLAND[k]) return null;
        const t = (f - r) / OFLY[k], q = heap(k);
        return <Paper key={k} x={lerp(TH.x, q.x, t)} y={lerp(TH.y, q.y, t) - 4 * 90 * t * (1 - t)} />;
      })}
      <Say f={f} a={s(0.4)} b={s(2.2)} x={OX} y={112} text="IT HAS TO BE *PERFECT.*" />
      <Say f={f} a={s(6)} b={s(8)} x={OX} y={112} text="*NOT* GOOD ENOUGH." />
      <Say f={f} a={s(10.5)} b={s(12.5)} x={OX} y={112} text="ONE MORE *PLAN.*" />
      <Say f={f} a={s(15)} b={s(16.6)} x={OX} y={112} text="*AGAIN.*" />
      <Say f={f} a={s(19)} b={s(21.4)} x={OX} y={112} text="ALMOST *READY…*" />
    </>
  );
};

/* ───────── MOTIVATION: кресло и телефон ───────── */
const T_WALK = s(1.7), T_SIT = Math.max(tDay(2.6), s(2.6)), T_PH = T_SIT + s(0.6), T_DROP = tDay(25), T_SLEEP = tDay(25.6);
const SLEEP2: Pose = { ...P.sitSleep, lean: -18, head: -24 };
const Phone2: React.FC<{ on: number; f: number }> = ({ on, f }) => (
  <g>
    <rect x={-10} y={-38} width={20} height={34} rx={4} fill="#0f1622" stroke="#9fb4c7" strokeWidth={2} />
    <rect x={-7} y={-35} width={14} height={28} rx={2} fill="#60A5FA" opacity={0.15 + 0.85 * on} />
    {on > 0.1 && [0, 1, 2, 3].map((k) => <rect key={k} x={-5} y={-10 - ((k * 7 + f * 1.6) % 24)} width={10} height={3} rx={1} fill="#eaf3ff" opacity={0.85 * on} />)}
  </g>
);
const motAt = (f: number): Pose => {
  if (f < T_WALK) return track(f, [[0, P.lookUp], [s(1.3), P.lookUp], [T_WALK, P.stand]]);
  if (f < T_SIT) return cycle(f, WALK, 16);
  if (f < T_PH) return track(f, [[T_SIT, P.stand], [T_SIT + s(0.4), P.sit], [T_PH, P.sitPhone]]);
  if (f < T_DROP) return cycle(f, [P.sitPhone, { ...P.sitPhone, aF: [42, 97], head: 18 }, P.sitPhone, { ...P.sitPhone, aF: [44, 99], head: 13 }], 22);
  if (f < T_SLEEP) return track(f, [[T_DROP, P.sitPhone], [T_DROP + 6, { ...P.sitPhone, aF: [30, 60] }], [T_SLEEP, P.sitSleep]]);
  return cycle(f, [P.sitSleep, SLEEP2], 50);
};
const Motivation: React.FC<LaneProps> = ({ f }) => {
  const face = f >= T_WALK && f < T_SIT ? -1 : 1;
  const x = f < T_WALK ? 470 : f < T_SIT ? lerp(470, 240, (f - T_WALK) / (T_SIT - T_WALK)) : 240;
  const pose = drag(motAt, f);
  const y = onGround(pose, G);
  const inHand = f >= T_PH - 4 && f < T_DROP + 6;
  const on = f < T_DROP ? 1 : 1 - prog(f, T_DROP + 4, T_DROP + 14);
  const hp = handPos(pose, x, y, face);
  const fall = prog(f, T_DROP + 6, T_DROP + 14);
  const h0 = handPos(P.sitPhone, 240, onGround(P.sitPhone, G));
  return (
    <>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="m1d" />
      <defs><radialGradient id="ph1"><stop offset="0" stopColor="#60A5FA" stopOpacity={0.8} /><stop offset="1" stopColor="#60A5FA" stopOpacity={0} /></radialGradient></defs>
      <Floor />
      <CShadow x={236} w={150} /><CShadow x={x} w={70} op={0.3} />
      <Couch x={180} />
      {f >= T_PH - 4 && on > 0 && <circle cx={inHand ? hp.x : h0.x} cy={(inHand ? hp.y : h0.y) - 20} r={120} fill="url(#ph1)" opacity={0.42 * on} style={{ mixBlendMode: "screen" }} />}
      <Stick x={x} y={y} pose={pose} face={face} rim={f >= T_PH && on > 0.2 ? "#60A5FA" : undefined} rimDir={1}
        holdF={inHand && f < T_DROP + 6 ? { node: <Phone2 on={on} f={f} />, level: true } : undefined} />
      {f >= T_DROP + 6 && (
        <g transform={`translate(${lerp(h0.x, 300, fall)} ${lerp(h0.y - 20, G - 4, fall * fall)}) rotate(${100 * fall})`}><Phone2 on={0} f={f} /></g>
      )}
      <rect x={-400} y={-1600} width={1880} height={2100} fill="#000" opacity={0.32 * prog(f, T_DROP + 6, T_DROP + 20)} />
      <Zzz f={f} a={tDay(26)} x={262} y={150} />
      <Say f={f} a={s(0.3)} b={s(1.9)} x={470} y={112} text="I'LL START WHEN I *FEEL* IT." />
      <Say f={f} a={s(5)} b={s(7.2)} x={250} y={142} text="*TOMORROW.*" />
      <Say f={f} a={s(9.5)} b={s(11.8)} x={250} y={142} text="I NEED MORE *MOTIVATION.*" />
      <Say f={f} a={s(14)} b={s(16.4)} x={250} y={142} text="JUST ONE MORE *VIDEO.*" />
    </>
  );
};

/* ───────── звук: только фоли ───────── */
const PITCH = [2, 0, 3, 1, 4, 2, 1, 3, 0, 4];
const SFX: [string, number, number, number?][] = [
  ...REL.map((r): [string, number, number, number] => ["sfx_brick_whoosh.wav", r - 3, 0.22, 8]),
  ...LAND.map((l, k): [string, number, number, number] => [`sfx_brick_pickaxe_hit_v${PITCH[k % PITCH.length]}.wav`, l, 0.45, 24]),
  ...OB.st.map((t, k): [string, number, number, number] => ["sfx_pencil_scratch.wav", t, 0.15, Math.max(3, 0.55 * OB.per[k])]),
  ...OB.st.map((t, k): [string, number, number, number] => ["sfx_paper_rip_crumple.wav", t + 0.55 * OB.per[k], 0.19, Math.max(10, OB.per[k] * 0.45 + 8)]),
  ...Array.from({ length: Math.floor((tDay(24) - tDay(3)) / s(2.2)) }, (_, k): [string, number, number, number] => ["sfx_phone_chime.wav", tDay(3) + k * s(2.2), 0.17, s(2.2)]),
  ["sfx_phone_drop_snore.wav", T_DROP + 6, 0.24, s(9)],
  ["sfx_house_ignite.wav", TWIN - 1, 0.42, s(3)],
  ...[1, 2, 3, 4].map((k): [string, number, number, number] => ["sfx_house_ignite.wav", TWIN - 1 + k * s(2.8), 0.2, s(3)]),
  ["sfx_stamp_slam.wav", TWIN + 8, 0.45, s(1)],
];

export const EP01: Episode = {
  title: "WHO NEVER ^STARTS?^",
  lanes: [Motivation, Obsession, Discipline],
  winner: 2,
  tWin: TWIN,
  focusX: 640,
  stamps: ["NEVER STARTED", "NEVER STARTED · 49 DRAFTS", null],
  quote: "PERFECTIONISM IS *PROCRASTINATION* IN DISGUISE.",
  corner: (_i, f) => `DAY ${clamp(Math.floor(dayF(f)), 1, 30)}`,
  ep: "EP 01",
  progress: (i, f) => (i < 2 ? 0 : LAND.filter((l) => f >= l).length / NB),
  score: [0, 0, 1],
  sfx: SFX,
};
