import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { C } from "./theme";

/**
 * Line-art heroine in smooth armor. Local coords: origin = pelvis.
 * Rig: torso → neck → head; shoulder → elbow → wrist (nested <g>, transformOrigin at joints, 6px overlap).
 * Elbows bend forward only (0..115°). Legs always present and straight-ish. Eyes clipped inside head.
 */
export type HeroineProps = {
  id: string;
  x: number;
  y: number;
  scale?: number;
  crack?: number; // 0..1 how far the kintsugi crack has spread
  heat?: number; // 0..1 anxious pulse; 0 = calm warm gold
  lid?: number; // 0 open .. 1 closed
  look?: [number, number];
  tilt?: number; // head tilt, deg
  spheres?: { l?: number; r?: number; l2?: number; r2?: number }; // drop progress 0..1 (1 = resting), >1.0..2 = lifting off
  xray?: number; // 0..1 shows little girl inside
  opacity?: number;
  statue?: number; // 0..1 smooth monolith look (no face detail, no crack)
};

const LINE = 3.2;

const Limb: React.FC<{ a: [number, number]; b: [number, number]; w: number }> = ({ a, b, w }) => (
  <>
    <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={C.silver} strokeWidth={w + LINE * 2} strokeLinecap="round" />
    <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={C.armorB} strokeWidth={w} strokeLinecap="round" />
  </>
);

/** Left arm (screen-left). Right arm = mirrored. Shoulder (-96,-292), elbow (-108,-150), wrist (-112,-12). */
const Arm: React.FC<{ up: number; fore: number; wrist: number }> = ({ up, fore, wrist }) => (
  <g style={{ transformOrigin: "-96px -292px", transform: `rotate(${up}deg)` }}>
    {/* upper arm overlaps 6px into torso */}
    <Limb a={[-92, -298]} b={[-108, -150]} w={26} />
    <g style={{ transformOrigin: "-108px -150px", transform: `rotate(${Math.max(0, Math.min(115, fore))}deg)` }}>
      <Limb a={[-108, -156]} b={[-112, -6]} w={24} />
      {/* slim bracer */}
      <path d="M -125 -82 Q -110 -88 -95 -82 L -97 -40 Q -111 -36 -126 -40 Z" fill={C.armorA} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
      <g style={{ transformOrigin: "-112px -12px", transform: `rotate(${wrist}deg)` }}>
        <g transform="translate(-112 -12) scale(0.72) translate(126 2)">
          {/* fingers: one path, each from its own knuckle on the palm edge, fanned, bases hidden under palm */}
          <path d="M -142 30 Q -146 50 -147 64 M -132 36 Q -134 58 -134 76 M -121 37 Q -120 58 -119 74 M -111 33 Q -107 50 -105 62" fill="none" stroke={C.silver} strokeWidth={9} strokeLinecap="round" />
          <path d="M -142 30 Q -146 50 -147 64 M -132 36 Q -134 58 -134 76 M -121 37 Q -120 58 -119 74 M -111 33 Q -107 50 -105 62" fill="none" stroke={C.skin} strokeWidth={3.5} strokeLinecap="round" />
          {/* thumb on the side of the palm */}
          <path d="M -104 6 Q -94 20 -96 34" fill="none" stroke={C.silver} strokeWidth={9} strokeLinecap="round" />
          <path d="M -104 6 Q -94 20 -96 34" fill="none" stroke={C.skin} strokeWidth={3.5} strokeLinecap="round" />
          {/* palm on top hides finger bases */}
          <path d="M -146 -6 Q -149 26 -140 40 Q -126 46 -110 40 Q -101 26 -104 -6 Z" fill={C.skin} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
        </g>
      </g>
    </g>
    {/* small elegant pauldron */}
    <path d="M -118 -312 Q -88 -326 -72 -298 Q -78 -272 -108 -268 Q -124 -288 -118 -312 Z" fill={C.armorA} stroke={C.silver} strokeWidth={LINE} />
  </g>
);

/** Leg (screen-left). Hip (-30,14), knee (-32,236), ankle (-33,446). */
const Leg: React.FC<{ hip: number; knee: number }> = ({ hip, knee }) => (
  <g style={{ transformOrigin: "-30px 14px", transform: `rotate(${hip}deg)` }}>
    <Limb a={[-30, 8]} b={[-32, 236]} w={40} />
    <g style={{ transformOrigin: "-32px 236px", transform: `rotate(${Math.max(-12, Math.min(0, knee))}deg)` }}>
      <Limb a={[-32, 230]} b={[-33, 440]} w={32} />
      <path d="M -52 396 L -52 462 Q -58 478 -42 480 L -12 480 Q -4 470 -14 456 L -14 396 Z" fill={C.armorA} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
    </g>
  </g>
);

