import React from "react";
import { P } from "./theme";

/**
 * Simple rounded 2.5D figure (Psych2Go-like). Origin = pelvis.
 * Rig: torso → neck → head; shoulder → elbow → wrist (nested <g>, joint origins, 6px overlap).
 * Elbows bend forward only (0..115). Legs always present. Eyes clipped. Hands are round mittens (no fingers).
 */
export type FigureProps = {
  id: string; x: number; y: number; s?: number; kind: "f" | "m"; flip?: boolean;
  glow?: number; smile?: number; lid?: number; look?: [number, number]; blush?: number;
  armL?: [number, number, number?]; armR?: [number, number, number?]; tilt?: number; opacity?: number;
  phoneL?: boolean; brows?: number; tear?: number; cold?: number; screenGlow?: number;
  holdL?: "phone" | "popcorn"; hairColor?: string; glasses?: boolean; mouthOpen?: number;
};
const W = 5;

const Limb: React.FC<{ a: [number, number]; b: [number, number]; w: number; fill?: string; pass?: 0 | 1 | 2 }> = ({ a, b, w, fill = P.body, pass = 2 }) => (
  <>
    {pass !== 1 && <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={P.line} strokeWidth={w + W * 2} strokeLinecap="round" />}
    {pass !== 0 && <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={fill} strokeWidth={w} strokeLinecap="round" />}
  </>
);

/** Left arm. Shoulder (-46,-170), elbow (-58,-92), wrist (-62,-14). [shoulderDeg, elbowDeg] */
const Arm: React.FC<{ a: [number, number, number?]; sleeve: string; pass: 0 | 1; phone?: boolean; popcorn?: boolean }> = ({ a, sleeve, pass, phone, popcorn }) => (
  <g style={{ transformOrigin: "-46px -170px", transform: `rotate(${a[0]}deg)` }}>
    <Limb a={[-42, -176]} b={[-58, -92]} w={24} fill={sleeve} pass={pass} />
    <g style={{ transformOrigin: "-58px -92px", transform: `rotate(${-Math.max(0, Math.min(115, a[1]))}deg)` }}>
      <Limb a={[-58, -98]} b={[-62, -14]} w={22} pass={pass} />
      <g style={{ transformOrigin: "-62px -14px", transform: `rotate(${a[2] ?? 0}deg)` }}>
        {pass === 1 && (
          <>
            {/* sandwich grip: palm (back) → phone → fingers (front) */}
            <circle cx={-62} cy={-6} r={15} fill={P.body} stroke={P.line} strokeWidth={W} />
            {popcorn && (
              <>
                <path d="M -100 -78 L -24 -78 L -32 4 L -92 4 Z" fill="#FFF6EE" stroke={P.line} strokeWidth={3} />
                <path d="M -96 -60 L -28 -60 M -94 -40 L -30 -40 M -76 -78 L -78 4 M -50 -78 L -48 4" stroke={P.coral} strokeWidth={6} />
                {[-92, -76, -60, -44, -30, -84, -52].map((cx, k) => (
                  <circle key={k} cx={cx} cy={-84 - (k > 4 ? 12 : 0)} r={11} fill="#FFF3C9" stroke={P.line} strokeWidth={2.5} />
                ))}
                <path d="M -78 -2 Q -62 8 -46 -2" fill="none" stroke={P.line} strokeWidth={14} strokeLinecap="round" />
                <path d="M -78 -2 Q -62 8 -46 -2" fill="none" stroke={P.body} strokeWidth={8} strokeLinecap="round" />
              </>
            )}
            {phone && (
              <>
                <rect x={-80} y={-52} width={36} height={62} rx={7} fill={P.plum} stroke={P.line} strokeWidth={3} />
                <rect x={-76} y={-47} width={28} height={50} rx={4} fill="#BFD6F2" />
                <path d="M -78 -2 Q -62 8 -46 -2" fill="none" stroke={P.line} strokeWidth={14} strokeLinecap="round" />
                <path d="M -78 -2 Q -62 8 -46 -2" fill="none" stroke={P.body} strokeWidth={8} strokeLinecap="round" />
              </>
            )}
          </>
        )}
      </g>
    </g>
  </g>
);

