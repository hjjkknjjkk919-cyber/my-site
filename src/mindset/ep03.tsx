/** MINDSET-03 «WHO HITS GOLD FIRST?» — побеждает OBSESSION. Ночь, разрез земли: у каждого свой туннель к золоту.
 * MOTIVATION копает рывками, «заряжается» роликами и бросает кирку в дюйме от своей (самой близкой!) жилы.
 * DISCIPLINE — ровно, с перерывами на воду и пот: к финалу 71 %, «STILL DIGGING».
 * OBSESSION — зависимость: копает без сна и отдыха, руки в крови, дрожь, круги под глазами — и первым пробивает золото. */
import React from "react";
import { random } from "remotion";
import { Burst, C, Dust, Emo, FPS, LaneBg, P, Pose, Say, Skyline, Stick, WALK, clamp, cycle, drag, handPos, lerp, mixHex, onGround, prog, s, track } from "./kit";
import { G } from "./props";
import { Episode, LaneProps, MS_FRAMES } from "./Mindset";
import { BLOOD, BloodDrops, CShadow, K, ShadowDefs, emoAt, idxAt, seg } from "./common";

const SC = 0.72; // шахтёры мельче — туннель тесный
const SY = 86, TC = 128, X0 = 150; // поверхность, потолок туннеля, начало туннеля (слева шахта с лестницей)
const IMPACT = 0.55;

/* ── удар киркой: отвод → замах над головой → удар в забой → отдача ── */
const RECOIL: Pose = { lean: 12, head: 4, aF: [70, 40], aB: [58, 44], lF: [16, 10], lB: [-16, 12] };
const RAISE: Pose = { lean: -10, head: -8, aF: [200, 40], aB: [186, 50], lF: [18, 8], lB: [-18, 14] };
const STRIKE: Pose = { lean: 24, head: 10, aF: [100, 6], aB: [88, 16], lF: [24, 18], lB: [-20, 16] };
const SWING: K[] = [[0, RECOIL], [0.38, RAISE], [IMPACT, STRIKE], [0.72, RECOIL], [1, RECOIL]];
const RCH = handPos(STRIKE, 0, 0, 1, SC).x + 60 * SC; // от бедра до острия кирки в момент удара

type Run = { n: number; iv: number; step: number } | { pause: number; tag: string };
type Plan = { st: number[]; per: number[]; step: number[]; hit: number[]; pauses: { a: number; b: number; tag: string; after: number }[]; end: number };
const plan = (t0: number, runs: Run[]): Plan => {
  const st: number[] = [], per: number[] = [], step: number[] = [], pauses: Plan["pauses"] = [];
  let t = t0;
  for (const r of runs) {
    if ("pause" in r) { pauses.push({ a: t, b: t + r.pause * FPS, tag: r.tag, after: st.length - 1 }); t += r.pause * FPS; continue; }
    for (let i = 0; i < r.n; i++) { st.push(t); per.push(r.iv * FPS); step.push(r.step); t += r.iv * FPS; }
  }
  return { st, per, step, hit: st.map((x, i) => x + IMPACT * per[i]), pauses, end: t };
};
/** Забой (ступенькой на каждом ударе) и плавная позиция героя между ударами. */
const digAt = (p: Plan, f: number) => X0 + p.hit.reduce((a, h, i) => (f >= h ? a + p.step[i] : a), 0);
const digSmooth = (p: Plan, f: number) => {
  const k = p.hit.filter((h) => f >= h).length;
  const base = digAt(p, f);
  if (k >= p.hit.length || k === 0) return base;
  const prev = p.hit[k - 1], next = p.hit[k];
  return f - prev < next - prev && next - prev < 1.2 * FPS ? base + p.step[k] * clamp((f - prev) / (next - prev), 0, 1) : base;
};
const pauseAt = (p: Plan, f: number) => p.pauses.find((q) => f >= q.a && f < q.b) ?? null;

