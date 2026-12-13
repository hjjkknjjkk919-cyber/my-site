// Ella Elige · EP1 · parte 4: SEÑAL 3 (decide contando contigo), estilo Nocturnal Editorial & Kintsugi.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import { Duo } from "./Ep1Shell";
import { WinZoom, AtlBg, RoomBg, Rooftop, SceneIdx, ProfileHead, PhoneHero, Desk } from "./Ep1Bg";
import { HAS_VOICE, LINES } from "./ep1Timings";
import { Label, Svg, arc, ring } from "./Ep1HookNocturnal";

const N: any = Lib;
const { C, W, H, SERIF, SANS, Parallax, Bedroom, Graphite, NightWindow, Closeup, Atlas, Spheres,
  WindowSilhouette, Dust, Plant, Cup, Words, Grain, glass, seg, capsule } = N;

const PART = LINES.filter((l) => /^\[6:00\]/.test(l.section));
const T0 = PART[0].start - 0.4, T1 = PART[PART.length - 1].end + 1.2;
export const P4_T0 = T0;
export const EP1_PART4_FRAMES = Math.ceil((T1 - T0) * 30);

const Room = ({ t, cam, children, warm }: any) => (
  <Svg>
    <Parallax depth={0.25} cam={cam}><RoomBg t={t} />{warm && <ellipse cx="1350" cy="160" rx="460" ry="340" fill="url(#amber)" opacity="0.5" />}</Parallax>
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
const Cal = ({ x, y, p, day, time, text, dim, w = 380 }: any) => (
  <div style={{ ...glass, position: "absolute", left: x, top: y, width: w, padding: "16px 20px", fontFamily: SANS, opacity: p * (dim ? 0.55 : 1), transform: `translateY(${(1 - p) * 18}px)`, ...(dim ? {} : { border: "1px solid rgba(243,179,76,0.35)" }) }}>
    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 15, letterSpacing: ".12em", opacity: 0.6 }}><span>{day}</span><span>{time}</span></div>
    <div style={{ fontFamily: SERIF, fontSize: 28, marginTop: 8, lineHeight: 1.2 }}>{text}</div>
  </div>
);

// manos tomadas (agarre: mano de él abajo, mano de ella encima; dedos en abanico sin cruzarse)
function Hands({ x, y, p }: { x: number; y: number; p: number }) {
  return (
    <g transform={`translate(${x} ${y + (1 - p) * 60})`} opacity={p} filter="url(#rimWarm)">
      <path d={capsule(-260, 60, -70, 10, 42, 34)} fill="#2E3550" />
      <ellipse cx="-40" cy="6" rx="58" ry="40" fill="#A8716A" />
      <path d={capsule(260, 70, 60, 0, 40, 30)} fill={C.knit} />
      <g>
        <ellipse cx="20" cy="-6" rx="56" ry="38" fill={C.skin} />
        {[-38, -12, 14, 40].map((dx, i) => (
          <path key={i} d={capsule(-2 + dx * 0.4, -10 + i * 2, -64 + dx, 22 + Math.abs(dx) * 0.15, 12, 10)} fill={C.skin} />
        ))}
        <path d={capsule(40, 20, 0, 44, 13, 11)} fill={C.skin} />
      </g>
    </g>
  );
}

