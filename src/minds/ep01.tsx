/** 5 MINDS · EP 01 — «WHO CATCHES THE LAST TRAIN?» Победитель: MOTIVATION (короткий рывок — его стихия).
 * Ночная станция метро, вид с платформы на поезд. OVERTHINKER стоит у самой двери и думает, OBSESSION работает на скамейке,
 * SPITE ждёт, пока ему скажут «не успеешь», MOTIVATION прибегает последним, падает на мокром полу и всё равно ныряет в дверь.
 * DISCIPLINE на станции нет — он спит: «FIRST TRAIN · 5:00 AM». 60 fps, сюжетное время = виртуальные кадры 30 fps (+ слоумо). */
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import {
  Burst, FONT, P, Pose, RUN, Rich, Say, Stick, WALK, Zzz, clamp, cycle, handPos, lerp, onGround, s, track,
} from "../mindset/kit";
import { CAST, Mind, NameTag, ORDER, Streaks, Thought, VT, ekeys, inout, lkeys, makeWarp, sm, win } from "./core";

/* ───────── сцена ───────── */
const EDGE = 1150; // край платформы = пол вагона
const GF = 1455, GB = 1335, GBB = 1290, GO = 1245; // земля: передний ряд, задний, скамейка, у двери
const DC = 790, DW = 70; // центр двери и ширина створки
const SCF = 1.25, SCB = 1.12, SCO = 1.08;
const T = (sec: number) => s(sec);

/* слоумо на нырке в дверь */
const W = makeWarp([{ a: T(14.55), b: T(15.45), rate: 0.3, ramp: 7 }], T(32));
export const MINDS01_FRAMES = Math.ceil(W.end * VT);

/* ───────── позы ───────── */
const LEAN: Pose = { lean: -9, head: -8, aF: [38, 115], aB: [28, 112], lF: [12, 6], lB: [-16, 8] }; // руки скрещены, спиной к колонне
const ANGRY: Pose = { lean: 10, head: 4, aF: [70, 115], aB: [58, 110], lF: [10, 4], lB: [-10, 6] };
const FIST1: Pose = { lean: 4, head: -10, aF: [150, 40], aB: [20, 30], lF: [10, 4], lB: [-10, 6] };
const FIST2: Pose = { lean: 8, head: -4, aF: [128, 70], aB: [24, 34], lF: [10, 4], lB: [-10, 6] };
const MAPHOLD: Pose = { lean: 6, head: 16, aF: [64, 72], aB: [54, 78], lF: [4, 2], lB: [-4, 2] };
const STEP_UP: Pose = { lean: 2, head: 8, aF: [64, 72], aB: [54, 78], lF: [48, 62], lB: [-6, 4] };
const SHRUG: Pose = { lean: -2, head: 6, aF: [40, 60], aB: [36, 64], lF: [4, 2], lB: [-4, 2] };
const CROUCH: Pose = { lean: 34, head: -8, aF: [-34, 70], aB: [46, 90], lF: [62, 104], lB: [-6, 96] };
const HURDLE: Pose = { lean: 26, head: -6, aF: [118, 24], aB: [-36, 60], lF: [92, 12], lB: [-44, 104] };
const SLIP1: Pose = { lean: -34, head: -16, aF: [128, 22], aB: [158, 28], lF: [88, 6], lB: [66, 14] };
const SLIP2: Pose = { lean: -10, head: -20, aF: [150, 14], aB: [170, 18], lF: [70, 10], lB: [52, 20] };
const LEAP: Pose = { lean: 58, head: -26, aF: [168, 8], aB: [154, 12], lF: [-6, 24], lB: [-28, 46] };
const LAND: Pose = { lean: 22, head: -4, aF: [60, 40], aB: [30, 50], lF: [52, 86], lB: [-4, 80] };
const SITF: Pose = { lean: -14, head: 10, aF: [-20, 30], aB: [-30, 30], lF: [80, 20], lB: [70, 30] }; // сел на пол после удара
const TYPE1: Pose = { ...P.type1, head: 18 }, TYPE2: Pose = { ...P.type2, head: 20 };
const LOOKUP_SIT: Pose = { ...P.type1, head: -16, lean: 4 };