/* ── расписания ── */
const OBS = plan(s(0.5), [{ n: 48, iv: 0.31, step: 840 / 73 }, { pause: 2.4, tag: "collapse" }, { n: 25, iv: 0.21, step: 840 / 73 }]); // без отдыха → срыв на колени → «NO! I CAN DO THIS!» → бешеный темп
const OPZ = OBS.pauses[0], OPG = OPZ.b - OPZ.a;
const TWIN = Math.ceil(OBS.hit[OBS.hit.length - 1]) + 2;
const GX = [610, 990, 990]; // жила: у мотивации — самая близкая
const DIS = plan(s(0.8), [{ n: 14, iv: 0.62, step: 17.5 }, { pause: 1.0, tag: "water" }, { n: 12, iv: 0.62, step: 17.5 }, { pause: 0.9, tag: "wipe" }, { n: 14, iv: 0.62, step: 17.5 }]);
const MOT = plan(s(0.4), [{ n: 10, iv: 0.28, step: 18 }, { n: 3, iv: 0.8, step: 10 }, { pause: 5.0, tag: "phone" }, { n: 12, iv: 0.28, step: 18 }, { n: 2, iv: 0.85, step: 10 }]);
const QUIT = MOT.end, WALK0 = QUIT + s(0.9), WALK1 = WALK0 + s(2.4), CLIMB1 = WALK1 + s(1.3);
const dayOf = (f: number) => clamp(1 + (29 * (f - s(0.5))) / (TWIN - s(0.5)), 1, 30);
const tDay = (d: number) => s(0.5) + ((d - 1) / 29) * (TWIN - s(0.5));

