import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Backdrop, FilmGrain } from "./Backdrop";
import { Ghost, Heroine } from "./Heroine";
import { Bubble, Title, Typing, Voice } from "./UI";
import { C, kf, sec, window01 } from "./theme";

export const HOOK_FRAMES = sec(75);

// Camera: [t, scale, cx, cy] — a visual shift every 4–6 s, all eased (no bounces).
const CAM: [number, number, number, number][] = [
  [0, 1.0, 960, 560], [3, 1.12, 960, 500], [9, 1.28, 1010, 430], [13.6, 1.3, 1010, 430],
  [15, 2.6, 960, 235], [18.5, 2.8, 985, 245], [22, 2.0, 1020, 320], [26.5, 2.2, 980, 340],
  [31, 1.7, 960, 330], [36, 1.9, 960, 300], [39.5, 1.9, 960, 300], [41, 1.0, 960, 560],
  [46, 1.12, 960, 520], [51.5, 1.65, 960, 380], [54.5, 3.3, 960, 205], [56.4, 3.3, 960, 205],
  [57.6, 0.95, 960, 560], [61, 1.0, 960, 560], [64.4, 1.0, 960, 560], [66, 1.45, 700, 420], [75, 1.55, 690, 410],
];
const cam = (f: number) => {
  const k = (i: number) => CAM.map((c) => [c[0], c[i]] as [number, number]);
  return { s: kf(f, k(1)), cx: kf(f, k(2)), cy: kf(f, k(3)) };
};

export const FuertesHook: React.FC = () => {
  const f = useCurrentFrame();
  const { s, cx, cy } = cam(f);
  const crack = kf(f, [[0, 0], [14.6, 0], [16, 0.18], [24, 0.18], [25.5, 0.34], [35.4, 0.34], [36.4, 0.42], [41, 0.42], [52, 1]]);
  const lid = kf(f, [[0, 0.25], [37.5, 0.25], [39, 0.65], [44, 0.65], [46, 0.3], [53, 0.3], [54.5, 0], [57, 0], [58, 0.25]]);
  const lookY = kf(f, [[0, 0.6], [14, 0.6], [15, 0.1], [22, 0.6], [38, 0.6], [40, 0], [75, 0]]);
  const tilt = kf(f, [[0, 0], [40, 0], [44, 3], [52, 2], [55, 0]]);
  const dim = kf(f, [[0, 1], [1.5, 0], [38.4, 0], [39.4, 0.62], [40.4, 0.62], [41.4, 0]]);
  const heroO = kf(f, [[0, 0.35], [3, 0.6], [13.5, 0.7], [15, 1]]);
  const callers = window01(f, 57.4, 61.2);
  const fight = window01(f, 60.8, 65);

  return (
    <AbsoluteFill style={{ background: C.bg }}>
      <Backdrop />
      <AbsoluteFill>
        <svg width={1920} height={1080}>
          <g transform={`translate(960 540) scale(${s}) translate(${-cx} ${-cy})`}>
            {/* vignette A: everyone calls her */}
            {callers > 0 &&
              [[420, -4], [660, 3], [1260, -3], [1500, 4]].map(([gx, ln], i) => (
                <g key={i} opacity={callers}>
                  <Ghost x={gx} y={620} s={0.72} o={0.55} flip={gx > 960} lean={ln} />
                  <rect x={gx + (gx > 960 ? -70 : 46)} y={300} width={22} height={38} rx={5} fill={C.gold} opacity={0.35 + 0.3 * Math.sin(f / 6 + i)} />
                  <path d={`M ${gx + (gx > 960 ? -80 : 80)} 330 Q ${(gx + 960) / 2} ${260 - i * 8} ${gx > 960 ? 1060 : 860} 300`} fill="none" stroke={C.steel} strokeOpacity={0.35} strokeDasharray="6 10" strokeDashoffset={-f * 1.5} strokeWidth={2} />
                </g>
              ))}
            {/* vignette B: between two arguing parents */}
            {fight > 0 && (
              <g opacity={fight}>
                <Ghost x={560} y={620} s={0.8} o={0.6} lean={6} />
                <Ghost x={1360} y={620} s={0.8} o={0.6} flip lean={6} />
                <path d={`M 640 ${290 + Math.sin(f / 3) * 4} l 30 -18 l 26 22 l 28 -20 l 24 18`} fill="none" stroke={C.steel} strokeWidth={3} opacity={0.6} />
                <path d={`M 1280 ${290 + Math.cos(f / 3) * 4} l -30 -18 l -26 22 l -28 -20 l -24 18`} fill="none" stroke={C.steel} strokeWidth={3} opacity={0.6} />
              </g>
            )}
            <Heroine id="h" x={960} y={600} scale={0.92} crack={crack} heat={1} lid={lid} look={[0, lookY]} tilt={tilt} opacity={heroO} />
          </g>
        </svg>
      </AbsoluteFill>

      {/* 0:00–0:14 — 2 a.m. message */}
      <Bubble who="Caro · 2:07" text="¿Puedes hablar un segundo?" x={150} y={300} at={1.5} out={13.6} ping />
      <Bubble text="Claro, dime" x={150} y={460} at={9.4} out={13.6} side="out" />
      {/* 0:14–0:22 */}
      <Bubble who="Caro" text="No sé qué haría sin ti" x={1240} y={640} at={19} out={22.2} ping />
      {/* 0:22–0:31 */}
      <Voice who="Mamá · audio" x={120} y={420} at={23} out={30.6} />
      {/* 0:31–0:40 */}
      <Bubble who="Las de siempre" text="¿Y tú todo bien?" x={120} y={300} at={31.4} out={39.4} ping />
      <Typing x={1330} y={520} at={33.2} out={35} />
      <Bubble text="Todo bien, no te preocupes" x={1240} y={520} at={35} out={39.4} side="out" ticks />

      {/* 1:05–1:15 */}
      <Title text="Las Fuertes" sub="(y nadie pregunta cómo están)" x={110} y={330} at={65.6} size={180} crack={kf(f, [[67, 0], [70, 1]])} />

      <FilmGrain dim={dim} />
    </AbsoluteFill>
  );
};