/* ───────── MOTIVATION ───────── */
const stairY = (x: number) => 1160 + ((x + 10) * 295) / 180;
type St = { x: number; y: number; pose: Pose; sc: number; rot: number; inside: boolean; show: boolean; face: number };
const trX = (t: number) => (t < T(16.6) ? 0 : 2300 * Math.pow(clamp((t - T(16.6)) / T(3.4), 0, 1), 2.2));
const doorOpen = (t: number) => 1 - Math.pow(clamp((t - T(15.0)) / T(0.5), 0, 1), 1.6);
const motAt = (t: number): St => {
  const base = { sc: SCF, rot: 0, inside: false, show: true, face: 1 };
  if (t < T(7.5)) return { ...base, x: -80, y: GF, pose: P.stand, show: false };
  if (t < T(9.0)) {
    const u = (t - T(7.5)) / T(1.5), x = lerp(-10, 170, u), pose = cycle(t, WALK, 18);
    return { ...base, x, y: onGround(pose, stairY(x), SCF), pose };
  }
  if (t < T(10.5)) {
    const pose = track(t, [[T(9.0), WALK[1]], [T(9.3), P.lookUp], [T(10.15), P.lookUp], [T(10.38), CROUCH], [T(10.5), CROUCH]]);
    return { ...base, x: 170, y: onGround(pose, GF, SCF), pose };
  }
  if (t < T(11.25)) { const pose = cycle(t, RUN, 12), x = lerp(170, 300, (t - T(10.5)) / T(0.75)); return { ...base, x, y: onGround(pose, GF, SCF), pose }; }
  if (t < T(11.75)) {
    const u = (t - T(11.25)) / T(0.5), pose = track(t, [[T(11.25), RUN[0]], [T(11.4), HURDLE], [T(11.6), HURDLE], [T(11.75), RUN[2]]]);
    return { ...base, x: lerp(300, 430, u), y: onGround(pose, GF, SCF) - 105 * Math.sin(Math.PI * u), pose };
  }
  if (t < T(12.9)) { const pose = cycle(t, RUN, 12), x = lerp(430, 560, (t - T(11.75)) / T(1.15)); return { ...base, x, y: onGround(pose, GF, SCF), pose }; }
  if (t < T(13.75)) { // поскользнулся на мокром полу: ноги вверх, на спину, проехал, вскочил
    const pose = track(t, [[T(12.9), RUN[1]], [T(13.02), SLIP1], [T(13.18), SLIP2], [T(13.42), SLIP2], [T(13.58), P.kneel], [T(13.75), RUN[3]]]);
    const rot = ekeys(t, [[T(12.9), 0], [T(13.0), -18], [T(13.18), -78], [T(13.42), -80], [T(13.6), -10], [T(13.75), 0]]);
    const x = lkeys(t, [[T(12.9), 560], [T(13.18), 590], [T(13.42), 630], [T(13.75), 645]]);
    const lying = sm((t - T(13.05)) / T(0.13)) * (1 - sm((t - T(13.45)) / T(0.2)));
    const y = lerp(onGround(pose, GF, SCF), GF - 14, lying) - 34 * Math.sin(Math.PI * clamp((t - T(12.9)) / T(0.16), 0, 1));
    return { ...base, x, y, pose, rot };
  }
  if (t < T(14.55)) { const pose = cycle(t, RUN, 11), x = lerp(645, 745, (t - T(13.75)) / T(0.8)); return { ...base, x, y: onGround(pose, GF, SCF), pose }; }
  const inY = onGround(P.stand, EDGE, 0.92);
  if (t < T(15.4)) { // нырок в закрывающуюся дверь (слоумо)
    const u = (t - T(14.55)) / T(0.85), pose = track(t, [[T(14.55), RUN[2]], [T(14.75), LEAP], [T(15.2), LEAP], [T(15.4), LAND]]);
    const y0 = onGround(RUN[2], GF, SCF), sc = lerp(SCF, 0.92, inout(u));
    return { ...base, x: lerp(745, 812, inout(u)), y: lerp(y0, onGround(LAND, EDGE, 0.92), inout(u)) - 150 * Math.sin(Math.PI * u), pose, sc, inside: u > 0.74 };
  }
  const pose = track(t, [[T(15.4), LAND], [T(15.7), P.stand], [T(15.95), P.cheer], [T(16.6), P.cheer], [T(17.2), { ...P.cheer, aF: [170, 10] }]]);
  return { ...base, x: 812 + trX(t), y: lerp(onGround(LAND, EDGE, 0.92), inY, sm((t - T(15.4)) / T(0.3))) + (onGround(pose, EDGE, 0.92) - inY), pose, sc: 0.92, inside: true };
};

/* ───────── SPITE ───────── */
const spAt = (t: number): St => {
  const base = { sc: SCB, rot: 0, inside: false, show: true, face: 1 };
  if (t < T(12.3)) return { ...base, x: 262, y: onGround(LEAN, GB, SCB), pose: LEAN };
  if (t < T(13.0)) { const pose = track(t, [[T(12.3), LEAN], [T(12.5), ANGRY], [T(13.0), ANGRY]]); return { ...base, x: 262, y: onGround(pose, GB, SCB), pose }; }
  if (t < T(14.9)) { const u = (t - T(13.0)) / T(1.9), pose = cycle(t, RUN, 11); return { ...base, x: lerp(262, 722, Math.pow(u, 0.85)), y: onGround(pose, GB, SCB), pose }; }
  if (t < T(15.6)) {
    const u = (t - T(14.9)) / T(0.7), pose = cycle(t, RUN, 11), sc = lerp(SCB, 0.95, u);
    return { ...base, x: lerp(722, 768, u), y: onGround(pose, lerp(GB, 1186, u), sc), pose, sc };
  }
  if (t < T(16.7)) { // удар в закрытую дверь → сел на пол
    const pose = track(t, [[T(15.6), RUN[0]], [T(15.72), { ...ANGRY, lean: -24, head: -30 }], [T(16.0), SITF], [T(16.7), SITF]]);
    const x = ekeys(t, [[T(15.6), 768], [T(15.75), 752], [T(16.0), 735]]);
    return { ...base, x, y: lerp(onGround(RUN[0], 1186, 0.95), 1186 - 26, sm((t - T(15.7)) / T(0.3))), pose, sc: 0.95 };
  }
  const pose = t < T(17.3) ? track(t, [[T(16.7), SITF], [T(17.0), P.kneel], [T(17.3), P.stand]]) : cycle(t, [FIST1, FIST2], 10);
  return { ...base, x: 735, y: t < T(17.0) ? lerp(1186 - 26, onGround(pose, 1196, 0.95), sm((t - T(16.7)) / T(0.3))) : onGround(pose, 1196, 0.95), pose, sc: 0.95 };
};