/* ── мир: разрез земли, туннель, крепь, шахта, жила ── */
/** Кирка: деревянная рукоять (от кисти по предплечью) + железный клюв поперёк на конце, острия загнуты к рукояти, проушина. */
const PICK_K = 1.2; // кирка крупнее — читается на телефоне
const Pick: React.FC<{ blood?: number }> = ({ blood = 0 }) => (
  <g transform={`scale(${PICK_K})`}>
    <line x1={0} y1={-12} x2={0} y2={66} stroke="#3d2614" strokeWidth={10} strokeLinecap="round" />
    <line x1={0} y1={-12} x2={0} y2={66} stroke="#9a6a3c" strokeWidth={6.5} strokeLinecap="round" />
    <line x1={-1.4} y1={-8} x2={-1.4} y2={44} stroke="#c08a52" strokeWidth={1.6} strokeLinecap="round" opacity={0.7} />
    <path d="M -34 47 Q -14 60 0 61 Q 14 60 34 47 Q 14 53 0 52 Q -14 53 -34 47 Z" fill="#7f8b97" stroke="#2c333b" strokeWidth={2.2} strokeLinejoin="round" />
    <path d="M -27 50 Q -12 56 0 56.5 Q 12 56 27 50" fill="none" stroke="#c9d3dc" strokeWidth={1.6} strokeLinecap="round" opacity={0.8} />
    <rect x={-6.5} y={48} width={13} height={15} rx={2.5} fill="#5d6873" stroke="#2c333b" strokeWidth={2} />
    {blood > 0.2 && <path d="M -3.2 0 h 6.4 v 18 h -6.4 Z" fill={BLOOD} opacity={0.85 * blood} />}
  </g>
);
const Nugget: React.FC<{ x: number; y: number; r: number; k: number; op?: number }> = ({ x, y, r, k, op = 1 }) => (
  <polygon opacity={op} fill="#F5C542" stroke="#9A6B0B" strokeWidth={2}
    points={Array.from({ length: 7 }, (_, i) => { const a = (i / 7) * Math.PI * 2, rr = r * (0.7 + 0.45 * random(`ng${k}_${i}`)); return `${x + Math.cos(a) * rr},${y + Math.sin(a) * rr * 0.8}`; }).join(" ")} />
);
const Mine: React.FC<{ f: number; dig: number; gx: number; glowX: number; glowC: string; broke?: number; seed: string }> = ({ f, dig, gx, glowX, glowC, broke = 0, seed }) => {
  const face = Array.from({ length: 9 }, (_, i) => `${dig + (random(`${seed}fc${i}_${Math.floor(dig / 6)}`) - 0.5) * 10},${TC + (i * (G - TC)) / 8}`).join(" ");
  return (
    <g>
      <defs>
        <linearGradient id={`soil${seed}`} x1="0" y1={SY} x2="0" y2="380" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#33231a" /><stop offset="1" stopColor="#1b120c" /></linearGradient>
        <radialGradient id={`lamp${seed}`}><stop offset="0" stopColor={glowC} stopOpacity={0.55} /><stop offset="1" stopColor={glowC} stopOpacity={0} /></radialGradient>
        <radialGradient id={`gold${seed}`}><stop offset="0" stopColor="#FDE68A" stopOpacity={0.9} /><stop offset="1" stopColor="#F59E0B" stopOpacity={0} /></radialGradient>
      </defs>
      {/* поверхность: ночной город и звёзды — видны, когда дорожка победителя раскрывается на весь экран */}
      {Array.from({ length: 40 }, (_, i) => <circle key={i} cx={random(`${seed}sx${i}`) * 1080} cy={-800 + random(`${seed}sy${i}`) * 760} r={1 + random(`${seed}sr${i}`) * 1.4} fill="#cfd8e6" opacity={0.25 + 0.4 * random(`${seed}so${i}`)} />)}
      <circle cx={930} cy={-150} r={34} fill="#d9dfe8" opacity={0.16} />
      <g transform={`translate(0 ${SY - 330})`}><Skyline /></g>
      <rect x={-400} y={SY} width={1880} height={420} fill={`url(#soil${seed})`} />
      {[SY + 16, TC - 10, G + 22].map((y, i) => <path key={i} d={`M -400 ${y} Q 200 ${y - 8} 540 ${y + 4} T 1480 ${y}`} fill="none" stroke="#45301f" strokeWidth={3} opacity={0.6} />)}
      {Array.from({ length: 46 }, (_, i) => {
        const x = random(`${seed}rx${i}`) * 1080, y = SY + 8 + random(`${seed}ry${i}`) * (380 - SY - 8), r = 4 + random(`${seed}rr${i}`) * 9;
        return <ellipse key={i} cx={x} cy={y} rx={r} ry={r * 0.7} fill="#3d2b1f" stroke="#57402d" strokeWidth={1.5} />;
      })}
      {/* жила: видна зрителю в разрезе, герою — нет */}
      <circle cx={gx + 50} cy={(TC + G) / 2} r={130 + 160 * broke} fill={`url(#gold${seed})`} opacity={0.25 + 0.6 * broke} />
      {Array.from({ length: 11 }, (_, i) => {
        const x = gx + 12 + random(`${seed}gx${i}`) * 80, y = TC + 26 + random(`${seed}gy${i}`) * (G - TC - 52);
        const tw = Math.max(0, Math.sin((f + i * 17) / 9));
        return (
          <g key={i}>
            <Nugget x={x} y={y} r={7 + random(`${seed}gr${i}`) * 7} k={i} op={0.85} />
            <path d={`M ${x + 3} ${y - 10} l 1.5 4 l 4 1.5 l -4 1.5 l -1.5 4 l -1.5 -4 l -4 -1.5 l 4 -1.5 Z`} fill="#fff" opacity={0.8 * tw} />
          </g>
        );
      })}
      {/* шахта с лестницей и туннель */}
      <rect x={70} y={SY} width={80} height={G - SY} fill="#0d0806" />
      {[88, 132].map((x) => <line key={x} x1={x} y1={SY - 10} x2={x} y2={G} stroke="#6b4a2c" strokeWidth={4} />)}
      {Array.from({ length: 11 }, (_, i) => <line key={i} x1={88} y1={SY + 6 + i * 22} x2={132} y2={SY + 6 + i * 22} stroke="#6b4a2c" strokeWidth={3} />)}
      <polygon points={`${X0},${TC} ${face} ${X0},${G}`} fill="#0d0806" />
      <line x1={X0} y1={TC} x2={dig} y2={TC} stroke="#4a3424" strokeWidth={3} />
      {Array.from({ length: Math.max(0, Math.floor((dig - X0 - 40) / 170)) }, (_, i) => {
        const x = X0 + 90 + i * 170;
        return <g key={i} stroke="#6b4a2c" strokeWidth={6} strokeLinecap="round"><line x1={x - 34} y1={TC + 2} x2={x + 34} y2={TC + 2} /><line x1={x - 30} y1={TC + 2} x2={x - 30} y2={G} /><line x1={x + 30} y1={TC + 2} x2={x + 30} y2={G} /></g>;
      })}
      <circle cx={glowX} cy={230} r={260} fill={`url(#lamp${seed})`} style={{ mixBlendMode: "screen" }} />
      {/* трава на поверхности */}
      <rect x={-400} y={SY - 3} width={1880} height={6} fill="#1d2b1e" />
    </g>
  );
};
/** Комья земли от удара. */
const Clods: React.FC<{ x: number; age: number; k: number }> = ({ x, age, k }) => age < 0 || age > 16 ? null : (
  <g>
    {Array.from({ length: 6 }, (_, i) => {
      const vx = -1 - random(`cv${k}_${i}`) * 3, vy = -2 - random(`cy${k}_${i}`) * 3, y0 = TC + 40 + random(`c0${k}_${i}`) * 120;
      const y = Math.min(G - 3, y0 + vy * age + 0.4 * age * age);
      return <circle key={i} cx={x + vx * age} cy={y} r={2.5 + random(`cr${k}_${i}`) * 2.5} fill="#5a4030" opacity={1 - age / 16} />;
    })}
  </g>
);
const swingPose = (p: Plan, f: number, keys: K[] = SWING): Pose | null => {
  const i = idxAt(p.st, f);
  if (i < 0 || f >= p.st[i] + p.per[i]) return null;
  return seg((f - p.st[i]) / p.per[i], keys);
};
const lastHitAge = (p: Plan, f: number) => { let a = 1e9, k = -1; p.hit.forEach((h, i) => { if (f >= h && f - h < a) { a = f - h; k = i; } }); return { a, k }; };

