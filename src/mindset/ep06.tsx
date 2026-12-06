/** MINDSET-06 «WHO GETS UP AT 5 AM?» Победитель: DISCIPLINE. Твист: одержимость не ложилась и «упала» в 7 утра. */
import React from "react";
import { Burst, C, Dust, P, Pose, RUN, Say, Stick, WALK, Zzz, cycle, lerp, linv, mixHex, onGround, prog, s, track } from "./kit";
import { Bed, Blanket, Chair, Clock, Desk, G, Lamp, Laptop, Nightstand, Phone, Room, Window } from "./props";
import { Episode, LaneProps } from "./Mindset";

const TWIN = s(24);
/** минуты с 22:00 */
export const mins = (f: number) => linv(f, [[0, 0], [s(5), 60], [s(9.6), 419], [s(10), 420], [s(16), 438], [s(20), 570], [s(24), 840], [s(34), 900]]);
const RINGS = [s(10), s(13), s(16)];
const BED = 120, LIE_X = 250, LIE_Y = 262;

const Motivation: React.FC<LaneProps> = ({ f }) => {
  const m = mins(f);
  let pose: Pose = P.liePhone;
  const keys: [number, Pose][] = [[0, P.liePhone], [s(7.5), P.liePhone], [s(8.3), P.lie]];
  RINGS.forEach((r) => keys.push([r + s(0.25), P.lie], [r + s(0.5), P.lieSlap], [r + s(0.8), P.lie]));
  pose = track(f, keys);
  const ring = RINGS.findIndex((r) => f >= r && f < r + s(0.5));
  const snoozes = RINGS.filter((r) => f >= r + s(0.5)).length;
  const note = snoozes > 0 && f < RINGS[snoozes - 1] + s(1.4) ? `SNOOZE ×${snoozes}` : undefined;
  const phoneOn = 1 - prog(f, s(7.6), s(8.2));
  return (
    <>
      <Room /><Window x={800} m={m} id="m6" />
      <Nightstand x={60} /><Clock x={60} y={G - 72} m={m} ring={ring >= 0} f={f} note={note} />
      <Bed x={BED} />
      <Stick x={LIE_X} y={LIE_Y} rot={-90} pose={pose} holdF={f < s(8.2) ? { node: <g transform="rotate(180)"><Phone on={phoneOn} /></g> } : undefined} />
      {f >= s(8.2) && <g transform={`translate(${LIE_X + 30} 268) rotate(90)`}><Phone on={0} /></g>}
      <Blanket x={BED} />
      <Zzz f={f} a={s(8.6)} b={s(9.9)} x={170} y={200} />
      <Zzz f={f} a={s(19.8)} x={170} y={200} />
      <Say f={f} a={s(0.4)} b={s(2.6)} x={280} y={150} text="TOMORROW I'LL *CHANGE.*" />
      <Say f={f} a={s(3.6)} b={s(5.8)} x={280} y={150} text="*ONE* MORE SCROLL." />
      <Say f={f} a={s(11)} b={s(12.8)} x={320} y={150} text="*5 MORE* MINUTES." />
      <Say f={f} a={s(14)} b={s(15.8)} x={320} y={150} text="*5 MORE…*" />
      <Say f={f} a={s(17.2)} b={s(19.6)} x={320} y={150} text="I'LL START *MONDAY.*" />
    </>
  );
};

const Obsession: React.FC<LaneProps> = ({ f }) => {
  const m = mins(f), X = 500;
  const typing = cycle(f, [P.type1, P.type2], 6);
  let pose: Pose;
  if (f < s(10)) pose = typing;
  else if (f < s(12.6)) pose = track(f, [[s(10), typing], [s(10.4), P.sitSmug], [s(12.2), P.sitSmug], [s(12.6), P.type1]]);
  else if (f < s(15)) pose = typing;
  else pose = track(f, [[s(15), P.type1], [s(15.8), P.sitNod], [s(16.3), P.type1], [s(17.2), P.sitNod], [s(17.6), P.type1], [s(18.6), P.sitNod], [s(19.5), P.faceplant]]);
  const tint = mixHex(mixHex(C.white, "#ff9a9a", prog(f, s(3), s(12))), "#8a8f96", prog(f, s(19.5), s(21)));
  return (
    <>
      <Room /><Window x={820} m={m} id="o6" />
      <Bed x={BED} /><Blanket x={BED} op={0.55} />
      <Lamp x={760} y={G - 104} on={1} />
      <Desk x={560} w={240} />
      <Laptop x={590} glow={f < s(19.5) ? 1 : 0.4} />
      <Clock x={700} y={G - 112} m={m} f={f} />
      <Chair x={X} />
      <Stick x={X} y={onGround(pose, G)} pose={pose} color={tint} />
      <Zzz f={f} a={s(20)} x={600} y={210} />
      <Say f={f} a={s(0.5)} b={s(2.8)} x={500} y={140} text="SLEEP IS FOR THE *WEAK.*" />
      <Say f={f} a={s(5)} b={s(7.2)} x={500} y={140} text="*NO* BREAKS. *NO* BED." />
      <Say f={f} a={s(10.3)} b={s(12.5)} x={500} y={140} text="ALREADY *AWAKE.*" />
      <Say f={f} a={s(20.4)} b={s(23)} x={500} y={140} text="*CRASHED.*" />
    </>
  );
};

