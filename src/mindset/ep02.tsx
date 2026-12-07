/** MINDSET-02 «WHO TAKES THE LEAP?» — побеждает MOTIVATION. Ночь, обрыв: с каждым днём пропасть шире.
 * MOTIVATION дважды тормозит у края (страх), «заряжается» роликами — и на пике эмоции перепрыгивает самую широкую пропасть.
 * OBSESSION — зависимость от подготовки: прыгает через меловую линию «ещё раз», без отдыха, пока не отказывают ноги.
 * DISCIPLINE строит мост доска за доской — ровно, с перерывами, но пропасть растёт быстрее моста. */
import React from "react";
import { random } from "remotion";
import { Burst, C, Dust, Emo, FONT, FPS, LaneBg, P, Pose, RUN, Say, Stick, WALK, clamp, cycle, drag, lerp, mixHex, onGround, s, track } from "./kit";
import { G } from "./props";
import { Episode, LaneProps, MS_FRAMES } from "./Mindset";
import { CShadow, K, ShadowDefs, emoAt, seg } from "./common";

const SC = 0.8;
const LIFT = 50; // камера выше: виден обрыв и глубина пропасти
const SY = 112 + LIFT; // строка реплик
const EDGE = 470; // край нашего обрыва
const lin = (f: number, a: number, b: number) => clamp((f - a) / Math.max(1, b - a), 0, 1);

/* ── хронометраж MOTIVATION (он же задаёт победу) ── */
const HOME = 150, RUNEND = EDGE - 46;
const RA0 = s(1.6), RA1 = s(2.7), SK1 = s(3.2), BK1 = s(4.2), HM1 = s(5.8);
const PH0 = s(6.3), PH1 = s(10.0), HY2 = s(10.4), RB0 = s(10.9), RB1 = s(12.0), SK2 = s(12.5), BK2 = s(13.6), HM2 = s(15.2);
const LOOK = s(17.3), UP = s(18.0), BACK0 = s(18.8), BACK1 = s(19.6), SP0 = s(19.9), JUMP = s(21.5);
const TWIN = s(22.3);
const gapAt = (f: number) => lerp(110, 290, lin(f, s(0.5), TWIN));
const FX = (f: number) => EDGE + gapAt(f);
const LX = FX(TWIN) + 60;
const dayOf = (f: number) => clamp(1 + (29 * (f - s(0.5))) / (TWIN - s(0.5)), 1, 30);