/* ───────── OBSESSION: копает без сна, руки в крови ───────── */
const KNEEL_UP: Pose = { lean: 4, head: -18, aF: [165, 25], aB: [40, 40], lF: [85, 95], lB: [-5, 85] };
/* срыв: колени подкашиваются → на коленях, кирка в землю, тяжело дышит → поднимает голову → встаёт с замахом */
const SAG: Pose = { lean: 40, head: 26, aF: [62, 20], aB: [48, 24], lF: [52, 74], lB: [-10, 62] };
const KNEEL_PICK: Pose = { lean: 30, head: 36, aF: [42, 10], aB: [16, 44], lF: [85, 95], lB: [-5, 85] };
const PANT: Pose = { lean: 22, head: 26, aF: [46, 12], aB: [20, 40], lF: [85, 95], lB: [-5, 85] };
const GRIT: Pose = { lean: 6, head: -12, aF: [74, 58], aB: [34, 56], lF: [85, 95], lB: [-5, 85] };
const obsAt = (f: number): Pose => {
  if (f < OBS.st[0]) return RECOIL;
  const sw = swingPose(OBS, f);
  if (sw && f < TWIN) return sw;
  if (f >= OPZ.a && f < OPZ.b) {
    const t = f - OPZ.a;
    if (t < 0.5 * OPG) return t < 12 ? track(f, [[OPZ.a, RECOIL], [OPZ.a + 6, SAG], [OPZ.a + 12, KNEEL_PICK]]) : cycle(f - OPZ.a - 12, [KNEEL_PICK, PANT], 16);
    return track(f, [[OPZ.a + 0.5 * OPG, KNEEL_PICK], [OPZ.a + 0.62 * OPG, GRIT], [OPZ.a + 0.8 * OPG, GRIT], [OPZ.b - 6, RAISE], [OPZ.b, RECOIL]]);
  }
  return track(f, [[TWIN - 2, STRIKE], [TWIN + 8, P.stand], [TWIN + s(0.7), P.kneel], [TWIN + s(1.3), KNEEL_UP]]);
};
const obsX = (f: number) => Math.min(digSmooth(OBS, Math.min(f, TWIN)), GX[1]) - RCH;
const obsEmo = (f: number): Emo => {
  const k = prog(f, s(2), s(20)), bl = prog(f, tDay(6), tDay(16));
  const dyn: Emo = { wide: 0.8 + 0.2 * k, brow: 0.7 + 0.2 * k, mouth: lerp(0.5, -0.2, k), bags: k, red: 0.9 * k, tremble: 0.15 + 0.8 * k, sweat: 0.4 + 0.6 * k, blood: bl };
  return emoAt(f, [
    [0, { wide: 0.8, brow: 0.7, mouth: 0.5, tremble: 0.15, sweat: 0.3 }],
    [s(2), dyn],
    [OPZ.a + 4, { lid: 0.62, brow: -0.5, mouth: -0.5, open: 0.5, bags: 1, red: 0.9, tremble: 1, sweat: 1, blood: bl }], // выдохся: веки тяжёлые, ртом хватает воздух
    [OPZ.a + Math.round(0.6 * OPG), { wide: 1, brow: 1, mouth: -0.4, open: 0.75, bags: 1, red: 1, tremble: 0.9, sweat: 1, blood: bl }], // «NO! I CAN DO THIS!»
    [OPZ.b + s(1.2), dyn],
    [TWIN, { wide: 0.9, brow: 0.2, mouth: 0.75, open: 0.45, tear: 1, bags: 1, red: 0.9, tremble: 0.7, sweat: 0.8, blood: 1 }], // хохочет и плачет
  ], 8);
};
const OB_DROPS = Array.from({ length: 60 }, (_, k) => Math.round(tDay(8)) + k * 13).filter((t) => t < TWIN);
const Obsession: React.FC<LaneProps> = ({ f }) => {
  const pose = drag(obsAt, f, 0.5), x = obsX(f), y = onGround(pose, G, SC);
  const dig = Math.min(digAt(OBS, f), GX[1]), broke = prog(f, TWIN - 2, TWIN + 12);
  const k = prog(f, s(2), s(20)), tint = mixHex(C.white, "#ff9a9a", k);
  const { a, k: hk } = lastHitAge(OBS, f);
  const e = obsEmo(f);
  return (
    <>
      <LaneBg /><ShadowDefs />
      <Mine f={f} dig={dig} gx={GX[1]} glowX={x + 20} glowC="#F87171" broke={broke} seed="o3" />
      <CShadow x={x} w={60} op={0.5} />
      <BloodDrops f={f} times={OB_DROPS} at={(t0) => { const q = obsAt(t0); return handPos(q, obsX(t0), onGround(q, G, SC), 1, SC); }} />
      {f < TWIN && <Clods x={dig - 4} age={a} k={hk} />}
      {f >= TWIN && Array.from({ length: 14 }, (_, i) => {
        const t = clamp((f - TWIN) / 22, 0, 1), x0 = GX[1] + 20 + random(`sp${i}`) * 60, y0 = TC + 40 + random(`sq${i}`) * 120;
        return <Nugget key={i} x={x0 - (40 + 120 * random(`sv${i}`)) * t} y={lerp(y0, G - 8, t * t)} r={6 + random(`sr${i}`) * 5} k={i + 40} />;
      })}
      {f >= TWIN + 8 && <g transform={`translate(${x + 40} ${G - 6}) rotate(80)`}><Pick blood={1} /></g>}
      <Stick x={x} y={y} pose={pose} sc={SC} color={tint} rim="#F87171" rimDir={1} emo={e} liveSpeed={1 + 2.5 * k}
        holdF={f < TWIN + 8 ? { node: <Pick blood={e.blood ?? 0} /> } : f >= TWIN + s(1.0) ? { node: <Nugget x={0} y={-6} r={10} k={99} />, level: true } : undefined} />
      <Burst t={f - TWIN} x={GX[1] + 20} y={(TC + G) / 2} />
      <Say f={f} a={s(0.3)} b={s(2.3)} x={420} y={112} text="*DEEPER.* NOW. MORE." />
      <Say f={f} a={s(6)} b={s(7.8)} x={460} y={112} text="NO SLEEP. *NO BREAKS.*" />
      <Say f={f} a={s(11.4)} b={s(13.6)} x={520} y={112} text="MY HANDS? *DOESN'T MATTER.*" />
      <Say f={f} a={OPZ.a + 8} b={OPZ.a + Math.round(0.56 * OPG)} x={620} y={112} text="I... *CAN'T...*" />
      <Say f={f} a={OPZ.a + Math.round(0.6 * OPG)} b={OPZ.b + s(1.4)} x={640} y={112} size={50} text="*NO!* I CAN DO THIS!" />
      <Say f={f} a={OPZ.b + s(2.2)} b={OPZ.b + s(3.6)} x={700} y={112} text="*DEEPER!*" />
      <Say f={f} a={TWIN + 4} b={TWIN + s(2)} x={760} y={112} text="^GOLD!!!^" />
    </>
  );
};

