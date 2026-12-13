// Ella Elige · EP1 · partes 5–8: SEÑAL 4, SEÑAL 5, LO INCÓMODO + ESTA SEMANA, VALE + RESUMEN.
import React from "react";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import { Label, Svg, arc, ring } from "./Ep1HookNocturnal";
import { Rooftop, ProfileHead, Things, PhoneHero, Desk, SalsaShoes } from "./Ep1Bg";
import { Atl, BeatFn, BigNum, Chip, Duo, HBar, Kicker, Room, Win, makePart } from "./Ep1Shell";

const N: any = Lib;
const { C, SERIF, SANS, Parallax, Closeup, OverShoulder, Atlas, Spheres, ManBust, Words, Card, glass, seg, clamp, crack, capsule } = N;
const pulseOf = (t: number) => 0.6 + 0.4 * Math.sin(t * 2.4);

/* ═════════ PARTE 5 · SEÑAL 4: sigues siendo tú ═════════ */
const beats5: BeatFn = ({ k, t, lt, dur, cam }) => {
  const pulse = pulseOf(t);
  switch (k) {
    case 0:
      return (<><Atl t={t} lt={lt} cam={cam}><BigNum n="4" lt={lt} /></Atl>
        <Words text="Al lado de él sigues siendo tú." t={lt} start={1.6} x={760} y={300} size={58} width={720} gold={[5, 6]} />
        <Words text="Incluso un poco más." t={lt} start={dur - 2} x={764} y={470} size={34} italic width={700} /></>);
    case 1:
      return (<><Room t={t} cam={cam}><Closeup t={t} glow={0.3} mood="thinking" pose={{ x: 900, y: 520, s: 1.15, tilt: 6 }} /></Room>
        <Words text="Haz memoria." t={lt} start={0.2} x={100} y={110} size={72} width={600} />
        <Words text="¿Qué hacías los domingos?" t={lt} start={1.4} x={104} y={220} size={44} italic width={600} gold={[2, 3]} /></>);
    case 2: {
      const things = ["La clase de salsa", "Caro", "Tus dibujos", "Tus domingos"];
      const fade = things.map((_, i) => seg(lt, 2.4 + i * 2.2, 3.4 + i * 2.2));
      return (<><Svg><Parallax depth={0.2} cam={cam}><Desk t={t} /></Parallax><Parallax depth={0.6} cam={cam}><Things t={t} fade={fade} y={500} /></Parallax></Svg>
        {things.map((s, i) => <div key={s} style={{ position: "absolute", left: 280 + i * 350 - 150, top: 700, width: 300, textAlign: "center", fontFamily: SANS, fontSize: 26, color: C.cream, opacity: 1 - 0.7 * fade[i], textDecoration: fade[i] > 0.6 ? "line-through" : "none" }}>{s}</div>)}
        <Words text="Sin una sola pelea." t={lt} start={0.6} x={170} y={90} size={58} width={900} /></>);
    }
    case 3:
      return (<><Duo t={t} cam={cam} her={{ mood: "tired", look: [8, 2], tear: 0.5 }} him={{ smile: 0.7, look: [2, 0] }} herOp={1 - 0.6 * seg(lt, 1, dur - 1)} />
        <Words text="Una casa que no es tuya." t={lt} start={0.4} x={110} y={90} size={52} width={700} />
        <Words text="Y ya no te acuerdas de qué te gustaba." t={lt} start={dur - 3.2} x={110} y={720} size={44} italic width={1200} gold={[6, 7, 8]} /></>);
    case 4: {
      const g = seg(lt, 3, dur - 1);
      return (<><Atl t={t} lt={lt} cam={cam}>
          <circle cx="680" cy="470" r={130 + 90 * g} fill={C.gold} opacity="0.22" filter="url(#goldGlow)" />
          <circle cx="680" cy="470" r={130 + 90 * g} fill={C.gold} opacity="0.28" />
          <circle cx="940" cy="470" r="140" fill={C.indigo} opacity="0.7" />
        </Atl>
        <div style={{ position: "absolute", left: 600 - 60 * g, top: 450, width: 160, textAlign: "center", fontFamily: SERIF, fontSize: 40, color: C.cream }}>yo</div>
        <div style={{ position: "absolute", left: 960, top: 450, width: 120, textAlign: "center", fontFamily: SERIF, fontSize: 40, color: "rgba(244,239,234,0.7)" }}>él</div>
        <Words text="Arthur Aron · autoexpansión" t={lt} start={0.3} x={110} y={80} size={52} width={900} />
        <Words text="En una buena relación tu mundo se agranda." t={lt} start={dur - 4} x={114} y={770} size={34} italic width={1100} gold={[6, 7]} /></>);
    }
    case 5: {
      const r = seg(lt, 0.8, dur - 1);
      return (<><Atl t={t} lt={lt} cam={cam}>
          <mask id="marble"><rect x="0" y="0" width="1600" height="900" fill="#fff" /><path d="M560,920 C560,720 640,600 724,572 L762,556 C760,520 756,500 752,470 C700,446 676,390 676,320 C676,220 732,160 800,160 C868,160 924,220 924,320 C924,390 900,446 848,470 C844,500 840,520 838,556 L876,572 C960,600 1040,720 1040,920 Z" fill="#000" opacity={r} /></mask>
          <defs><filter id="stone" colorInterpolationFilters="sRGB"><feColorMatrix type="matrix" values="0.25 0.45 0.1 0 0.28  0.25 0.45 0.1 0 0.26  0.25 0.45 0.1 0 0.27  0 0 0 1 0" /></filter></defs>
          <rect x="560" y="140" width="480" height="760" rx="10" fill="#2A2533" />
          <Closeup t={t} glow={0.1} rim="rimWarm" mood="soft" pose={{ x: 800, y: 480, s: 0.88 }} />
          <g filter="url(#stone)" opacity={1 - r}><Closeup t={0} glow={0} rim="rimWarm" mood="calm" pose={{ x: 800, y: 480, s: 0.88 }} /></g>
          <path d="M540,300 L620,330 L600,380 M1000,500 L1060,520" fill="none" />
          <g filter="url(#goldGlow)" opacity={r * (0.6 + 0.4 * pulse)}><path d={crack([[560, 260], [620, 300], [600, 360], [660, 400]], 3)} fill={C.gold} /></g>
        </Atl>
        <Words text="El efecto Miguel Ángel" t={lt} start={0.6} x={110} y={80} size={56} width={800} gold={[2, 3]} />
        <Words text="Drigotas y Rusbult · 1999" t={lt} start={2.4} x={114} y={170} size={24} font={SANS} color="rgba(244,239,234,0.65)" width={600} /></>);
    }
    case 6:
      return (<><Svg><Parallax depth={0.3} cam={cam}><Rooftop t={t} cx={800} /></Parallax></Svg>
        <Label x={150} y={360} p={seg(lt, 1, 1.5)} kicker="SE SENTÍAN ASÍ" text="Más contentas" w={300} />
        <Label x={1150} y={360} p={seg(lt, 3, 3.5)} kicker="Y ADEMÁS" text="Más probable seguir juntos" w={300} /></>);
    case 7: {
      const wob = Math.sin(t * 5) * 7;
      return (<><Room t={t} cam={cam} warm>
          <g transform={`rotate(${wob} 600 900) translate(${Math.sin(t * 2.5) * 20} ${Math.abs(Math.sin(t * 5)) * -10})`}><ManBust t={t} x={600} y={500} s={1} smile={1} /></g>
          {[0, 1, 2].map((i) => <text key={i} x={850 + i * 60} y={260 - ((t * 60 + i * 50) % 160)} fontFamily={SERIF} fontSize="54" fill={C.gold} opacity={0.6 * (1 - ((t * 60 + i * 50) % 160) / 160)}>♪</text>)}
        </Room>
        <Chip x={1060} y={160} w={360} p={seg(lt, 0.4, 0.9)}><Kicker>CLASE DE SALSA · MARTES 20:00</Kicker>Él vino a verte.</Chip>
        <Words text="Aunque baile como refrigerador." t={lt} start={2} x={1060} y={360} size={44} italic width={480} gold={[3]} />
        <Chip x={1060} y={560} w={360} p={seg(lt, dur - 3, dur - 2.5)}><Kicker>A CARO</Kicker>«¿Y cómo te fue en el trabajo?»</Chip></>);
    }
    case 8:
      return (<><Room t={t} cam={cam}><g opacity={1 - 0.7 * seg(lt, 1, dur)}><Closeup t={t} glow={0.5} mood="tired" tear={0.8} look={[-4, 4]} pose={{ x: 1120, y: 520, s: 1.05, tilt: -3 }} /></g></Room>
        <Words text="No hace ruido." t={lt} start={0.4} x={100} y={100} size={72} width={700} />
        <Words text="Vas desapareciendo de a poquito y nadie grita." t={lt} start={2.2} x={104} y={220} size={32} font={SANS} color="rgba(244,239,234,0.75)" width={640} /></>);
    default:
      return (<><Svg><Parallax depth={0.2} cam={cam}><Desk t={t} /></Parallax><Parallax depth={0.6} cam={cam}><PhoneHero t={t} x={1140} y={460} rot={-7} s={0.95} msgs={{ title: "Notas", list: [{ text: "1. ¿Qué dejé de hacer?", p: seg(lt, 1.2, 1.7) }, { text: "2. ¿Me lo pidió?", p: seg(lt, 4, 4.5) }] }} typing={false} /></Parallax></Svg>
        <Words text="Prueba de dos preguntas" t={lt} start={0.2} x={100} y={90} size={56} width={760} />
        <Label x={104} y={230} p={seg(lt, 1.2, 1.7)} kicker="UNO" text="¿Qué dejaste de hacer desde que estás con él?" w={460} />
        <Label x={104} y={380} p={seg(lt, 4, 4.5)} kicker="DOS" text="¿Te lo pidió, o lo dejaste tú para no tener problemas?" w={460} /></>);
  }
};

