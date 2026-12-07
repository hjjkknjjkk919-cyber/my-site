/** MINDSET-01 v7 «WHO ACTUALLY FINISHES?» — ZERO MUSIC, только реалистичные фоли. У каждого своя философия и психологический портрет:
 * MOTIVATION живёт на эмоциях: стартует с огнём → скучно, бросает → «заряжается» роликами → снова рывок → «завтра» → вина → лента → сон.
 * OBSESSION — зависимость: начинает сразу и не может остановиться, без сна; кривая башня без фундамента растёт быстрее всех,
 *   на «ещё одном» кирпиче рушится → пустота, слёзы → срыв: дрожащими руками снова «ещё один».
 * DISCIPLINE тоже устаёт: пот, одышка, вытирает лоб, кровь на кистях — смотрит на ладони и продолжает; дом по одному кирпичу. */
import React from "react";
import { random, spring } from "remotion";
import { Burst, C, Dust, Emo, FPS, Floor, LaneBg, P, Pose, RUN, Say, Stick, WALK, Zzz, clamp, cycle, drag, handPos, lerp, mixHex, onGround, prog, s, track } from "./kit";
import { Couch, G } from "./props";
import { Episode, LaneProps, MS_FRAMES } from "./Mindset";

/* ───────── общее ───────── */
type K = [number, Pose];
/** Фаза цикла → поза по сплайну; хлёст броска — за счёт короткого отрезка COCK → RELEASE. */
const seg = (u: number, keys: K[]): Pose => track(u, keys);
/** Расписание циклов: nA по 0.85 с, nB по 0.5 с, nC с интервалом c0 → c1; gaps — пауза (с) после цикла i. */
const sched = (t0: number, nA: number, nB: number, nC: number, c0: number, c1: number, gaps: Record<number, number> = {}) => {
  const st: number[] = [], per: number[] = [];
  let t = t0;
  for (let i = 0; i < nA + nB + nC; i++) {
    const iv = (i < nA ? 0.85 : i < nA + nB ? 0.5 : lerp(c0, c1, (i - nA - nB) / Math.max(1, nC - 1))) * FPS;
    st.push(t); per.push(iv); t += iv + (gaps[i] ?? 0) * FPS;
  }
  return { st, per };
};
const BLOOD = "#B3121B";
/** Обычный красный кирпич: тело, тёмная кромка, светлая грань сверху; крыша — темнее. */
const BRK = { body: "#A64A2B", edge: "#5E2614", lite: "#D9825A", roof: "#7E341F", roofEdge: "#4C1C0C", print: "#5c0b10" }; // кирпичный цвет (ночь — чуть глуше)
const BRICK_HELD = <rect x={-22} y={-12} width={44} height={20} rx={2} fill={BRK.body} stroke={BRK.edge} strokeWidth={2.2} />;
/** Плавный переход между состояниями лица. */
const mixEmo = (a: Emo, b: Emo, k: number): Emo => {
  const out: Emo = {};
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]) as Set<keyof Emo>;
  keys.forEach((q) => { out[q] = lerp(a[q] ?? (q === "lid" ? 0.08 : 0), b[q] ?? (q === "lid" ? 0.08 : 0), clamp(k, 0, 1)); });
  return out;
};
/** Состояния по времени: [кадр, лицо] — между соседними плавно за fade кадров. */
const emoAt = (f: number, keys: [number, Emo][], fade = 6): Emo => {
  let k = 0;
  for (let i = 0; i < keys.length; i++) if (f >= keys[i][0]) k = i;
  if (k === 0 || f - keys[k][0] >= fade) return keys[k][1];
  return mixEmo(keys[k - 1][1], keys[k][1], (f - keys[k][0]) / fade);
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
const WIPE_I = 13, HANDS_I = 22; // паузы: вытирает пот / смотрит на окровавленные ладони
const BR = sched(s(0.8), 8, 12, NB - 20, 0.26, 0.2, { [WIPE_I]: 0.9, [HANDS_I]: 1.3 }); // первый удар ~1.1 с — хук без тишины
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
/** Усталость: сутулится, голова ниже, задняя рука висит. */
const tired = (p: Pose, k: number): Pose => ({ ...p, lean: p.lean + 8 * k, head: p.head + 9 * k, aB: [p.aB[0] - 6 * k, p.aB[1]] });
const throwKeys = (k: number): K[] => [[0, tired(READY, k)], [0.12, PICK], [0.25, COCK], [0.4, RELEASE], [0.62, tired(FOLLOW, k)], [1, tired(READY, k)]];
const WIPE: Pose = { lean: -4, head: 8, aF: [104, 115], aB: [-6, 16], lF: [8, 6], lB: [-8, 6] }; // предплечье по лбу
const WIPE2: Pose = { lean: -6, head: 2, aF: [120, 115], aB: [-6, 16], lF: [8, 6], lB: [-8, 6] };
const HANDS: Pose = { lean: 8, head: 26, aF: [40, 100], aB: [30, 104], lF: [6, 4], lB: [-6, 4] }; // смотрит на ладони
const HANDS2: Pose = { lean: 10, head: 30, aF: [46, 106], aB: [34, 100], lF: [6, 4], lB: [-6, 4] };
const RH = handPos(RELEASE, HXD, onGround(RELEASE, G));

const BrickR: React.FC<{ sl: Slot; sx?: number; sy?: number; rim: string; print?: boolean }> = ({ sl, sx = 1, sy = 1, rim, print }) => {
  const cx = sl.x + sl.w / 2, by = sl.y + BH;
  return (
    <g transform={`translate(${cx} ${by}) scale(${sx} ${sy}) translate(${-cx} ${-by})`}>
      <rect x={sl.x + 1} y={sl.y + 1} width={sl.w - 2} height={BH - 2} rx={2} fill={sl.roof ? BRK.roof : BRK.body} stroke={sl.roof ? BRK.roofEdge : BRK.edge} strokeWidth={2.2} />
      <line x1={sl.x + 4} y1={sl.y + 3.8} x2={sl.x + sl.w - 4} y2={sl.y + 3.8} stroke={rim || BRK.lite} strokeWidth={1.6} opacity={0.8} />
      {print && <path d={`M ${cx - 7} ${sl.y + 8} q 5 -3 9 1 q 3 4 -2 6 q -6 1 -7 -7 Z`} fill={BRK.print} opacity={0.8} />}
    </g>
  );
};
const FlyBrick: React.FC<{ x: number; y: number; w: number; a: number; op?: number }> = ({ x, y, w, a, op = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${a})`} opacity={op}>
    <rect x={-w / 2} y={-BH / 2} width={w} height={BH} rx={2} fill={BRK.body} stroke={BRK.edge} strokeWidth={2.2} />
    <line x1={-w / 2 + 3} y1={-BH / 2 + 2.8} x2={w / 2 - 3} y2={-BH / 2 + 2.8} stroke={BRK.lite} strokeWidth={1.6} opacity={0.75} />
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
const fatAt = (f: number) => prog(f, tDay(7), tDay(20));
const pauseOf = (f: number) => {
  const i = idxAt(BR.st, f);
  if (i < 0 || i >= NB - 1) return null;
  const e = BR.st[i] + BR.per[i];
  return f >= e ? { i, e, n: BR.st[i + 1] } : null;
};
const disAt = (f: number): Pose => {
  const i = idxAt(BR.st, f);
  if (i < 0) return track(f, [[0, P.lookUp], [s(0.4), P.lookUp], [BR.st[0], READY]]);
  if (f >= END_D) return track(f, [[END_D, tired(READY, 1)], [TWIN, P.lookUp], [TWIN + s(0.5), ONEUP]]);
  const k = fatAt(BR.st[i]), pz = pauseOf(f);
  if (!pz) return seg((f - BR.st[i]) / BR.per[i], throwKeys(k));
  const { e, n } = pz, g = n - e, r0 = tired(READY, k);
  return i === WIPE_I
    ? track(f, [[e, r0], [e + 0.3 * g, WIPE], [e + 0.65 * g, WIPE2], [n, r0]])
    : track(f, [[e, r0], [e + 0.25 * g, HANDS], [e + 0.75 * g, HANDS2], [n, r0]]);
};
const BLOOD_D = (f: number) => prog(f, tDay(13), tDay(21));
const disEmo = (f: number): Emo => {
  const k = fatAt(f), pz = pauseOf(f);
  const base: Emo = { lid: 0.1 + 0.32 * k, brow: 0.45 - 0.8 * k, mouth: -0.1 - 0.4 * k, open: k > 0.35 ? 0.1 + 0.25 * k * (0.5 + 0.5 * Math.sin(f / 6)) : 0,
    sweat: prog(f, tDay(8), tDay(12)), blood: BLOOD_D(f) };
  if (f >= END_D) return mixEmo(base, { ...base, lid: 0.42, brow: -0.1, mouth: 0.75, open: 0 }, prog(f, TWIN - 4, TWIN + 8)); // уставшая улыбка
  if (!pz) return base;
  const w = Math.min(prog(f, pz.e, pz.e + 6), 1 - prog(f, pz.n - 6, pz.n));
  return mixEmo(base, pz.i === WIPE_I ? { ...base, lid: 0.62, open: 0.75, brow: -0.45 } : { ...base, lid: 0.2, brow: -0.95, mouth: -0.85, open: 0 }, w);
};
/** Капли крови с кистей на пол (с DAY 14). */
const DROPS = Array.from({ length: 40 }, (_, k) => tDay(14) + k * 15).filter((t) => t < END_D);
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
          <>
            {lit > 0 && <ellipse cx={HX0 + 132} cy={G - BH * 3} rx={90 * lit} ry={55 * lit} fill="#FDE68A" opacity={0.35} />}
            <rect x={HX0 + 88} y={G - BH * 4} width={88} height={BH * 2} fill={lit > 0 ? "#FEF08A" : "#0b0e13"} stroke={BRK.edge} strokeWidth={3} />
            <line x1={HX0 + 132} y1={G - BH * 4} x2={HX0 + 132} y2={G - BH * 2} stroke={BRK.edge} strokeWidth={3} />
          </>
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
          return <BrickR key={k} sl={sl} rim={warm} print={LAND[k] > tDay(15) && random(`bp${k}`) < 0.6} sx={age < 8 ? lerp(1.12, 1, sp) : 1} sy={age < 8 ? lerp(0.82, 1, sp) : 1} />;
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
        {DROPS.map((t0, k) => {
          const a = f - t0;
          if (a < 0) return null;
          const q = disAt(t0), h = handPos(q, HXD, onGround(q, G)), y = h.y + 6 + 0.45 * a * a;
          return y < G ? <circle key={k} cx={h.x} cy={y} r={2.2} fill={BLOOD} />
            : <ellipse key={k} cx={h.x} cy={G + 1.5} rx={3 + random(`dr${k}`) * 2} ry={1.5} fill={BLOOD} opacity={0.8} />;
        })}
        <Stick x={HXD} y={onGround(pose, G)} pose={pose} color={mixHex(C.white, "#fff6dd", p)} rim={warm} rimDir={1} emo={disEmo(f)} liveSpeed={1 + 0.6 * fatAt(f)}
          holdF={inHand ? { node: <g><rect x={-22} y={-12} width={44} height={BH} rx={2} fill={BRK.body} stroke={BRK.edge} strokeWidth={2.2} />
            {BLOOD_D(f) > 0.3 && <path d="M -6 -10 q 6 -2 10 2 q 2 5 -4 6 Z" fill={BRK.print} opacity={0.85} />}</g>, level: true } : undefined} />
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
        <Say f={f} a={s(0.2)} b={s(2.4)} x={HXD + 40} y={112} text="NO MOOD. ^DOING IT ANYWAY.^" />
        <Say f={f} a={s(5.6)} b={s(7.4)} x={HXD} y={112} text="UGLY IS ^FINE.^" />
        <Say f={f} a={BR.st[WIPE_I] + BR.per[WIPE_I]} b={BR.st[WIPE_I] + BR.per[WIPE_I] + s(1.6)} x={HXD} y={112} text="*TIRED.* ^STILL HERE.^" />
        <Say f={f} a={BR.st[HANDS_I] + BR.per[HANDS_I]} b={BR.st[HANDS_I] + BR.per[HANDS_I] + s(1.2)} x={HXD} y={112} text="IT *HURTS.*" />
        <Say f={f} a={BR.st[HANDS_I] + BR.per[HANDS_I] + s(1.3)} b={BR.st[HANDS_I] + BR.per[HANDS_I] + s(2.9)} x={HXD} y={112} text="ONE MORE ^BRICK.^" />
        <Say f={f} a={s(20)} b={s(21.8)} x={HXD} y={112} text="^SHOW UP.^" />
      </g>
    </>
  );
};

/* ───────── OBSESSION: зависимость — кривая башня «ещё один, ещё один» ───────── */
const OX = 330, TX = 600, NL = 12;
type OSlot = { cx: number; cy: number; rot: number; L: number; j: number };
const drift = (L: number) => 1.0 * L + 0.16 * L * L; // без фундамента и отвеса — уводит вправо
const OSL: OSlot[] = (() => {
  const out: OSlot[] = [];
  for (let L = 0; L < NL; L++) for (let j = 0; j < 2; j++)
    out.push({ cx: TX + (j ? 22 : -22) + drift(L) + (random(`oj${L}${j}`) - 0.5) * 8, cy: G - BH * (L + 0.5), rot: (random(`or${L}${j}`) - 0.5) * (3 + 0.7 * L), L, j });
  out.push({ cx: TX + drift(NL) + 4, cy: G - BH * (NL + 0.5), rot: 9, L: NL, j: 0 }); // «ещё один» — последний
  return out;
})();
const NO = OSL.length;
const OB = (() => {
  const st: number[] = [], per: number[] = [];
  let t = s(0.4); // начинает сразу, без раскачки
  for (let i = 0; i < NO; i++) { const iv = (i < NO - 1 ? lerp(0.5, 0.4, i / (NO - 2)) : 0.7) * FPS; st.push(t); per.push(iv); t += iv; }
  return { st, per };
})();
const OREL = OB.st.map((t, i) => t + 0.4 * OB.per[i]);
const OFLY = OB.per.map((p) => Math.max(6, 0.3 * p));
const OLAND = OREL.map((r, i) => r + OFLY[i]);
const W0 = Math.ceil(OLAND[NO - 1]), T_COL = W0 + s(0.9), TP = 9; // шатается → валится
const END_O = OB.st[NO - 1] + OB.per[NO - 1];
const R0 = Math.round(tDay(25.5)), T_PLACE = R0 + s(2.6); // срыв: снова «ещё один»
const READY_O: Pose = { lean: 12, head: 4, aF: [24, 40], aB: [10, 40], lF: [14, 16], lB: [-10, 14] };
const THROW_O: K[] = [[0, READY_O], [0.12, PICK], [0.25, COCK], [0.4, RELEASE], [0.62, FOLLOW], [1, READY_O]];
const SHIELD: Pose = { lean: -14, head: 12, aF: [150, 100], aB: [135, 100], lF: [12, 14], lB: [-16, 10] };
const STARE: Pose = { lean: 4, head: 16, aF: [4, 6], aB: [-4, 6], lF: [5, 2], lB: [-5, 2] };
const STOOP: Pose = { lean: 14, head: 18, aF: [8, 10], aB: [-2, 10], lF: [6, 6], lB: [-6, 6] };
const ORH = handPos(RELEASE, OX, onGround(RELEASE, G));
const rotAt = (x: number, y: number, px: number, py: number, deg: number) => {
  const a = (deg * Math.PI) / 180, dx = x - px, dy = y - py;
  return { x: px + dx * Math.cos(a) - dy * Math.sin(a), y: py + dx * Math.sin(a) + dy * Math.cos(a) };
};
const wob = (f: number) => {
  if (f < W0) return 0.5 * Math.sin(f / 5) * (OLAND.filter((l) => f >= l).length / NO);
  const g = clamp((f - W0) / (T_COL - W0), 0, 1);
  return (1.5 + 5 * g) * Math.sin((f - W0) / 2.6);
};
const topple = (t: number) => wob(T_COL) + 40 * (clamp(t, 0, TP) / TP) ** 2;
/** Положение кирпича башни: стоит / качается / валится и катится в завал. */
const obPos = (k: number, f: number) => {
  const b = OSL[k];
  if (f < T_COL) { const q = rotAt(b.cx, b.cy, TX, G, wob(f)); return { ...q, r: b.rot + wob(f) }; }
  const t = f - T_COL;
  if (t <= TP) { const q = rotAt(b.cx, b.cy, TX, G, topple(t)); return { ...q, r: b.rot + topple(t) }; }
  const p1 = rotAt(b.cx, b.cy, TX, G, topple(TP)), D = 8 + b.L * 1.0, u = clamp((t - TP) / D, 0, 1);
  const rx = TX + 20 + b.L * 15 + b.j * 24 + (random(`rx${k}`) - 0.5) * 40, ry = G - BH / 2 - (random(`ry${k}`) < 0.3 ? BH * 0.8 : 0);
  const a2 = t - TP - D, hop = a2 >= 0 && a2 < 7 ? 9 * (a2 / 7) * (1 - a2 / 7) * 4 * (1 - b.L / 14) : 0;
  return { x: lerp(p1.x, rx, u), y: p1.y + (ry - p1.y) * u * u - hop, r: lerp(b.rot + topple(TP), (random(`rf${k}`) - 0.5) * 150, u) };
};
const obsAt = (f: number): Pose => {
  const i = idxAt(OB.st, f);
  if (i < 0) return READY_O;
  if (f < END_O) return seg((f - OB.st[i]) / OB.per[i], THROW_O);
  if (f < T_COL) return track(f, [[END_O, READY_O], [END_O + 8, P.lookUp]]);
  if (f < R0) return track(f, [[T_COL, P.lookUp], [T_COL + 5, SHIELD], [T_COL + s(0.7), SHIELD], [T_COL + s(1.3), STARE], [T_COL + s(2.0), P.kneel], [T_COL + s(2.9), P.hug]]);
  return track(f, [[R0, P.hug], [R0 + s(0.8), STOOP], [R0 + s(1.3), PICK], [R0 + s(1.9), P.carry], [T_PLACE, P.bend], [T_PLACE + s(0.7), STOOP]]);
};
const obsEmo = (f: number): Emo => {
  const k = prog(f, s(2), s(11));
  return emoAt(f, [
    [0, { wide: 0.8, brow: 0.6, mouth: 0.6, lid: 0, tremble: 0.15, sweat: 0.3 }],
    [s(2), { wide: 0.8 + 0.2 * k, brow: 0.6 + 0.3 * k, mouth: lerp(0.6, -0.15, k), lid: 0, bags: k, red: 0.9 * k, tremble: 0.15 + 0.75 * k, sweat: 0.4 + 0.5 * k }],
    [END_O, { wide: 1, brow: 0.9, mouth: -0.1, open: 0.3, bags: 1, red: 0.9, tremble: 0.9, sweat: 0.9 }],
    [T_COL, { wide: 1, brow: -0.25, mouth: 0, open: 0.85, bags: 1, red: 0.9, tremble: 0.6 }],
    [T_COL + s(1.3), { lid: 0.5, brow: -1, mouth: -0.85, tear: 1, bags: 1, red: 0.7, tremble: 0.25 }, ],
    [R0, { wide: 0.5, lid: 0.1, brow: -0.5, mouth: -0.35, bags: 1, red: 0.9, tremble: 1, sweat: 0.6 }],
  ], 8);
};
const Obsession: React.FC<LaneProps> = ({ f }) => {
  const i = idxAt(OB.st, f), building = i >= 0 && f < END_O;
  const u = building ? (f - OB.st[i]) / OB.per[i] : -1;
  const pose = drag(obsAt, f, building ? clamp(OB.per[i] / 22, 0.3, 1) : 1);
  const brickNode = <rect x={-22} y={-12} width={44} height={BH} rx={2} fill={BRK.body} stroke={BRK.edge} strokeWidth={2.2} />;
  const inHand = (building && u >= 0.12 && u < 0.4) || (f >= R0 + s(1.3) && f < T_PLACE + 4);
  const k = prog(f, s(2), s(11)), fallen = prog(f, T_COL, T_COL + s(1.5));
  const tint = mixHex(mixHex(C.white, "#ff9a9a", k), "#a3a9b3", fallen); // мания краснит, после обвала — серый
  const lampC = mixHex("#FBBF24", "#F87171", prog(f, s(3), s(11)));
  // лампа на шнуре: после обвала раскачивается и мигает
  const ta = f - T_COL, swing = ta > 0 ? 22 * Math.exp(-ta / 45) * Math.sin(ta / 6) : 1.5 * Math.sin(f / 23);
  const flick = ta > 0 && ta < s(2.5) && random(`fl${Math.floor(f / 2)}`) < 0.35 ? 0.25 : 1;
  const lampOn = (1 - 0.55 * prog(f, T_COL + s(2), T_COL + s(3.5))) * flick;
  const BX = 470, BY = 24, cord = 62, la = (swing * Math.PI) / 180, lx = BX + cord * Math.sin(la), ly = BY + cord * Math.cos(la);
  // тряска: каждый кирпич слегка, обвал — сильно
  let amp = 0;
  OLAND.forEach((l) => { const a = f - l; if (f < T_COL && a >= 0 && a < 5) amp = Math.max(amp, 2.5 * (1 - a / 5)); });
  const ia = f - (T_COL + TP + 6); if (ia >= 0 && ia < 12) amp = Math.max(amp, 8 * (1 - ia / 12));
  const dx = amp * (f % 2 ? 1 : -1), dy = amp * 0.5 * (f % 2 ? -1 : 1);
  const placed = f >= T_PLACE;
  const PB = handPos(P.bend, OX, onGround(P.bend, G));
  return (
    <>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="o1d" />
      <polygon points={`${lx - 12},${ly + 8} ${lx + 12},${ly + 8} ${lx + 260 + 2 * swing},${G} ${lx - 260 + 2 * swing},${G}`} fill={lampC} opacity={0.16 * lampOn} />
      <g transform={`translate(${dx} ${dy})`}>
        <Floor />
        <CShadow x={TX + (f > T_COL ? 110 : 10)} w={f > T_COL ? 300 : 120} op={0.35} />
        <CShadow x={OX} w={80} /><CShadow x={236} w={110} />
        <BrickR sl={{ x: 192, y: G - BH, w: 44, roof: false }} rim={lampC} /><BrickR sl={{ x: 236, y: G - BH, w: 44, roof: false }} rim={lampC} />
        <BrickR sl={{ x: 214, y: G - 2 * BH, w: 44, roof: false }} rim={lampC} />
        {OSL.map((b, q) => {
          if (f < OLAND[q]) return null;
          const p = obPos(q, f), age = f - OLAND[q];
          const sp = spring({ frame: age, fps: FPS, config: { damping: 12, stiffness: 300 } }), sq = f < T_COL && age < 8;
          return (
            <g key={q} transform={`translate(${p.x} ${p.y}) rotate(${p.r}) scale(${sq ? lerp(1.14, 1, sp) : 1} ${sq ? lerp(0.8, 1, sp) : 1})`}>
              <rect x={-21} y={-BH / 2 + 1} width={42} height={BH - 2} rx={2} fill={BRK.body} stroke={BRK.edge} strokeWidth={2.2} />
              <line x1={-17} y1={-BH / 2 + 3.8} x2={17} y2={-BH / 2 + 3.8} stroke={lampC} strokeWidth={1.6} opacity={0.8 * lampOn} />
            </g>
          );
        })}
        {/* пыль обвала */}
        {f > T_COL + TP && Array.from({ length: 12 }, (_, q) => {
          const a = (f - T_COL - TP - (q % 4) * 3) / 50;
          if (a < 0 || a > 1) return null;
          return <circle key={q} cx={TX + 10 + q * 20 + 30 * a * (random(`dd${q}`) - 0.3)} cy={G - 10 - 60 * a * random(`dy${q}`)} r={12 + 40 * a} fill="#8f8577" opacity={0.4 * (1 - a)} />;
        })}
        {placed && <g transform={`translate(${PB.x} ${G - BH / 2})`}>{brickNode}</g>}
        <Stick x={OX} y={onGround(pose, G)} pose={pose} color={tint} rim={lampOn > 0.5 ? lampC : undefined} rimDir={1} emo={obsEmo(f)}
          liveSpeed={1 + 2.5 * k} holdF={inHand ? { node: brickNode, level: true } : undefined} />
        {OSL.map((b, q) => {
          if (f < OREL[q] || f >= OLAND[q]) return null;
          const h = 50 + 0.1 * Math.abs(b.cx - ORH.x), t = (f - OREL[q]) / OFLY[q];
          const x = lerp(ORH.x, b.cx, t), y = lerp(ORH.y, b.cy, t) - 4 * h * t * (1 - t);
          return <FlyBrick key={q} x={x} y={y} w={44} a={200 * t} />;
        })}
      </g>
      {/* лампочка */}
      <line x1={BX} y1={-10} x2={lx} y2={ly} stroke="#4a5260" strokeWidth={2} />
      <circle cx={lx} cy={ly + 6} r={18} fill={lampC} opacity={0.25 * lampOn} />
      <circle cx={lx} cy={ly + 6} r={8} fill={lampOn > 0.5 ? "#FFF3C4" : "#5b4a2a"} stroke={C.line} strokeWidth={2} />
      <Say f={f} a={s(0.3)} b={s(2.3)} x={OX - 30} y={112} text="*MORE.* I CAN'T STOP." />
      <Say f={f} a={s(4.6)} b={s(6.4)} x={OX - 30} y={112} text="NO SLEEP. *NO BREAKS.*" />
      <Say f={f} a={s(8.4)} b={s(10)} x={OX - 30} y={112} text="*FASTER!*" />
      <Say f={f} a={OB.st[NO - 1] - 4} b={T_COL - 2} x={OX - 30} y={112} text="ONE *MORE…*" />
      <Say f={f} a={T_COL + s(2.2)} b={T_COL + s(4.6)} x={OX + 40} y={112} text="WHY DO I FEEL SO  *EMPTY?*" />
      <Say f={f} a={R0 + s(1.4)} b={R0 + s(3.6)} x={OX + 20} y={112} text="JUST ONE… *MORE.*" />
    </>
  );
};

/* ───────── MOTIVATION: живёт на эмоциях — стартует с огнём, выдыхается, «подзаряжается» роликами и бросает снова ───────── */
const MX = 330, CX = 100, COUCH_X = 40; // рабочее место, где сидит, кресло
const MSL: Slot[] = [
  ...Array.from({ length: 6 }, (_, k) => ({ x: 560 + k * 44, y: G - BH, w: 44, roof: false })),
  ...Array.from({ length: 5 }, (_, k) => ({ x: 582 + k * 44, y: G - 2 * BH, w: 44, roof: false })),
];
const MB = (() => {
  const st: number[] = [], per: number[] = [];
  const add = (t0: number, n: number, iv: number) => { let t = t0; for (let i = 0; i < n; i++) { st.push(t); per.push(iv * FPS); t += iv * FPS; } return t; };
  const q1 = add(add(s(0.6), 5, 0.38), 2, 0.8); // заряд 1: 5 с огнём, 2 вяло
  const spike = s(8.6), run1 = spike + s(1.2);
  const q2 = add(add(run1, 3, 0.38), 1, 0.9); // заряд 2: 3 с огнём, 1 вяло
  return { st, per, q1, spike, run1, q2 };
})();
const Q1 = MB.q1, W1A = Q1 + s(0.7), W1B = W1A + s(1.0), PH1 = W1B + s(0.5);
const SPIKE = MB.spike, RUN0 = SPIKE + s(0.6), RUN1 = MB.run1;
const Q2 = MB.q2, W2A = Q2 + s(0.7), W2B = W2A + s(1.0), PH2 = W2B + s(0.5);
const G0 = PH2 + s(0.8), G1 = G0 + s(2.6); // укол вины на кресле
const T_DROP = tDay(25), T_SLEEP = tDay(25.6);
const FAST = (i: number) => MB.per[i] < 0.5 * FPS;
const MREL = MB.st.map((t, i) => t + (FAST(i) ? 0.4 : 0.45) * MB.per[i]);
const MFLY = MB.per.map((p) => Math.max(6, 0.3 * p));
const MLAND = MREL.map((r, i) => r + MFLY[i]);
const READY_M: Pose = { lean: -2, head: -8, aF: [22, 34], aB: [-12, 26], lF: [10, 10], lB: [-10, 8] }; // заведён
const READY_S: Pose = { lean: 12, head: 16, aF: [4, 8], aB: [-4, 8], lF: [5, 2], lB: [-5, 2] }; // скучно
const THROW_M: K[] = [[0, READY_M], [0.12, PICK], [0.25, COCK], [0.4, RELEASE], [0.62, FOLLOW], [1, READY_M]];
const THROW_S: K[] = [[0, READY_S], [0.14, PICK], [0.3, { ...COCK, aF: [165, 60], lean: -4 }], [0.45, { ...RELEASE, aF: [100, 12], lean: 8 }], [0.68, READY_S], [1, READY_S]];
const BORED: Pose = { lean: 8, head: 22, aF: [-4, 6], aB: [-8, 6], lF: [4, 2], lB: [-4, 2] };
const SLEEP2: Pose = { ...P.sitSleep, lean: -18, head: -24 };
const GUILT: Pose = { ...P.sit, lean: -8, head: -6, aF: [34, 70], aB: [22, 40] };
const SIGH: Pose = { ...P.sit, lean: -17, head: 14, aF: [28, 58], aB: [20, 36] };
const PHONE_CYC: Pose[] = [P.sitPhone, { ...P.sitPhone, aF: [42, 97], head: 18 }, P.sitPhone, { ...P.sitPhone, aF: [44, 99], head: 13 }];
const MRH = handPos(RELEASE, MX, onGround(RELEASE, G));
/** Телефон: мотивационные ролики — «огонёк» и бегущая лента. */
const Phone2: React.FC<{ on: number; f: number }> = ({ on, f }) => (
  <g>
    <rect x={-10} y={-38} width={20} height={34} rx={4} fill="#0f1622" stroke="#64748b" strokeWidth={2} />
    <rect x={-7} y={-35} width={14} height={28} rx={2} fill="#1d4ed8" opacity={0.2 + 0.8 * on} />
    {on > 0.1 && <path d="M 0 -31 q 5 6 2 10 q 3 -1 3 -4 q 4 5 -1 9 q -7 2 -8 -5 q 0 -5 4 -10 Z" fill="#F97316" opacity={on} />}
    {on > 0.1 && [0, 1].map((k) => <rect key={k} x={-5} y={-12 + k * 4 - ((f * 1.2) % 4)} width={10} height={2} rx={1} fill="#eaf3ff" opacity={0.8 * on} />)}
  </g>
);
const couch = (f: number, sit: number) =>
  f < sit + s(0.5) ? track(f, [[sit, P.stand], [sit + 10, P.sit], [sit + s(0.5), P.sitPhone]]) : cycle(f, PHONE_CYC, 22);
const motAt = (f: number): Pose => {
  const i = idxAt(MB.st, f);
  if (i < 0) return READY_M;
  if (f < MB.st[i] + MB.per[i]) return seg((f - MB.st[i]) / MB.per[i], FAST(i) ? THROW_M : THROW_S);
  if (f < W1A) return track(f, [[Q1, READY_S], [Q1 + 8, BORED]]);
  if (f < W1B) return cycle(f, WALK, 16);
  if (f < SPIKE) return couch(f, W1B);
  if (f < RUN0) return track(f, [[SPIKE, P.sitPhone], [SPIKE + 6, P.stand], [SPIKE + 11, P.cheer], [RUN0, P.cheer]]);
  if (f < RUN1) return cycle(f, RUN, 12);
  if (f < W2A) return track(f, [[Q2, READY_S], [Q2 + 8, BORED]]);
  if (f < W2B) return cycle(f, WALK, 18);
  if (f >= G0 && f < G1) return track(f, [[G0, P.sitPhone], [G0 + s(0.5), GUILT], [G0 + s(1.1), GUILT], [G0 + s(1.7), SIGH], [G1 - s(0.3), SIGH], [G1, P.sitPhone]]);
  if (f < T_DROP) return couch(f, W2B);
  if (f < T_SLEEP) return track(f, [[T_DROP, P.sitPhone], [T_DROP + 6, { ...P.sitPhone, aF: [30, 60] }], [T_SLEEP, P.sitSleep]]);
  return cycle(f, [P.sitSleep, SLEEP2], 50);
};
const motX = (f: number) => {
  if (f >= W1A && f < W1B) return { x: lerp(MX, CX, (f - W1A) / (W1B - W1A)), face: -1 };
  if (f >= W1B && f < RUN0) return { x: CX, face: 1 };
  if (f >= RUN0 && f < RUN1) return { x: lerp(CX, MX, (f - RUN0) / (RUN1 - RUN0)), face: 1 };
  if (f >= W2A && f < W2B) return { x: lerp(MX, CX, (f - W2A) / (W2B - W2A)), face: -1 };
  if (f >= W2B) return { x: CX, face: 1 };
  return { x: MX, face: 1 };
};
const motEmo = (f: number): Emo => emoAt(f, [
  [0, { wide: 0.6, brow: 0.5, mouth: 0.85, lid: 0 }], // «чувствую — летим!»
  [MB.st[5], { lid: 0.35, brow: -0.1, mouth: -0.25 }], // ряд надоел
  [Q1 + 4, { lid: 0.45, brow: -0.3, mouth: -0.45 }], // «скучно»
  [PH1, { lid: 0.25, brow: 0.1, mouth: 0.35, look: -1 }], // ролики: дофамин
  [SPIKE + 4, { wide: 0.7, brow: 0.6, mouth: 0.8, lid: 0 }], // новый заряд
  [MB.st[10], { lid: 0.35, brow: -0.2, mouth: -0.3 }],
  [Q2 + 4, { lid: 0.45, brow: -0.45, mouth: -0.5 }],
  [PH2, { lid: 0.35, brow: -0.1, mouth: 0.1, look: -1, bags: 0.25 }],
  [G0 + s(0.4), { lid: 0.2, brow: -0.9, mouth: -0.6, look: 0.4, bags: 0.3 }], // вина
  [G0 + s(1.6), { lid: 0.55, brow: -0.8, mouth: -0.7, open: 0.4, bags: 0.4 }], // вздох
  [G1, { lid: 0.5, brow: -0.5, mouth: -0.3, look: -1, bags: 0.45 }], // снова в ленту
  [T_DROP + 6, { lid: 1, brow: -0.4, mouth: -0.35, bags: 0.45 }],
], 8);
const Motivation: React.FC<LaneProps> = ({ f }) => {
  const { x, face } = motX(f);
  const pose = drag(motAt, f);
  const y = onGround(pose, G);
  const i = idxAt(MB.st, f), inThrow = i >= 0 && f < MB.st[i] + MB.per[i];
  const u = inThrow ? (f - MB.st[i]) / MB.per[i] : -1;
  const brickIn = inThrow && u >= (FAST(i) ? 0.12 : 0.14) && u < (FAST(i) ? 0.4 : 0.45);
  const phoneIn = (f >= PH1 - 4 && f < SPIKE + 4) || (f >= PH2 - 4 && f < T_DROP + 6);
  const on = f < T_DROP ? 1 : 1 - prog(f, T_DROP + 4, T_DROP + 14);
  const fall = prog(f, T_DROP + 6, T_DROP + 14);
  const h0 = handPos(P.sitPhone, CX, onGround(P.sitPhone, G));
  return (
    <>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="m1d" />
      <Floor />
      <CShadow x={COUCH_X + 56} w={150} /><CShadow x={x} w={70} op={0.3} /><CShadow x={680} w={300} op={0.25} />
      <Couch x={COUCH_X} />
      <BrickR sl={{ x: 192, y: G - BH, w: 44, roof: false }} rim="" /><BrickR sl={{ x: 236, y: G - BH, w: 44, roof: false }} rim="" />
      <BrickR sl={{ x: 214, y: G - 2 * BH, w: 44, roof: false }} rim="" />
      {MSL.map((sl, k) => {
        if (f < MLAND[k]) return null;
        const age = f - MLAND[k], sp = spring({ frame: age, fps: FPS, config: { damping: 14, stiffness: 260 } });
        return <BrickR key={k} sl={sl} rim="" sx={age < 8 ? lerp(1.12, 1, sp) : 1} sy={age < 8 ? lerp(0.82, 1, sp) : 1} />;
      })}
      {MSL.map((sl, k) => {
        const age = f - MLAND[k];
        return age >= 0 && age < 14 ? <Sparks key={k} k={k + 200} x={sl.x + sl.w / 2} y={sl.y + BH - 4} age={age} /> : null;
      })}
      <defs><radialGradient id="ph1"><stop offset="0" stopColor="#60A5FA" stopOpacity={0.8} /><stop offset="1" stopColor="#60A5FA" stopOpacity={0} /></radialGradient></defs>
      {phoneIn && on > 0 && (() => { const hp = handPos(pose, x, y, face); return <circle cx={hp.x} cy={hp.y - 20} r={120} fill="url(#ph1)" opacity={0.42 * on} style={{ mixBlendMode: "screen" }} />; })()}
      <Stick x={x} y={y} pose={pose} face={face} emo={motEmo(f)} rim={phoneIn && on > 0.2 ? "#60A5FA" : undefined} rimDir={1}
        holdF={brickIn ? { node: BRICK_HELD, level: true } : phoneIn ? { node: <Phone2 on={on} f={f} />, level: true } : undefined} />
      {MSL.map((sl, k) => {
        if (f < MREL[k] || f >= MLAND[k]) return null;
        const ex = sl.x + sl.w / 2, ey = sl.y + BH / 2, h = 60 + 0.12 * Math.abs(ex - MRH.x), t = (f - MREL[k]) / MFLY[k];
        return <FlyBrick key={k} x={lerp(MRH.x, ex, t)} y={lerp(MRH.y, ey, t) - 4 * h * t * (1 - t)} w={44} a={180 * t} />;
      })}
      {f >= T_DROP + 6 && (
        <g transform={`translate(${lerp(h0.x, CX + 60, fall)} ${lerp(h0.y - 20, G - 4, fall * fall)}) rotate(${100 * fall})`}><Phone2 on={0} f={f} /></g>
      )}
      <rect x={-400} y={-1600} width={1880} height={2100} fill="#000" opacity={0.32 * prog(f, T_DROP + 6, T_DROP + 20)} />
      <Zzz f={f} a={tDay(26)} x={CX + 22} y={150} />
      <Say f={f} a={s(0.2)} b={s(2.2)} x={MX + 40} y={112} text="I FEEL IT! *LET'S GO!*" />
      <Say f={f} a={Q1 - 4} b={Q1 + s(1.6)} x={MX} y={112} text="UGH. *BORING.*" />
      <Say f={f} a={PH1 + s(0.4)} b={SPIKE - 4} x={CX + 200} y={142} text="I NEED MORE *MOTIVATION.*" />
      <Say f={f} a={SPIKE} b={RUN1 + s(0.6)} x={MX} y={112} text="OKAY! *FOR REAL THIS TIME!*" />
      <Say f={f} a={Q2 - 4} b={Q2 + s(1.8)} x={MX} y={112} text="...*TOMORROW.*" />
      <Say f={f} a={G0 + s(0.5)} b={G0 + s(2.3)} x={CX + 200} y={142} text="WHAT'S WRONG WITH *ME?*" />
      <Say f={f} a={G1 + s(0.2)} b={T_DROP - 4} x={CX + 200} y={142} text="JUST ONE MORE *VIDEO.*" />
    </>
  );
};

/* ───────── звук: только фоли ───────── */
/** v5: только реалистичные фоли и мало — ночной фон, кладка кирпича, обвал, вибрация/падение телефона, щелчок света, штамп.
 * Без свистов, «кирки», вздохов и сопения. В каскаде DAY 21–30 звучит каждый 3-й кирпич, у одержимости — тихо и редко. */
type Cue = [string, number, number, number];
const BRS = (k: number) => `real_brick_set_${[0, 2, 3, 1][k % 4]}.wav`;
const SFX: Cue[] = [
  ["real_amb_night.wav", 0, 0.6, MS_FRAMES],
  ...LAND.map((l, k): Cue | null => (k < 20 || (k - 20) % 3 === 0 || k === NB - 1 ? [BRS(k), l, k === NB - 1 ? 0.8 : k < 20 ? 0.65 : 0.45, 20] : null)).filter((c): c is Cue => !!c),
  ...OLAND.map((l, k): Cue | null => (k % 3 === 1 ? [BRS(k + 1), l, 0.18, 18] : null)).filter((c): c is Cue => !!c),
  ...MLAND.map((l, k): Cue => [BRS(k + 2), l, FAST(k) ? 0.3 : 0.22, 18]),
  ["real_tower_collapse.wav", T_COL + 3, 0.75, s(3.2)],
  ...[PH1 + s(0.3), PH2 + s(0.3), G1 + s(0.2)].map((t): Cue => ["real_phone_buzz.wav", t, 0.16, s(0.8)]),
  ["real_phone_drop.wav", T_DROP + 13, 0.5, s(1)],
  ["real_light_on.wav", TWIN - 1, 0.5, s(0.7)],
  ["real_stamp.wav", TWIN + 8, 0.7, s(1)],
];

export const EP01: Episode = {
  title: "WHO ACTUALLY ^FINISHES?^",
  lanes: [Motivation, Obsession, Discipline],
  winner: 2,
  tWin: TWIN,
  focusX: 640,
  stamps: [`QUIT ON DAY ${Math.floor(dayF(Q2))}`, `BURNED OUT ON DAY ${Math.floor(dayF(T_COL))}`, null],
  quote: "MOTIVATION *FADES.* | OBSESSION *BURNS OUT.* | DISCIPLINE ^BUILDS.^",
  motto: ["RUNS ON FEELINGS", "CAN'T STOP · NEEDS MORE", "TIRED · SHOWS UP ANYWAY"],
  corner: (_i, f) => `DAY ${clamp(Math.floor(dayF(f)), 1, 30)}`,
  ep: "EP 01",
  progress: (i, f) => (i === 0 ? MLAND.filter((l) => f >= l).length / NB : i === 1 ? (f < T_COL + TP ? OLAND.filter((l) => f >= l).length : f >= T_PLACE ? 1 : 0) / NB : LAND.filter((l) => f >= l).length / NB),
  score: [0, 0, 1],
  sfx: SFX,
};
