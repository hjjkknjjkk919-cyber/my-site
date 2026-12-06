/** MINDSET-01 «WHO NEVER STARTS?» — прокрастинация. Победитель: DISCIPLINE. Твист: одержимость тоже не начала (49 черновиков). */
import React from "react";
import { Burst, C, Dust, Floor, LaneBg, P, Pose, Rain, Say, Stick, WALK, Zzz, clamp, cycle, handPos, lerp, mixHex, onGround, prog, s, track } from "./kit";
import { Brick, Couch, DraftTable, G, Paper, PaperHeap, Phone, Pile, Stool } from "./props";
import { Episode, LaneProps } from "./Mindset";

const TWIN = s(24);

const Motivation: React.FC<LaneProps> = ({ f }) => {
  const tA = s(2.4), tB = s(3.4);
  let x = 470, face = 1, pose: Pose;
  if (f < tA) pose = track(f, [[0, P.lookUp], [s(1.8), P.lookUp], [tA, P.stand]]);
  else if (f < tB) { face = -1; x = lerp(470, 240, (f - tA) / (tB - tA)); pose = cycle(f, WALK, 16); }
  else { x = 240; pose = track(f, [[tB, P.stand], [s(3.9), P.sit], [s(4.3), P.sitPhone], [s(19), P.sitPhone], [s(20.4), P.sitSleep]]); }
  const phone = f >= s(3.9) ? 1 - prog(f, s(19.5), s(20.5)) : -1;
  return (
    <>
      <LaneBg /><Rain f={f} seed="m1" /><Dust f={f} seed="m1d" />
      <Floor />
      <Couch x={180} /><Pile x={600} />
      <Stick x={x} y={onGround(pose, G)} pose={pose} face={face} holdF={phone >= 0 ? { node: <Phone on={phone} />, level: true } : undefined} />
      <Zzz f={f} a={s(20.6)} x={262} y={150} />
      <Say f={f} a={s(0.5)} b={s(2.6)} x={470} y={112} text="I'LL START WHEN I *FEEL* IT." />
      <Say f={f} a={s(5)} b={s(7.4)} x={250} y={142} text="*TOMORROW.*" />
      <Say f={f} a={s(9.5)} b={s(12)} x={250} y={142} text="I NEED MORE *MOTIVATION.*" />
      <Say f={f} a={s(14)} b={s(16.6)} x={250} y={142} text="JUST ONE MORE *VIDEO.*" />
    </>
  );
};

const OB_T0 = s(4.2), OB_C = s(2.2);
const throwsAt = (f: number) => clamp(Math.floor((f - OB_T0 - s(1.9)) / OB_C) + 1, 0, 9);
const Obsession: React.FC<LaneProps> = ({ f }) => {
  const tA = s(2.6), tB = s(3.4);
  let x = 470, face = 1, pose: Pose, ball: { x: number; y: number } | null = null, inHand = false;
  if (f < tA) pose = track(f, [[0, P.lookUp], [s(2), P.lookUp], [tA, P.stand]]);
  else if (f < tB) { face = -1; x = lerp(470, 250, (f - tA) / (tB - tA)); pose = cycle(f, WALK, 16); }
  else if (f < OB_T0) { x = 250; pose = track(f, [[tB, P.stand], [s(3.9), P.sit], [OB_T0, P.sitWrite]]); }
  else {
    x = 250;
    const u = (f - OB_T0) % OB_C;
    if (u < s(1.4)) pose = cycle(f, [P.sitWrite, P.sitWrite2], 8);
    else if (u < s(1.75)) { pose = track(u, [[s(1.4), P.sitWrite], [s(1.55), P.crumple]]); inHand = u >= s(1.5); }
    else { pose = track(u, [[s(1.75), P.crumple], [s(1.9), P.throwBack], [s(2.2), P.sitWrite]]); inHand = u < s(1.9); }
    if (u >= s(1.9)) {
      const t = (u - s(1.9)) / (OB_C - s(1.9)), h0 = handPos(P.throwBack, x, onGround(P.throwBack, G));
      ball = { x: lerp(h0.x, 130, t), y: lerp(h0.y, G - 60, t) - 120 * Math.sin(Math.PI * t) };
    }
  }
  const n = throwsAt(f), tint = mixHex(C.white, "#ff9a9a", prog(f, s(8), s(22)));
  return (
    <>
      <LaneBg /><Rain f={f} seed="o1" /><Dust f={f} seed="o1d" />
      <Floor />
      <Pile x={600} />
      <PaperHeap x={130} n={n * 5} />
      <DraftTable x={330} drafts={1 + n * 6} />
      <Stool x={250} />
      <Stick x={x} y={onGround(pose, G)} pose={pose} face={face} color={tint} holdF={inHand ? { node: <Paper x={0} y={0} />, level: true } : undefined} />
      {ball && <Paper x={ball.x} y={ball.y} />}
      <Say f={f} a={s(0.6)} b={s(2.6)} x={470} y={112} text="IT HAS TO BE *PERFECT.*" />
      <Say f={f} a={s(6)} b={s(8.2)} x={260} y={142} text="*NOT* GOOD ENOUGH." />
      <Say f={f} a={s(10.5)} b={s(12.6)} x={260} y={142} text="ONE MORE *PLAN.*" />
      <Say f={f} a={s(15)} b={s(17)} x={260} y={142} text="*AGAIN.*" />
      <Say f={f} a={s(19)} b={s(21.5)} x={260} y={142} text="ALMOST *READY…*" />
    </>
  );
};