/* ───────── OVERTHINKER ───────── */
const ovAt = (t: number): St => {
  const base = { sc: SCO, rot: 0, inside: false, show: true, face: 1 };
  const x = ekeys(t, [[T(13.3), 600], [T(13.8), 626], [T(13.95), 626], [T(14.4), 600], [T(14.6), 600], [T(15.3), 634], [T(15.95), 634], [T(16.25), 626]]);
  let pose: Pose = MAPHOLD;
  if (t >= T(13.3) && t < T(14.45)) pose = cycle(t, WALK.map((p) => ({ ...p, aF: MAPHOLD.aF, aB: MAPHOLD.aB, head: 12 })), 16);
  if (t >= T(14.45)) pose = track(t, [[T(14.45), MAPHOLD], [T(14.6), MAPHOLD], [T(15.25), STEP_UP], [T(15.95), STEP_UP], [T(16.15), SHRUG], [T(18.5), SHRUG]]);
  return { ...base, x, y: onGround(pose, GO, SCO), pose };
};

/* ───────── OBSESSION ───────── */
const obAt = (t: number): St => {
  const base = { sc: SCO, rot: 0, inside: false, show: true, face: 1 };
  const typing = cycle(t, [TYPE1, TYPE2], 5);
  const pose = t < T(18.8) ? typing : track(t, [[T(18.8), TYPE1], [T(19.2), LOOKUP_SIT], [T(21), LOOKUP_SIT]]);
  return { ...base, x: 455, y: onGround(P.sit, GBB, SCO), pose };
};

/* ───────── окружение ───────── */
const Car: React.FC<{ ox: number; open: number; hero?: boolean; t: number; warn: number }> = ({ ox, open, hero, t, warn }) => {
  const winX = [[40, 250], [300, 510], [560, 690], [890, 1040]];
  return (
    <g transform={`translate(${ox} 0)`}>
      <rect x={0} y={600} width={1060} height={EDGE - 600 + 6} rx={22} fill="url(#carBody)" />
      <rect x={0} y={600} width={1060} height={44} rx={20} fill="#1d232c" />
      <rect x={0} y={866} width={1060} height={14} fill="#2a9d8f" opacity={0.85} />
      <rect x={0} y={884} width={1060} height={3} fill="#7fd6cb" opacity={0.5} />
      {winX.map(([a, b], i) => (
        <g key={i}>
          <rect x={a} y={688} width={b - a} height={160} rx={16} fill="url(#interior)" />
          <rect x={a} y={800} width={b - a} height={48} rx={6} fill="#7b4d2a" opacity={0.55} />
          {Array.from({ length: Math.floor((b - a) / 46) }, (_, k) => <path key={k} d={`M ${a + 22 + k * 46} 692 v 22 a 7 7 0 1 0 0.1 0`} fill="none" stroke="#8a6b3c" strokeWidth={2.5} opacity={0.7} />)}
          <rect x={a} y={688} width={b - a} height={160} rx={16} fill="none" stroke="#11161d" strokeWidth={7} />
          <path d={`M ${a + 14} 700 L ${a + 54} 700 L ${a + 20} 836 L ${a + 8} 836 Z`} fill="#ffffff" opacity={0.08} />
        </g>
      ))}
      {/* дверь */}
      <rect x={DC - DW - 8} y={826} width={2 * DW + 16} height={EDGE - 826 + 4} rx={8} fill="#0d1116" />
      <rect x={DC - DW} y={834} width={2 * DW} height={EDGE - 834} fill="url(#interior)" />
      <rect x={DC - DW} y={1080} width={2 * DW} height={EDGE - 1080} fill="#5b3e24" opacity={0.6} />
      {[-1, 1].map((d) => {
        const px = d < 0 ? DC - DW - DW * open : DC + DW * open;
        return (
          <g key={d}>
            <rect x={px} y={834} width={DW} height={EDGE - 834} fill="url(#doorPanel)" stroke="#11161d" strokeWidth={3} />
            <rect x={px + 12} y={862} width={DW - 24} height={130} rx={8} fill="url(#interior)" opacity={0.9} />
            <rect x={px + 12} y={862} width={DW - 24} height={130} rx={8} fill="none" stroke="#11161d" strokeWidth={4} />
          </g>
        );
      })}
      <circle cx={DC} cy={812} r={9} fill={warn > 0 ? "#ff3b30" : "#5a1d1d"} />
      {warn > 0 && <circle cx={DC} cy={812} r={30} fill="#ff3b30" opacity={0.25 * warn} />}
      {hero && <rect x={0} y={1128} width={1060} height={22} fill="#0b0e12" />}
    </g>
  );
};

