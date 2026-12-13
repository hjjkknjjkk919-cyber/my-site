// Ella Elige · EP1 · parte 3: SEÑAL 2 (con él no tienes que adivinar), estilo Nocturnal Editorial & Kintsugi.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import { Duo } from "./Ep1Shell";
import { Butterflies } from "./Ep1Bg";
import { WinZoom, AtlBg, RoomBg, SceneIdx } from "./Ep1Bg";
import { HAS_VOICE, LINES } from "./ep1Timings";
import { Label, Svg } from "./Ep1HookNocturnal";

const N: any = Lib;
const { C, W, H, SERIF, SANS, Parallax, Bedroom, Graphite, NightWindow, Closeup, OverShoulder, Atlas, Spheres,
  WindowSilhouette, Dust, Plant, Words, Card, Grain, glass, seg, clamp } = N;

const PART = LINES.filter((l) => /^\[4:00\]/.test(l.section));
const T0 = PART[0].start - 0.4, T1 = PART[PART.length - 1].end + 1.2;
export const P3_T0 = T0;
export const EP1_PART3_FRAMES = Math.ceil((T1 - T0) * 30);

const Room = ({ t, cam, children }: any) => (
  <Svg>
    <Parallax depth={0.25} cam={cam}><RoomBg t={t} /></Parallax>
    <Parallax depth={0.6} cam={cam}>{children}</Parallax>
    <Parallax depth={1.3} cam={cam}><Plant x={-60} y={930} s={1.4} t={t} /><Dust t={t} n={10} op={0.25} seed={9} /></Parallax>
  </Svg>
);
const Atl = ({ t, lt, cam, children }: any) => (
  <Svg>
    <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
    <Parallax depth={0.6} cam={cam}>{children}</Parallax>
    <Parallax depth={1.3} cam={cam}><Dust t={t} n={18} op={0.28} seed={5} /></Parallax>
  </Svg>
);
const Win = ({ t, cam, pulse = 0.4, children }: any) => (
  <Svg>
    <Parallax depth={0.25} cam={cam}><WinZoom><NightWindow t={t} /></WinZoom></Parallax>
    <Parallax depth={0.6} cam={cam}><WinZoom><WindowSilhouette t={t} pulse={pulse} /></WinZoom><Dust t={t} n={30} box={[600, 200, 700, 650]} color={C.warmRim} op={0.45} seed={11} />{children}</Parallax>
  </Svg>
);
const Bar = ({ x, y, w, p, color, label, value }: any) => (
  <>
    <div style={{ position: "absolute", left: x, top: y, width: w, height: 54, borderRadius: 27, background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.12)" }}>
      <div style={{ width: `${p * 100}%`, height: "100%", borderRadius: 27, background: color, boxShadow: color === C.gold ? `0 0 30px ${C.gold}88` : "none" }} />
    </div>
    <div style={{ position: "absolute", left: x, top: y - 44, fontFamily: SANS, fontSize: 22, color: "rgba(244,239,234,0.72)" }}>{label}</div>
    <div style={{ position: "absolute", left: x + w + 30, top: y - 8, fontFamily: SERIF, fontSize: 54, color: C.cream, opacity: clamp(p * 3) }}>{value}</div>
  </>
);

function Beat({ k, t, lt, dur, cam }: { k: number; t: number; lt: number; dur: number; cam: any }) {
  const pulse = 0.6 + 0.4 * Math.sin(t * 2.4);
  switch (k) {
    case 0: // DOS
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <text x="420" y="720" textAnchor="middle" fontFamily={SERIF} fontSize="620" fill={C.gold} opacity={0.95 * seg(lt, 0, 0.6)} filter="url(#goldGlow)">2</text>
          </Atl>
          <Words text="Con él no tienes que adivinar." t={lt} start={0.3} x={760} y={330} size={62} width={720} />
        </>
      );
    case 1: { // lunes / miércoles / viernes
      const days = [["LUNES", "«Nunca me había sentido así»", 0.3], ["MIÉRCOLES", "…", 2.6], ["VIERNES", "", 4.6]] as const;
      return (
        <>
          <Room t={t} cam={cam}><Closeup t={t} glow={1} mood="thinking" look={[-8, 6]} pose={{ x: 700, y: 540, s: 1.3, tilt: 6 }} /></Room>
          {days.map(([d, txt, a], i) => {
            const p = seg(lt, a as number, (a as number) + 0.5);
            return (
              <div key={d} style={{ ...glass, position: "absolute", left: 1090, top: 70 + i * 190, width: 400, padding: "14px 18px", fontFamily: SANS, opacity: p * (i === 1 ? 0.6 : 1), transform: `translateY(${(1 - p) * 16}px)` }}>
                <div style={{ fontSize: 14, letterSpacing: ".14em", opacity: 0.55, marginBottom: 6 }}>{d}</div>
                {i < 2 ? <div style={{ fontFamily: i === 0 ? SERIF : SANS, fontSize: i === 0 ? 28 : 34 }}>{txt}</div> : (
                  <div style={{ display: "flex", gap: 14, alignItems: "center" }}>
                    <div style={{ width: 96, height: 72, borderRadius: 10, background: `linear-gradient(135deg, ${C.indigo}, ${C.rose})`, display: "grid", placeItems: "center", fontSize: 12, letterSpacing: ".08em" }}>MEME</div>
                    <div style={{ fontSize: 22 }}>jajaja mira esto</div>
                  </div>
                )}
              </div>
            );
          })}
          <Words text="Y tú, el finde entero analizando el meme." t={lt} start={dur - 3.4} x={100} y={100} size={56} width={640} gold={[7]} />
        </>
      );
    }
    case 2: { // Skinner: refuerzo intermitente, tragamonedas
      const spin = lt < dur - 2.5;
      const sym = (i: number) => ["gold", "rose", "dark"][(Math.floor(t * (spin ? 10 : 0) + i * 2) % 3 + 3) % 3];
      const lever = Math.max(0, Math.sin(lt * 2.2)) * 40;
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            {/* tragamonedas sin contornos */}
            <rect x="380" y="250" width="440" height="460" rx="40" fill={C.indigo} />
            <rect x="400" y="270" width="400" height="80" rx="20" fill={C.night} />
            {[0, 1, 2].map((i) => {
              const s = sym(i); const cx = 470 + i * 130;
              return (
                <g key={i}>
                  <rect x={cx - 55} y="390" width="110" height="160" rx="18" fill="#141722" />
                  <circle cx={cx} cy="470" r="34" fill={s === "gold" ? C.gold : s === "rose" ? C.rose : "#07080D"} filter={s === "gold" ? "url(#goldGlow)" : undefined} />
                </g>
              );
            })}
            <rect x="420" y="600" width="360" height="70" rx="20" fill={C.night} />
            <rect x="834" y={340 + lever} width="18" height={160 - lever} rx="9" fill={C.cream} opacity="0.5" />
            <circle cx="843" cy={330 + lever} r="26" fill={C.terra} />
            {/* paloma de Skinner (silueta) picoteando */}
            <g transform={`translate(1180 620) rotate(${Math.max(0, Math.sin(t * 6)) * 18} 0 0)`}>
              <ellipse cx="0" cy="0" rx="70" ry="44" fill="#3A3F58" />
              <circle cx="66" cy="-34" r="26" fill="#3A3F58" />
              <path d="M88,-34 L112,-26 L88,-22 Z" fill={C.terra} />
              <circle cx="72" cy="-40" r="4" fill={C.cream} />
              <path d="M-60,-10 C-110,-30 -130,0 -100,20 Z" fill="#2E3248" />
            </g>
            <rect x="1060" y="690" width="260" height="10" rx="5" fill={C.cream} opacity="0.15" />
            {Array.from({ length: 5 }, (_, i) => <circle key={i} cx={1240 + i * 14} cy="684" r="5" fill={C.gold} opacity={rnd2(i, t) } />)}
          </Atl>
          <Words text="Refuerzo intermitente." t={lt} start={0.3} x={110} y={80} size={64} width={900} gold={[1]} />
          <Words text="B. F. Skinner · palomas, años cincuenta" t={lt} start={1.4} x={114} y={170} size={24} font={SANS} color="rgba(244,239,234,0.65)" width={700} />
          <Words text="Si el premio llega a veces, picotea más." t={lt} start={dur - 4.2} x={900} y={250} size={36} italic width={560} />
        </>
      );
    }
    case 3: { // Levine y Heller: ansiosa se acerca, evitativo se aleja
      const a = t * 0.9;
      const ax = 800 + Math.cos(a) * 260, ay = 470 + Math.sin(a) * 120;
      const bx = 800 + Math.cos(a + 0.9) * 260, by = 470 + Math.sin(a + 0.9) * 120;
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <ellipse cx="800" cy="470" rx="260" ry="120" fill={C.cream} opacity="0.04" />
            {[0, 1, 2].map((i) => {
              const r = 50 + (((t * 60 + i * 40) % 120));
              return <circle key={i} cx={ax} cy={ay} r={r} fill={C.terra} opacity={0.22 * (1 - (r - 50) / 120)} />;
            })}
            <circle cx={ax} cy={ay} r="46" fill={C.rose} />
            <circle cx={bx} cy={by} r="46" fill={C.indigo} />
            <ellipse cx={bx - 14} cy={by - 16} rx="12" ry="7" fill={C.coldRim} opacity="0.25" />
          </Atl>
          <div style={{ position: "absolute", left: ax - 60, top: ay + 60, width: 120, textAlign: "center", fontFamily: SANS, fontSize: 18, letterSpacing: ".1em", color: C.rose }}>ANSIOSA</div>
          <div style={{ position: "absolute", left: bx - 70, top: by + 60, width: 140, textAlign: "center", fontFamily: SANS, fontSize: 18, letterSpacing: ".1em", color: "rgba(244,239,234,0.6)" }}>EVITATIVO</div>
          <Words text="Amir Levine y Rachel Heller · «Attached»" t={lt} start={0.3} x={110} y={70} size={44} width={1000} />
          <Words text="La alarma se siente muchísimo como química." t={lt} start={dur - 4} x={110} y={760} size={40} italic width={1100} gold={[5]} />
        </>
      );
    }
    case 4: // al principio, un poco aburrido
      return (
        <>
          <Room t={t} cam={cam}><ellipse cx="1350" cy="160" rx="460" ry="340" fill="url(#amber)" opacity="0.5" /><Closeup t={t} glow={0.2} rim="rimWarm" mood="soft" mug pose={{ x: 820, y: 500, s: 1.05, tilt: 3 }} /></Room>
          <Card t={lt} start={0.6} x={1160} y={120} from="Él · 19:31" text="Ya salí. Llego 8:05." w={320} />
          <Card t={lt} start={2.4} x={1200} y={270} from="Él · 20:04" text="Estoy abajo." w={280} />
          <Words text="Un poco aburrido." t={lt} start={1} x={100} y={110} size={78} width={900} gold={[2]} />
          <Words text="Te contesta. Llega a la hora que dijo." t={lt} start={2.6} x={104} y={230} size={30} font={SANS} color="rgba(244,239,234,0.72)" width={600} />
        </>
      );
    case 5: // si creciste adivinando el humor de alguien
      return (
        <>
          <Duo t={t} cam={cam} warm={false} her={{ mood: "thinking", look: [9, -6] }} him={{ smile: 0.35, look: [-4, 2] }} />
          <Words text="Esa calma te va a parecer falta de química." t={lt} start={dur * 0.45} x={100} y={100} size={60} width={820} gold={[6, 7, 8]} />
        </>
      );
    case 6: { // puente colgante de Vancouver (1974)
      const sway = Math.sin(t * 1.6) * 14;
      const deck = (x: number) => 520 + Math.sin(((x - 160) / 1280) * Math.PI) * 60 + Math.sin(((x - 160) / 1280) * Math.PI) * sway;
      const xs = Array.from({ length: 33 }, (_, i) => 160 + i * 40);
      const top = xs.map((x) => `${x},${deck(x)}`).join(" L");
      const bot = xs.slice().reverse().map((x) => `${x},${deck(x) + 16}`).join(" L");
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}>
              <rect width={W} height={H} fill={C.ink} />
              <path d="M0,900 L0,420 C120,440 160,520 180,900 Z" fill="#1A1925" />
              <path d="M1600,900 L1600,420 C1480,440 1440,520 1420,900 Z" fill="#1A1925" />
              <ellipse cx="800" cy="900" rx="600" ry="160" fill={C.indigo} opacity="0.35" filter="url(#soft)" />
            </Parallax>
            <Parallax depth={0.6} cam={cam}>
              <rect x="150" y="380" width="24" height="180" rx="6" fill="#2A2738" />
              <rect x="1426" y="380" width="24" height="180" rx="6" fill="#2A2738" />
              {xs.filter((_, i) => i % 2 === 0).map((x) => {
                const yTop = 390 + Math.abs((x - 800) / 640) ** 2 * 0 + 40 * Math.sin(((x - 160) / 1280) * Math.PI);
                return <rect key={x} x={x - 1.5} y={yTop} width="3" height={deck(x) - yTop} fill={C.cream} opacity="0.2" />;
              })}
              <path d={`M${top} L${bot} Z`} fill="#3A3346" />
              {/* hombre en el puente + la chica de la encuesta */}
              <g transform={`translate(760 ${deck(760) - 4})`}><rect x="-12" y="-80" width="24" height="80" rx="10" fill="#2E3550" /><circle cx="0" cy="-94" r="14" fill={C.skinSh} /></g>
              <g transform={`translate(840 ${deck(840) - 4})`}><rect x="-12" y="-76" width="24" height="76" rx="10" fill={C.knit} /><circle cx="0" cy="-90" r="13" fill={C.skin} /><ellipse cx="0" cy="-102" rx="11" ry="9" fill={C.hair} /></g>
            </Parallax>
            <Parallax depth={1.3} cam={cam}><Dust t={t} n={16} op={0.25} seed={14} /></Parallax>
          </Svg>
          <Words text="Vancouver · 1974" t={lt} start={0.3} x={110} y={80} size={60} width={700} />
          <Words text="un puente colgante que se mueve con el viento" t={lt} start={1.2} x={114} y={170} size={26} font={SANS} color="rgba(244,239,234,0.68)" width={700} />
          <div style={{ ...glass, position: "absolute", left: 1080, top: 150, width: 300, padding: "14px 18px", fontFamily: SANS, opacity: seg(lt, dur - 5, dur - 4.4) }}>
            <div style={{ fontSize: 14, letterSpacing: ".12em", opacity: 0.55 }}>ENCUESTA</div>
            <div style={{ fontFamily: SERIF, fontSize: 24, marginTop: 6 }}>…y al final, su número</div>
          </div>
        </>
      );
    }
    case 7: // casi la mitad vs uno de cada ocho
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}><g /></Atl>
          <Bar x={220} y={360} w={820} p={0.5 * seg(lt, 0.4, 2)} color={C.gold} label="Puente que se mueve" value="≈ 1/2" />
          <Bar x={220} y={560} w={820} p={0.125 * seg(lt, 2.6, 3.6)} color={C.indigo} label="Puente firme" value="1/8" />
          <Words text="¿Quién la llamó después?" t={lt} start={0.2} x={220} y={110} size={60} width={900} />
        </>
      );
    case 8: // el cuerpo confundió el miedo con atracción
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}><Butterflies t={t} m={seg(lt, dur * 0.45, dur * 0.45 + 1.2)} n={11} /></Atl>
          <Label x={150} y={360} p={seg(lt, 0.6, 1.2)} kicker="LO QUE SIENTE EL CUERPO" text="Miedo, estómago apretado" w={320} />
          <Label x={1140} y={360} p={seg(lt, 1.8, 2.4)} kicker="LO QUE CREE LA CABEZA" text="Atracción" w={300} />
          <Words text="«Mariposas.» Eran nervios." t={lt} start={dur - 3.4} x={150} y={720} size={54} width={1000} gold={[1, 2]} />
        </>
      );
    case 9: // lo dejó ir; seis meses después entendió
      return (
        <>
          <Duo t={t} cam={cam} her={{ mood: "sad", look: [9, 1], tear: seg(lt, 2, 3.5) }} him={{ smile: 0.5, look: [-5, 0] }} himX={seg(lt, 1.2, dur - 1) * 420} himOp={1 - seg(lt, 1.2, dur - 1)} />
          <Words text="Un hombre tranquilo. Lo dejó ir." t={lt} start={0.6} x={100} y={100} size={60} width={760} />
          <Words text="Seis meses después entendió qué era." t={lt} start={dur - 3} x={104} y={260} size={34} font={SERIF} italic width={760} gold={[4, 5]} />
        </>
      );
    default: { // escribe su inicial
      const letter = lt > 2 ? "A" : "";
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}><Spheres t={t} items={[[300, 260, 30], [1300, 640, 44]]} /></Atl>
          <div style={{ ...glass, position: "absolute", left: 400, top: 380, width: 800, padding: "20px 26px", fontFamily: SANS, opacity: seg(lt, 0.2, 0.6) }}>
            <div style={{ fontSize: 15, letterSpacing: ".12em", opacity: 0.55, marginBottom: 10 }}>AÑADE UN COMENTARIO</div>
            <div style={{ fontFamily: SERIF, fontSize: 64, color: C.gold, textShadow: `0 0 24px ${C.gold}88`, minHeight: 76 }}>{letter}<span style={{ color: C.cream, opacity: Math.sin(t * 8) > 0 ? 0.8 : 0 }}>|</span></div>
          </div>
          <Words text="Solo la inicial. Nadie va a saber quién es." t={lt} start={1} x={400} y={220} size={46} width={900} />
        </>
      );
    }
  }
}
const rnd2 = (i: number, t: number) => (Math.sin(t * 6 + i) > 0.2 ? 0.9 : 0.2);

