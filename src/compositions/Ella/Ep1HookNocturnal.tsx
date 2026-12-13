// Ella Elige · EP1 · gancho (0:00 → fin de la sección GANCHO) en estilo Nocturnal Editorial & Kintsugi.
// Reutiliza el rig y los fondos de src/nocturnal/lib.jsx (el mismo código que el prototipo interactivo).
import React from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import { WinZoom, AtlBg, RoomBg, SceneIdx, ProfileHead, Desk, PhoneHero } from "./Ep1Bg";
import { HAS_VOICE, LINES } from "./ep1Timings";

const N: any = Lib;
const { C, W, H, SERIF, SANS, Defs, Parallax, Bedroom, Graphite, NightWindow, Closeup, OverShoulder, Atlas, Spheres,
  WindowSilhouette, ManBust, Dust, Plant, Cup, Words, Card, Grain, glass, seg, clamp, crack } = N;

/* fuentes locales (Google Fonts no carga dentro del Chromium del render) */
if (typeof document !== "undefined") {
  const h = delayRender("nocturnal fonts");
  Promise.all([
    new FontFace("Fraunces", `url(${staticFile("fonts/nocturnal/Fraunces.ttf")})`),
    new FontFace("Fraunces", `url(${staticFile("fonts/nocturnal/Fraunces-Italic.ttf")})`, { style: "italic" }),
    new FontFace("Inter", `url(${staticFile("fonts/nocturnal/Inter.woff2")})`),
  ].map((f) => f.load().then((x) => document.fonts.add(x)))).then(() => continueRender(h), () => continueRender(h));
}

const HOOK = LINES.filter((l) => l.section.startsWith("[0:00]"));
export const EP1N_HOOK_FRAMES = Math.ceil((HOOK[HOOK.length - 1].end + 1.4) * 30);

export const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
    <Defs />
    {children}
  </svg>
);

// anillo (annulus) relleno entre ángulos a0→a1, sin trazo
export function arc(cx: number, cy: number, r1: number, r2: number, a0: number, a1: number) {
  const p = (r: number, a: number) => `${cx + r * Math.cos(a)},${cy + r * Math.sin(a)}`;
  const large = a1 - a0 > Math.PI ? 1 : 0;
  return `M${p(r2, a0)} A${r2},${r2} 0 ${large} 1 ${p(r2, a1)} L${p(r1, a1)} A${r1},${r1} 0 ${large} 0 ${p(r1, a0)} Z`;
}
export const ring = (cx: number, cy: number, R: number, r: number) =>
  `M${cx - R},${cy} a${R},${R} 0 1 0 ${2 * R},0 a${R},${R} 0 1 0 ${-2 * R},0 Z M${cx - r},${cy} a${r},${r} 0 1 0 ${2 * r},0 a${r},${r} 0 1 0 ${-2 * r},0 Z`;

export const Label: React.FC<{ x: number; y: number; p: number; kicker: string; text: string; w?: number }> = ({ x, y, p, kicker, text, w = 300 }) => (
  <div style={{ ...glass, position: "absolute", left: x, top: y, width: w, padding: "14px 18px", fontFamily: SANS, opacity: p, transform: `translateY(${(1 - p) * 14}px)`, filter: `blur(${(1 - p) * 6}px)` }}>
    <div style={{ fontSize: 13, letterSpacing: "0.12em", opacity: 0.55 }}>{kicker}</div>
    <div style={{ fontFamily: SERIF, fontSize: 26, marginTop: 4, lineHeight: 1.2 }}>{text}</div>
  </div>
);