/** Left leg. Hip (-22,0), knee (-24,110), ankle (-25,212). */
const Leg: React.FC<{ pass: 0 | 1 }> = ({ pass }) => (
  <g style={{ transformOrigin: "-22px 0px" }}>
    <Limb a={[-22, -6]} b={[-24, 110]} w={28} pass={pass} />
    <g style={{ transformOrigin: "-24px 110px" }}>
      <Limb a={[-24, 104]} b={[-25, 206]} w={26} pass={pass} />
      {pass === 1 && <path d="M -44 200 Q -46 226 -20 226 L -4 226 Q 4 214 -10 204 Z" fill={P.plum} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />}
    </g>
  </g>
);

/** Hand position in parent coords (for props like the glowing thread). */
export const handAt = (x: number, y: number, s: number, flip: boolean, side: "L" | "R", deg: number) => {
  const r = (deg * Math.PI) / 180;
  const vx = -16 * Math.cos(r) - 164 * Math.sin(r);
  const vy = -16 * Math.sin(r) + 164 * Math.cos(r);
  let lx = -46 + vx;
  const ly = -170 + vy;
  if (side === "R") lx = -lx;
  if (flip) lx = -lx;
  return [x + lx * s, y + ly * s] as [number, number];
};

export const Figure: React.FC<FigureProps> = ({
  id, x, y, s = 1, kind, flip, glow = 0, smile = 0.6, lid = 0, look = [0, 0], blush = 0.5, armL = [8, 0], armR = [8, 0], tilt = 0, opacity = 1,
  phoneL = false, brows = 0, tear = 0, cold = 0, screenGlow = 0, holdL, hairColor, glasses = false, mouthOpen = 0,
}) => {
  const f = kind === "f";
  const cloth = f ? P.dress : P.shirt;
  const hair = hairColor ?? (f ? P.hairF : P.hairM);
  const m = 12 * smile;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} opacity={opacity}
      style={{ filter: [
        "drop-shadow(8px 10px 6px rgba(58,30,44,0.35))",
        glow ? `drop-shadow(0 0 ${18 * glow}px ${P.glow}) drop-shadow(0 0 ${40 * glow}px ${P.glow})` : "",
        cold ? `grayscale(${0.7 * cold}) brightness(${1 - 0.25 * cold}) hue-rotate(${-20 * cold}deg)` : "",
      ].join(" ") }}>
      <defs>
        <clipPath id={`${id}-eL`}><ellipse cx={-22} cy={-285} rx={9} ry={12} /></clipPath>
        <clipPath id={`${id}-eR`}><ellipse cx={22} cy={-285} rx={9} ry={12} /></clipPath>
      </defs>
      <Leg pass={0} />
      <g transform="scale(-1 1)"><Leg pass={0} /></g>
      <Leg pass={1} />
      <g transform="scale(-1 1)"><Leg pass={1} /></g>
      <g style={{ transformOrigin: "0px 0px" }}>
        {/* long hair behind the body: same bone chain torso → neck → head */}
        {f && (
          <g style={{ transformOrigin: "0px -196px", transform: `rotate(${tilt * 0.3}deg)` }}>
            <g style={{ transformOrigin: "0px -212px", transform: `rotate(${tilt}deg)` }}>
              <path d="M -66 -300 C -80 -230 -84 -180 -76 -120 Q -60 -108 -44 -124 L 44 -124 Q 60 -108 76 -120 C 84 -180 80 -230 66 -300 Z" fill={hair} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
            </g>
          </g>
        )}
        {/* torso / dress */}
        {f ? (
          <path d="M -40 -196 Q 0 -206 40 -196 Q 52 -150 46 -100 Q 76 -40 80 8 Q 0 26 -80 8 Q -76 -40 -46 -100 Q -52 -150 -40 -196 Z" fill={cloth} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
        ) : (
          <path d="M -50 -196 Q 0 -208 50 -196 Q 58 -100 50 6 Q 0 16 -50 6 Q -58 -100 -50 -196 Z" fill={cloth} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
        )}
        <Arm a={armL} sleeve={cloth} pass={0} phone={phoneL || holdL === "phone"} popcorn={holdL === "popcorn"} />
        <g transform="scale(-1 1)"><Arm a={armR} sleeve={cloth} pass={0} /></g>
        <Arm a={armL} sleeve={cloth} pass={1} phone={phoneL || holdL === "phone"} popcorn={holdL === "popcorn"} />
        <g transform="scale(-1 1)"><Arm a={armR} sleeve={cloth} pass={1} /></g>
        {/* neck → head */}
        <g style={{ transformOrigin: "0px -196px", transform: `rotate(${tilt * 0.3}deg)` }}>
          <Limb a={[0, -190]} b={[0, -214]} w={18} />
          <g style={{ transformOrigin: "0px -212px", transform: `rotate(${tilt}deg)` }}>
            <circle cx={0} cy={-280} r={70} fill={P.body} stroke={P.line} strokeWidth={W} />
            {[-22, 22].map((ex, i) => (
              <g key={ex} clipPath={`url(#${id}-${i ? "eR" : "eL"})`}>
                <ellipse cx={ex} cy={-285} rx={9} ry={12} fill="#FFFFFF" />
                <circle cx={ex + look[0] * 3} cy={-283 + look[1] * 3} r={7} fill={P.line} />
                <circle cx={ex + look[0] * 3 + 2.5} cy={-286 + look[1] * 3} r={2} fill="#FFFFFF" />
                <rect x={ex - 10} y={-298} width={20} height={1 + lid * 24} fill={P.body} />
              </g>
            ))}
            {brows !== 0 && (
              <path d={`M -36 ${-306 - brows * 4} L -10 ${-304 + brows * 4} M 36 ${-306 - brows * 4} L 10 ${-304 + brows * 4}`} fill="none" stroke={P.line} strokeWidth={4.5} strokeLinecap="round" />
            )}
            {tear > 0 && <path d="M -26 -270 Q -32 -254 -26 -246 Q -20 -254 -26 -270 Z" fill="#CFE6FF" stroke={P.line} strokeWidth={2} opacity={tear} />}
            {screenGlow > 0 && <ellipse cx={0} cy={-250} rx={60} ry={40} fill="#BFD6F2" opacity={0.35 * screenGlow} style={{ mixBlendMode: "screen" }} />}
            <ellipse cx={-36} cy={-262} rx={11} ry={6} fill={P.coral} opacity={0.35 * blush} />
            <ellipse cx={36} cy={-262} rx={11} ry={6} fill={P.coral} opacity={0.35 * blush} />
            {mouthOpen > 0.05 ? (
              <ellipse cx={0} cy={-250} rx={10} ry={3 + 8 * mouthOpen} fill={P.plum} stroke={P.line} strokeWidth={3} />
            ) : (
              <path d={`M -14 -252 Q 0 ${-252 + m} 14 -252`} fill="none" stroke={P.line} strokeWidth={4} strokeLinecap="round" />
            )}
            {glasses && <path d="M -38 -285 a 16 14 0 1 0 32 0 a 16 14 0 1 0 -32 0 M 6 -285 a 16 14 0 1 0 32 0 a 16 14 0 1 0 -32 0 M -6 -287 Q 0 -292 6 -287" fill="none" stroke={P.line} strokeWidth={3.5} />}
            {f ? (
              <path d="M -72 -282 C -78 -340 -30 -366 6 -360 C 50 -354 80 -322 72 -276 C 58 -306 30 -322 0 -318 C -26 -314 -54 -302 -72 -270 Z" fill={hair} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
            ) : (
              <path d="M -70 -286 C -72 -340 -30 -360 4 -358 C 44 -356 74 -334 70 -288 C 54 -318 20 -324 -10 -322 C -40 -318 -60 -306 -70 -286 Z" fill={hair} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
            )}
          </g>
        </g>
      </g>
    </g>
  );
};