/* ───────── DISCIPLINE: ровно, с перерывами ───────── */
const WIPE: Pose = { lean: -4, head: 8, aF: [104, 115], aB: [-6, 16], lF: [8, 6], lB: [-8, 6] };
const WIPE2: Pose = { lean: -6, head: 2, aF: [120, 115], aB: [-6, 16], lF: [8, 6], lB: [-8, 6] };
const DRINK: Pose = { lean: -10, head: -24, aF: [150, 108], aB: [-6, 12], lF: [6, 4], lB: [-6, 4] };
const disAt = (f: number): Pose => {
  if (f < DIS.st[0]) return RECOIL;
  const sw = swingPose(DIS, f);
  if (sw) return sw;
  const pz = pauseAt(DIS, f);
  if (pz) {
    const g = pz.b - pz.a;
    return pz.tag === "water"
      ? track(f, [[pz.a, RECOIL], [pz.a + 0.25 * g, DRINK], [pz.a + 0.75 * g, DRINK], [pz.b, RECOIL]])
      : track(f, [[pz.a, RECOIL], [pz.a + 0.3 * g, WIPE], [pz.a + 0.65 * g, WIPE2], [pz.b, RECOIL]]);
  }
  return RECOIL;
};
const disX = (f: number) => digSmooth(DIS, f) - RCH;
const disEmo = (f: number): Emo => {
  const k = prog(f, tDay(6), tDay(24)), pz = pauseAt(DIS, f);
  const base: Emo = { lid: 0.12 + 0.3 * k, brow: 0.4 - 0.6 * k, mouth: -0.1 - 0.25 * k, sweat: prog(f, tDay(7), tDay(12)), open: k > 0.4 ? 0.2 : 0 };
  if (pz?.tag === "water") return { ...base, lid: 0.5, brow: 0, mouth: 0, open: 0 };
  if (pz?.tag === "wipe") return { ...base, lid: 0.6, open: 0.7, brow: -0.4 };
  return base;
};
const Discipline: React.FC<LaneProps> = ({ f }) => {
  const pose = drag(disAt, f, 0.6), x = disX(f), y = onGround(pose, G, SC), dig = digAt(DIS, f);
  const pz = pauseAt(DIS, f), { a, k: hk } = lastHitAge(DIS, f);
  const bottle = <g><rect x={-5} y={-16} width={10} height={20} rx={3} fill="#60A5FA" opacity={0.85} stroke="#cfe3ff" strokeWidth={1.5} /></g>;
  return (
    <>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="d3d" />
      <Mine f={f} dig={dig} gx={GX[2]} glowX={x + 20} glowC="#F59E0B" seed="d3" />
      <CShadow x={x} w={60} op={0.5} />
      <Clods x={dig - 4} age={a} k={hk + 300} />
      <Stick x={x} y={y} pose={pose} sc={SC} color={mixHex(C.white, "#fff6dd", prog(f, 0, TWIN))} rim="#F59E0B" rimDir={1} emo={disEmo(f)} liveSpeed={1.2}
        holdF={pz?.tag === "water" ? { node: bottle, level: true } : pz ? undefined : { node: <Pick /> }} holdB={pz ? { node: <Pick /> } : undefined} />
      <Say f={f} a={s(0.2)} b={s(2.2)} x={420} y={112} text="ONE ^SWING^ AT A TIME." />
      <Say f={f} a={DIS.pauses[0].a} b={DIS.pauses[0].a + s(1.6)} x={480} y={112} text="^BREAK.^ THEN BACK." />
      <Say f={f} a={DIS.pauses[1].a} b={DIS.pauses[1].a + s(1.5)} x={560} y={112} text="*TIRED.* ^STILL HERE.^" />
      <Say f={f} a={s(20.4)} b={s(22.4)} x={620} y={112} text="^STEADY.^" />
    </>
  );
};