const LedSign: React.FC<{ t: number }> = ({ t }) => {
  const troll = t >= T(12.0) && t < T(14.4);
  const blink = troll && Math.floor((t - T(12.0)) / 6) % 2 === 0;
  return (
    <g transform="translate(0 186)">
      <line x1={330} y1={54} x2={330} y2={392} stroke="#2b313b" strokeWidth={4} />
      <line x1={750} y1={54} x2={750} y2={392} stroke="#2b313b" strokeWidth={4} />
      <rect x={250} y={390} width={580} height={104} rx={10} fill="#07080a" stroke="#2b313b" strokeWidth={5} />
      <rect x={262} y={402} width={556} height={80} rx={4} fill="#140b02" />
      <text x={540} y={459} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={troll ? 40 : 44} letterSpacing={troll ? 3 : 6}
        fill={troll ? (blink ? "#ff5a3c" : "#b8341f") : "#ffb020"} style={{ textShadow: undefined }}>
        {troll ? "YOU WON'T MAKE IT" : t > T(15.6) ? "NO MORE TRAINS" : "LAST TRAIN  23:59"}
      </text>
      <rect x={262} y={402} width={556} height={80} rx={4} fill="url(#ledGlow)" opacity={0.6} />
    </g>
  );
};

const Stairs: React.FC = () => (
  <g>
    <polygon points="-60,1160 200,1160 200,1560 -60,1560" fill="#0a0c10" />
    {Array.from({ length: 10 }, (_, i) => {
      const x0 = -40 + i * 23, y0 = 1160 + i * 29.5;
      return (
        <g key={i}>
          <rect x={x0} y={y0} width={250 - x0} height={29.5} fill={i % 2 ? "#1b2029" : "#1e242e"} />
          <line x1={x0} y1={y0} x2={210} y2={y0} stroke="#3a4352" strokeWidth={2.5} />
        </g>
      );
    })}
    <line x1={-40} y1={1080} x2={200} y2={1376} stroke="#5d6777" strokeWidth={6} strokeLinecap="round" />
    <line x1={-40} y1={1084} x2={200} y2={1380} stroke="#2a3038" strokeWidth={3} />
  </g>
);

const Bench: React.FC<{ seat: number }> = ({ seat }) => (
  <g>
    <rect x={370} y={seat} width={180} height={14} rx={4} fill="#3a2f26" />
    <rect x={370} y={seat - 56} width={180} height={12} rx={4} fill="#2f2620" />
    <rect x={382} y={seat + 12} width={10} height={GBB - seat - 12} fill="#1f2228" />
    <rect x={528} y={seat + 12} width={10} height={GBB - seat - 12} fill="#1f2228" />
    <ellipse cx={460} cy={GBB + 2} rx={100} ry={7} fill="#000" opacity={0.45} />
  </g>
);

const Laptop: React.FC<{ hx: number; hy: number; t: number }> = ({ hx, hy, t }) => (
  <g transform={`translate(${hx} ${hy}) scale(1.35) translate(${-hx} ${-hy})`}>
    <polygon points={`${hx - 26},${hy + 8} ${hx + 40},${hy + 8} ${hx + 46},${hy + 14} ${hx - 22},${hy + 14}`} fill="#9aa4b1" />
    <g transform={`translate(${hx + 44} ${hy + 10}) rotate(-104)`}>
      <rect x={0} y={-5} width={58} height={6} rx={2} fill="#9aa4b1" />
      <rect x={2} y={-3} width={54} height={3} fill={Math.floor(t / 4) % 3 ? "#bfe0ff" : "#e7f3ff"} />
    </g>
    <circle cx={hx + 20} cy={hy - 30} r={70} fill="url(#screenGlow)" />
  </g>
);

const WetSign: React.FC<{ t: number }> = ({ t }) => {
  const r = lkeys(t, [[T(12.95), 0], [T(13.25), -70], [T(13.5), -90]]), dx = lkeys(t, [[T(12.95), 0], [T(13.5), 46]]);
  return (
    <g transform={`translate(${600 + dx} ${GF}) rotate(${r})`}>
      <polygon points="-24,0 -8,-72 8,-72 24,0" fill="#f2c230" stroke="#7a5b06" strokeWidth={3} strokeLinejoin="round" />
      <polygon points="-6,-54 6,-54 0,-64" fill="#1b1b1b" />
      <text x={0} y={-26} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={11} fill="#1b1b1b">WET</text>
      <text x={0} y={-12} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={11} fill="#1b1b1b">FLOOR</text>
    </g>
  );
};

const Suitcase: React.FC = () => (
  <g transform="translate(35 0)">
    <ellipse cx={330} cy={GF + 2} rx={44} ry={6} fill="#000" opacity={0.5} />
    <rect x={296} y={GF - 78} width={68} height={74} rx={9} fill="#5b2c6f" stroke="#2b1236" strokeWidth={3} />
    <line x1={318} y1={GF - 78} x2={318} y2={GF - 104} stroke="#9aa4b1" strokeWidth={4} />
    <line x1={342} y1={GF - 78} x2={342} y2={GF - 104} stroke="#9aa4b1" strokeWidth={4} />
    <line x1={316} y1={GF - 104} x2={344} y2={GF - 104} stroke="#9aa4b1" strokeWidth={5} strokeLinecap="round" />
    <circle cx={304} cy={GF - 2} r={4} fill="#111" /><circle cx={356} cy={GF - 2} r={4} fill="#111" />
  </g>
);