const CRACKS = [
  { d: "M -6 -314 L 10 -288 L -4 -262 L 18 -236 L 8 -212 L 26 -190 L 14 -166 L 32 -138", a: 0, b: 0.6 },
  { d: "M 10 -288 L 38 -294 L 60 -282 L 92 -290", a: 0.3, b: 0.75 },
  { d: "M -4 -262 L -30 -252 L -46 -228 L -74 -218", a: 0.45, b: 0.9 },
  { d: "M 18 -236 L 48 -228 L 72 -206 L 84 -210", a: 0.65, b: 1 },
  { d: "M 8 -212 L -14 -196 L -22 -172", a: 0.75, b: 1 },
];

const Sphere: React.FC<{ id: string; cx: number; cy: number; r: number; p: number }> = ({ id, cx, cy, r, p }) => {
  if (p <= 0) return null;
  const drop = interpolate(p, [0, 1], [-260, 0], { extrapolateRight: "clamp" });
  const lift = p > 1 ? interpolate(p, [1, 2], [0, -220], { extrapolateRight: "clamp" }) : 0;
  const o = p > 1 ? interpolate(p, [1, 1.4, 2], [1, 0.7, 0], { extrapolateRight: "clamp" }) : interpolate(p, [0, 0.3], [0, 1]);
  const blur = p > 1 ? interpolate(p, [1, 2], [0, 14], { extrapolateRight: "clamp" }) : 0;
  return (
    <g transform={`translate(0 ${drop + lift})`} opacity={o} style={{ filter: blur ? `blur(${blur}px)` : undefined }}>
      <circle cx={cx} cy={cy} r={r} fill={`url(#${id}-sph)`} />
      <circle cx={cx} cy={cy} r={r} fill="none" stroke={C.steel} strokeOpacity={0.32} strokeWidth={1.5} />
      <path d={`M ${cx - r * 0.62} ${cy - r * 0.48} A ${r * 0.8} ${r * 0.8} 0 0 1 ${cx + r * 0.1} ${cy - r * 0.8}`} fill="none" stroke={C.steel} strokeOpacity={0.45} strokeWidth={2.2} strokeLinecap="round" />
    </g>
  );
};