/* ───────── MOTIVATION: рывок → «медленно» → ролики → рывок → бросает в дюйме ───────── */
const ROCK_X = (() => { const pz = MOT.pauses[0]; return digSmooth(MOT, pz.a) - RCH - 44; })();
const SIT_P = { ...P.sitPhone };
const PHONE_CYC: Pose[] = [P.sitPhone, { ...P.sitPhone, aF: [42, 97], head: 18 }, P.sitPhone, { ...P.sitPhone, aF: [44, 99], head: 13 }];
const SLOW_SWING: K[] = [[0, { ...RECOIL, lean: 18, head: 14 }], [0.4, { ...RAISE, aF: [170, 50] }], [IMPACT, STRIKE], [0.75, { ...RECOIL, lean: 18, head: 16 }], [1, { ...RECOIL, lean: 18, head: 16 }]];
const DROP_PICK: Pose = { lean: 8, head: 18, aF: [20, 8], aB: [-8, 8], lF: [5, 2], lB: [-5, 2] };
const CL1: Pose = { lean: -4, head: -12, aF: [172, 20], aB: [120, 70], lF: [70, 100], lB: [10, 20] };
const CL2: Pose = { lean: -4, head: -12, aF: [120, 70], aB: [172, 20], lF: [10, 20], lB: [70, 100] };
const motQuitX = digSmooth(MOT, QUIT) - RCH;
const motAt = (f: number): Pose => {
  if (f < MOT.st[0]) return RECOIL;
  const i = idxAt(MOT.st, f);
  if (i >= 0 && f < MOT.st[i] + MOT.per[i]) return seg((f - MOT.st[i]) / MOT.per[i], MOT.per[i] > 0.5 * FPS ? SLOW_SWING : SWING);
  const pz = pauseAt(MOT, f);
  if (pz) {
    if (f < pz.a + s(0.5)) return track(f, [[pz.a, RECOIL], [pz.a + s(0.5), P.sit]]);
    if (f > pz.b - s(0.4)) return track(f, [[pz.b - s(0.4), P.sitPhone], [pz.b - s(0.15), P.stand], [pz.b, RECOIL]]);
    return f < pz.a + s(0.8) ? track(f, [[pz.a + s(0.5), P.sit], [pz.a + s(0.8), SIT_P]]) : cycle(f, PHONE_CYC, 22);
  }
  if (f < WALK0) return track(f, [[QUIT, RECOIL], [QUIT + 6, DROP_PICK], [WALK0, P.stand]]);
  if (f < WALK1) return cycle(f, WALK, 16);
  return cycle(f, [CL1, CL2], 14);
};
const motPos = (f: number) => {
  const pz = pauseAt(MOT, f);
  if (pz) return { x: lerp(digSmooth(MOT, pz.a) - RCH, ROCK_X + 6, prog(f, pz.a, pz.a + s(0.5)) * (1 - prog(f, pz.b - s(0.4), pz.b))), y: 0, face: 1, op: 1 };
  if (f < WALK0) return { x: digSmooth(MOT, Math.min(f, QUIT)) - RCH, y: 0, face: 1, op: 1 };
  if (f < WALK1) return { x: lerp(motQuitX, 110, (f - WALK0) / (WALK1 - WALK0)), y: 0, face: -1, op: 1 };
  const t = clamp((f - WALK1) / (CLIMB1 - WALK1), 0, 1);
  return { x: 110, y: -(G - SY + 40) * t, face: 1, op: 1 - prog(f, CLIMB1 - 8, CLIMB1) };
};
const motEmo = (f: number): Emo => {
  const pz = MOT.pauses[0];
  return emoAt(f, [
    [0, { wide: 0.6, brow: 0.5, mouth: 0.85 }],
    [MOT.st[10], { lid: 0.35, brow: -0.1, mouth: -0.25 }],
    [pz.a + s(0.8), { lid: 0.25, brow: 0.1, mouth: 0.35, look: -1 }],
    [pz.b - 6, { wide: 0.7, brow: 0.6, mouth: 0.8 }],
    [MOT.st[25] ?? QUIT, { lid: 0.4, brow: -0.3, mouth: -0.4 }],
    [QUIT, { lid: 0.45, brow: -0.6, mouth: -0.6 }],
  ], 8);
};
const Phone3: React.FC<{ f: number }> = ({ f }) => (
  <g>
    <rect x={-10} y={-38} width={20} height={34} rx={4} fill="#0f1622" stroke="#9fb4c7" strokeWidth={2} />
    <rect x={-7} y={-35} width={14} height={28} rx={2} fill="#60A5FA" />
    <path d="M 0 -31 q 5 6 2 10 q 3 -1 3 -4 q 4 5 -1 9 q -7 2 -8 -5 q 0 -5 4 -10 Z" fill="#F97316" />
    {[0, 1].map((k) => <rect key={k} x={-5} y={-12 + k * 4 - ((f * 1.2) % 4)} width={10} height={2} rx={1} fill="#eaf3ff" opacity={0.8} />)}
  </g>
);
const Motivation: React.FC<LaneProps> = ({ f }) => {
  const pose = drag(motAt, f, 0.6), pos = motPos(f), y = onGround(pose, G, SC) + pos.y;
  const dig = digAt(MOT, f), pz = pauseAt(MOT, f), { a, k: hk } = lastHitAge(MOT, f);
  const phone = !!pz && f >= pz.a + s(0.6) && f < pz.b - s(0.4);
  const holdPick = f < QUIT + 6 && !pz;
  const climbing = f >= WALK1;
  return (
    <>
      <LaneBg /><ShadowDefs /><Dust f={f} seed="m3d" />
      <Mine f={f} dig={dig} gx={GX[0]} glowX={f < WALK0 ? pos.x + 20 : motQuitX} glowC="#FBBF24" seed="m3" />
      <ellipse cx={ROCK_X} cy={G - 12} rx={34} ry={20} fill="#4a3627" stroke="#6b4f39" strokeWidth={2.5} />
      <defs><radialGradient id="ph3"><stop offset="0" stopColor="#60A5FA" stopOpacity={0.35} /><stop offset="1" stopColor="#60A5FA" stopOpacity={0} /></radialGradient></defs>
      {phone && <circle cx={pos.x + 30} cy={y - 40} r={110} fill="url(#ph3)" style={{ mixBlendMode: "screen" }} />}
      {!climbing && <CShadow x={pos.x} w={60} op={0.5} />}
      <Clods x={dig - 4} age={a} k={hk + 600} />
      {f >= QUIT + 6 && <g transform={`translate(${motQuitX + 46} ${G - 5}) rotate(${lerp(20, 82, prog(f, QUIT + 6, QUIT + 14))})`}><Pick /></g>}
      {pz && <g transform={`translate(${ROCK_X + 40} ${G - 4}) rotate(78)`}><Pick /></g>}
      <g opacity={pos.op}>
        <Stick x={pos.x} y={y} pose={pose} face={pos.face} sc={SC} rim={phone ? "#60A5FA" : "#FBBF24"} rimDir={1} emo={motEmo(f)}
          holdF={holdPick ? { node: <Pick /> } : phone ? { node: <Phone3 f={f} />, level: true } : undefined} />
      </g>
      <Say f={f} a={s(0.2)} b={s(2.2)} x={420} y={112} text="GOLD! I *FEEL* IT!" />
      <Say f={f} a={MOT.st[10]} b={MOT.st[10] + s(1.8)} x={460} y={112} text="UGH. *SO SLOW.*" />
      <Say f={f} a={MOT.pauses[0].a + s(1)} b={MOT.pauses[0].b - s(0.6)} x={420} y={112} text="I NEED MORE *MOTIVATION.*" />
      <Say f={f} a={MOT.pauses[0].b - 4} b={MOT.pauses[0].b + s(1.8)} x={460} y={112} text="OKAY! *LET'S GO!*" />
      <Say f={f} a={QUIT} b={QUIT + s(2.4)} x={460} y={112} text="THERE'S *NOTHING* HERE." />
    </>
  );
};