/**
 * Seated figure seen from behind. Origin = seat point between the hips (y = seat surface).
 * Rig: torso → neck → head; shoulder → elbow → wrist; hip → knee → ankle (nested <g> at joints).
 * part="legs" draws only the shins/feet (they hang under the seat, behind a bench plank); part="body" the rest.
 * inner: which arm reaches to the partner ("R" = screen-right).
 */
export const SitBack: React.FC<{ id: string; x: number; y: number; s?: number; kind: "f" | "m"; part: "legs" | "body"; inner: "L" | "R"; reach?: number; tilt?: number }> = ({
  id, x, y, s = 1, kind, part, inner, reach = 45, tilt = 0,
}) => {
  const f = kind === "f";
  const cloth = f ? P.dress : P.shirt;
  const hair = f ? P.hairF : P.hairM;
  const shin = (side: number) => (
    <g key={side} transform={`scale(${side} 1)`}>
      <g style={{ transformOrigin: "-24px 6px" }}>
        <Limb a={[-24, 0]} b={[-26, 104]} w={24} fill="#EBD9CE" />
        <path d="M -42 100 Q -44 118 -22 118 L -10 118 Q -4 108 -14 100 Z" fill={P.plum} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
      </g>
    </g>
  );
  const arm = (side: "L" | "R", pass: 0 | 1) => {
    const isInner = side === inner;
    const up = isInner ? reach : 6;
    const fore = isInner ? 8 : 34;
    const g = (
      <g style={{ transformOrigin: "-54px -138px", transform: `rotate(${up}deg)` }}>
        <Limb a={[-50, -144]} b={[-62, -66]} w={22} fill={cloth} pass={pass} />
        <g style={{ transformOrigin: "-62px -66px", transform: `rotate(${-fore}deg)` }}>
          <Limb a={[-62, -72]} b={[-64, 4]} w={20} pass={pass} />
          <g style={{ transformOrigin: "-64px 4px" }}>
            {pass === 1 && <circle cx={-64} cy={10} r={13} fill={P.body} stroke={P.line} strokeWidth={W} />}
          </g>
        </g>
      </g>
    );
    return side === "R" ? <g key={side + pass} transform="scale(-1 1)">{g}</g> : <g key={side + pass}>{g}</g>;
  };
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} style={{ filter: "drop-shadow(6px 8px 5px rgba(14,6,12,0.45))" }}>
      {part === "legs" ? (
        <>{shin(1)}{shin(-1)}</>
      ) : (
        <>
          {/* back of the torso */}
          <path d={f
            ? "M -50 6 Q -56 -60 -46 -130 Q -40 -152 0 -156 Q 40 -152 46 -130 Q 56 -60 50 6 Q 0 16 -50 6 Z"
            : "M -54 6 Q -60 -70 -52 -132 Q -44 -156 0 -158 Q 44 -156 52 -132 Q 60 -70 54 6 Q 0 16 -54 6 Z"}
            fill={cloth} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
          {arm("L", 0)}{arm("R", 0)}{arm("L", 1)}{arm("R", 1)}
          <g style={{ transformOrigin: "0px -150px", transform: `rotate(${tilt * 0.3}deg)` }}>
            <Limb a={[0, -146]} b={[0, -170]} w={18} />
            <g style={{ transformOrigin: "0px -168px", transform: `rotate(${tilt}deg)` }}>
              <circle cx={0} cy={-232} r={62} fill={P.body} stroke={P.line} strokeWidth={W} />
              {!f && (
                <>
                  <path d="M -62 -236 Q -74 -228 -62 -214" fill={P.body} stroke={P.line} strokeWidth={4} />
                  <path d="M 62 -236 Q 74 -228 62 -214" fill={P.body} stroke={P.line} strokeWidth={4} />
                  <path d="M -63 -240 C -66 -292 -30 -298 0 -298 C 30 -298 66 -292 63 -240 C 62 -214 52 -192 34 -184 Q 0 -176 -34 -184 C -52 -192 -62 -214 -63 -240 Z" fill={hair} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
                  <path d="M -20 -270 Q -12 -240 -18 -210 M 16 -276 Q 24 -246 18 -214" fill="none" stroke="#7A5A66" strokeOpacity={0.6} strokeWidth={2.5} />
                </>
              )}
              {f && (
                <path d="M -64 -240 C -70 -296 -30 -300 0 -300 C 30 -300 70 -296 64 -240 C 70 -170 66 -110 54 -70 Q 28 -58 0 -64 Q -28 -58 -54 -70 C -66 -110 -70 -170 -64 -240 Z" fill={hair} stroke={P.line} strokeWidth={W} strokeLinejoin="round" />
              )}
              {f && <path d="M -20 -150 Q -26 -110 -22 -80 M 18 -160 Q 26 -120 20 -84" fill="none" stroke={P.line} strokeOpacity={0.35} strokeWidth={2.5} />}
            </g>
          </g>
        </>
      )}
    </g>
  );
};

/** Wrist position of SitBack's inner arm, in parent coords. */
export const sitHand = (x: number, y: number, s: number, inner: "L" | "R", reach: number) => {
  const r = (reach * Math.PI) / 180;
  const vx = -14, vy = 152;
  let lx = -54 + vx * Math.cos(r) - vy * Math.sin(r);
  const ly = -138 + vx * Math.sin(r) + vy * Math.cos(r);
  if (inner === "R") lx = -lx;
  return [x + lx * s, y + (ly + 10) * s] as [number, number];
};