function Beat({ k, t, lt, dur, cam }: { k: number; t: number; lt: number; dur: number; cam: any }) {
  const pulse = 0.6 + 0.4 * Math.sin(t * 2.4);
  switch (k) {
    case 0: // TRES
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <text x="420" y="720" textAnchor="middle" fontFamily={SERIF} fontSize="620" fill={C.gold} opacity={0.95 * seg(lt, 0, 0.6)} filter="url(#goldGlow)">3</text>
          </Atl>
          <Words text="Decide contando contigo." t={lt} start={0.3} x={760} y={340} size={64} width={720} gold={[2]} />
        </>
      );
    case 1: // martes para el sábado; el viaje contado antes
      return (
        <>
          <Room t={t} cam={cam} warm><Closeup t={t} glow={0.2} rim="rimWarm" mood="neutral" look={[7, 0]} pose={{ x: 640, y: 560, s: 0.95, flip: true }} /></Room>
          <Cal x={1120} y={90} p={seg(lt, 0.6, 1.1)} day="MARTES" time="14:10" text="¿Vamos al cine el sábado?" />
          <Cal x={1170} y={270} p={seg(lt, 2.4, 2.9)} day="SÁBADO" time="22:04" text="¿Qué haces?" dim w={300} />
          <Cal x={1120} y={420} p={seg(lt, dur - 3.4, dur - 2.9)} day="ANTES DE COMPRAR" time="✈" text="«Me sale un viaje, ¿te parece?»" />
          <Words text="Se ve en cosas chicas." t={lt} start={0.3} x={100} y={110} size={68} width={620} />
        </>
      );
    case 2: { // todas de último minuto
      const items = [["SÁBADO", "22:04"], ["VIERNES", "23:15"], ["DOMINGO", "21:40"], ["SÁBADO", "23:02"]];
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}><Spheres t={t} items={[[1400, 220, 30]]} /></Atl>
          {items.map(([d, h], i) => (
            <Cal key={i} x={880 + i * 40} y={170 + i * 120} p={seg(lt, 0.3 + i * 0.35, 0.8 + i * 0.35)} day={d} time={h} text="¿qué haces?" dim w={340} />
          ))}
          <Words text="Una, la tiene cualquiera." t={lt} start={0.3} x={110} y={170} size={60} width={680} />
          <Words text="El problema es cuando todas son así." t={lt} start={dur - 2.6} x={114} y={330} size={40} italic width={680} gold={[4, 5]} />
        </>
      );
    }
    case 3: { // Coan 2006: manos tomadas calman la zona del miedo
      const hand = seg(lt, dur * 0.45, dur * 0.45 + 1.2);
      const fear = 1 - hand * 0.85;
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <ProfileHead t={t} x={760} y={410} s={0.9} spotP={0} />
            <g transform={`rotate(${t * 6} 800 330)`} opacity={seg(lt, 0.3, 1)}>
              <path d={ring(800, 330, 250, 228)} fillRule="evenodd" fill={C.cream} opacity="0.08" />
              <path d={arc(800, 330, 228, 250, 0, 1.2)} fill={C.coldRim} opacity="0.3" />
            </g>
            <circle cx="800" cy="300" r={60 + 12 * pulse} fill={C.terra} opacity={0.55 * fear * seg(lt, 1.2, 2)} filter="url(#soft)" />
            <circle cx="800" cy="300" r="14" fill={fear > 0.5 ? C.terra : C.gold} opacity={seg(lt, 1.2, 2)} filter="url(#goldGlow)" />
            <Hands x={800} y={790} p={hand} />
          </Atl>
          <Words text="James Coan · 2006" t={lt} start={0.3} x={110} y={70} size={52} width={700} />
          <Label x={150} y={260} p={seg(lt, 1.6, 2.2)} kicker="ANTE UNA DESCARGA" text={fear > 0.5 ? "Zona del miedo: encendida" : "Zona del miedo: se calma"} w={320} />
          <Words text="Más, cuanto mejor era el matrimonio." t={lt} start={dur - 3.2} x={1040} y={640} size={32} italic width={460} />
        </>
      );
    }
    case 4: // Vale revisa el celular cada diez minutos
      return (
        <>
          <Svg><Parallax depth={0.2} cam={cam}><Desk t={t} /></Parallax><Parallax depth={0.6} cam={cam}><PhoneHero t={t} x={1140} y={460} rot={-6} s={0.95} msgs={{ title: "Andrés", list: [{ text: "¿Llegaste bien?", me: true, p: seg(lt, 0.4, 0.9) }, { text: "Visto 23:52", p: seg(lt, 1.6, 2.1) }] }} typing={false} /></Parallax></Svg>
          <Words text="El celular, cada diez minutos." t={lt} start={0.6} x={100} y={110} size={84} width={900} gold={[2, 3]} />
          <Label x={104} y={420} p={seg(lt, 1.8, 2.3)} kicker="VALE" text="23:41 · 23:52 · 00:03 · 00:14" w={520} />
        </>
      );
    case 5: // Sue Johnson: ¿estás ahí para mí?
      return (
        <>
          <Duo t={t} cam={cam} her={{ mood: "sad", look: [9, -3], tear: 0.5 * (1 - seg(lt, dur * 0.6, dur * 0.6 + 1.5)) }} him={{ smile: 0.3 + 0.5 * seg(lt, dur * 0.6, dur * 0.6 + 1), look: [-8, 0] }} thread={seg(lt, dur * 0.6, dur * 0.6 + 1.2)} />
          <Words text="Sue Johnson, terapeuta" t={lt} start={0.3} x={104} y={90} size={26} font={SANS} color="rgba(244,239,234,0.65)" />
          <Words text="«¿Estás ahí para mí?»" t={lt} start={dur * 0.5} x={100} y={150} size={74} italic width={760} gold={[1, 2]} />
        </>
      );
    case 6: { // el carro, martes 7:02
      const ring2 = Math.sin(t * 10) > 0 ? 1 : 0.6;
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            {/* carro con el capó abierto, sin contornos */}
            <g transform="translate(330 560)" opacity={seg(lt, 0.3, 0.9)}>
              <path d="M0,120 L0,60 C20,20 80,0 160,-4 L300,-4 C360,0 400,30 430,60 L520,70 C560,76 580,96 580,120 Z" fill="#2E3550" />
              <path d="M330,-4 L470,-110 L490,-96 L380,4 Z" fill="#3A4160" />
              <path d="M180,6 L300,6 C330,8 350,26 360,50 L170,50 Z" fill={C.indigo} />
              <circle cx="120" cy="122" r="46" fill="#0E0F15" /><circle cx="460" cy="122" r="46" fill="#0E0F15" />
              <circle cx="120" cy="122" r="18" fill="#3A3F58" /><circle cx="460" cy="122" r="18" fill="#3A3F58" />
              {[0, 1, 2].map((i) => <circle key={i} cx={440 + i * 20} cy={-30 - ((t * 40 + i * 30) % 90)} r={10 + i * 3} fill={C.cream} opacity={0.08} />)}
            </g>
          </Atl>
          <div style={{ ...glass, position: "absolute", left: 1080, top: 150, width: 360, padding: "22px 24px", fontFamily: SANS, textAlign: "center", opacity: seg(lt, 0.8, 1.3) }}>
            <div style={{ fontSize: 16, letterSpacing: ".14em", opacity: 0.6 }}>MARTES · 7:02</div>
            <div style={{ fontFamily: SERIF, fontSize: 40, margin: "10px 0" }}>Llamando…</div>
            <div style={{ width: 70, height: 70, borderRadius: 35, margin: "10px auto 0", background: C.gold, opacity: ring2, boxShadow: `0 0 ${30 * ring2}px ${C.gold}` }} />
          </div>
          <Words text="¿A quién llamas?" t={lt} start={0.6} x={110} y={100} size={64} width={700} />
          <Words text="¿Y contesta?" t={lt} start={dur - 2.2} x={114} y={210} size={64} width={700} gold={[1]} />
        </>
      );
    }
    default: { // próximos tres meses: ¿dónde estás tú?
      const cols = [["MES 1", ["Viaje con amigos", "Mudanza"]], ["MES 2", ["Boda de su primo", ""]], ["MES 3", ["Vacaciones", "?"]]] as const;
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}><g /></Atl>
          {cols.map(([m, items], i) => (
            <div key={m} style={{ ...glass, position: "absolute", left: 300 + i * 340, top: 300, width: 300, padding: "18px 20px", fontFamily: SANS, opacity: seg(lt, 0.4 + i * 0.4, 0.9 + i * 0.4) }}>
              <div style={{ fontSize: 15, letterSpacing: ".14em", opacity: 0.6, marginBottom: 14 }}>{m}</div>
              {items.map((s, j) => (
                <div key={j} style={{ height: 58, borderRadius: 14, marginBottom: 12, display: "grid", placeItems: "center", fontSize: s === "?" ? 40 : 20, fontFamily: s === "?" ? SERIF : SANS,
                  background: s === "?" ? "transparent" : s ? "rgba(255,255,255,0.07)" : "transparent", border: s === "?" ? `2px dashed ${C.gold}` : "none", color: s === "?" ? C.gold : C.cream,
                  opacity: s === "?" ? seg(lt, 2.4, 3) * (0.7 + 0.3 * pulse) : 1 }}>{s}</div>
              ))}
            </div>
          ))}
          <Words text="¿Dónde estás tú?" t={lt} start={1.4} x={300} y={120} size={72} width={900} gold={[2, 3]} />
          <Words text="Si no sabes contestar, probablemente él tampoco lo pensó." t={lt} start={dur - 4} x={300} y={640} size={30} font={SANS} color="rgba(244,239,234,0.72)" width={1000} />
        </>
      );
    }
  }
}

export const EllaEp1Part4: React.FC<{ noAudio?: boolean }> = ({ noAudio }) => {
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