/* ── мир: два обрыва, пропасть с дымкой, флаг на том берегу ── */
const jag = (seed: string, side: number) => [0, 24, 55, 92, 135, 185].map((dy, i) => [side * ((i % 2 ? -9 : 5) + (random(`${seed}${i}`) - 0.5) * 10), G + dy] as const);
const JL = jag("jl", -1), JR = jag("jr", 1);
const World: React.FC<{ f: number; seed: string; glowX: number; glowC: string; glowOp?: number }> = ({ f, seed, glowX, glowC, glowOp = 0.35 }) => {
  const fx = FX(f), px = fx + 170;
  const left = `-400,${G} ${JL.map(([dx, y]) => `${EDGE + dx},${y}`).join(" ")} ${EDGE - 20},430 -400,430`;
  const right = `1480,${G} 1480,430 ${fx + 20},430 ${[...JR].reverse().map(([dx, y]) => `${fx + dx},${y}`).join(" ")}`;
  const cloth = Array.from({ length: 7 }, (_, i) => [px + i * 10, G - 128 + 4.5 * Math.sin(f / 5 - i * 0.9) * (i / 6)] as const);
  return (
    <g>
      <defs>
        <linearGradient id={`rock${seed}`} x1="0" y1={G} x2="0" y2="430" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#2c2722" /><stop offset="1" stopColor="#100d0b" /></linearGradient>
        <linearGradient id={`chasm${seed}`} x1="0" y1={G} x2="0" y2="430" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#0b0f17" /><stop offset="1" stopColor="#020304" /></linearGradient>
        <radialGradient id={`hg${seed}`}><stop offset="0" stopColor={glowC} stopOpacity={1} /><stop offset="1" stopColor={glowC} stopOpacity={0} /></radialGradient>
        <radialGradient id={`fg${seed}`}><stop offset="0" stopColor="#FCD34D" stopOpacity={0.55} /><stop offset="1" stopColor="#F59E0B" stopOpacity={0} /></radialGradient>
      </defs>
      {/* звёзды и луна — видны, когда дорожка победителя раскрывается на весь экран */}
      {Array.from({ length: 40 }, (_, i) => <circle key={i} cx={random(`${seed}sx${i}`) * 1080} cy={-800 + random(`${seed}sy${i}`) * 900} r={1 + random(`${seed}sr${i}`) * 1.4} fill="#cfd8e6" opacity={0.25 + 0.4 * random(`${seed}so${i}`)} />)}
      <circle cx={930} cy={-150} r={34} fill="#d9dfe8" opacity={0.16} />
      <polygon points={`-400,330 ${Array.from({ length: 23 }, (_, i) => `${-400 + i * 85},${262 + 26 * random(`ridge${i}`)}`).join(" ")} 1480,330`} fill="#0a0e16" />
      <rect x={EDGE - 40} y={G - 2} width={fx - EDGE + 80} height={440 - G} fill={`url(#chasm${seed})`} />
      <ellipse cx={(EDGE + fx) / 2} cy={420} rx={(fx - EDGE) * 0.8} ry={40} fill="#9fb3c8" opacity={0.07} />
      <circle cx={px + 30} cy={G - 100} r={150} fill={`url(#fg${seed})`} style={{ mixBlendMode: "screen" }} />
      {[left, right].map((pts, k) => <polygon key={k} points={pts} fill={`url(#rock${seed})`} stroke="#4a4038" strokeWidth={2} />)}
      <line x1={-400} y1={G} x2={EDGE + JL[0][0]} y2={G} stroke="#6b5f54" strokeWidth={3} />
      <line x1={fx + JR[0][0]} y1={G} x2={1480} y2={G} stroke="#6b5f54" strokeWidth={3} />
      {Array.from({ length: 34 }, (_, i) => {
        const far = i % 2 === 1, x = far ? fx + 16 + random(`${seed}rx${i}`) * 280 : -20 + random(`${seed}rx${i}`) * (EDGE - 30), yy = G + 14 + random(`${seed}ry${i}`) * 80, r = 3 + random(`${seed}rr${i}`) * 7;
        return <ellipse key={i} cx={x} cy={yy} rx={r} ry={r * 0.6} fill="#3a332c" opacity={0.8} />;
      })}
      {Array.from({ length: 24 }, (_, i) => {
        const far = i % 2 === 1, x = far ? fx + 20 + random(`${seed}gx${i}`) * 300 : random(`${seed}gx${i}`) * (EDGE - 20);
        return <path key={i} d={`M ${x} ${G} l -3 -9 M ${x} ${G} l 1 -11 M ${x} ${G} l 4 -8`} stroke="#3e4a36" strokeWidth={2} strokeLinecap="round" />;
      })}
      {/* флаг на том берегу */}
      <line x1={px} y1={G} x2={px} y2={G - 132} stroke="#cbd5e1" strokeWidth={3.5} strokeLinecap="round" />
      <polygon points={[...cloth.map(([x, y]) => `${x},${y}`), ...[...cloth].reverse().map(([x, y]) => `${x},${y + 34}`)].join(" ")} fill="#F5B83D" stroke="#9A6B0B" strokeWidth={2} />
      <circle cx={glowX} cy={G - 70} r={240} fill={`url(#hg${seed})`} opacity={glowOp} style={{ mixBlendMode: "screen" }} />
    </g>
  );
};
/** Камешки, срывающиеся с края в пропасть. */
const Pebbles: React.FC<{ f: number; times: number[]; x: (t0: number) => number; dir?: number }> = ({ f, times, x, dir = 1 }) => (
  <g>
    {times.flatMap((t0, k) => {
      const a = f - t0;
      if (a < 0 || a > 40) return [];
      return Array.from({ length: 5 }, (_, i) => {
        const vx = dir * (0.4 + random(`pb${k}_${i}`) * 1.6);
        return <circle key={`${k}_${i}`} cx={x(t0) + vx * a} cy={G + 2 + 0.32 * a * a * (0.7 + 0.5 * random(`pv${k}_${i}`))} r={2 + random(`pr${k}_${i}`) * 2.5} fill="#5a4e44" opacity={1 - a / 40} />;
      });
    })}
  </g>
);

