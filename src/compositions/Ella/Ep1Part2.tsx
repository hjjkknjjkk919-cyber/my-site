// Ella Elige · EP1 · parte 2: HISTORIA (Vale y Andrés) + SEÑAL 1, estilo Nocturnal Editorial & Kintsugi.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import { Duo } from "./Ep1Shell";
import { WinZoom, AtlBg, RoomBg, SceneIdx } from "./Ep1Bg";
import { HAS_VOICE, LINES } from "./ep1Timings";
import { Label, Svg, arc, ring } from "./Ep1HookNocturnal";

const N: any = Lib;
const { C, W, H, SERIF, SANS, Parallax, Bedroom, Graphite, NightWindow, Closeup, OverShoulder, Atlas, Spheres,
  WindowSilhouette, ManBust, Dust, Plant, Cup, Words, Card, Grain, glass, seg, clamp, crack } = N;

const PART = LINES.filter((l) => /^\[(1:40|2:30)\]/.test(l.section));
const T0 = PART[0].start - 0.4, T1 = PART[PART.length - 1].end + 1.2;
export const P2_T0 = T0;
export const EP1_PART2_FRAMES = Math.ceil((T1 - T0) * 30);

const typed = (txt: string, lt: number, a: number, cps = 26) => txt.slice(0, Math.max(0, Math.floor((lt - a) * cps)));
const Cursor = ({ t, on }: { t: number; on: boolean }) => <span style={{ opacity: on && Math.sin(t * 10) > 0 ? 1 : 0 }}>|</span>;

const Room = ({ t, cam, children, fg = true }: any) => (
  <Svg>
    <Parallax depth={0.25} cam={cam}><RoomBg t={t} /></Parallax>
    <Parallax depth={0.6} cam={cam}>{children}</Parallax>
    {fg && <Parallax depth={1.3} cam={cam}><Plant x={-60} y={930} s={1.4} t={t} /><Dust t={t} n={10} op={0.25} seed={9} /></Parallax>}
  </Svg>
);
const Atl = ({ t, lt, cam, children }: any) => (
  <Svg>
    <Parallax depth={0.2} cam={cam}><AtlBg t={t} lt={lt} /></Parallax>
    <Parallax depth={0.6} cam={cam}>{children}</Parallax>
    <Parallax depth={1.3} cam={cam}><Dust t={t} n={18} op={0.28} seed={5} /></Parallax>
  </Svg>
);