export const EllaEp1Part3: React.FC<{ noAudio?: boolean }> = ({ noAudio }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = T0 + frame / fps;
  let k = PART.findIndex((l, i) => t < (PART[i + 1] ? PART[i + 1].start - 0.2 : Infinity));
  if (k < 0) k = PART.length - 1;
  const start = k === 0 ? T0 : PART[k].start - 0.2;
  const end = PART[k + 1] ? PART[k + 1].start - 0.2 : T1;
  const lt = t - start, dur = end - start;
  const cam = { x: Math.sin(t * 0.21) * 10, y: Math.cos(t * 0.17) * 6, push: seg(lt, 0, dur) * 0.06 };
  const fade = Math.min(k === 0 ? 1 : seg(lt, 0, 0.3), 1 - seg(lt, dur - (k === PART.length - 1 ? 0.6 : 0.25), dur));
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {HAS_VOICE && !noAudio && <Audio src={staticFile("audio/ella/ep1/voice.mp3")} startFrom={Math.round(T0 * fps)} endAt={Math.round(T1 * fps)} />}
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `scale(${width / W})`, transformOrigin: "0 0", overflow: "hidden" }}>
        <div style={{ position: "absolute", inset: 0, opacity: fade }}>
          <SceneIdx.Provider value={LINES.indexOf(PART[k])}><Beat k={k} t={t} lt={lt} dur={dur} cam={cam} /></SceneIdx.Provider>
        </div>
        <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(5,6,10,.55) 100%)" }} />
        <Grain t={t} />
      </div>
    </AbsoluteFill>
  );
};