/* ───────── MOTIVATION: страх у края → ролики → снова страх → пик эмоции → прыжок ───────── */
const SKID: Pose = { lean: -24, head: -8, aF: [70, 30], aB: [120, 40], lF: [34, 10], lB: [-12, 22] };
const PEEK: Pose = { lean: -6, head: 32, aF: [-8, 14], aB: [10, 14], lF: [4, 2], lB: [-6, 4] };
const PEAK: Pose = { lean: -4, head: -8, aF: [70, 115], aB: [64, 115], lF: [8, 4], lB: [-8, 4] };
const CROUCH: Pose = { lean: 30, head: -6, aF: [-40, 30], aB: [-30, 30], lF: [60, 90], lB: [10, 80] };
const LEAP: Pose = { lean: 18, head: -10, aF: [150, 30], aB: [135, 30], lF: [75, 95], lB: [-25, 30] };
const LAND: Pose = { lean: 28, head: 8, aF: [70, 20], aB: [50, 20], lF: [55, 85], lB: [-5, 70] };
const SIT_SAD: Pose = { lean: 10, head: 30, aF: [40, 60], aB: [30, 60], lF: [88, 92], lB: [82, 88] };
const SIT_LOOK: Pose = { lean: -6, head: -10, aF: [30, 40], aB: [22, 40], lF: [88, 92], lB: [82, 88] };
const HYPE: Pose[] = [P.cheer, { ...P.cheer, aF: [128, 40], aB: [160, 18], head: -18 }];
const PHONE_CYC: Pose[] = [P.sitPhone, { ...P.sitPhone, aF: [42, 97], head: 18 }, P.sitPhone, { ...P.sitPhone, aF: [44, 99], head: 13 }];
const motAt = (f: number): Pose => {
  if (f < RA0 - 6) return cycle(f, HYPE, 14);
  if (f < RA0) return track(f, [[RA0 - 6, P.cheer], [RA0, RUN[0]]]);
  if (f < RA1) return cycle(f - RA0, RUN, 12);
  if (f < SK1) return track(f, [[RA1, RUN[2]], [RA1 + 5, SKID], [SK1, SKID]]);
  if (f < BK1) return track(f, [[SK1, SKID], [SK1 + 8, PEEK], [BK1 - 6, PEEK], [BK1, P.stand]]);
  if (f < HM1) return cycle(f, WALK, 16);
  if (f < PH0) return track(f, [[HM1, P.stand], [PH0, P.sitPhone]]);
  if (f < PH1) return cycle(f, PHONE_CYC, 22);
  if (f < HY2) return track(f, [[PH1, P.sitPhone], [PH1 + 6, P.sit], [HY2, P.stand]]);
  if (f < RB0) return cycle(f, HYPE, 12);
  if (f < RB1) return cycle(f - RB0, RUN, 12);
  if (f < SK2) return track(f, [[RB1, RUN[2]], [RB1 + 5, SKID], [SK2, SKID]]);
  if (f < BK2) return track(f, [[SK2, SKID], [SK2 + 8, PEEK], [BK2 - 6, PEEK], [BK2, P.stand]]);
  if (f < HM2) return cycle(f, WALK, 18);
  if (f < LOOK) return track(f, [[HM2, P.stand], [HM2 + 12, SIT_SAD]]);
  if (f < UP) return track(f, [[LOOK, SIT_SAD], [LOOK + 10, SIT_LOOK]]);
  if (f < BACK0) return track(f, [[UP, SIT_LOOK], [UP + 8, P.stand], [UP + 14, PEAK], [BACK0, PEAK]]);
  if (f < BACK1) return cycle(f, WALK, 14);
  if (f < SP0) return track(f, [[BACK1, P.stand], [SP0, CROUCH]]);
  if (f < JUMP - 4) return cycle(f - SP0, RUN, 9);
  if (f < JUMP) return track(f, [[JUMP - 4, RUN[0]], [JUMP, CROUCH]]);
  if (f < TWIN) return track(f, [[JUMP, CROUCH], [JUMP + 6, LEAP], [TWIN - 4, LEAP], [TWIN, LAND]]);
  return track(f, [[TWIN, LAND], [TWIN + 10, LAND], [TWIN + 20, P.cheer]]);
};
const motPos = (f: number) => {
  const run = (a: number, b: number) => ({ x: lerp(HOME, RUNEND, lin(f, a, b)), y: 0, face: 1 });
  const skid = (a: number, b: number) => ({ x: RUNEND + 18 * Math.sin((lin(f, a, b) * Math.PI) / 2), y: 0, face: 1 });
  if (f < RA0) return { x: HOME, y: 0, face: 1 };
  if (f < RA1) return run(RA0, RA1);
  if (f < BK1) return skid(RA1, SK1);
  if (f < HM1) return { x: lerp(RUNEND + 18, HOME, lin(f, BK1, HM1)), y: 0, face: -1 };
  if (f < RB0) return { x: HOME, y: 0, face: 1 };
  if (f < RB1) return run(RB0, RB1);
  if (f < BK2) return skid(RB1, SK2);
  if (f < HM2) return { x: lerp(RUNEND + 18, HOME, lin(f, BK2, HM2)), y: 0, face: -1 };
  if (f < BACK0) return { x: HOME, y: 0, face: 1 };
  if (f < BACK1) return { x: lerp(HOME, 50, lin(f, BACK0, BACK1)), y: 0, face: -1 };
  if (f < SP0) return { x: 50, y: 0, face: 1 };
  if (f < JUMP) return { x: lerp(50, EDGE - 8, Math.pow(lin(f, SP0, JUMP), 1.25)), y: 0, face: 1 };
  if (f < TWIN) { const u = lin(f, JUMP, TWIN); return { x: lerp(EDGE - 8, LX, u), y: -4 * 130 * u * (1 - u), face: 1 }; }
  return { x: LX + 10 * lin(f, TWIN, TWIN + 6), y: 0, face: 1 };
};
const motEmo = (f: number): Emo => emoAt(f, [
  [0, { wide: 0.6, brow: 0.5, mouth: 0.85 }],
  [RA1, { wide: 1, brow: 0.8, mouth: -0.3, open: 0.6 }],
  [SK1 + 8, { lid: 0.2, brow: -0.4, mouth: -0.4 }],
  [BK1, { lid: 0.35, brow: -0.3, mouth: -0.3 }],
  [PH0, { lid: 0.25, brow: 0.1, mouth: 0.35, look: -1 }],
  [PH1, { wide: 0.7, brow: 0.6, mouth: 0.8 }],
  [RB1, { wide: 1, brow: 0.8, mouth: -0.3, open: 0.6 }],
  [SK2 + 8, { lid: 0.4, brow: -0.6, mouth: -0.6 }],
  [HM2, { lid: 0.5, brow: -0.7, mouth: -0.7, tear: 0.6 }],
  [LOOK, { lid: 0.2, brow: -0.2, mouth: -0.2, look: 1, tear: 0.6 }],
  [UP, { wide: 0.5, brow: -0.5, mouth: -0.1, open: 0.4 }],
  [JUMP, { wide: 1, brow: 0.6, mouth: 0.5, open: 0.8 }],
  [TWIN, { wide: 0.7, brow: 0.7, mouth: 1, open: 0.5, tear: 0.4 }],
], 6);
const PhoneF: React.FC<{ f: number }> = ({ f }) => (
  <g>
    <rect x={-10} y={-38} width={20} height={34} rx={4} fill="#0f1622" stroke="#9fb4c7" strokeWidth={2} />
    <rect x={-7} y={-35} width={14} height={28} rx={2} fill="#60A5FA" />
    <path d="M 0 -31 q 5 6 2 10 q 3 -1 3 -4 q 4 5 -1 9 q -7 2 -8 -5 q 0 -5 4 -10 Z" fill="#F97316" />
    {[0, 1].map((k) => <rect key={k} x={-5} y={-12 + k * 4 - ((f * 1.2) % 4)} width={10} height={2} rx={1} fill="#eaf3ff" opacity={0.8} />)}
  </g>
);
const Motivation: React.FC<LaneProps> = ({ f }) => {
  const pose = drag(motAt, f, 0.6), pos = motPos(f), y = onGround(pose, G, SC) + pos.y;
  const phone = f >= PH0 + 6 && f < PH1;
  const flying = f >= JUMP && f < TWIN;
  return (
    <>
      <g transform={`translate(0 ${-LIFT})`}>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="m2d" />
      <World f={f} seed="m2" glowX={pos.x} glowC={phone ? "#60A5FA" : "#FBBF24"} glowOp={0.3 + 0.3 * lin(f, UP, JUMP)} />
      <Pebbles f={f} times={[RA1 + 6, RB1 + 6, JUMP - 2]} x={() => EDGE - 2} />
      {!flying && <CShadow x={pos.x} w={60} op={0.5} />}
      <Stick x={pos.x} y={y} pose={pose} face={pos.face} sc={SC} rim={phone ? "#60A5FA" : "#FBBF24"} rimDir={1} emo={motEmo(f)}
        holdF={phone ? { node: <PhoneF f={f} />, level: true } : undefined} />
      <Burst t={f - TWIN} x={LX} y={G - 50} />
      <Say f={f} a={s(0.2)} b={RA0 + 6} x={420} y={SY} text="I'M GONNA *JUMP* IT!" />
      <Say f={f} a={SK1} b={BK1 + s(0.6)} x={420} y={SY} text="NOPE. *TOO FAR.*" />
      <Say f={f} a={PH0 + s(0.6)} b={PH1 - s(0.3)} x={420} y={SY} text="I NEED MORE *MOTIVATION.*" />
      <Say f={f} a={SK2} b={BK2 + s(0.8)} x={440} y={SY} text="NEXT TIME. *FOR SURE.*" />
      <Say f={f} a={UP + 6} b={SP0 + s(0.4)} x={420} y={SY} text="NOW OR ^NEVER!^" />
      <Say f={f} a={TWIN + 4} b={TWIN + s(2.2)} x={640} y={SY} text="^I DID IT!!!^" />
      </g>
    </>
  );
};

