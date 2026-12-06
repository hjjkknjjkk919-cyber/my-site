/** MINDSET-10 «YOU MISSED ONE DAY. NOW WHAT?» Победитель: DISCIPLINE («never miss twice»).
 * Дорожка из светящихся плиток-дней; плитка 30 рушится в грозу. */
import React from "react";
import { Burst, C, Dust, FONT, Floor, LaneBg, P, Pose, RUN, Rain, Say, Stick, WALK, clamp, cycle, lerp, linv, mixHex, onGround, prog, s, track } from "./kit";
import { G } from "./props";
import { Episode, LaneProps } from "./Mindset";

const TWIN = s(24), TW = 128, SX = 420, GOLD = 66;
const STORM = s(5.4), FLASH = s(6), CRACK = s(6.3);
const dayOf = (n: number) => (n <= 30 ? n : Math.round(31 + ((n - 31) * 69) / (GOLD - 31)));

/** Плитки мира; cam — левый край кадра в мировых координатах; fade — гаснут впереди. */
const Tiles: React.FC<{ f: number; cam: number; gold?: boolean; darkFrom?: number; dark?: number }> = ({ f, cam, gold, darkFrom = 1e9, dark = 0 }) => {
  const n0 = Math.floor(cam / TW) - 1;
  const crack = prog(f, CRACK, CRACK + 20);
  return (
    <g>
      {Array.from({ length: 12 }, (_, i) => {
        const n = n0 + i, cx = n * TW - cam;
        if (n === 30) {
          if (f < CRACK) return <rect key={n} x={cx - 60} y={G} width={120} height={14} rx={3} fill="#0d1218" stroke="#7f93a8" strokeWidth={3} />;
          return (
            <g key={n}>
              {[-1, 1].map((d) => (
                <rect key={d} x={d < 0 ? -60 : 0} y={0} width={60} height={14} rx={3} fill="#1a0b0b" stroke={C.red} strokeWidth={3}
                  transform={`translate(${cx} ${G + 70 * crack * crack}) rotate(${d * 28 * crack})`} opacity={1 - crack * 0.85} />
              ))}
              <text x={cx} y={G + 48} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill={C.red}
                stroke="#000" strokeWidth={5} paintOrder="stroke" opacity={crack}>DAY 30 · MISSED</text>
            </g>
          );
        }
        const isGold = gold && n === GOLD, off = n > darkFrom ? dark : 0;
        return (
          <g key={n} opacity={1 - off * 0.85}>
            <rect x={cx - 60} y={G} width={120} height={14} rx={3} fill={isGold ? "#3a2a0c" : "#0d1218"} stroke={isGold ? C.gold : n < 30 ? "#a9c0d6" : "#7f93a8"}
              strokeWidth={3} style={{ filter: `drop-shadow(0 0 ${isGold ? 14 : 6}px ${isGold ? C.gold : "#7fa6c9"})` }} />
            {isGold && (
              <g>
                <line x1={cx + 40} y1={G} x2={cx + 40} y2={G - 150} stroke={C.line} strokeWidth={5} strokeLinecap="round" />
                <path d={`M ${cx + 42} ${G - 150} L ${cx + 108} ${G - 134} L ${cx + 42} ${G - 116} Z`} fill={C.gold} style={{ filter: `drop-shadow(0 0 10px ${C.gold})` }} />
                <text x={cx} y={G + 48} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill={C.gold} stroke="#000" strokeWidth={5} paintOrder="stroke">DAY 100</text>
              </g>
            )}
          </g>
        );
      })}
    </g>
  );
};
const Storm: React.FC<{ f: number; seed: string }> = ({ f, seed }) => (
  <>
    <Rain f={f} seed={seed} op={0.14 + 0.22 * prog(f, STORM, STORM + 10) * (1 - prog(f, s(9), s(11)))} n={190} />
    <Dust f={f} seed={seed + "d"} />
  </>
);
const walkTo = (f: number) => linv(f, [[0, 22.4 * TW], [STORM, 29.4 * TW]]);