const MapProp: React.FC = () => (
  <g>
    <rect x={-30} y={-22} width={60} height={42} rx={3} fill="#e9e2cf" stroke="#8b7d5e" strokeWidth={2} />
    <path d="M -22 10 Q -6 -12 6 2 T 24 -12" fill="none" stroke="#d14b4b" strokeWidth={2.5} />
    <path d="M -24 -8 L 20 14 M -10 -18 L -4 18" stroke="#7d8fa3" strokeWidth={1.6} />
    <circle cx={24} cy={-12} r={3} fill="#d14b4b" />
  </g>
);

/** Персонаж с цветным неоновым свечением, подписью и (опционально) шлейфом. */
const Hero: React.FC<{ who: Mind; st: St; t: number; emo?: React.ComponentProps<typeof Stick>["emo"]; hold?: React.ReactNode; tag?: number; tagB?: number; live?: number; dim?: number; floor?: number }> = ({ who, st, t, emo, hold, tag, tagB, live = 1, dim = 0, floor }) => {
  const c = CAST[who];
  if (!st.show) return null;
  const head = st.y - 126 * st.sc - 34;
  const body = (refl: boolean) => (
    <Stick x={st.x} y={st.y} pose={st.pose} sc={st.sc} face={st.face} rot={st.rot} t={t} wear={c.wear} rim={c.color} rimDir={st.face} glow={refl ? 0 : 1.3} live={live} emo={refl ? undefined : emo}
      color={refl ? c.color : undefined} holdF={hold && !refl ? { node: hold, level: true } : undefined} />
  );
  return (
    <g opacity={1 - 0.42 * dim}>
      {floor !== undefined && <g transform={`translate(0 ${floor}) scale(1 -0.42) translate(0 ${-floor})`} opacity={0.09}>{body(true)}</g>}
      <ellipse cx={st.x} cy={(floor ?? st.y + 90 * st.sc) + 2} rx={46 * st.sc} ry={8 * st.sc} fill="#000" opacity={st.rot ? 0.25 : 0.5} />
      {body(false)}
      {tag !== undefined && <NameTag t={t} a={tag} b={tagB} who={who} x={st.x} y={head - 34} />}
    </g>
  );
};