/* ───────── OBSESSION: «ещё один повтор» через меловую линию, пока не откажут ноги ───────── */
const CL = 300, OA = CL - 52, OB = CL + 52;
const AIR: Pose = { lean: 12, head: -6, aF: [110, 40], aB: [95, 40], lF: [55, 85], lB: [5, 50] };
const REP_K: K[] = [[0, P.stand], [0.22, CROUCH], [0.3, AIR], [0.72, AIR], [0.84, LAND], [1, P.stand]];
type Rep = { a: number; d: number; h: number; dir: number };
const REPS: Rep[] = (() => {
  const r: Rep[] = [];
  let t = s(0.4), k = 0;
  for (;;) {
    const d = Math.round(FPS * (t < s(9) ? lerp(0.8, 0.52, lin(t, 0, s(9))) : lerp(0.52, 0.8, lin(t, s(11), s(17.2)))));
    if (t + d > s(17.6)) break;
    r.push({ a: t, d, h: lerp(72, 22, lin(t, s(7), s(17.2))), dir: k % 2 ? -1 : 1 });
    t += d; k++;
  }
  return r;
})();
const T_FAIL = REPS[REPS.length - 1].a + REPS[REPS.length - 1].d;
const FAIL_X = REPS[REPS.length - 1].dir > 0 ? OB : OA;
const SLUMP_K: Pose = { lean: 40, head: 40, aF: [30, 20], aB: [20, 20], lF: [85, 95], lB: [-5, 85] };
const SIT_SLUMP: Pose = { lean: 24, head: 38, aF: [24, 30], aB: [14, 30], lF: [88, 92], lB: [82, 88] };
const repAt = (f: number) => { for (let k = REPS.length - 1; k >= 0; k--) if (f >= REPS[k].a) return k; return -1; };
const obsAt = (f: number): Pose => {
  if (f < REPS[0].a) return P.stand;
  if (f < T_FAIL) { const r = REPS[repAt(f)]; return seg((f - r.a) / r.d, REP_K); }
  return track(f, [[T_FAIL, P.stand], [T_FAIL + 8, CROUCH], [T_FAIL + 13, { ...AIR, lF: [30, 30], lB: [0, 20] }], [T_FAIL + 18, LAND], [T_FAIL + 26, P.kneel],
    [T_FAIL + s(1.4), SLUMP_K], [T_FAIL + s(1.9), P.bend], [T_FAIL + s(2.3), P.kneel], [T_FAIL + s(3), SIT_SLUMP]]);
};
const obsPos = (f: number) => {
  if (f < REPS[0].a) return { x: OA, y: 0, face: 1 };
  if (f < T_FAIL) {
    const r = REPS[repAt(f)], v = lin((f - r.a) / r.d, 0.28, 0.74);
    const [x0, x1] = r.dir > 0 ? [OA, OB] : [OB, OA];
    return { x: lerp(x0, x1, v), y: -4 * r.h * v * (1 - v), face: r.dir };
  }
  const v = lin(f, T_FAIL + 10, T_FAIL + 18);
  return { x: FAIL_X + 14 * v, y: -4 * 8 * v * (1 - v), face: 1 };
};
const obsBase = (f: number): Emo => {
  const k = lin(f, s(2), s(17));
  return { wide: 0.8 + 0.2 * k, brow: 0.7, mouth: lerp(0.4, -0.2, k), bags: k, red: 0.9 * k, tremble: 0.15 + 0.7 * k, sweat: 0.3 + 0.7 * k, open: k > 0.5 ? 0.35 : 0 };
};
const obsEmo = (f: number): Emo => f < T_FAIL ? obsBase(f) : emoAt(f, [
  [T_FAIL, obsBase(T_FAIL)],
  [T_FAIL + s(1), { lid: 0.55, brow: -0.5, mouth: -0.5, open: 0.5, tremble: 1, sweat: 1, bags: 1, red: 0.9 }],
  [TWIN, { lid: 0.5, brow: -0.6, mouth: -0.6, open: 0.3, tremble: 1, sweat: 1, bags: 1, red: 0.9, tear: 0.7, look: 1 }],
], 10);
const Obsession: React.FC<LaneProps> = ({ f }) => {
  const pose = drag(obsAt, f, 0.5), pos = obsPos(f), y = onGround(pose, G, SC) + pos.y;
  const k = lin(f, s(2), s(17)), rep = Math.max(0, repAt(Math.min(f, T_FAIL - 1)));
  return (
    <>
      <g transform={`translate(0 ${-LIFT})`}>
      <LaneBg /><ShadowDefs />
      <World f={f} seed="o2" glowX={pos.x} glowC="#F87171" />
      <rect x={CL - 2} y={G - 1} width={4} height={5} fill="#e5e7eb" opacity={0.8} />
      {[OA, OB].map((x) => <ellipse key={x} cx={x} cy={G + 1} rx={16} ry={2.5} fill="#e5e7eb" opacity={0.12 + 0.2 * k} />)}
      <CShadow x={pos.x} w={60 - Math.min(20, -pos.y / 3)} op={0.5} />
      <text x={40} y={300} textAnchor="start" fontFamily={FONT} fontWeight={800} fontSize={30} letterSpacing={2} fill="#F87171" opacity={0.75}>
        REP {((rep + 1) * 41).toLocaleString("en-US")}
      </text>
      <Stick x={pos.x} y={y} pose={pose} face={pos.face} sc={SC} color={mixHex(C.white, "#ff9a9a", k)} rim="#F87171" rimDir={1} emo={obsEmo(f)} liveSpeed={1 + 2.5 * k} />
      <Say f={f} a={s(0.3)} b={s(2.3)} x={460} y={SY} text="ONE MORE *REP.*" />
      <Say f={f} a={s(6)} b={s(7.8)} x={460} y={SY} text="AGAIN. *AGAIN.* *AGAIN.*" />
      <Say f={f} a={s(11.2)} b={s(13.4)} x={480} y={SY} text="NOT READY. *MORE PRACTICE.*" />
      <Say f={f} a={T_FAIL + 20} b={T_FAIL + s(2.6)} x={480} y={SY} text="MY LEGS... *ONE MORE...*" />
      </g>
    </>
  );
};