const Motivation: React.FC<LaneProps> = ({ f }) => {
  let w = walkTo(f), face = 1, pose: Pose;
  if (f < STORM) pose = cycle(f, WALK, 18);
  else if (f < s(12.5)) pose = track(f, [[STORM, P.stand], [s(7.8), P.stand], [s(8.3), P.despair]]);
  else if (f < s(17)) { face = -1; w = lerp(29.4 * TW, 25.6 * TW, (f - s(12.5)) / s(4.5)); pose = cycle(f, WALK, 20); }
  else pose = track(f, [[s(17), P.despair], [s(18), P.hug]]);
  const cam = (f < s(12.5) ? w : 29.4 * TW) - SX, sx = w - cam;
  return (
    <>
      <LaneBg /><Storm f={f} seed="m10" /><Floor color="#1a2028" />
      <Tiles f={f} cam={cam} darkFrom={29} dark={prog(f, s(13), s(17))} />
      <Stick x={sx} y={onGround(pose, G)} pose={pose} face={face} />
      <Say f={f} a={s(7.4)} b={s(9.6)} x={sx} y={112} text="STREAK *BROKEN.*" />
      <Say f={f} a={s(10)} b={s(12.3)} x={sx} y={112} text="WHAT'S THE *POINT?*" />
    </>
  );
};

const Obsession: React.FC<LaneProps> = ({ f }) => {
  let w = walkTo(f), pose: Pose, lift = 0;
  if (f < STORM) pose = cycle(f, WALK, 18);
  else if (f < s(9.8)) pose = P.stand;
  else if (f < s(10.4)) { const t = (f - s(9.8)) / s(0.6); w = lerp(29.4 * TW, 30.8 * TW, t); lift = 46 * Math.sin(Math.PI * t); pose = RUN[0]; }
  else if (f < s(16.2)) { w = lerp(30.8 * TW, 42.4 * TW, (f - s(10.4)) / s(5.8)); pose = cycle(f, RUN, 12); }
  else { w = lerp(42.4 * TW, 42.8 * TW, prog(f, s(16.2), s(16.8))); pose = track(f, [[s(16.2), RUN[2]], [s(16.9), P.kneel]]); }
  const cam = Math.min(w, 42.8 * TW) - SX, sx = w - cam;
  const tint = mixHex(mixHex(C.white, "#ff8a8a", prog(f, s(10.4), s(15.5))), "#6d727a", prog(f, s(16.6), s(18)));
  return (
    <>
      <LaneBg /><Storm f={f} seed="o10" /><Floor color="#1a2028" />
      <Tiles f={f} cam={cam} darkFrom={42} dark={prog(f, s(17), s(20))} />
      {f > s(16.8) && Array.from({ length: 5 }, (_, i) => {
        const t = ((f - s(16.8) + i * 9) % 45) / 45;
        return <circle key={i} cx={sx + 10 + i * 6 + 18 * t} cy={G - 150 - 90 * t} r={10 + 22 * t} fill="#7d838c" opacity={0.45 * (1 - t)} />;
      })}
      <Stick x={sx} y={onGround(pose, G) - lift} pose={pose} color={tint} />
      <Say f={f} a={s(7.4)} b={s(9.6)} x={sx} y={112} text="I'LL DO *DOUBLE.*" />
      <Say f={f} a={s(12.8)} b={s(14.8)} x={SX} y={112} text="*TRIPLE.*" />
      <Say f={f} a={s(17.6)} b={s(20)} x={sx} y={112} text="*BURNED OUT.*" />
    </>
  );
};