/* ───────── звук: реалистичные фоли, редко ───────── */
type Cue = [string, number, number, number];
const PK = (k: number) => `real_pick_dirt_${k % 3}.wav`;
const SFX: Cue[] = [
  ...DIS.hit.filter((h) => h < TWIN + s(3)).map((h, k): Cue => [PK(k), h, 0.36, 18]),
  ...OBS.hit.map((h, k): Cue | null => (k % 2 === 0 ? [PK(k + 1), h, 0.2, 16] : null)).filter((c): c is Cue => !!c),
  ...MOT.hit.map((h, k): Cue | null => (k % 2 === 0 ? [PK(k + 2), h, 0.22, 16] : null)).filter((c): c is Cue => !!c),
  ["real_phone_buzz.wav", MOT.pauses[0].a + s(1.2), 0.14, s(0.8)],
  ["real_land.wav", OBS.pauses[0].a + 10, 0.32, s(0.8)], // колени в землю
  ["sfx_tired_breath.wav", OBS.pauses[0].a + 14, 0.38, Math.round(0.5 * (OBS.pauses[0].b - OBS.pauses[0].a))],
  ["real_pick_drop.wav", QUIT + 10, 0.4, s(1)],
  ["real_gold_break.wav", TWIN - 1, 0.5, s(2.5)],
  ["real_amb_night.wav", TWIN, 0.4, MS_FRAMES - TWIN], // после прорыва — ночное небо над шахтой, без дыры в звуке
  ["real_stamp.wav", TWIN + 8, 0.5, s(1)],
];

export const EP03: Episode = {
  fit: 0.82,
  title: "WHO HITS ^GOLD^ FIRST?",
  lanes: [Motivation, Obsession, Discipline],
  winner: 1,
  tWin: TWIN,
  focusX: 830,
  stamps: ["QUIT 1 INCH BEFORE GOLD", null, "STILL DIGGING"],
  quote: "GOLD GOES TO THE ONE | WHO ^CAN'T STOP.^",
  motto: ["RUNS ON FEELINGS", "CAN'T STOP · NEEDS MORE", "TIRED · SHOWS UP ANYWAY"],
  corner: (_i, f) => `DAY ${Math.floor(dayOf(f))}`,
  ep: "EP 03",
  progress: (i, f) => clamp((Math.min(digAt([MOT, OBS, DIS][i], f), GX[i]) - X0) / (GX[1] - X0), 0, 1) * (i === 1 && f >= TWIN ? 1 / clamp((digAt(OBS, f) - X0) / (GX[1] - X0), 0.01, 1) : 1),
  score: [1, 1, 1],
  sfx: SFX,
};