/* ───────── DISCIPLINE: мост доска за доской, с перерывами ───────── */
const PL = 30, PILE = EDGE - 80, PX0 = PILE + 30;
type DSeg = { a: number; b: number; kind: "pick" | "out" | "lay" | "hammer" | "wipe" | "back"; n: number; x0: number; x1: number };
const DPLAN: DSeg[] = (() => {
  const out: DSeg[] = [];
  let t = s(0.6), n = 0;
  const add = (kind: DSeg["kind"], sec: number, x0: number, x1: number) => { const d = Math.round(sec * FPS); out.push({ a: t, b: t + d, kind, n, x0, x1 }); t += d; };
  while (t < MS_FRAMES) {
    const stand = EDGE + n * PL - 26;
    add("pick", 0.5, PX0, PX0);
    add("out", (stand - PX0) / 180 + 0.15, PX0, stand);
    add("lay", 0.45, stand, stand);
    add("hammer", 0.95, stand, stand);
    n++;
    if (n === 3 || n === 6) add("wipe", 1.0, stand, stand);
    add("back", (stand - PX0) / 230 + 0.1, stand, PX0);
  }
  return out;
})();
const dIdx = (f: number) => { for (let k = DPLAN.length - 1; k >= 0; k--) if (f >= DPLAN[k].a) return k; return -1; };
const KNEEL_H: Pose = { ...P.kneel, lean: 26, head: 30, aF: [90, 40], aB: [40, 40] };
const HUP: Pose = { ...P.kneel, lean: 20, head: 30, aF: [145, 60], aB: [40, 40] };
const HDOWN: Pose = { ...P.kneel, lean: 30, head: 34, aF: [72, 18], aB: [40, 40] };
const WIPE: Pose = { lean: -4, head: 8, aF: [104, 115], aB: [-6, 16], lF: [8, 6], lB: [-8, 6] };
const WIPE2: Pose = { lean: -6, head: 2, aF: [120, 115], aB: [-6, 16], lF: [8, 6], lB: [-8, 6] };
const CARRY_W: Pose[] = WALK.map((p): Pose => ({ ...p, aF: [62, 95], aB: [50, 95] }));
const disAt = (f: number): Pose => {
  const i = dIdx(f);
  if (i < 0) return P.stand;
  const g = DPLAN[i], d = g.b - g.a;
  switch (g.kind) {
    case "pick": return track(f, [[g.a, P.stand], [g.a + 0.45 * d, P.bend], [g.b, P.carry]]);
    case "out": return cycle(f - g.a, CARRY_W, 16);
    case "lay": return track(f, [[g.a, P.carry], [g.a + 0.6 * d, P.bend], [g.b, KNEEL_H]]);
    case "hammer": return f - g.a < 4 ? track(f, [[g.a, KNEEL_H], [g.a + 4, HUP]]) : cycle(f - g.a - 4, [HUP, HDOWN], 10);
    case "wipe": return track(f, [[g.a, KNEEL_H], [g.a + 0.25 * d, P.stand], [g.a + 0.5 * d, WIPE], [g.a + 0.8 * d, WIPE2], [g.b, P.stand]]);
    default: return f - g.a < 6 ? track(f, [[g.a, DPLAN[i - 1]?.kind === "wipe" ? P.stand : KNEEL_H], [g.a + 6, WALK[0]]]) : cycle(f - g.a, WALK, 16);
  }
};
const disPos = (f: number) => {
  const i = dIdx(f);
  if (i < 0) return { x: PX0, face: 1 };
  const g = DPLAN[i];
  return { x: lerp(g.x0, g.x1, lin(f, g.a, g.b)), face: g.kind === "pick" || g.kind === "back" ? -1 : 1 };
};
const laidAt = (f: number) => DPLAN.filter((q) => q.kind === "lay" && f >= q.a + 0.5 * (q.b - q.a)).length;
const HAMMER_HITS = DPLAN.filter((q) => q.kind === "hammer").flatMap((q) => [0, 1, 2].map((j) => q.a + 4 + 5 + 10 * j).filter((t) => t < q.b));
const disEmo = (f: number): Emo => {
  const k = lin(f, s(4), s(20)), g = DPLAN[dIdx(f)];
  const base: Emo = { lid: 0.12 + 0.3 * k, brow: 0.4 - 0.6 * k, mouth: -0.1 - 0.25 * k, sweat: lin(f, s(5), s(10)), open: k > 0.4 ? 0.2 : 0 };
  if (f >= s(14.4) && f < s(16.2)) return { ...base, lid: 0.1, brow: 0.4, mouth: -0.35, look: 1 };
  if (g?.kind === "wipe") return { ...base, lid: 0.6, open: 0.7, brow: -0.4 };
  return base;
};
const Plank: React.FC<{ w?: number }> = ({ w = 48 }) => <rect x={-w / 2} y={-4} width={w} height={8} rx={1.5} fill="#8a5a33" stroke="#3d2716" strokeWidth={1.5} />;
const Hammer: React.FC = () => (
  <g>
    <line x1={0} y1={-8} x2={0} y2={30} stroke="#8a5a33" strokeWidth={5} strokeLinecap="round" />
    <rect x={-10} y={26} width={20} height={9} rx={2} fill="#a7b3bf" stroke="#4b5563" strokeWidth={1.5} />
  </g>
);
const Discipline: React.FC<LaneProps> = ({ f }) => {
  const pose = drag(disAt, f, 0.6), pos = disPos(f), y = onGround(pose, G, SC);
  const i = dIdx(f), g = i >= 0 ? DPLAN[i] : null, laid = laidAt(f);
  const slide = g?.kind === "lay" ? lin(f, g.a + 0.5 * (g.b - g.a), g.b) : 1;
  const picked = DPLAN.filter((q) => q.kind === "pick" && f >= q.a + 0.45 * (q.b - q.a)).length;
  const carrying = (g?.kind === "pick" && f >= g.a + 0.45 * (g.b - g.a)) || g?.kind === "out" || (g?.kind === "lay" && f < g.a + 0.5 * (g.b - g.a));
  const posts = Array.from({ length: Math.floor(laid / 3) + 1 }, (_, k) => EDGE - 14 + k * 3 * PL);
  return (
    <>
      <g transform={`translate(0 ${-LIFT})`}>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="d2d" />
      <World f={f} seed="d2" glowX={pos.x} glowC="#F59E0B" />
      {/* штабель досок */}
      {Array.from({ length: Math.max(0, 12 - picked) }, (_, k) => <rect key={k} x={PILE - 24 + (k % 2) * 3} y={G - 8 - k * 7} width={46} height={7} rx={1.5} fill="#7a4f2c" stroke="#3d2716" strokeWidth={1.2} />)}
      {/* мост: доски + стойки + верёвка-перила */}
      {Array.from({ length: laid }, (_, k) => (
        <rect key={k} x={EDGE + k * PL - 2 - (k === laid - 1 ? (1 - slide) * 18 : 0)} y={G - 1} width={PL + 3} height={9} rx={1.5} fill="#8a5a33" stroke="#3d2716" strokeWidth={1.5} />
      ))}
      {posts.map((x, k) => <line key={k} x1={x} y1={G + 6} x2={x} y2={G - 38} stroke="#6b4a2c" strokeWidth={4} strokeLinecap="round" />)}
      {posts.length > 1 && <path d={posts.slice(1).reduce((d, x, k) => `${d} Q ${(posts[k] + x) / 2} ${G - 26} ${x} ${G - 36}`, `M ${posts[0]} ${G - 36}`)} fill="none" stroke="#c4a574" strokeWidth={2} />}
      <CShadow x={pos.x} w={60} op={0.5} />
      <Stick x={pos.x} y={y} pose={pose} face={pos.face} sc={SC} color={mixHex(C.white, "#fff6dd", lin(f, 0, TWIN))} rim="#F59E0B" rimDir={1} emo={disEmo(f)} liveSpeed={1.2}
        holdF={carrying ? { node: <Plank />, level: true } : g?.kind === "hammer" ? { node: <Hammer /> } : undefined} />
      <Say f={f} a={s(0.3)} b={s(2.3)} x={420} y={SY} text="ONE ^PLANK^ AT A TIME." />
      <Say f={f} a={(DPLAN.find((q) => q.kind === "wipe")?.a ?? s(8))} b={(DPLAN.find((q) => q.kind === "wipe")?.a ?? s(8)) + s(1.6)} x={480} y={SY} text="*TIRED.* ^KEEP BUILDING.^" />
      <Say f={f} a={s(14.4)} b={s(16.4)} x={500} y={SY} text="THE GAP IS *GROWING?*" />
      <Say f={f} a={s(19.4)} b={s(21.2)} x={460} y={SY} text="^STEADY.^" />
      </g>
    </>
  );
};