function Beat({ k, t, lt, dur, cam }: { k: number; t: number; lt: number; dur: number; cam: any }) {
  const pulse = 0.6 + 0.4 * Math.sin(t * 2.4);
  switch (k) {
    case 0: { // Vale 26, ocho meses con Andrés; sábado 23:40
      return (
        <>
          <Room t={t} cam={cam}><OverShoulder t={t} crackP={0} crackPulse={0} /></Room>
          <Words text="Vale, 26." t={lt} start={0.3} x={90} y={90} size={84} width={600} gold={[0]} />
          <Words text="Ocho meses saliendo con Andrés." t={lt} start={1.4} x={94} y={200} size={30} font={SANS} color="rgba(244,239,234,0.72)" width={600} />
          <div style={{ ...glass, position: "absolute", left: 1220, top: 90, padding: "10px 16px", fontFamily: SANS, fontSize: 18, opacity: seg(lt, 3, 3.5) }}>Sábado · 23:40</div>
          <Card t={lt} start={4.6} x={1220} y={170} from="Andrés" text="perdón, se me pasó, ¿mañana?" w={330} />
        </>
      );
    }
    case 1: { // escribe un párrafo para sus amigas, lo borra, escribe otro
      const p1 = "Seguro estaba cansado, esta semana tuvo mucho trabajo y además su mamá…";
      const p2 = "Bueno, igual no es para tanto, ¿no?";
      const tA = 0.6, dA = p1.length / 30, tDel = tA + dA + 0.6, dDel = 0.9, tB = tDel + dDel + 0.4;
      let txt = typed(p1, lt, tA, 30);
      if (lt > tDel) txt = p1.slice(0, Math.max(0, p1.length - Math.floor((lt - tDel) / dDel * p1.length)));
      if (lt > tB) txt = typed(p2, lt, tB, 30);
      return (
        <>
          <Room t={t} cam={cam}><Closeup t={t} glow={1} look={[-7, 8]} mood="tired" tear={0.55 * seg(lt, 2, 3)} pose={{ x: 720, y: 520, s: 1.35, tilt: -3 }} /></Room>
          <div style={{ ...glass, position: "absolute", left: 1080, top: 200, width: 420, padding: "18px 22px", opacity: seg(lt, 0.2, 0.6) }}>
            <div style={{ fontFamily: SANS, fontSize: 15, letterSpacing: ".1em", opacity: 0.55, marginBottom: 8 }}>LAS DE SIEMPRE</div>
            <div style={{ fontFamily: SANS, fontSize: 24, lineHeight: 1.35, minHeight: 100, background: "rgba(201,130,142,0.18)", borderRadius: 14, padding: "12px 14px" }}>{txt}<Cursor t={t} on /></div>
          </div>
          <Words text="Escribe. Borra. Escribe otro." t={lt} start={tDel} x={100} y={110} size={64} width={620} gold={[1]} />
        </>
      );
    }
    case 2: { // Andrés no es malo… y aun así, estómago apretado
      const tags = ["Simpático", "La invita a comer", "Le presentó a dos amigos"];
      return (
        <>
          <Room t={t} cam={cam}>
            <ellipse cx="560" cy="300" rx="420" ry="320" fill="url(#amber)" opacity="0.45" />
            <ManBust t={t} x={560} y={470} s={1.05} smile={0.8} look={[4, 0]} />
          </Room>
          {tags.map((s, i) => (
            <div key={s} style={{ ...glass, position: "absolute", left: 960 + (i % 2) * 60, top: 150 + i * 92, padding: "12px 18px", fontFamily: SANS, fontSize: 24, opacity: seg(lt, 0.6 + i * 0.6, 1.1 + i * 0.6), transform: `translateY(${(1 - seg(lt, 0.6 + i * 0.6, 1.1 + i * 0.6)) * 16}px)` }}>
              <span style={{ color: C.gold, marginRight: 10 }}>✓</span>{s}
            </div>
          ))}
          <Words text="Y aun así, el estómago apretado." t={lt} start={dur * 0.55} x={960} y={480} size={46} width={560} italic gold={[4, 5]} />
        </>
      );
    }
    case 3: { // el audio de Caro, 4:12
      const prog = seg(lt, 2, dur, ) * 0.35;
      const bars = 42;
      return (
        <>
          <Svg>
            <Parallax depth={0.25} cam={cam}><WinZoom><NightWindow t={t} /></WinZoom></Parallax>
            <Parallax depth={0.6} cam={cam}><WinZoom><WindowSilhouette t={t} pulse={0.3} /></WinZoom></Parallax>
          </Svg>
          <div style={{ ...glass, position: "absolute", left: 110, top: 220, width: 560, padding: "18px 22px", opacity: seg(lt, 0.4, 0.9), background: "rgba(255,255,255,0.08)" }}>
            <div style={{ fontFamily: SANS, fontSize: 15, letterSpacing: ".1em", opacity: 0.55, marginBottom: 12 }}>CARO · AUDIO</div>
            <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
              <div style={{ width: 46, height: 46, borderRadius: 23, background: C.gold, color: C.ink, display: "grid", placeItems: "center", fontSize: 18 }}>▶</div>
              <div style={{ display: "flex", alignItems: "center", gap: 4, height: 50, flex: 1 }}>
                {Array.from({ length: bars }, (_, i) => {
                  const h = 8 + Math.abs(Math.sin(i * 1.7) * 30 + Math.sin(i * 0.6) * 10);
                  const on = i / bars < prog;
                  return <div key={i} style={{ width: 5, height: h * (on ? 0.8 + 0.2 * Math.sin(t * 12 + i) : 1), borderRadius: 3, background: on ? C.gold : "rgba(244,239,234,0.35)" }} />;
                })}
              </div>
              <div style={{ fontFamily: SANS, fontSize: 20, opacity: 0.7 }}>4:12</div>
            </div>
          </div>
          <Words text="«¿Estoy exagerando?»" t={lt} start={0.6} x={110} y={100} size={64} width={700} italic />
          <Words text="Al final te cuento qué le dijo." t={lt} start={dur - 4} x={114} y={420} size={30} font={SANS} color="rgba(244,239,234,0.75)" width={600} />
        </>
      );
    }
    case 4: { // la defensa que nadie pidió
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <Spheres t={t} items={[[300, 640, 40], [1320, 220, 34], [1250, 680, 52], [520, 220, 24]]} />
          </Atl>
          <Words text="¿Armaste la defensa de un hombre que ni te la pidió?" t={lt} start={0.2} x={200} y={300} size={70} width={1200} gold={[2, 3, 4]} stagger={0.07} />
          <Words text="Esta lista es para ti." t={lt} start={2.6} x={204} y={560} size={30} font={SANS} color="rgba(244,239,234,0.72)" />
        </>
      );
    }
    case 5: { // UNO. No tienes que convencerlo
      const m = seg(lt, 1, 2);
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <text x="420" y="720" textAnchor="middle" fontFamily={SERIF} fontSize="620" fill={C.gold} opacity={0.95 * seg(lt, 0, 0.6)} filter="url(#goldGlow)">1</text>
            <rect x="760" y="620" width="620" height="14" rx="7" fill={C.cream} opacity={0.12 * m} />
            <rect x="760" y="620" width={14} height="14" rx="7" fill={C.terra} opacity={m} />
          </Atl>
          <Words text="No tienes que convencerlo de que le importas." t={lt} start={0.3} x={760} y={300} size={58} width={720} />
          <div style={{ position: "absolute", left: 760, top: 650, fontFamily: SANS, fontSize: 16, letterSpacing: ".12em", color: "rgba(244,239,234,0.55)", opacity: m }}>CONVENCER · 0 %</div>
        </>
      );
    }
    case 6: { // sin campaña: indirectas, cronómetro
      const items = [["Historia con indirecta", 0.5], ["¿La vio? ¿La vio?", 1.6], ["Tardó 14 min en contestar", 2.8]] as const;
      return (
        <>
          <Room t={t} cam={cam}><OverShoulder t={t} crackP={0} crackPulse={0} /></Room>
          {items.map(([s, a], i) => {
            const p = seg(lt, a, a + 0.5), x = seg(lt, a + 0.8, a + 1.2);
            return (
              <div key={s} style={{ ...glass, position: "absolute", left: 1220, top: 120 + i * 120, width: 320, padding: "14px 18px", fontFamily: SANS, fontSize: 22, opacity: p * (1 - 0.45 * x), transform: `translateY(${(1 - p) * 16}px)` }}>
                <span style={{ position: "relative" }}>{s}<span style={{ position: "absolute", left: 0, top: "52%", height: 2, width: `${x * 100}%`, background: C.gold }} /></span>
              </div>
            );
          })}
          <Words text="Sin campaña." t={lt} start={0.4} x={90} y={90} size={78} width={600} gold={[1]} />
        </>
      );
    }
    case 7: { // Gottman: laboratorio del amor, 130 parejas, 6 años
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            {/* departamento-laboratorio en corte */}
            <rect x="860" y="250" width="560" height="380" rx="10" fill={C.indigo} opacity="0.5" />
            <rect x="880" y="270" width="520" height="340" rx="6" fill="#1A1D2B" />
            <rect x="900" y="520" width="200" height="70" rx="10" fill={C.rose} opacity="0.5" />
            <ellipse cx="960" cy="500" rx="22" ry="26" fill={C.knit} /><ellipse cx="1040" cy="500" rx="22" ry="26" fill="#2E3550" />
            <circle cx="960" cy="462" r="18" fill={C.skin} /><circle cx="1040" cy="462" r="18" fill={C.skin} />
            <rect x="1240" y="300" width="110" height="90" rx="6" fill={C.indigo} />
            <path d="M1300,320 C1330,330 1336,356 1316,366 C1300,360 1290,340 1300,320 Z" fill={C.cream} opacity="0.5" />
            {[[900, 284], [1376, 284]].map(([cx, cy], i) => (
              <g key={i}><rect x={cx - 14} y={cy - 8} width="28" height="18" rx="4" fill={C.cream} opacity="0.55" /><circle cx={cx} cy={cy + 1} r="5" fill={C.terra} opacity={0.5 + 0.5 * Math.sin(t * 4 + i)} /></g>
            ))}
            {Array.from({ length: 130 }, (_, i) => (
              <circle key={i} cx={160 + (i % 13) * 40} cy={520 + Math.floor(i / 13) * 28} r="6" fill={C.cream} opacity={0.6 * seg(lt, 1 + i * 0.012, 1.3 + i * 0.012)} />
            ))}
          </Atl>
          <Words text="John Gottman" t={lt} start={0.3} x={150} y={90} size={70} width={700} />
          <Words text="130 parejas de recién casados · 6 años" t={lt} start={1} x={154} y={190} size={26} font={SANS} color="rgba(244,239,234,0.7)" width={700} />
          <Card t={lt} start={dur - 4.4} x={1180} y={180} from="Ella" text="¡Mira ese pájaro!" w={250} reply />
        </>
      );
    }
    case 8: { // 86 % vs 33 %
      const a = seg(lt, 5.3, 6.6), b = seg(lt, 6.8, 8), q = seg(lt, 0.6, 1.2) * (1 - seg(lt, 4.9, 5.4));
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <rect x="560" y={760 - 520 * 0.86 * a} width="180" height={520 * 0.86 * a} rx="14" fill={C.gold} filter="url(#goldGlow)" opacity={0.85 + 0.15 * pulse} />
            <rect x="860" y={760 - 520 * 0.33 * b} width="180" height={520 * 0.33 * b} rx="14" fill={C.indigo} />
            <rect x="500" y="760" width="600" height="2" fill={C.cream} opacity="0.25" />
          </Atl>
          <div style={{ position: "absolute", left: 560, top: 215, width: 180, textAlign: "center", fontFamily: SERIF, fontSize: 64, color: C.cream, opacity: a }}>{Math.round(86 * a)}%</div>
          <div style={{ position: "absolute", left: 860, top: 560, width: 180, textAlign: "center", fontFamily: SERIF, fontSize: 64, color: C.cream, opacity: b }}>{Math.round(33 * b)}%</div>
          <div style={{ position: "absolute", left: 540, top: 780, width: 220, textAlign: "center", fontFamily: SANS, fontSize: 20, color: "rgba(244,239,234,0.7)" }}>siguen juntas</div>
          <div style={{ position: "absolute", left: 840, top: 780, width: 220, textAlign: "center", fontFamily: SANS, fontSize: 20, color: "rgba(244,239,234,0.7)" }}>se divorciaron</div>
          <Words text="Responder a los pequeños llamados." t={lt} start={0.2} x={110} y={80} size={52} width={900} />
          <div style={{ position: "absolute", left: 500, top: 330, width: 600, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 92, color: C.gold, opacity: q }}>¿Cuántas veces?</div>
        </>
      );
    }
    case 9: { // la entrevista del jueves
      return (
        <>
          <Room t={t} cam={cam}><ellipse cx="1350" cy="160" rx="460" ry="340" fill="url(#amber)" opacity="0.5" /><Closeup t={t} glow={0.2} rim="rimWarm" mood="surprised" look={[6, -2]} pose={{ x: 620, y: 500, s: 1.05, flip: true, tilt: 4 }} /></Room>
          <Card t={lt} start={0.4} x={1150} y={160} from="Él · 19:02" text="¿Cómo te fue en la entrevista?" w={340} />
          <div style={{ ...glass, position: "absolute", left: 1240, top: 330, width: 170, padding: "12px 14px", fontFamily: SANS, textAlign: "center", opacity: seg(lt, 1.6, 2.1) }}>
            <div style={{ fontSize: 14, letterSpacing: ".12em", opacity: 0.6 }}>JUEVES</div>
            <div style={{ fontFamily: SERIF, fontSize: 56, color: C.gold, textShadow: `0 0 20px ${C.gold}88` }}>12</div>
          </div>
          <Words text="Nadie se lo recordó." t={lt} start={dur - 2.6} x={100} y={110} size={64} width={600} gold={[2, 3]} />
        </>
      );
    }
    case 10: { // Shelly Gable 2004: cuando cuentas algo bueno
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}><Spheres t={t} items={[[1400, 700, 30]]} /></Atl>
          <Words text="Shelly Gable · 2004" t={lt} start={0.3} x={110} y={80} size={56} width={700} />
          <Words text="¿Qué pasa cuando cuentas algo bueno?" t={lt} start={1.4} x={114} y={170} size={28} font={SANS} color="rgba(244,239,234,0.72)" width={800} />
          <Card t={lt} start={2.6} x={560} y={330} from="Tú" text="¡Me dieron el puesto!" w={330} reply />
        </>
      );
    }
    case 11: { // reacciones: entusiasmo vs «qué bien»
      return (
        <>
          <Atl t={t} lt={lt} cam={cam}>
            <path d={`M220,760 L${220 + 1160 * seg(lt, 1.5, 4)},760 L${220 + 1160 * seg(lt, 1.5, 4)},${760 - 300 * seg(lt, 1.5, 4)} Z`} fill={C.gold} opacity="0.18" />
          </Atl>
          <Card t={lt} start={0.2} x={150} y={150} from="Respuesta A" text="¡¿En serio?! Cuéntame todo, ¿cómo fue?" w={420} reply />
          <Card t={lt} start={0.9} x={900} y={150} from="Respuesta B" text="qué bien. Oye, hoy en el trabajo…" w={420} />
          <div style={{ position: "absolute", left: 900, top: 150, width: 420, height: 110, borderRadius: 18, background: "rgba(18,20,29,0.5)", opacity: seg(lt, 2, 2.6) }} />
          <Words text="Más contentas. Y les iba mejor con el tiempo." t={lt} start={2.2} x={150} y={420} size={56} width={1100} gold={[0, 1]} />
        </>
      );
    }
    case 12: { // haz la prueba
      return (
        <>
          <Duo t={t} cam={cam} her={{ mood: "soft", look: [8, -1] }} him={{ smile: 0.85 + 0.1 * Math.sin(t * 2), look: [-8, 1] }} thread={seg(lt, 2, 3) * 0.8} />
          <Words text="Haz la prueba." t={lt} start={0.2} x={100} y={100} size={76} width={600} gold={[2]} />
          <Label x={104} y={260} p={seg(lt, 1.8, 2.3)} kicker="A" text="¿Te pregunta cómo fue?" w={380} />
          <Label x={104} y={380} p={seg(lt, 3, 3.5)} kicker="B" text="«Qué bien» y te cuenta lo suyo" w={380} />
        </>
      );
    }
    default: { // 13 · energía para sostener algo que debería sostenerse solo
      const lvl = 0.85 - 0.6 * seg(lt, 1.6, dur - 0.6);
      return (
        <>
          <Room t={t} cam={cam} fg={false}><Closeup t={t} glow={0.6} mood="tired" tear={0.5} mug pose={{ x: 920, y: 520, s: 1.05 }} /></Room>
          <div style={{ position: "absolute", left: 120, top: 330, width: 300, height: 120, borderRadius: 22, ...glass, padding: 10, boxSizing: "border-box" }}>
            <div style={{ width: `${lvl * 100}%`, height: "100%", borderRadius: 14, background: lvl > 0.45 ? C.gold : C.terra, boxShadow: `0 0 24px ${lvl > 0.45 ? C.gold : C.terra}88` }} />
          </div>
          <div style={{ position: "absolute", left: 430, top: 365, width: 16, height: 50, borderRadius: 6, background: "rgba(255,255,255,0.12)" }} />
          <div style={{ position: "absolute", left: 120, top: 470, fontFamily: SANS, fontSize: 18, letterSpacing: ".12em", color: "rgba(244,239,234,0.6)" }}>ENERGÍA · {Math.round(lvl * 100)} %</div>
          <Words text="Parece poca cosa." t={lt} start={0.2} x={100} y={100} size={70} width={700} />
          <Words text="Haz la cuenta." t={lt} start={2} x={104} y={200} size={34} font={SANS} color="rgba(244,239,234,0.75)" />
        </>
      );
    }
  }
}

export const EllaEp1Part2: React.FC<{ noAudio?: boolean }> = ({ noAudio }) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = T0 + frame / fps; // tiempo absoluto del episodio (sincroniza con voice.mp3)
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