export const Minds01: React.FC = () => {
  const frame = useCurrentFrame();
  const v = frame / VT, t = W.story(v);
  const open = doorOpen(t), tx = trX(t), warn = t > T(14.0) && t < T(15.55) && Math.floor(t / 5) % 2 === 0 ? 1 : 0;
  const mo = motAt(t), sp = spAt(t), ov = ovAt(t), ob = obAt(t);

  /* камера: ключи + слежение за MOTIVATION во время спринта */
  const kc: [number, number][] = [[0, 540], [T(1.2), 540], [T(3.8), 560], [T(7.1), 540], [T(8.3), 300], [T(10.2), 300], [T(14.5), 700], [T(15.0), 760], [T(15.8), 770], [T(16.9), 560], [T(21), 540]];
  const ky: [number, number][] = [[0, 1095], [T(1.2), 1095], [T(3.8), 1110], [T(7.1), 1100], [T(8.3), 1185], [T(10.2), 1185], [T(14.5), 1215], [T(15.0), 1140], [T(15.8), 1090], [T(16.9), 1095], [T(21), 1095]];
  const kz: [number, number][] = [[0, 1.24], [T(1.2), 1.24], [T(3.8), 1.3], [T(7.1), 1.26], [T(8.3), 1.4], [T(10.2), 1.38], [T(14.5), 1.4], [T(15.0), 1.66], [T(15.8), 1.55], [T(16.9), 1.24], [T(21), 1.24]];
  const fw = win(t, T(10.2), T(10.7)) * (1 - win(t, T(14.2), T(14.6)));
  const z0 = ekeys(t, kz), z = lerp(z0, 1.34, fw);
  const cxRaw = lerp(ekeys(t, kc), clamp(mo.x + 150, 540 / z, 1080 - 540 / z), fw);
  const cyRaw = lerp(ekeys(t, ky), 1215, fw);
  const cx = clamp(cxRaw, 540 / z, 1080 - 540 / z), cy = cyRaw;
  const shake = t > T(15.55) && t < T(15.8) ? 5 * (1 - (t - T(15.55)) / T(0.25)) * Math.sin(t * 3.1) : 0;
  const cam = `translate(${540 + shake} 960) scale(${z}) translate(${-cx} ${-cy})`;

  /* эмоции */
  const moEmo = t < T(9.0) ? { mouth: 0.6, lid: 0.15 } : t < T(10.4) ? { wide: 1, brow: 0.6, mouth: -0.1, open: 0.5 } : t < T(15.5) ? { wide: 0.6, brow: 0.9, mouth: 0.2, open: 0.35, sweat: t > T(12.9) ? 0.6 : 0 } : { mouth: 1, wide: 0.5, brow: 0.3 };
  const spEmo = t < T(12.3) ? { lid: 0.35, brow: 0.5, mouth: 0.35 } : t < T(15.65) ? { wide: 0.8, brow: 1, mouth: -0.6, open: 0.3 } : t < T(17.2) ? { lid: 0.5, brow: -0.6, mouth: -0.4, open: 0.4 } : { wide: 0.6, brow: 1, mouth: -0.8, open: 0.6 };
  const ovEmo = t < T(15.5) ? { brow: -0.7, mouth: -0.3, look: 0.2, sweat: 0.35, tremble: 0.25 } : { wide: 1, brow: -0.9, mouth: -0.5, open: 0.4, sweat: 0.6 };
  const obEmo = t < T(19.2) ? { wide: 0.5, brow: 0.8, mouth: -0.2, bags: 0.9, red: 0.5, tremble: 0.2, look: -0.4 } : { wide: 1, brow: -0.4, mouth: -0.2, open: 0.5, bags: 0.9, red: 0.5, sweat: 0.8 };

  const obHand = handPos(ob.pose, ob.x, ob.y, 1, SCO);
  const runFocus = win(t, T(10.2), T(10.6)) * (1 - win(t, T(16.0), T(16.6)));
  const dimOb = runFocus * (1 - win(t, T(18.6), T(18.9)));
  const dimSp = runFocus * (1 - win(t, T(12.2), T(12.4)) * (1 - win(t, T(14.3), T(14.6)))) * (1 - win(t, T(15.55), T(15.8)));
  const dimOv = runFocus * (1 - win(t, T(13.2), T(13.4)) * (1 - win(t, T(14.4), T(14.6)))) * (1 - win(t, T(15.5), T(15.9)));
  const mapOnFloor = t > T(16.0);
  const mapFly = clamp((t - T(17.0)) / T(1.6), 0, 1);
  const ghost = t > T(14.45) && t < T(15.45);

  return (
    <AbsoluteFill style={{ background: "#05070a", fontFamily: FONT }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="carBody" x1="0" y1="600" x2="0" y2="1150" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#4a5565" /><stop offset="0.55" stopColor="#323a46" /><stop offset="1" stopColor="#1d222a" /></linearGradient>
          <linearGradient id="interior" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff1c9" /><stop offset="0.6" stopColor="#f7c977" /><stop offset="1" stopColor="#c78f45" /></linearGradient>
          <linearGradient id="doorPanel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#59636f" /><stop offset="1" stopColor="#3d4651" /></linearGradient>
          <linearGradient id="floor" x1="0" y1="1150" x2="0" y2="1920" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#1a1e25" /><stop offset="0.5" stopColor="#111419" /><stop offset="1" stopColor="#07080b" /></linearGradient>
          <linearGradient id="pool" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffd88a" stopOpacity={0.28} /><stop offset="1" stopColor="#ffd88a" stopOpacity={0} /></linearGradient>
          <linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#dfe9ff" stopOpacity={0.16} /><stop offset="1" stopColor="#dfe9ff" stopOpacity={0} /></linearGradient>
          <linearGradient id="pillar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#262c35" /><stop offset="0.5" stopColor="#353d48" /><stop offset="1" stopColor="#1b2027" /></linearGradient>
          <radialGradient id="ledGlow"><stop offset="0" stopColor="#ff9a2a" stopOpacity={0.25} /><stop offset="1" stopColor="#ff9a2a" stopOpacity={0} /></radialGradient>
          <radialGradient id="screenGlow"><stop offset="0" stopColor="#9fd0ff" stopOpacity={0.35} /><stop offset="1" stopColor="#9fd0ff" stopOpacity={0} /></radialGradient>
          <radialGradient id="goldGlow"><stop offset="0" stopColor="#ffd36b" stopOpacity={0.55} /><stop offset="1" stopColor="#ffd36b" stopOpacity={0} /></radialGradient>
          <pattern id="tiles" width="60" height="40" patternUnits="userSpaceOnUse"><rect width="60" height="40" fill="#151a22" /><path d="M 0 0 H 60 M 0 0 V 40" stroke="#0c0f14" strokeWidth={3} /></pattern>
        </defs>

        <g transform={cam}>
          {/* стена тоннеля за поездом */}
          <rect x={-200} y={560} width={1480} height={600} fill="url(#tiles)" />
          <rect x={-200} y={760} width={1480} height={40} fill="#2a9d8f" opacity={0.35} />
          <g opacity={win(t, T(16.8), T(18))}>
            <rect x={300} y={640} width={480} height={90} rx={8} fill="#0b0e13" stroke="#2c3440" strokeWidth={4} />
            <text x={540} y={700} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={44} letterSpacing={4} fill="#cfd8e3">LINE 5 → DOWNTOWN</text>
          </g>
          {/* поезд: 3 вагона, едет вправо */}
          <g transform={`translate(${tx} 0)`}>
            {[-2, -1, 0].map((k) => <Car key={k} ox={k * 1080} open={k === 0 ? open : 1 - win(t, T(15.0), T(15.5))} hero={k === 0} t={t} warn={warn} />)}
            {/* MOTIVATION внутри вагона — между салоном и створками */}
            {mo.inside && (
              <g clipPath="url(#doorClip)">
                <Hero who="motivation" st={{ ...mo, x: mo.x - tx }} t={t} emo={moEmo} />
              </g>
            )}
            <clipPath id="doorClip"><rect x={DC - DW - 8} y={600} width={2 * DW + 16} height={EDGE - 600} /></clipPath>
            {/* створки поверх героя: стекло пропускает верх тела */}
            {mo.inside && [-1, 1].map((d) => {
              const px = d < 0 ? DC - DW - DW * open : DC + DW * open;
              return (
                <g key={d}>
                  <rect x={px} y={992} width={DW} height={EDGE - 992} fill="url(#doorPanel)" stroke="#11161d" strokeWidth={3} />
                  <rect x={px} y={834} width={DW} height={28} fill="url(#doorPanel)" />
                  <rect x={px} y={834} width={12} height={EDGE - 834} fill="#4a535e" />
                  <rect x={px + DW - 12} y={834} width={12} height={EDGE - 834} fill="#4a535e" />
                  <rect x={px + 12} y={862} width={DW - 24} height={130} rx={8} fill="#cfe8ff" opacity={0.12} />
                </g>
              );
            })}
          </g>
          {/* потолок, лампы, табло */}
          <rect x={-200} y={240} width={1480} height={330} fill="#090b10" />
          <rect x={-200} y={556} width={1480} height={14} fill="#151a21" />
          {[120, 960].map((lx) => (
            <g key={lx}>
              <rect x={lx - 110} y={540} width={220} height={12} rx={6} fill="#eef4ff" />
              <rect x={lx - 130} y={534} width={260} height={24} rx={12} fill="#eef4ff" opacity={0.15} />
              <polygon points={`${lx - 110},552 ${lx + 110},552 ${lx + 260},1560 ${lx - 260},1560`} fill="url(#cone)" />
            </g>
          ))}
          <LedSign t={t} />
          {/* платформа */}
          <rect x={-200} y={EDGE} width={1480} height={800} fill="url(#floor)" />
          <rect x={-200} y={EDGE} width={1480} height={16} fill="#d1a12a" />
          {Array.from({ length: 30 }, (_, i) => <circle key={i} cx={-180 + i * 50} cy={EDGE + 8} r={3} fill="#8a6a16" />)}
          <rect x={-200} y={EDGE + 16} width={1480} height={60} fill="#ffffff" opacity={0.03} />
          {/* тёплые пятна света из окон на полу */}
          <g transform={`translate(${tx} 0)`} opacity={1 - win(t, T(17.5), T(19.5))}>
            {[[40, 250], [300, 510], [560, 690], [720, 860], [890, 1040]].map(([a, b], i) => (
              <polygon key={i} points={`${a},${EDGE + 16} ${b},${EDGE + 16} ${b + 60},${EDGE + 260} ${a - 60},${EDGE + 260}`} fill="url(#pool)" />
            ))}
          </g>
          <Stairs />
          {/* колонна */}
          <rect x={196} y={240} width={52} height={GB - 240 + 4} fill="url(#pillar)" />
          <rect x={188} y={GB - 4} width={68} height={10} fill="#262c35" />
          {/* скамейка + OBSESSION с ноутбуком */}
          <Bench seat={ob.y + 8} />
          <Hero who="obsession" st={ob} t={t} emo={obEmo} tag={T(1.0)} tagB={T(3.0)} live={0.6} floor={GBB} dim={dimOb} />
          <Laptop hx={obHand.x} hy={obHand.y} t={t} />
          {/* SPITE */}
          <Hero who="spite" st={sp} t={t} emo={spEmo} tag={T(1.4)} tagB={T(3.6)} floor={t < T(14.9) ? GB : undefined} dim={dimSp} />
          {t > T(15.6) && t < T(16.9) && (
            <g>
              <Burst t={(t - T(15.6)) * 1.6} x={772} y={1010} />
              {[0, 1, 2].map((i) => { const a = (t / 4 + i * 2.1); return <text key={i} x={735 + Math.cos(a) * 34} y={1000 + Math.sin(a) * 10} fontSize={22} fill="#ffd36b" fontFamily={FONT}>★</text>; })}
            </g>
          )}
          {/* OVERTHINKER с картой */}
          <Hero who="overthinker" st={ov} t={t} emo={ovEmo} tag={T(0.6)} tagB={T(2.6)} live={1.2} floor={GO} dim={dimOv}
            hold={!mapOnFloor ? <MapProp /> : undefined} />
          {mapOnFloor && (
            <g transform={`translate(${lerp(860, 1300, mapFly)} ${lerp(GO - 4, 900, Math.pow(mapFly, 0.7)) - 120 * Math.sin(Math.PI * mapFly)}) rotate(${mapFly * 540 + (1 - win(t, T(16.0), T(16.3))) * 40})`}>
              <MapProp />
            </g>
          )}
          {/* передний ряд */}
          <Suitcase />
          <WetSign t={t} />
          {/* MOTIVATION снаружи: золотой шлейф в слоумо */}
          {!mo.inside && ghost && [9, 6, 3].map((d, i) => {
            const g = motAt(t - d);
            return <g key={d} opacity={0.14 + 0.08 * i}><Stick x={g.x} y={g.y} pose={g.pose} sc={g.sc} rot={g.rot} t={t - d} wear="cap" color="#ffd36b" glow={0} live={0} /></g>;
          })}
          {!mo.inside && mo.show && <circle cx={mo.x} cy={mo.y - 60} r={160} fill="url(#goldGlow)" opacity={0.5 + 0.5 * win(t, T(10.4), T(11))} />}
          <Streaks t={t} x={mo.x} y={mo.y} color="#ffd36b" k={(win(t, T(10.5), T(10.8)) - win(t, T(12.85), T(12.95)) + win(t, T(13.75), T(13.95))) * (1 - win(t, T(15.3), T(15.5)))} />
          {!mo.inside && <Hero who="motivation" st={mo} t={t} emo={moEmo} tag={T(7.9)} tagB={T(9.0)} floor={t > T(9.0) && t < T(14.6) ? GF : undefined} />}

          {/* реплики */}
          <Thought t={t} a={T(2.4)} b={T(5.2)} x={ov.x - 120} y={ov.y - 300} hx={ov.x + 6} hy={ov.y - 160} text="WHAT IF IT'S | THE *WRONG* TRAIN?" />
          <Thought t={t} a={T(5.6)} b={T(8.2)} x={ov.x - 120} y={ov.y - 300} hx={ov.x + 6} hy={ov.y - 160} text="WHAT IF THE | DOORS *CRUSH* ME?" />
          <Thought t={t} a={T(8.6)} b={T(10.8)} x={ov.x - 120} y={ov.y - 300} hx={ov.x + 6} hy={ov.y - 160} text="WHAT IF I | LOOK *STUPID?*" />
          <Thought t={t} a={T(11.0)} b={T(13.1)} x={ov.x - 120} y={ov.y - 300} hx={ov.x + 6} hy={ov.y - 160} text="WHAT IF | I *MISS* IT?" />
          <Thought t={t} a={T(13.9)} b={T(14.5)} x={ov.x - 60} y={ov.y - 270} hx={ov.x + 6} hy={ov.y - 160} text="WAIT…" />
          <Thought t={t} a={T(16.4)} b={T(19.0)} x={ov.x - 60} y={ov.y - 300} hx={ov.x + 6} hy={ov.y - 160} text="NEXT TIME | I'LL *PLAN* BETTER." />
          <Say f={t} a={T(3.1)} b={T(5.4)} x={455} y={1040} text="ONE MORE *EMAIL.*" size={38} />
          <Say f={t} a={T(6.2)} b={T(8.0)} x={455} y={1040} text="ALMOST *DONE…*" size={38} />
          <Say f={t} a={T(3.9)} b={T(6.0)} x={300} y={1080} text="NOBODY SAID I *CAN'T.*" size={36} />
          <Say f={t} a={T(12.35)} b={T(13.5)} x={300} y={1080} text="OH *YEAH?!*" size={52} />
          <Say f={t} a={T(9.0)} b={T(10.3)} x={mo.x + 70} y={mo.y - 230} text="LAST TRAIN?!" size={44} />
          <Say f={t} a={T(10.35)} b={T(11.9)} x={mo.x + 110} y={mo.y - 250} text="^LET'S GOOO!^" size={56} />
          <Say f={t} a={T(15.75)} b={T(18.2)} x={DC + tx} y={790} text="^I MADE IT!!!^" size={50} />
          <Say f={t} a={T(17.4)} b={T(19.8)} x={560} y={1050} text="*WATCH ME* NEXT TIME!" size={42} />
          <Say f={t} a={T(18.9)} b={T(21.0)} x={480} y={1000} text="…WAIT. WHAT *TIME* IS IT?" size={36} />
        </g>
      </svg>

      {/* HUD: серия, вопрос, таймер */}
      <div style={{ position: "absolute", top: 92, width: 1080, textAlign: "center", fontWeight: 700, fontSize: 24, letterSpacing: 8, color: "#8a7650" }}>5 MINDS · EP 01</div>
      <div style={{ position: "absolute", top: 128, width: 1080, textAlign: "center", fontWeight: 700, fontSize: 70, lineHeight: 1, color: "#F4F6F8" }}>
        <Rich text="WHO CATCHES THE ^LAST TRAIN?^" f={t} a={-3} perWord={2} />
      </div>
      {(() => {
        const rem = Math.max(0, Math.ceil((T(15.0) - t) / 30)), closed = t >= T(15.5);
        const hot = rem <= 3 && !closed;
        return (
          <div style={{ position: "absolute", top: 222, width: 1080, textAlign: "center", fontWeight: 700, letterSpacing: 3, opacity: t < T(20.8) ? 1 : 0 }}>
            <span style={{ fontSize: 22, color: "#8d99a6", marginRight: 14 }}>{closed ? "DOORS CLOSED" : "DOORS CLOSE IN"}</span>
            {!closed && <span style={{ fontSize: 44, color: hot ? "#ff4d3d" : "#ffb020", textShadow: hot ? "0 0 18px #ff4d3d" : "0 0 12px #ffb02066" }}>0:{String(rem).padStart(2, "0")}</span>}
          </div>
        );
      })()}
      {/* виньетка */}
      <AbsoluteFill style={{ pointerEvents: "none", background: "radial-gradient(ellipse at 50% 52%, transparent 52%, rgba(0,0,0,0.6) 100%)" }} />
    </AbsoluteFill>
  );
};