/* ───────── звук: реалистичные фоли, редко ───────── */
type Cue = [string, number, number, number];
const SFX: Cue[] = [
  ["real_amb_night.wav", 0, 0.4, MS_FRAMES], // чистая ночь (сверчки) вместо гудящего ветра
  ["real_run_steps.wav", RA0, 0.32, RA1 - RA0],
  ["real_skid.wav", RA1, 0.45, s(1)],
  ["real_phone_buzz.wav", PH0 + s(1), 0.14, s(0.8)],
  ["real_run_steps.wav", RB0, 0.32, RB1 - RB0],
  ["real_skid.wav", RB1, 0.45, s(1)],
  ["real_rock_crumble.wav", s(6.5), 0.22, s(2)],
  ["real_rock_crumble.wav", s(15.5), 0.22, s(2)],
  ["real_run_steps.wav", SP0, 0.4, JUMP - SP0],
  ["real_land.wav", TWIN, 0.5, s(1)],
  ["real_stamp.wav", TWIN + 8, 0.5, s(1)],
  ...REPS.map((r, k): Cue | null => (k % 2 === 0 ? ["real_land.wav", r.a + Math.round(0.84 * r.d), 0.12, s(0.6)] : null)).filter((c): c is Cue => !!c),
  ["real_land.wav", T_FAIL + 18, 0.3, s(0.8)],
  ...HAMMER_HITS.filter((t) => t < TWIN + s(3)).map((t, k): Cue => [`real_hammer_${k % 2}.wav`, t, 0.3, 12]),
  ...DPLAN.filter((q) => q.kind === "lay" && q.a < TWIN + s(3)).map((q): Cue => ["real_plank_drop.wav", q.a + Math.round(0.55 * (q.b - q.a)), 0.25, s(0.8)]),
];

export const EP02: Episode = {
  fit: 0.82,
  title: "WHO TAKES THE ^LEAP?^",
  lanes: [Motivation, Obsession, Discipline],
  winner: 0,
  tWin: TWIN,
  focusX: 700,
  stamps: [null, "TOO TIRED TO JUMP", "TOO SLOW FOR THIS ONE"],
  quote: "SOME GAPS AREN'T BUILT. | THEY'RE ^JUMPED.^",
  motto: ["RUNS ON FEELINGS", "CAN'T STOP · NEEDS MORE", "TIRED · SHOWS UP ANYWAY"],
  corner: (_i, f) => `DAY ${Math.floor(dayOf(f))} · GAP ${(gapAt(f) / 100).toFixed(1)}M`,
  ep: "EP 02",
  progress: (i, f) => i === 0 ? (f < JUMP ? 0 : lin(f, JUMP, TWIN)) : i === 1 ? 0 : clamp((laidAt(f) * PL) / gapAt(f), 0, 1),
  score: [1, 0, 1],
  sfx: SFX,
};