/* ═════════ PARTE 6 · SEÑAL 5: la relación avanza ═════════ */
const beats6: BeatFn = ({ k, t, lt, dur, cam }) => {
  const pulse = pulseOf(t);
  switch (k) {
    case 0:
      return (<><Atl t={t} lt={lt} cam={cam}><BigNum n="5" lt={lt} /></Atl>
        <Words text="La relación avanza." t={lt} start={0.6} x={760} y={340} size={66} width={720} gold={[2]} /></>);
    case 1: {
      const steps = [["8 MESES", "Conociste a su mamá"], ["1 AÑO", "Hablan de ahorrar juntos"], ["2 AÑOS", "¿Navidad dónde?"]];
      return (<><Atl t={t} lt={lt} cam={cam}>
          {steps.map((_, i) => <rect key={i} x={260 + i * 380} y={640 - i * 150} width="360" height="14" rx="7" fill={C.cream} opacity={0.15 * seg(lt, 0.4 + i * 2.5, 1 + i * 2.5)} />)}
          {Array.from({ length: 30 }, (_, i) => { const u = i / 29; return <circle key={i} cx={300 + u * 1000} cy={620 - u * 320} r="3" fill={C.gold} opacity={seg(lt, u * 8, u * 8 + 0.4) * 0.8} />; })}
        </Atl>
        {steps.map(([a, b], i) => <Chip key={a} x={270 + i * 380} y={520 - i * 150} w={330} p={seg(lt, 0.6 + i * 2.5, 1.1 + i * 2.5)}><Kicker>{a}</Kicker>{b}</Chip>)}
        <Words text="No todo al mismo ritmo. Pero se mueve." t={lt} start={dur - 3} x={110} y={90} size={48} width={1000} gold={[6, 7]} /></>);
    }
    case 2:
      return (<><Atl t={t} lt={lt} cam={cam}><g /></Atl>
        <Chip x={520} y={330} w={560} p={seg(lt, 0.3, 0.8)} style={{ background: "rgba(201,214,255,0.10)", border: "1px solid rgba(201,214,255,0.35)", textAlign: "center" }}>
          <Kicker>SITUATIONSHIP · DÍA 412</Kicker><div style={{ fontFamily: SERIF, fontSize: 40 }}>«Nos estamos conociendo»</div>
        </Chip>
        <Words text="Congelado." t={lt} start={0.6} x={520} y={150} size={72} width={600} />
        <Words text="Y si preguntas, la que presiona eres tú." t={lt} start={dur - 3.4} x={520} y={600} size={36} italic width={800} gold={[6, 7]} /></>);
    case 3: {
      const slide = seg(lt, 1.5, 5), lift = seg(lt, dur - 4, dur - 1.5);
      return (<><Atl t={t} lt={lt} cam={cam}>
          <path d="M200,520 L700,760 L700,780 L200,540 Z" fill={C.indigo} />
          <g transform={`translate(${220 + slide * 400} ${440 + slide * 190}) rotate(25)`}><rect x="0" y="0" width="110" height="80" rx="8" fill="#8A6A55" /><rect x="0" y="34" width="110" height="10" fill="#6E5242" /></g>
          <g transform={`translate(1060 ${640 - lift * 160})`}><rect x="0" y="0" width="140" height="100" rx="8" fill="#8A6A55" /><rect x="0" y="44" width="140" height="12" fill="#6E5242" />
            <ellipse cx="-6" cy="60" rx="22" ry="16" fill={C.skin} /><ellipse cx="146" cy="60" rx="22" ry="16" fill="#A8716A" /></g>
        </Atl>
        <Words text="Scott Stanley · Universidad de Denver" t={lt} start={0.3} x={110} y={80} size={44} width={1100} />
        <div style={{ position: "absolute", left: 300, top: 800, fontFamily: SANS, fontSize: 24, letterSpacing: ".1em", color: "rgba(244,239,234,0.6)" }}>SE DESLIZAN</div>
        <div style={{ position: "absolute", left: 1040, top: 800, fontFamily: SANS, fontSize: 24, letterSpacing: ".1em", color: C.gold }}>DECIDEN</div></>);
    }
    case 4:
      return (<><Atl t={t} lt={lt} cam={cam}><g /></Atl>
        <Words text="¿Quién tuvo más problemas después?" t={lt} start={0.2} x={220} y={110} size={52} width={1100} />
        <HBar x={220} y={360} w={820} p={0.78 * seg(lt, 0.8, 2.4)} color={C.terra} label="Se deslizaron a vivir juntos" />
        <HBar x={220} y={560} w={820} p={0.4 * seg(lt, 1.6, 3.2)} color={C.gold} label="Lo decidieron" />
        <div style={{ position: "absolute", left: 220, top: 660, fontFamily: SANS, fontSize: 16, color: "rgba(244,239,234,0.45)" }}>Ilustrativo · Rhoades, Stanley y Markman, 2009</div></>);
    case 5: {
      const yrs = [1938, 1960, 1980, 2000, 2024];
      return (<><Atl t={t} lt={lt} cam={cam}>
          <rect x="200" y="560" width="1200" height="2" fill={C.cream} opacity="0.25" />
          {yrs.map((y, i) => <g key={y} opacity={seg(lt, 0.4 + i * 0.4, 0.9 + i * 0.4)}><rect x={200 + i * 290} y={440 - i * 8} width="120" height={110 + i * 8} rx="8" fill={i === 4 ? C.gold : C.indigo} opacity={i === 4 ? 0.8 : 0.7} /><circle cx={260 + i * 290} cy="561" r="6" fill={C.gold} /></g>)}
        </Atl>
        {yrs.map((y, i) => <div key={y} style={{ position: "absolute", left: 200 + i * 290, top: 590, width: 120, textAlign: "center", fontFamily: SERIF, fontSize: 32, color: C.cream, opacity: seg(lt, 0.4 + i * 0.4, 0.9 + i * 0.4) }}>{y}</div>)}
        <Words text="Harvard · Robert Waldinger" t={lt} start={0.3} x={200} y={90} size={52} width={900} />
        <Chip x={200} y={700} w={760} p={seg(lt, dur - 5, dur - 4.4)} gold>Pareja feliz a los 50 → mejor salud a los 80. Mejor predictor que el colesterol.</Chip></>);
    }
    case 6:
      return (<><Room t={t} cam={cam} warm><Closeup t={t} glow={0.1} rim="rimWarm" mood="neutral" tear={0.6} look={[-4, 0]} pose={{ x: 1000, y: 500, s: 1.15, tilt: -3 }} /></Room>
        <Words text="No estás exagerando." t={lt} start={0.3} x={100} y={120} size={74} width={700} gold={[2]} /></>);
    default:
      return (<><Atl t={t} lt={lt} cam={cam}><g /></Atl>
        <Words text="Preguntar después de un año qué son es una pregunta normal." t={lt} start={0.1} x={150} y={250} size={92} width={1300} stagger={0.06} gold={[9, 10]} /></>);
  }
};

