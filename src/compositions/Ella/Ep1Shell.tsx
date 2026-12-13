// Ella Elige · EP1 · utilidades compartidas por las partes: fondos, tarjetas y el «shell» que corta una sección de la locución.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import { WinZoom, AtlBg, RoomBg, SceneIdx } from "./Ep1Bg";
import { HAS_VOICE, LINES } from "./ep1Timings";
import { Svg } from "./Ep1HookNocturnal";

const N: any = Lib;
const { C, W, H, SERIF, SANS, Closeup, ManBust, Parallax, Bedroom, Graphite, NightWindow, WindowSilhouette, Dust, Plant, Grain, glass, seg, clamp } = N;

export const Room = ({ t, cam, children, warm }: any) => (
  <Svg>
    <Parallax depth={0.25} cam={cam}><RoomBg t={t} />{warm && <ellipse cx="1350" cy="160" rx="460" ry="340" fill="url(#amber)" opacity="0.5" />}</Parallax>
    <Parallax depth={0.6} cam={cam}>{children}</Parallax>
    <Parallax depth={1.3} cam={cam}><Plant x={-60} y={930} s={1.4} t={t} /><Dust t={t} n={10} op={0.25} seed={9} /></Parallax>
  </Svg>
);
// dos planos: ella (izquierda) y él (derecha); hilo dorado opcional entre los dos
export const Duo = ({ t, cam, her = {}, him = {}, herOp = 1, himOp = 1, himX = 0, thread = 0, warm = true }: any) => (
  <Room t={t} cam={cam} warm={warm}>
    <g opacity={himOp} transform={`translate(${himX} 0)`}><ManBust t={t} x={him.x ?? 1330} y={him.y ?? 450} s={him.s ?? 0.85} smile={him.smile ?? 0.5} look={him.look ?? [-6, 0]} /></g>
    <g opacity={herOp}><Closeup t={t} glow={0.15} rim="rimWarm" tear={her.tear ?? 0} mood={her.mood ?? "soft"} look={her.look ?? [7, 0]} pose={{ x: her.x ?? 860, y: her.y ?? 540, s: her.s ?? 0.9, tilt: her.tilt ?? 0, flip: her.flip }} /></g>
    {thread > 0 && <g filter="url(#goldGlow)" opacity={thread}><path d={N.crack([[960, 640], [1040, 600], [1090, 640], [1170, 590], [1220, 620]], 2.6)} fill={C.gold} /></g>}
  </Room>
);
export const Atl = ({ t, lt, cam, children }: any) => (
  <Svg>
    <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
    <Parallax depth={0.6} cam={cam}>{children}</Parallax>
    <Parallax depth={1.3} cam={cam}><Dust t={t} n={18} op={0.28} seed={5} /></Parallax>
  </Svg>
);
export const Win = ({ t, cam, pulse = 0.4, op = 1, children }: any) => (
  <Svg>
    <Parallax depth={0.25} cam={cam}><WinZoom><NightWindow t={t} /></WinZoom></Parallax>
    <Parallax depth={0.6} cam={cam}><g opacity={op}><WinZoom><WindowSilhouette t={t} pulse={pulse} /></WinZoom></g><Dust t={t} n={30} box={[600, 200, 700, 650]} color={C.warmRim} op={0.45} seed={11} />{children}</Parallax>
  </Svg>
);
export const Chip = ({ x, y, p, children, w, gold, dim, style }: any) => (
  <div style={{ ...glass, position: "absolute", left: x, top: y, width: w, padding: "14px 18px", fontFamily: SANS, fontSize: 24, opacity: p * (dim ? 0.5 : 1), transform: `translateY(${(1 - p) * 16}px)`, filter: `blur(${(1 - p) * 6}px)`, ...(gold ? { border: "1px solid rgba(243,179,76,0.4)", background: "rgba(201,130,142,0.18)" } : {}), ...style }}>{children}</div>
);
export const Kicker = ({ children }: any) => <div style={{ fontSize: 14, letterSpacing: ".14em", opacity: 0.58, marginBottom: 6 }}>{children}</div>;
export const BigNum = ({ n, lt }: { n: string; lt: number }) => (
  <text x="420" y="720" textAnchor="middle" fontFamily={SERIF} fontSize="620" fill={C.gold} opacity={0.95 * seg(lt, 0, 0.6)} filter="url(#goldGlow)">{n}</text>
);
export const HBar = ({ x, y, w, p, color, label, value }: any) => (
  <>
    <div style={{ position: "absolute", left: x, top: y, width: w, height: 54, borderRadius: 27, background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.12)" }}>
      <div style={{ width: `${p * 100}%`, height: "100%", borderRadius: 27, background: color, boxShadow: color === C.gold ? `0 0 30px ${C.gold}88` : "none" }} />
    </div>
    <div style={{ position: "absolute", left: x, top: y - 44, fontFamily: SANS, fontSize: 22, color: "rgba(244,239,234,0.72)" }}>{label}</div>
    {value && <div style={{ position: "absolute", left: x + w + 30, top: y - 6, fontFamily: SERIF, fontSize: 48, color: C.cream, opacity: clamp(p * 3) }}>{value}</div>}
  </>
);

export type BeatFn = (p: { k: number; t: number; lt: number; dur: number; cam: any }) => React.ReactNode;

// corta las líneas de las secciones dadas y monta los «beats» (uno por línea), con su tramo de voice.mp3

// Transiciones entre beats: se superponen el beat anterior y el nuevo durante TR s.
// Tipo por índice de línea: 0 fundido, 1 empuje lateral, 2 zoom con desenfoque, 3 destello dorado.
const TR = 0.55;
const ease = (x: number) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
export function stage(t: number, bounds: { s: number; e: number }[], render: (k: number, lt: number, dur: number) => React.ReactNode, idx: (k: number) => number, inFirst: number, outLast: number) {
  let k = bounds.findIndex((b) => t < b.e);
  if (k < 0) k = bounds.length - 1;
  const b = bounds[k], lt = t - b.s, dur = b.e - b.s;
  const p = k > 0 ? Math.min(1, Math.max(0, lt / TR)) : 1, e = ease(p);
  const type = idx(k) % 4;
  const base = k === 0 && inFirst > 0 ? seg(lt, 0, inFirst) : 1;
  const tail = k === bounds.length - 1 ? 1 - seg(lt, dur - outLast, dur) : 1;
  let cur: React.CSSProperties = { opacity: Math.min(base, tail) }, prev: React.CSSProperties = {};
  if (p < 1) {
    if (type === 1) { prev = { transform: `translateX(${-e * 160}px)`, filter: `blur(${e * 6}px)` }; cur = { transform: `translateX(${(1 - e) * 160}px)`, opacity: e }; }
    else if (type === 2) { prev = { transform: `scale(${1 + 0.12 * e})`, filter: `blur(${e * 10}px)` }; cur = { transform: `scale(${0.94 + 0.06 * e})`, opacity: e }; }
    else { prev = {}; cur = { opacity: e }; }
  }
  const L = (st: React.CSSProperties, kk: number, node: React.ReactNode) => (
    <div key={kk} style={{ position: "absolute", inset: 0, transformOrigin: "50% 50%", ...st }}><SceneIdx.Provider value={idx(kk)}>{node}</SceneIdx.Provider></div>
  );
  const pb = k > 0 ? bounds[k - 1] : null;
  return (
    <>
      {p < 1 && pb && L(prev, k - 1, render(k - 1, t - pb.s, pb.e - pb.s))}
      {L(cur, k, render(k, lt, dur))}
      {p < 1 && type === 3 && <div style={{ position: "absolute", inset: 0, pointerEvents: "none", mixBlendMode: "screen", opacity: Math.sin(Math.PI * p) * 0.55, background: "radial-gradient(ellipse at 70% 35%, rgba(243,179,76,.9), rgba(217,123,102,.35) 40%, transparent 70%)" }} />}
    </>
  );
}

export function makePart(re: RegExp, Beat: BeatFn, tailPad = 1.2) {
  const PART = LINES.filter((l) => re.test(l.section));
  const T0 = PART[0].start - 0.4, T1 = PART[PART.length - 1].end + tailPad;
  const Comp: React.FC<{ noAudio?: boolean }> = ({ noAudio }) => {
    const frame = useCurrentFrame();
    const { fps, width } = useVideoConfig();
    const t = T0 + frame / fps;
    const bounds = PART.map((l, i) => ({ s: i === 0 ? T0 : l.start - 0.2, e: PART[i + 1] ? PART[i + 1].start - 0.2 : T1 }));
    const camOf = (lt: number, dur: number) => ({ x: Math.sin(t * 0.21) * 10, y: Math.cos(t * 0.17) * 6, push: seg(lt, 0, dur) * 0.06 });
    return (
      <AbsoluteFill style={{ background: C.ink }}>
        {HAS_VOICE && !noAudio && <Audio src={staticFile("audio/ella/ep1/voice.mp3")} startFrom={Math.round(T0 * fps)} endAt={Math.round(T1 * fps)} />}
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `scale(${width / W})`, transformOrigin: "0 0", overflow: "hidden" }}>
          {stage(t, bounds, (k, lt, dur) => Beat({ k, t, lt, dur, cam: camOf(lt, dur) }), (k) => LINES.indexOf(PART[k]), 0.4, 0.6)}
          <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(5,6,10,.55) 100%)" }} />
          <Grain t={t} />
        </div>
      </AbsoluteFill>
    );
  };
  return { Comp, T0, T1, frames: Math.ceil((T1 - T0) * 30) };
}