/* ═════════ los 10 momentos del gancho (uno por línea de locución) ═════════ */
function Beat({ k, t, lt, dur, cam }: { k: number; t: number; lt: number; dur: number; cam: any }) {
  const pulse = 0.6 + 0.4 * Math.sin(t * 2.4);
  switch (k) {
    case 0: { // chat: tres mensajes largos de ella, una palabra de él
      return (
        <>
          <Svg>
            <Parallax depth={0.25} cam={cam}><RoomBg t={t} /></Parallax>
            <Parallax depth={0.6} cam={cam}><OverShoulder t={t} crackP={0} crackPulse={0} /><Dust t={t} n={24} box={[300, 100, 900, 600]} op={0.4} seed={2} /></Parallax>
            <Parallax depth={1.3} cam={cam}><Plant x={-60} y={930} s={1.4} t={t} /></Parallax>
          </Svg>
          <Card t={lt} start={0.2} x={1210} y={50} from="Tú · 22:58" text="Oye, no sé si me expliqué bien, lo que me dolió no fue que no vinieras, fue que no avisaras…" w={360} reply />
          <Card t={lt} start={0.9} x={1230} y={240} from="Tú · 23:06" text="Y no te lo digo para pelear, de verdad, solo quiero entender qué pasó" w={340} reply />
          <Card t={lt} start={1.6} x={1330} y={400} from="Tú · 23:19" text="¿Sigues ahí?" w={220} reply />
          <Card t={lt} start={2.6} x={1400} y={520} from="Él · 23:40" text="ok" w={150} />
          <Card t={lt} start={dur * 0.62} x={1180} y={650} from="Tú · 23:41" text="Perdón, no quise ser intensa" w={330} reply />
          <Words text="¿Y la que pide perdón eres tú?" t={lt} start={dur * 0.66} x={90} y={90} size={70} width={720} gold={[3, 4]} />
        </>
      );
    }
    case 1: { // explicarle tres veces
      const n = lt < 1.2 ? 0 : lt < 2.4 ? 1 : lt < 3.6 ? 2 : 3;
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
            <Parallax depth={1.3} cam={cam}><Dust t={t} n={18} op={0.3} seed={4} /></Parallax>
          </Svg>
          {[0, 1, 2].map((i) => (
            <Card key={i} t={lt} start={0.3 + i * 1.2} x={980 + i * 34} y={170 + i * 150} from={`Tú · intento ${i + 1}`} text={["Te lo explico otra vez…", "Lo que quise decir es…", "No es por pelear, pero…"][i]} w={420} reply />
          ))}
          <div style={{ position: "absolute", left: 1460, top: 90, fontFamily: SERIF, fontSize: 120, color: C.gold, opacity: n ? 1 : 0, textShadow: `0 0 30px ${C.gold}88` }}>{n || ""}</div>
          <Words text="La respuesta ya la tienes." t={lt} start={dur * 0.55} x={100} y={300} size={76} width={720} gold={[3, 4]} />
          <Words text="Lo que pasa es que no te gusta." t={lt} start={dur - 2.4} x={104} y={500} size={36} italic width={700} />
        </>
      );
    }
    case 2: { // Helen Fisher 2010: escáner + foto del ex
      const scan = (lt * 0.45) % 1;
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
            <Parallax depth={0.6} cam={cam}>
              <ProfileHead t={t} x={760} y={410} s={0.9} spotP={seg(lt, 2, 3)} />
              <g opacity={seg(lt, 0.2, 1)} transform={`rotate(${t * 6} 800 330)`}>
                <path d={ring(800, 330, 250, 228)} fillRule="evenodd" fill={C.cream} opacity="0.1" />
                <path d={arc(800, 330, 228, 250, 0, 1.2)} fill={C.coldRim} opacity="0.35" />
                <path d={arc(800, 330, 228, 250, 3.2, 3.9)} fill={C.coldRim} opacity="0.25" />
              </g>
              <rect x="560" y={120 + scan * 520} width="480" height="3" fill={C.coldRim} opacity={0.5 * seg(lt, 0.6, 1.2)} filter="url(#soft6)" />
            </Parallax>
            <Parallax depth={1.3} cam={cam}><Dust t={t} n={20} op={0.3} seed={5} /></Parallax>
          </Svg>
          <Words text="Helen Fisher · 2010" t={lt} start={0.3} x={110} y={70} size={52} width={700} />
          <Words text="personas a las que acababan de dejar" t={lt} start={1.1} x={114} y={150} size={24} font={SANS} color="rgba(244,239,234,0.62)" width={600} />
          <div style={{ ...glass, position: "absolute", left: 1150, top: 260, width: 230, padding: 16, opacity: seg(lt, 3.6, 4.3), transform: `translateY(${(1 - seg(lt, 3.6, 4.3)) * 18}px) rotate(3deg)` }}>
            <svg viewBox="0 0 200 200" width="196" height="196">
              <rect width="200" height="200" rx="12" fill={C.indigo} />
              <circle cx="100" cy="84" r="38" fill="#3A3550" />
              <path d="M30,200 C34,140 70,124 100,124 C130,124 166,140 170,200 Z" fill="#3A3550" />
            </svg>
            <div style={{ fontFamily: SANS, fontSize: 15, letterSpacing: ".12em", opacity: 0.6, marginTop: 8 }}>SU EX</div>
          </div>
        </>
      );
    }
    case 3: { // la misma zona que la cocaína
      const g = seg(lt, 0.3, 1.4);
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
            <Parallax depth={0.6} cam={cam}>
              <g transform={`translate(800 360) scale(${1.3 + 0.1 * seg(lt, 0, dur)}) translate(-800 -300)`}>
                <ProfileHead t={t} x={760} y={410} s={1} spotP={0} scan={0.8} />
                <circle cx="800" cy="300" r={70 + 10 * pulse} fill={C.gold} opacity={0.45 * g * pulse} filter="url(#soft)" />
                <circle cx="800" cy="300" r="16" fill={C.gold} opacity={g} filter="url(#goldGlow)" />
              </g>
              <rect x="900" y="299" width={320 * seg(lt, 1, 1.6)} height="1.5" fill={C.cream} opacity="0.35" />
              <rect x={400 + (1 - seg(lt, 2.2, 2.8)) * 300} y="299" width={300 * seg(lt, 2.2, 2.8)} height="1.5" fill={C.cream} opacity="0.35" />
            </Parallax>
          </Svg>
          <Label x={1150} y={250} p={seg(lt, 1.2, 1.8)} kicker="AMOR NO CORRESPONDIDO" text="Sistema de recompensa" />
          <Label x={170} y={250} p={seg(lt, 2.6, 3.2)} kicker="LA MISMA ZONA" text="Adicción a la cocaína" w={300} />
          <Words text="Tonta no eres." t={lt} start={dur - 2} x={110} y={740} size={76} width={900} gold={[1, 2]} />
        </>
      );
    }
    case 4: { // 85 % del día pensando en su ex
      const p = seg(lt, 0.4, 3.2) * 0.85;
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
            <Parallax depth={0.6} cam={cam}>
              <path d={ring(1060, 450, 250, 214)} fillRule="evenodd" fill={C.indigo} opacity="0.55" />
              {p > 0.001 && <path d={arc(1060, 450, 214, 250, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2)} fill={C.gold} filter="url(#goldGlow)" opacity={0.75 + 0.25 * pulse} />}
              {Array.from({ length: 24 }, (_, i) => {
                const a = (i / 24) * Math.PI * 2 - Math.PI / 2;
                return <rect key={i} x={1060 + Math.cos(a) * 272 - 2} y={450 + Math.sin(a) * 272 - 2} width="4" height="4" rx="2" fill={C.cream} opacity={i % 6 ? 0.2 : 0.5} />;
              })}
            </Parallax>
            <Parallax depth={1.3} cam={cam}><Dust t={t} n={18} op={0.3} seed={9} color={C.gold} /></Parallax>
          </Svg>
          <div style={{ position: "absolute", left: 960, top: 380, width: 200, textAlign: "center", fontFamily: SERIF, fontSize: 92, color: C.cream }}>{Math.round(p * 100)}%</div>
          <Words text="del día despiertas, pensando en su ex." t={lt} start={1.2} x={110} y={330} size={54} width={640} gold={[5, 6]} />
          <Words text="Fisher et al. · 2010" t={lt} start={2.2} x={114} y={540} size={20} font={SANS} color="rgba(244,239,234,0.5)" />
          <Words text="Bienvenida al club más grande del mundo." t={lt} start={dur - 3.2} x={110} y={720} size={40} italic width={1100} gold={[3, 4, 5]} />
        </>
      );
    }
    case 5: { // «paz»: la palabra que más se repite en los comentarios
      const th = seg(lt, 1.6, 3);
      return (
        <>
          <Svg>
            <Parallax depth={0.25} cam={cam}><RoomBg t={t} /><ellipse cx="1350" cy="160" rx="460" ry="340" fill="url(#amber)" opacity="0.5" /></Parallax>
            <Parallax depth={0.6} cam={cam}>
              <ManBust t={t} x={1330} y={450} s={0.85} smile={0.4 + 0.4 * th} look={[-7, 0]} />
              <Closeup t={t} glow={0.15} rim="rimWarm" mood={th > 0.5 ? "soft" : "neutral"} look={[8, 0]} pose={{ x: 860, y: 540, s: 0.9 }} />
              <g filter="url(#goldGlow)" opacity={th}><path d={crack([[960, 640], [1040, 600], [1090, 640], [1170, 590], [1220, 620]], 2.6)} fill={C.gold} /></g>
              <Dust t={t} n={26} box={[700, 200, 800, 500]} color={C.warmRim} op={0.5} seed={13} />
            </Parallax>
          </Svg>
          <div style={{ position: "absolute", left: 90, top: 150, fontFamily: SERIF, fontStyle: "italic", fontSize: 190, color: C.gold, opacity: seg(lt, 1.2, 2), transform: `scale(${0.9 + 0.1 * seg(lt, 1.2, 2.4)})`, transformOrigin: "0 50%", textShadow: `0 0 40px ${C.gold}99` }}>paz</div>
          <Words text="la palabra que más se repite en los comentarios" t={lt} start={0.3} x={100} y={100} size={26} font={SANS} color="rgba(244,239,234,0.7)" width={560} stagger={0.04} />
          <Words text="Sin descifrar un «ok» a medianoche." t={lt} start={dur - 2.8} x={100} y={420} size={36} italic width={560} />
        </>
      );
    }
    case 6: { // no te voy a decir «déjalo»
      return (
        <>
          <Svg>
            <Parallax depth={0.25} cam={cam}><RoomBg t={t} /></Parallax>
            <Parallax depth={0.6} cam={cam}><Closeup t={t} glow={0.9} mood="sad" tear={seg(lt, 0.8, 2)} pose={{ x: 760, y: 520, s: 1.35 }} /><Dust t={t} n={24} box={[300, 100, 900, 600]} op={0.4} seed={3} /></Parallax>
            <Parallax depth={1.3} cam={cam}><Plant x={-60} y={930} s={1.4} t={t} /></Parallax>
          </Svg>
          <Words text="Cinco cosas para comparar sin adivinar." t={lt} start={0.5} x={100} y={100} size={72} width={640} gold={[5]} />
          <Words text="5 cosas que pasan cuando un hombre es para ti" t={lt} start={3} x={104} y={290} size={26} font={SANS} color="rgba(244,239,234,0.7)" width={560} stagger={0.05} />
        </>
      );
    }
    case 7: { // la cuarta casi nadie la nota
      const cp = seg(lt, 0.8, 2);
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
            <Parallax depth={0.6} cam={cam}>
              <Spheres t={t} items={[[420, 300, 40], [1180, 260, 30], [1240, 620, 46], [380, 640, 24]]} />
              <text x="800" y="680" textAnchor="middle" fontFamily={SERIF} fontSize="620" fill={C.cream} opacity={0.92 * seg(lt, 0, 0.8)}>4</text>
              <mask id="c4"><rect x="0" y="0" width="1600" height={160 + cp * 600} fill="#fff" /></mask>
              <g mask="url(#c4)" filter="url(#goldGlow)" opacity={0.7 + 0.3 * pulse}>
                <path d={crack([[760, 220], [800, 300], [780, 380], [830, 450], [812, 540], [850, 640]], 6)} fill={C.gold} />
                <path d={crack([[780, 380], [730, 410], [700, 470]], 4)} fill={C.gold} />
              </g>
            </Parallax>
          </Svg>
          <Words text="casi nadie la nota" t={lt} start={1} x={110} y={760} size={44} font={SERIF} italic width={800} />
        </>
      );
    }
    case 8: { // 15 años casada (broma)
      return (
        <>
          <Svg>
            <Parallax depth={0.25} cam={cam}><WinZoom><NightWindow t={t} /></WinZoom></Parallax>
            <Parallax depth={0.6} cam={cam}><WinZoom><WindowSilhouette t={t} pulse={0.4} /></WinZoom><Dust t={t} n={30} box={[600, 200, 700, 650]} color={C.warmRim} op={0.45} seed={11} /></Parallax>
          </Svg>
          <Card t={lt} start={0.4} x={110} y={140} from="Comentario" text="15 años casada y aquí estoy, viendo esto igual" w={430} reply />
          <div style={{ position: "absolute", left: 130, top: 300, fontFamily: SANS, fontSize: 20, color: C.gold, opacity: seg(lt, 1.6, 2.1) }}>♥ 2,4 mil</div>
          <Words text="Bienvenida. Aquí nadie pregunta." t={lt} start={2.2} x={110} y={380} size={48} width={600} />
        </>
      );
    }
    default: { // 9 · al final te cuento qué hizo Vale
      return (
        <>
          <Svg>
            <Parallax depth={0.2} cam={cam}><Desk t={t} /></Parallax>
            <Parallax depth={0.6} cam={cam}><PhoneHero t={t} x={1110} y={470} rot={-8} s={0.98} msgs={{ title: "Andrés", list: [{ text: "Ok" }, { text: "Ya llegué, gracias por hoy", me: true, p: seg(lt, 0.4, 0.8) }] }} typing={lt > 1} /></Parallax>
            <Parallax depth={1.3} cam={cam}><Dust t={t} n={18} op={0.3} seed={5} /></Parallax>
          </Svg>
          <Words text="La historia de Vale" t={lt} start={0.6} x={90} y={90} size={72} width={680} gold={[3]} />
          <Words text="y lo que hizo con un mensaje de las 23:40" t={lt} start={2.4} x={94} y={280} size={28} font={SANS} color="rgba(244,239,234,0.7)" />
        </>
      );
    }
  }
}