export const Heroine: React.FC<HeroineProps> = ({
  id, x, y, scale = 1, crack = 0, heat = 1, lid = 0, look = [0, 0], tilt = 0, spheres = {}, xray = 0, opacity = 1, statue = 0,
}) => {
  const f = useCurrentFrame();
  const breath = Math.sin(f / 38);
  const blinkT = f % 137;
  const blink = blinkT < 5 ? Math.sin((blinkT / 5) * Math.PI) : 0;
  const lidAmt = Math.min(1, lid + blink * (1 - lid));
  const load = Math.min(1, (spheres.l ?? 0) > 1 ? 0 : (spheres.l ?? 0)) + Math.min(1, (spheres.r ?? 0) > 1 ? 0 : (spheres.r ?? 0));
  const slump = load * 3;
  const pulse = 0.55 + 0.45 * (heat * (0.5 + 0.5 * Math.sin(f / 4.5)) + (1 - heat));
  const crackCol = interpolate(heat, [0, 1], [0, 1]) > 0.5 ? "#FFB43A" : C.gold;
  const faceO = 1 - statue;

  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`} opacity={opacity}>
      <defs>
        <linearGradient id={`${id}-arm`} x1="0" y1="0" x2="0.4" y2="1">
          <stop offset="0" stopColor={statue ? "#3A4558" : C.armorA} />
          <stop offset="1" stopColor={C.armorB} />
        </linearGradient>
        <radialGradient id={`${id}-sph`} cx="38%" cy="34%" r="70%">
          <stop offset="0" stopColor="#1B2130" />
          <stop offset="0.6" stopColor={C.void} />
          <stop offset="1" stopColor="#05060A" />
        </radialGradient>
        <filter id={`${id}-glow`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={4} result="b" />
          <feMerge><feMergeNode in="b" /><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
        <clipPath id={`${id}-chest`}>
          <path d="M -86 -292 Q 0 -324 86 -292 Q 80 -220 64 -150 Q 0 -124 -64 -150 Q -80 -220 -86 -292 Z" />
        </clipPath>
        <clipPath id={`${id}-eyeL`}><ellipse cx={-27} cy={-445} rx={15} ry={7.5} /></clipPath>
        <clipPath id={`${id}-eyeR`}><ellipse cx={27} cy={-445} rx={15} ry={7.5} /></clipPath>
      </defs>

      {/* legs behind torso */}
      <Leg hip={1} knee={0} />
      <g transform="scale(-1 1)"><Leg hip={1} knee={0} /></g>

      <g style={{ transformOrigin: "0px 10px", transform: `translateY(${slump}px) scaleY(${1 + breath * 0.006})` }}>
        {/* long hair behind the body (same bone chain: torso → neck → head) */}
        <g style={{ transformOrigin: "0px -330px", transform: `rotate(${tilt * 0.3}deg)` }}>
          <g style={{ transformOrigin: "0px -362px", transform: `rotate(${tilt}deg)` }}>
            <path d="M -66 -492 C -84 -420 -98 -330 -110 -204 Q -100 -186 -90 -198 Q -80 -182 -68 -196 Q -56 -184 -46 -196 L 46 -196 Q 56 -184 68 -196 Q 80 -182 90 -198 Q 100 -186 110 -204 C 98 -330 84 -420 66 -492 Z" fill={statue ? "#2F394A" : "#232B39"} stroke={C.silver} strokeOpacity={0.75} strokeWidth={LINE} strokeLinejoin="round" />
            <path d="M -84 -380 Q -92 -300 -96 -230 M 84 -380 Q 92 -300 96 -230" fill="none" stroke={C.silver} strokeOpacity={0.3} strokeWidth={1.8} />
          </g>
        </g>
        {/* torso bodysuit */}
        <path
          d="M -80 30 C -86 -20 -76 -60 -62 -100 C -56 -140 -80 -210 -90 -262 Q -96 -292 -82 -304 Q -50 -326 -16 -330 L 16 -330 Q 50 -326 82 -304 Q 96 -292 90 -262 C 80 -210 56 -140 62 -100 C 76 -60 86 -20 80 30 Q 0 46 -80 30 Z"
          fill={C.armorB} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round"
        />
        {/* chest plate */}
        <path d="M -86 -292 Q 0 -324 86 -292 Q 80 -220 64 -150 Q 0 -124 -64 -150 Q -80 -220 -86 -292 Z" fill={`url(#${id}-arm)`} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
        <path d="M -68 -232 Q -36 -200 -4 -226 M 4 -226 Q 36 -200 68 -232 M 0 -316 L 0 -150" fill="none" stroke={C.silver} strokeOpacity={0.35} strokeWidth={2} />
        <path d="M -62 -112 Q 0 -98 62 -112" fill="none" stroke={C.silver} strokeOpacity={0.5} strokeWidth={2} />
        {/* armored skirt (faulds) over the hips */}
        <path d="M -84 18 Q 0 40 84 18 L 98 124 Q 0 150 -98 124 Z" fill={`url(#${id}-arm)`} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
        <path d="M -90 72 Q 0 96 90 72" fill="none" stroke={C.silver} strokeOpacity={0.45} strokeWidth={2} />

        {/* x-ray: little girl holding blocks inside */}
        {xray > 0 && (
          <g opacity={xray}>
            <path d="M -86 -292 Q 0 -324 86 -292 Q 80 -220 64 -150 Q 0 -124 -64 -150 Q -80 -220 -86 -292 Z" fill="#0E1420" opacity={0.85} />
            <g stroke={C.steel} strokeWidth={2.4} fill="none" strokeLinecap="round">
              <circle cx={0} cy={-232} r={17} />
              <path d="M 0 -215 L 0 -160 M -16 -150 L 0 -160 L 16 -150 M -22 -232 L -30 -262 M 22 -232 L 30 -262" />
              <rect x={-40} y={-300} width={34} height={30} />
              <rect x={6} y={-304} width={34} height={34} />
            </g>
          </g>
        )}

        {/* kintsugi crack, kept inside the armor */}
        {crack > 0 && statue < 1 && (
          <g clipPath={`url(#${id}-chest)`} filter={`url(#${id}-glow)`} opacity={(1 - statue) * pulse}>
            {CRACKS.map((c, i) => {
              const p = interpolate(crack, [c.a, c.b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
              return p > 0 ? (
                <path key={i} d={c.d} pathLength={1} strokeDasharray={`${p} 1`} fill="none" stroke={crackCol} strokeWidth={i === 0 ? 3.2 : 2.4} strokeLinecap="round" strokeLinejoin="round" />
              ) : null;
            })}
          </g>
        )}

        {/* arms in front of torso */}
        <Arm up={-2 + breath * 0.6} fore={6} wrist={0} />
        <g transform="scale(-1 1)"><Arm up={-2 + breath * 0.6} fore={6} wrist={0} /></g>

        {/* neck → head */}
        <g style={{ transformOrigin: "0px -330px", transform: `rotate(${tilt * 0.3}deg)` }}>
          <Limb a={[0, -324]} b={[0, -362]} w={24} />
          <path d="M -32 -330 Q 0 -342 32 -330 L 28 -318 Q 0 -328 -28 -318 Z" fill={C.armorA} stroke={C.silver} strokeWidth={LINE} />
          <g style={{ transformOrigin: "0px -362px", transform: `rotate(${tilt}deg)` }}>
            <path d="M -64 -468 C -66 -402 -38 -360 0 -352 C 38 -360 66 -402 64 -468 C 64 -520 36 -542 0 -542 C -36 -542 -64 -520 -64 -468 Z" fill={C.skin} stroke={C.silver} strokeWidth={LINE} />
            <g opacity={faceO}>
              {/* eyes: white, pupil and lid clipped to the eye white */}
              {[-27, 27].map((ex, i) => (
                <g key={ex}>
                  <g clipPath={`url(#${id}-${i ? "eyeR" : "eyeL"})`}>
                    <ellipse cx={ex} cy={-445} rx={15} ry={7.5} fill={C.silver} opacity={0.9} />
                    <circle cx={ex + look[0] * 5} cy={-445 + look[1] * 2.5} r={5.2} fill={C.bg} />
                    <rect x={ex - 17} y={-454} width={34} height={2 + lidAmt * 16} fill={C.skin} />
                  </g>
                  {/* upper lash line follows the lid */}
                  <path d={`M ${ex - 17} ${-446 + lidAmt * 8} Q ${ex} ${-455 + lidAmt * 14} ${ex + 17} ${-446 + lidAmt * 8} l ${i ? 5 : -5} -5`} transform={i ? undefined : `translate(${2 * ex} 0) scale(-1 1)`} fill="none" stroke={C.silver} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" />
                </g>
              ))}
              <path d="M -42 -468 Q -28 -474 -13 -469 M 13 -469 Q 28 -474 42 -468" fill="none" stroke={C.silver} strokeWidth={2.2} strokeLinecap="round" />
              <path d="M -2 -430 Q 4 -416 -3 -411" fill="none" stroke={C.steel} strokeWidth={2} strokeLinecap="round" />
              <path d="M -13 -387 Q -6 -391 0 -388 Q 6 -391 13 -387 M -10 -386 Q 0 -379 10 -386" fill="none" stroke={C.steel} strokeWidth={2.2} strokeLinecap="round" />
            </g>
            {/* front hair: side part fringe + strands framing the face */}
            <path d="M -70 -462 C -76 -540 -22 -568 14 -558 C 58 -550 82 -512 72 -452 C 60 -492 34 -508 6 -502 C -24 -496 -50 -482 -70 -446 Z" fill={statue ? "#3A4558" : C.armorA} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
            <path d="M -66 -470 C -76 -420 -74 -380 -86 -322 Q -74 -326 -64 -346 C -60 -390 -58 -430 -56 -462 Z M 70 -462 C 80 -412 78 -372 90 -314 Q 78 -318 68 -338 C 64 -380 62 -420 60 -452 Z" fill={statue ? "#3A4558" : C.armorA} stroke={C.silver} strokeWidth={LINE} strokeLinejoin="round" />
            <path d="M -16 -540 Q -40 -500 -54 -470 M 30 -540 Q 50 -510 60 -480" fill="none" stroke={C.silver} strokeOpacity={0.4} strokeWidth={1.8} />
          </g>
        </g>

        {/* weights on the shoulders */}
        <Sphere id={id} cx={-106} cy={-350} r={42} p={spheres.l ?? 0} />
        <Sphere id={id} cx={108} cy={-358} r={50} p={spheres.r ?? 0} />
        <Sphere id={id} cx={-150} cy={-330} r={34} p={spheres.l2 ?? 0} />
        <Sphere id={id} cx={156} cy={-336} r={38} p={spheres.r2 ?? 0} />
      </g>
    </g>
  );
};

/** Blurred faceless silhouette for "other people". */
export const Ghost: React.FC<{ x: number; y: number; s?: number; o?: number; flip?: boolean; lean?: number }> = ({ x, y, s = 1, o = 0.5, flip, lean = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s}) rotate(${lean})`} opacity={o} style={{ filter: "blur(1.5px)" }}>
    <ellipse cx={0} cy={-420} rx={62} ry={76} fill="#1A2030" stroke={C.steel} strokeWidth={2.5} />
    <path d="M -60 30 L -56 440 M 60 30 L 56 440" stroke={C.steel} strokeWidth={50} strokeLinecap="round" />
    <path d="M -60 30 L -56 440 M 60 30 L 56 440" stroke="#161B26" strokeWidth={45} strokeLinecap="round" />
    <path d="M -96 -300 Q 0 -350 96 -300 L 84 40 Q 0 60 -84 40 Z" fill="#161B26" stroke={C.steel} strokeWidth={2.5} />
  </g>
);