const Discipline: React.FC<LaneProps> = ({ f }) => {
  const m = mins(f);
  let x = 190, y = 0, rot = 0, face = -1, pose: Pose = P.stand;
  const stand = onGround(P.stand, G);
  if (f < s(2.2)) { pose = track(f, [[0, P.stand], [s(1.1), P.stand], [s(1.4), P.press], [s(1.9), P.stand]]); y = stand; }
  else if (f < s(3)) { const t = prog(f, s(2.2), s(3)); face = 1; x = lerp(190, LIE_X, t); y = lerp(stand, LIE_Y, t); rot = -90 * t; pose = track(f, [[s(2.2), P.stand], [s(3), P.lie]]); }
  else if (f < s(10.25)) { face = 1; x = LIE_X; y = LIE_Y; rot = -90; pose = P.lie; }
  else if (f < s(10.8)) { const t = prog(f, s(10.25), s(10.75)); face = 1; x = LIE_X; y = lerp(LIE_Y, 265, t); rot = -90 * (1 - t); pose = track(f, [[s(10.25), P.lie], [s(10.75), P.longSit]]); }
  else if (f < s(11.5)) { const t = prog(f, s(10.8), s(11.5)); face = 1; x = lerp(LIE_X, 440, t); y = lerp(265, stand, t); pose = track(f, [[s(10.8), P.longSit], [s(11.5), P.stand]]); }
  else if (f < s(12.6)) { face = 1; x = 440; pose = track(f, [[s(11.5), P.stand], [s(11.9), P.stretch], [s(12.4), P.stretch], [s(12.6), P.stand]]); y = onGround(pose, G); }
  else if (f < s(13.6)) { face = 1; x = lerp(440, 690, (f - s(12.6)) / s(1)); pose = cycle(f, WALK, 16); y = onGround(pose, G); }
  else if (f < TWIN + s(0.2)) { face = 1; x = 690; pose = cycle(f, RUN.map((p) => ({ ...p, lean: 8 })), 14); y = onGround(pose, G); }
  else { face = 1; x = 690; pose = track(f, [[TWIN + s(0.2), P.stand], [TWIN + s(0.6), P.cheer]]); y = onGround(pose, G); }
  const lampOn = 1 - prog(f, s(1.45), s(1.55));
  const sun = prog(f, TWIN - 6, TWIN + 6);
  return (
    <>
      <Room />
      <rect x={-400} y={-1600} width={1880} height={1930} fill="#000" opacity={0.35 * (1 - lampOn) * (1 - prog(f, s(17), s(22)))} />
      <Window x={800} m={m} id="d6" />
      <Nightstand x={60} /><Lamp x={60} y={G - 66} on={lampOn} />
      <Clock x={330} y={G - 104} m={m} ring={f >= s(10) && f < s(10.4)} f={f} note={f >= s(10.4) && f < s(11.6) ? "OFF" : undefined} />
      <Bed x={BED} />
      <Stick x={x} y={y} rot={rot} pose={pose} face={face} color={mixHex(C.white, "#fff1cf", sun)} />
      {f >= s(2.8) && f < s(10.5) && <Blanket x={BED} />}
      {f >= s(10.5) && <Blanket x={BED} op={0.5} />}
      <Zzz f={f} a={s(4)} b={s(9.9)} x={170} y={200} />
      {f >= TWIN && <Dust f={f} seed="d6s" color="#ffe2a0" />}
      <Burst t={f - TWIN} x={875} y={170} />
      <Say f={f} a={s(0.3)} b={s(2.4)} x={260} y={112} text="^10 PM.^ LIGHTS OUT." />
      <Say f={f} a={s(10.7)} b={s(12.6)} x={440} y={112} text="^UP.^ NO DEBATE." />
      <Say f={f} a={s(15)} b={s(17.2)} x={640} y={112} text="^WHILE^ THEY SNOOZE." />
      <Say f={f} a={s(19.6)} b={s(21.8)} x={640} y={112} text="^ALREADY^ AHEAD." />
    </>
  );
};

export const EP06: Episode = {
  title: "WHO GETS UP AT ^5 AM?^",
  lanes: [Motivation, Obsession, Discipline],
  winner: 2,
  tWin: TWIN,
  focusX: 760,
  stamps: ["SNOOZED 3×", "CRASHED AT 7 AM", null],
  ep: "EP 02",
  progress: (i, f) => (i === 0 ? 0 : i === 1 ? 0.4 * prog(f, s(0.5), s(19.5)) : prog(f, s(10.4), TWIN)),
  score: [0, 0, 2],
  quote: "^5 AM^ STARTS AT ^10 PM.^",
  music: "ep06.mp3",
  sfx: [
    ["boom", 0, 0.7],
    ["click", s(1.45), 0.7],
    ["typing", s(0.3), 0.25, s(9.5)],
    ["alarm", s(10), 0.55, s(0.6)],
    ["alarm", s(13), 0.55, s(0.5)],
    ["alarm", s(16), 0.55, s(0.5)],
    ["slap", s(10.5), 0.6], ["slap", s(13.5), 0.6], ["slap", s(16.5), 0.6],
    ["thud", s(19.45), 0.6],
    ["burst", TWIN, 0.85],
    ["stamp", TWIN + 8, 0.8],
    ["whoosh", TWIN + s(1.2), 0.6],
    ["pop", s(29.6), 0.6],
  ],
};