export const EllaEp1HookNocturnal: React.FC<{ noAudio?: boolean }> = ({ noAudio }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = frame / fps;
  let k = HOOK.findIndex((l, i) => t < (HOOK[i + 1] ? HOOK[i + 1].start : Infinity));
  if (k < 0) k = HOOK.length - 1;
  const start = k === 0 ? 0 : HOOK[k].start - 0.2;
  const end = HOOK[k + 1] ? HOOK[k + 1].start - 0.2 : HOOK[k].end + 1.4;
  const lt = t - start, dur = end - start;
  const cam = { x: Math.sin(t * 0.21) * 10, y: Math.cos(t * 0.17) * 6, push: seg(lt, 0, dur) * 0.06 };
  const fade = k === 0 ? 1 - seg(lt, dur - 0.25, dur) : Math.min(seg(lt, 0, 0.3), 1 - seg(lt, dur - 0.25, dur));
  const scale = width / W;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {HAS_VOICE && !noAudio && <Audio src={staticFile("audio/ella/ep1/voice.mp3")} endAt={Math.ceil((HOOK[HOOK.length - 1].end + 1.4) * fps)} />}
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transform: `scale(${scale})`, transformOrigin: "0 0", overflow: "hidden" }}>
        <div style={{ position: "absolute", inset: 0, opacity: k === HOOK.length - 1 ? Math.min(seg(lt, 0, 0.3), 1 - seg(lt, dur - 0.6, dur)) : fade }}>
          <SceneIdx.Provider value={LINES.indexOf(HOOK[k])}><Beat k={k} t={t} lt={lt} dur={dur} cam={cam} /></SceneIdx.Provider>
        </div>
        <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(5,6,10,.55) 100%)" }} />
        <Grain t={t} />
      </div>
    </AbsoluteFill>
  );
};