const Discipline: React.FC<LaneProps> = ({ f }) => {
  let w = walkTo(f), pose: Pose, lift = 0;
  if (f < STORM) pose = cycle(f, WALK, 18);
  else if (f < s(9.8)) pose = P.stand;
  else if (f < s(10.5)) { const t = (f - s(9.8)) / s(0.7); w = lerp(29.4 * TW, 30.9 * TW, t); lift = 34 * Math.sin(Math.PI * t); pose = WALK[0]; }
  else if (f < s(23.4)) { w = lerp(30.9 * TW, GOLD * TW, (f - s(10.5)) / s(12.9)); pose = cycle(f, RUN.map((p) => ({ ...p, lean: 8 })), 14); }
  else { w = GOLD * TW; pose = track(f, [[s(23.4), P.stand], [TWIN + s(0.4), P.cheer]]); }
  const cam = w - SX, sx = w - cam;
  const lit = prog(f, TWIN - 4, TWIN + 6);
  return (
    <>
      <LaneBg /><Storm f={f} seed="d10" /><Floor color="#1a2028" />
      <Tiles f={f} cam={cam} gold />
      {f >= TWIN && <Dust f={f} seed="d10s" color="#ffe2a0" />}
      <Stick x={sx} y={onGround(pose, G) - lift} pose={pose} color={mixHex(C.white, "#fff1cf", lit)} />
      <Burst t={f - TWIN} x={sx + 30} y={G - 110} />
      <Say f={f} a={s(7.4)} b={s(9.6)} x={sx} y={112} text="^NEVER^ MISS TWICE." />
      <Say f={f} a={s(12.5)} b={s(14.5)} x={SX} y={112} text="^SMALL^ STEPS." />
      <Say f={f} a={s(16.5)} b={s(18.5)} x={SX} y={112} text="^EVERY^ DAY." />
      <Say f={f} a={s(20.5)} b={s(22.5)} x={SX} y={112} text="^ALMOST.^" />
    </>
  );
};

/** Вспышка молнии на весь кадр. */
const Flash: React.FC<{ f: number }> = ({ f }) => {
  const t = f - FLASH;
  if (t < 0 || t > 8) return null;
  return <div style={{ position: "absolute", inset: 0, zIndex: 6, background: "#dfe8ff", opacity: t < 2 ? 0.55 : t < 4 ? 0.1 : t < 6 ? 0.4 : 0.4 * (1 - (t - 6) / 2) }} />;
};

export const EP10: Episode = {
  title: "MISSED ONE DAY. ^NOW WHAT?^",
  lanes: [Motivation, Obsession, Discipline],
  winner: 2,
  tWin: TWIN,
  focusX: 470,
  stamps: ["QUIT ON DAY 30", "BURNED OUT ON DAY 42", null],
  ep: "EP 03",
  progress: (i, f) => {
    if (i === 0) return Math.min(29, Math.floor(walkTo(f) / TW + 0.6)) / 100;
    if (i === 1) return (f < s(9.8) ? Math.min(29, Math.floor(walkTo(f) / TW + 0.6)) : Math.floor(clamp(lerp(29.4, 42.4, (f - s(9.8)) / s(6.4)), 29, 42) + 0.6)) / 100;
    return dayOf(Math.floor(clamp(f < s(9.8) ? walkTo(f) / TW + 0.6 : lerp(30.9, GOLD, (f - s(10.5)) / s(12.9)) + 0.4, 22, GOLD))) / 100;
  },
  score: [0, 0, 3],
  quote: "MISS ONCE — ^ACCIDENT.^ | MISS TWICE — *NEW HABIT.*",
  corner: (i, f) => {
    if (f >= CRACK && f < s(9.8)) return "!DAY 30 · MISSED";
    if (i === 0) return f < CRACK ? `DAY ${Math.floor(walkTo(f) / TW + 0.6)}` : "!STREAK 0";
    if (i === 1) return f < s(16.8) ? `DAY ${Math.floor(clamp(lerp(29.4, 42.4, (f - s(9.8)) / s(6.4)), 29, 42) + 0.6)}` : "!DAY 42";
    return `DAY ${dayOf(Math.floor(clamp(f < s(9.8) ? walkTo(f) / TW + 0.6 : lerp(30.9, GOLD, (f - s(10.5)) / s(12.9)) + 0.4, 22, GOLD)))}`;
  },
  overlay: Flash,
  music: "ep10.mp3",
  sfx: [
    ["boom", 0, 0.7],
    ["thunder", FLASH - 2, 0.75],
    ["crack", CRACK, 0.7],
    ["jump", s(9.8), 0.5],
    ["smoke", s(16.9), 0.6],
    ["burst", TWIN, 0.85],
    ["stamp", TWIN + 8, 0.8],
    ["whoosh", TWIN + s(1.2), 0.6],
    ["pop", s(29.6), 0.6],
  ],
};