const DI_T0 = s(2.6), DI_C = s(2.0), HX = 630;
const place = (r: number): Pose => ({ lean: -2, head: -10, aF: [44 + r * 11, 14], aB: [24, 30], lF: [4, 2], lB: [-4, 2] });
const Discipline: React.FC<LaneProps> = ({ f }) => {
  const k = Math.floor((f - DI_T0) / DI_C), u = (f - DI_T0) % DI_C;
  const rows = f < DI_T0 ? 0 : clamp(k + (u >= s(1.3) ? 1 : 0), 0, 10);
  let pose: Pose = P.stand, inHand = false, fly: { x: number; y: number } | null = null;
  const x = 520;
  if (f < DI_T0) pose = track(f, [[0, P.lookUp], [s(2), P.lookUp], [DI_T0, P.stand]]);
  else if (k < 10) {
    pose = track(u, [[0, P.stand], [s(0.4), P.bend], [s(0.55), P.bend], [s(0.9), P.carry], [s(1.25), place(k)], [s(1.55), place(k)], [s(2.0), P.stand]]);
    inHand = u >= s(0.5) && u < s(1.25);
    if (u >= s(1.25) && u < s(1.3) + 2) {
      const h = handPos(place(k), x, onGround(place(k), G)), t = clamp((u - s(1.25)) / 4, 0, 1);
      fly = { x: lerp(h.x, HX + 100, t), y: lerp(h.y, G - 18 * (k + 1), t) };
    }
  } else pose = track(f, [[DI_T0 + 10 * DI_C, P.stand], [s(23.2), P.lookUp], [TWIN + s(0.3), P.cheer]]);
  const lift = f > TWIN + s(0.3) ? 16 * Math.max(0, Math.sin(((f - TWIN) / s(0.7)) * Math.PI)) : 0;
  const roof = prog(f, s(23.2), s(23.7)), lit = prog(f, TWIN - 4, TWIN + 6);
  return (
    <>
      <LaneBg /><Rain f={f} seed="d1" op={0.16 * (1 - lit * 0.7)} /><Dust f={f} seed="d1d" color={lit > 0 ? "#ffe2a0" : "#ffffff"} />
      <Floor />
      {/* дом растёт по ряду в день; окно — пропуск в рядах 4–6 */}
      {Array.from({ length: rows }, (_, r) => (
        <g key={r}>
          {Array.from({ length: 6 }, (_, c) => {
            const bx = HX + c * 40 + (r % 2 ? 20 : 0);
            if (r >= 3 && r <= 5 && c >= 2 && c <= 3) return null;
            if (r % 2 && c === 5) return null;
            return <Brick key={c} x={bx} y={G - 18 * (r + 1)} />;
          })}
        </g>
      ))}
      {rows >= 6 && <rect x={HX + 82} y={G - 108} width={76} height={52} fill={lit > 0 ? "#ffd27a" : "#0b0e13"} stroke="#d48a55" strokeWidth={3}
        style={{ filter: lit > 0 ? `drop-shadow(0 0 ${26 * lit}px #ffb347)` : undefined }} />}
      {roof > 0 && <polygon points={`${HX - 16},${G - 180} ${HX + 256},${G - 180} ${HX + 120},${G - 262}`} transform={`translate(0 ${-220 * (1 - roof)})`}
        fill="#24160f" stroke="#d48a55" strokeWidth={5} strokeLinejoin="round" />}
      {k < 10 && <Pile x={585} n={3} />}
      <Stick x={x} y={onGround(pose, G) - lift} pose={pose} color={mixHex(C.white, "#fff1cf", lit)} holdF={inHand ? { node: <g transform="translate(-19 -4)"><Brick x={0} y={0} /></g>, level: true } : undefined} />
      {fly && <Brick x={fly.x - 19} y={fly.y} />}
      <Burst t={f - TWIN} x={HX + 120} y={G - 82} />
      <Say f={f} a={s(0.5)} b={s(2.4)} x={520} y={112} text="JUST ^TWO^ MINUTES." />
      <Say f={f} a={s(7)} b={s(9)} x={520} y={112} text="UGLY IS ^FINE.^" />
      <Say f={f} a={s(12)} b={s(14)} x={520} y={112} text="ONE MORE ^BRICK.^" />
      <Say f={f} a={s(17)} b={s(19)} x={520} y={112} text="^SHOW UP.^" />
      <Say f={f} a={s(21)} b={s(22.8)} x={520} y={112} text="^AGAIN.^" />
    </>
  );
};

export const EP01: Episode = {
  title: "WHO NEVER ^STARTS?^",
  lanes: [Motivation, Obsession, Discipline],
  winner: 2,
  tWin: TWIN,
  focusX: 700,
  stamps: ["NEVER STARTED", "NEVER STARTED · 49 DRAFTS", null],
  ep: "EP 01",
  progress: (i, f) => (i < 2 ? 0 : f < DI_T0 ? 0 : clamp(((f - DI_T0) / DI_C), 0, 10) / 10),
  score: [0, 0, 1],
  quote: "PERFECTIONISM IS *PROCRASTINATION* IN DISGUISE.",
  corner: (_i, f) => `DAY ${clamp(1 + Math.floor((f - DI_T0) / s(0.69)), 1, 30)}`,
  music: "ep01.mp3",
  sfx: [
    ["boom", 0, 0.7],
    ...Array.from({ length: 10 }, (_, k): [string, number, number] => ["brick", DI_T0 + k * DI_C + s(1.28), 0.55]),
    ...Array.from({ length: 9 }, (_, k): [string, number, number] => ["crumple", OB_T0 + k * OB_C + s(1.45), 0.45]),
    ["brick", s(23.65), 0.8],
    ["burst", TWIN, 0.85],
    ["stamp", TWIN + 8, 0.8],
    ["whoosh", TWIN + s(1.2), 0.6],
    ["pop", s(29.6), 0.6],
  ],
};