/* ═════════ PARTE 7 · LO INCÓMODO + ESTA SEMANA ═════════ */
const WEEK = ["Cuenta: ¿cuántas veces explicaste y cuántas preguntó él primero?", "Cuéntale algo bueno y mira qué hace con eso.", "Recupera una cosa de antes. Una sola.", "Haz la pregunta que vienes posponiendo. En persona."];
const beats7: BeatFn = ({ k, t, lt, dur, cam }) => {
  const pulse = pulseOf(t);
  switch (k) {
    case 0: {
      const items = ["Tranquila", "Tu vida", "Tus amigas", "Tus planes"];
      return (<><Room t={t} cam={cam}><g transform={`translate(${seg(lt, 2.4, dur) * 500} 0)`} opacity={1 - seg(lt, 2.4, dur)}><ManBust t={t} x={1150} y={520} s={0.9} smile={0} rim="rimColdBack" /></g></Room>
        <Words text="Ahora lo incómodo." t={lt} start={0.2} x={100} y={90} size={66} width={700} />
        {items.map((s, i) => <Chip key={s} x={100} y={240 + i * 86} w={330} p={seg(lt, 0.6 + i * 0.3, 1.1 + i * 0.3)}><span style={{ color: C.gold, marginRight: 10 }}>✓</span>{s}</Chip>)}
        <Words text="Y aun así, puede no elegirte." t={lt} start={dur - 2.4} x={100} y={620} size={40} italic width={700} gold={[3, 4]} /></>);
    }
    case 1: {
      const g = seg(lt, 3, 4.5);
      return (<><Atl t={t} lt={lt} cam={cam}><ProfileHead t={t} x={760} y={410} s={0.9} spotP={0} />
          <circle cx="800" cy="300" r={60 + 12 * pulse} fill={C.terra} opacity={0.5 * g} filter="url(#soft)" />
          <circle cx="800" cy="300" r="14" fill={C.terra} opacity={g} filter="url(#goldGlow)" /></Atl>
        <Words text="Naomi Eisenberger · 2003" t={lt} start={0.3} x={110} y={70} size={52} width={800} />
        <Label x={150} y={320} p={seg(lt, 2, 2.5)} kicker="RECHAZO SOCIAL" text="Se enciende…" w={280} />
        <Label x={1160} y={320} p={seg(lt, 4.5, 5)} kicker="DOLOR FÍSICO" text="…la misma zona" w={280} /></>);
    }
    case 2: {
      const days = Math.floor(21 * seg(lt, 3, dur - 2));
      return (<><Atl t={t} lt={lt} cam={cam}>
          <rect x="260" y="330" width="300" height="200" rx="22" fill={C.cream} opacity="0.85" />
          <rect x="260" y="330" width="300" height="50" rx="22" fill={C.terra} />
          {Array.from({ length: 6 }, (_, i) => <ellipse key={i} cx={320 + (i % 3) * 90} cy={420 + Math.floor(i / 3) * 60} rx="30" ry="16" fill="#D8D2D6" />)}
          {Array.from({ length: 21 }, (_, i) => <rect key={i} x={800 + (i % 7) * 80} y={330 + Math.floor(i / 7) * 80} width="64" height="64" rx="12" fill={i < days ? C.gold : C.cream} opacity={i < days ? 0.75 : 0.08} />)}
        </Atl>
        <Words text="Paracetamol, tres semanas." t={lt} start={0.6} x={110} y={90} size={56} width={1000} />
        <Words text="Nathan DeWall · Kentucky · 2010" t={lt} start={1.6} x={114} y={180} size={24} font={SANS} color="rgba(244,239,234,0.65)" width={700} />
        <Words text="Menos dolor por los rechazos de todos los días." t={lt} start={dur - 3.6} x={110} y={640} size={38} italic width={1200} gold={[1]} /></>);
    }
    case 3:
      return (<><Room t={t} cam={cam} warm><Closeup t={t} glow={0.1} rim="rimWarm" mood="soft" tear={1} pose={{ x: 600, y: 520, s: 1.1, flip: true }} /></Room>
        <Words text="Ese dolor es real." t={lt} start={2.4} x={960} y={200} size={64} width={600} gold={[2, 3]} />
        <Words text="Ojo: no es una receta." t={lt} start={dur - 1.8} x={964} y={320} size={40} italic width={560} /></>);
    case 4:
      return (<><Win t={t} cam={cam} pulse={0.9} />
        <Words text="A veces no te quiere y ya." t={lt} start={1.6} x={100} y={100} size={62} width={760} />
        <Words text="No te faltó nada." t={lt} start={dur - 2} x={104} y={260} size={44} italic width={700} gold={[2, 3]} /></>);
    case 5:
      return (<><Room t={t} cam={cam} warm><Closeup t={t} glow={0.1} rim="rimWarm" mood="neutral" look={[-3, 0]} pose={{ x: 1060, y: 500, s: 1.1 }} /></Room>
        <Words text="Lo que sí decides tú:" t={lt} start={0.2} x={100} y={110} size={56} width={700} />
        <Words text="cuánto tiempo te quedas esperando." t={lt} start={1.6} x={104} y={210} size={56} italic width={700} gold={[0, 1]} /></>);
    default: { // 6..10 · esta semana
      const active = k - 7;
      const BG = [
        <Room key="w" t={t} cam={cam} warm><Closeup t={t} glow={0.1} rim="rimWarm" mood="neutral" look={[-6, 2]} pose={{ x: 1180, y: 560, s: 0.95, tilt: -2 }} /></Room>,
        <Atl key="a" t={t} lt={lt} cam={cam}><g /></Atl>,
        <Room key="b" t={t} cam={cam} warm><Closeup t={t} glow={0.1} rim="rimWarm" mood="soft" pose={{ x: 1180, y: 520, s: 1.05 }} /></Room>,
        <Svg key="c"><Parallax depth={0.2} cam={cam}><Desk t={t} /></Parallax><Parallax depth={0.6} cam={cam}><g transform="translate(700 90) scale(0.6)"><Things t={t} fade={[1 - seg(lt, 1, 2.5), 1, 1, 1]} glow={[seg(lt, 1, 2.5), 0, 0, 0]} /></g></Parallax></Svg>,
        <Svg key="d"><Parallax depth={0.3} cam={cam}><Rooftop t={t} cx={1120} /></Parallax></Svg>,
      ];
      return (<>{BG[k - 6]}
        <div style={{ ...glass, position: "absolute", left: 100, top: 120, width: 640, padding: "24px 28px", fontFamily: SANS, opacity: k === 6 ? seg(lt, 0.2, 0.7) : 1 }}>
          <div style={{ fontFamily: SERIF, fontSize: 44, marginBottom: 18 }}>Esta semana</div>
          {WEEK.map((s, i) => {
            const on = i === active, done = i < active;
            return (
              <div key={i} style={{ display: "flex", gap: 16, alignItems: "flex-start", margin: "14px 0", opacity: k === 6 ? seg(lt, 1 + i * 0.4, 1.4 + i * 0.4) : on ? 1 : done ? 0.75 : 0.4 }}>
                <div style={{ width: 30, height: 30, borderRadius: 8, flexShrink: 0, marginTop: 2, background: done || (on && lt > 1.2) ? C.gold : "rgba(255,255,255,0.08)", boxShadow: on ? `0 0 18px ${C.gold}88` : "none", color: C.ink, display: "grid", placeItems: "center", fontSize: 18 }}>{done || (on && lt > 1.2) ? "✓" : ""}</div>
                <div style={{ fontSize: on ? 26 : 22, lineHeight: 1.3, color: on ? C.cream : "rgba(244,239,234,0.8)" }}>{s}</div>
              </div>
            );
          })}
        </div></>);
    }
  }
};

/* ═════════ PARTE 8 · VALE + RESUMEN ═════════ */
const FIVE = ["No tienes que convencerlo", "No tienes que adivinar", "Decide contando contigo", "Sigues siendo tú", "La relación avanza"];
const beats8: BeatFn = ({ k, t, lt, dur, cam }) => {
  const pulse = pulseOf(t);
  switch (k) {
    case 0:
      return (<><Room t={t} cam={cam}><Closeup t={t} glow={0.9} mood="surprised" tear={seg(lt, 3, 4.5) * 0.7} look={[-7, 7]} pose={{ x: 1150, y: 520, s: 1.15, tilt: -4 }} /></Room>
        <Chip x={100} y={100} w={430} p={seg(lt, 0.2, 0.6)}><Kicker>CARO · AUDIO · 4:12</Kicker><div style={{ height: 6, borderRadius: 3, background: `linear-gradient(90deg, ${C.gold} ${seg(lt, 0.5, dur) * 100}%, rgba(255,255,255,0.15) 0)` }} /></Chip>
        <Words text="«¿Cuándo fue la última vez que estuviste tranquila con él?»" t={lt} start={2.4} x={100} y={260} size={50} italic width={760} gold={[7]} /></>);
    case 1: {
      const off = seg(lt, dur - 1.4, dur - 0.2);
      return (<><Room t={t} cam={cam}><OverShoulder t={t} crackP={0} crackPulse={0} /></Room>
        <Card t={lt} start={0.2} x={1220} y={90} from="Andrés · 23:40" text="perdón, se me pasó, ¿mañana?" w={330} />
        <Card t={lt} start={1.6} x={1300} y={250} from="Vale · 23:41" text="Ok" w={160} reply />
        <Words text="Ella sí se dio cuenta." t={lt} start={dur - 3} x={90} y={90} size={64} width={700} gold={[1]} />
        <div style={{ position: "absolute", inset: 0, background: C.ink, opacity: off * 0.85 }} /></>);
    }
    case 2:
      return (<><Room t={t} cam={cam} warm><g transform={`rotate(${Math.sin(t * 1.4) * 3} 620 900)`}><ManBust t={t} x={620} y={500} s={1} smile={0.2} look={[5, 0]} /></g></Room>
        <Chip x={1000} y={120} w={300} p={seg(lt, 0.3, 0.7)}><Kicker>DOS SEMANAS DESPUÉS</Kicker>«¿Qué somos?»</Chip>
        <Card t={lt} start={2.4} x={1000} y={280} from="Andrés" text="No me gustan las etiquetas." w={380} />
        <Card t={lt} start={dur - 2.6} x={1080} y={440} from="Vale" text="A mí sí." w={220} reply /></>);
    case 3:
      return (<><Svg><Parallax depth={0.2} cam={cam}><Desk t={t} /></Parallax><Parallax depth={0.6} cam={cam}>
          <ellipse cx="1120" cy="520" rx="320" ry="300" fill={C.gold} opacity={0.22 * seg(lt, 1, 3)} filter="url(#soft)" />
          <g transform={`translate(1120 520) scale(1.9) rotate(${-10 + Math.sin(t) * 2})`}><SalsaShoes /></g>
          <g opacity={seg(lt, 2.4, 4)}>{[0, 1, 2].map((i) => <text key={i} x={1250 + i * 60} y={300 - ((t * 50 + i * 50) % 150)} fontFamily={SERIF} fontSize="48" fill={C.gold} opacity={0.7 * (1 - ((t * 50 + i * 50) % 150) / 150)}>♪</text>)}</g>
        </Parallax></Svg>
        <Words text="Todavía no terminó." t={lt} start={0.3} x={100} y={100} size={60} width={700} />
        <Words text="Vale volvió a la clase de salsa." t={lt} start={dur - 3} x={104} y={220} size={48} italic width={700} gold={[4, 5, 6]} /></>);
    case 4:
      return (<><Atl t={t} lt={lt} cam={cam}><g /></Atl>
        <div style={{ ...glass, position: "absolute", left: 400, top: 120, width: 800, padding: "30px 38px", fontFamily: SANS }}>
          <div style={{ fontSize: 15, letterSpacing: ".14em", opacity: 0.6, marginBottom: 8 }}>CAPTURA ESTO</div>
          <div style={{ fontFamily: SERIF, fontSize: 46, marginBottom: 14 }}>Cuando es para ti</div>
          {FIVE.map((s, i) => (
            <div key={s} style={{ display: "flex", gap: 18, alignItems: "baseline", margin: "12px 0", opacity: seg(lt, 0.8 + i * 1.4, 1.2 + i * 1.4) }}>
              <span style={{ fontFamily: SERIF, fontSize: 40, color: C.gold, width: 30 }}>{i + 1}</span><span style={{ fontSize: 30, color: i === 3 ? C.gold : C.cream }}>{s}</span>
            </div>
          ))}
        </div></>);
    case 5:
      return (<><Room t={t} cam={cam}><OverShoulder t={t} crackP={0} crackPulse={0} /></Room>
        <Card t={lt} start={0.3} x={1220} y={100} from="Él" text="¿Y tú qué buscas?" w={300} />
        <Card t={lt} start={2.6} x={1240} y={250} from="Tú" text="▶ Mira este video" w={280} reply /></>);
    default: {
      const typed = lt > 3.4 ? "4" : "";
      return (<><Atl t={t} lt={lt} cam={cam}><Spheres t={t} items={[[300, 260, 30], [1300, 640, 44], [1260, 220, 22]]} /></Atl>
        <Words text="¿Cuál te faltó?" t={lt} start={0.3} x={400} y={180} size={66} width={900} />
        <div style={{ ...glass, position: "absolute", left: 400, top: 360, width: 800, padding: "20px 26px", fontFamily: SANS, opacity: seg(lt, 0.4, 0.8) }}>
          <div style={{ fontSize: 15, letterSpacing: ".12em", opacity: 0.55, marginBottom: 10 }}>AÑADE UN COMENTARIO</div>
          <div style={{ fontFamily: SERIF, fontSize: 72, color: C.gold, textShadow: `0 0 24px ${C.gold}88`, minHeight: 84 }}>{typed}<span style={{ color: C.cream, opacity: Math.sin(t * 8) > 0 ? 0.8 : 0 }}>|</span></div>
        </div>
        <Words text="Te leo." t={lt} start={dur - 1.8} x={400} y={560} size={52} italic width={600} gold={[1]} /></>);
    }
  }
};

export const P5 = makePart(/^\[7:20\]/, beats5);
export const P6 = makePart(/^\[8:50\]/, beats6);
export const P7 = makePart(/^\[(10:00|10:50)\]/, beats7);
export const P8 = makePart(/^\[(11:20|11:50)\]/, beats8, 3);
