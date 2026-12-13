// Ella Elige · EP1 · miniatura (1280×720) y portada vertical (1080×1920) en estilo Nocturnal.
// Regla del portrait: ella es la figura que brilla, él queda gris; promesa concreta con número.
import React from "react";
import { AbsoluteFill } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import "./Ep1HookNocturnal"; // carga de fuentes locales

const N: any = Lib;
const { C, SERIF, SANS, Defs, Closeup, ManBust, HeadCloseup, Dust, crack, glass, capsule } = N;
const T = 3.1;

const Grain = ({ w, h }: any) => (
  <svg width={w} height={h} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.07 }}>
    <filter id="grB"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="100%" height="100%" filter="url(#grB)" />
  </svg>
);
const Vignette = () => <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 60% 45%, transparent 48%, rgba(5,6,10,.62) 100%)" }} />;
const GreyDefs = () => (
  <defs>
    <filter id="grey" colorInterpolationFilters="sRGB"><feColorMatrix type="saturate" values="0.15" /><feComponentTransfer><feFuncR type="linear" slope="0.62" /><feFuncG type="linear" slope="0.62" /><feFuncB type="linear" slope="0.7" /></feComponentTransfer></filter>
    <linearGradient id="bgB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#14151F" /><stop offset="0.6" stopColor={C.night} /><stop offset="1" stopColor="#2A2238" /></linearGradient>
  </defs>
);

/* pareja: ella brilla (halo dorado + rim cálido), él gris; hilo dorado entre los dos */
const Pair = ({ her, him, thread }: any) => (
  <g>
    <g filter="url(#grey)" opacity="0.8"><ManBust t={T} x={him[0]} y={him[1]} s={him[2]} smile={0.35} look={[-7, 0]} rim="rimCold" /></g>
    <ellipse cx={her[0]} cy={her[1] - 30} rx={330 * her[2]} ry={360 * her[2]} fill={C.gold} opacity="0.2" filter="url(#soft)" />
    <ellipse cx={her[0]} cy={her[1] - 60} rx={200 * her[2]} ry={220 * her[2]} fill={C.warmRim} opacity="0.18" filter="url(#soft)" />
    <Closeup t={T} glow={0.2} rim="rimWarm" mood="soft" look={[8, -1]} pose={{ x: her[0], y: her[1], s: her[2] }} />
    <g filter="url(#goldGlow)"><path d={crack(thread, 3.2)} fill={C.gold} /></g>
  </g>
);


/* ella en el sofá: rodillas al pecho, brazos rodeando las piernas, barbilla sobre las rodillas, llorando.
   Huesos anidados: hombro → codo → muñeca → mano (palma, dedos en abanico y pulgar). */
const Hand = ({ x, y, dir }: any) => (
  <g transform={`translate(${x} ${y}) scale(${dir} 1)`}>
    <ellipse cx="6" cy="0" rx="20" ry="15" fill={C.skin} />
    {[-10, -3.5, 3, 9.5].map((dy, i) => <path key={i} d={capsule(18, dy, 34 - Math.abs(i - 1.5) * 2, dy * 1.35 + 3, 5, 4.2)} fill={C.skin} />)}
    <path d={capsule(4, -12, 18, -20, 5.5, 4.5)} fill={C.skin} />
    <ellipse cx="2" cy="4" rx="12" ry="8" fill={C.skinSh} opacity="0.35" />
  </g>
);
const Arm = ({ sh, el, wr, dir, noHand }: any) => (
  <g style={{ transformOrigin: `${sh[0]}px ${sh[1]}px` }}>
    <path d={capsule(sh[0], sh[1], el[0], el[1], 31, 27)} fill={C.knit} />
    <path d={capsule(sh[0] - dir * 12, sh[1] + 10, el[0] - dir * 10, el[1], 9, 8)} fill={C.knitSh} opacity="0.6" />
    <g style={{ transformOrigin: `${el[0]}px ${el[1]}px` }}>
      <path d={capsule(el[0], el[1], wr[0], wr[1], 27, 21)} fill={C.knit} />
      <path d={capsule(el[0], el[1] + 12, wr[0], wr[1] + 10, 12, 8)} fill={C.knitSh} opacity="0.75" />
      <path d={capsule(el[0], el[1] - 10, wr[0], wr[1] - 9, 6, 5)} fill={C.knitHi} opacity="0.6" />
      <path d={capsule(wr[0] - dir * 14, wr[1], wr[0] - dir * 2, wr[1], 23, 22)} fill={C.knitSh} />
      {!noHand && <g style={{ transformOrigin: `${wr[0]}px ${wr[1]}px` }}><Hand x={wr[0] + dir * 6} y={wr[1]} dir={dir} /></g>}
    </g>
  </g>
);
const Sofa = () => (
  <g>
    <rect x="-40" y="230" width="860" height="460" rx="60" fill="#2E1C28" />
    <rect x="10" y="270" width="380" height="320" rx="48" fill="#382230" />
    <rect x="410" y="270" width="380" height="320" rx="48" fill="#3A2432" />
    <path d="M60,290 C140,280 300,280 360,296 C300,300 140,300 60,310 Z" fill="#4A2E3C" opacity="0.8" />
    <rect x="-40" y="570" width="880" height="200" rx="40" fill="#43283A" />
    <rect x="-40" y="576" width="880" height="12" rx="6" fill="#5A3648" opacity="0.8" />
    <path d="M590,470 C620,420 720,430 740,488 C752,548 700,588 640,588 C590,582 566,532 590,470 Z" fill="#7E4A5C" />
    <path d="M610,470 C640,440 700,446 716,480 C690,462 650,460 610,470 Z" fill={C.rose} opacity="0.5" />
    {/* repisa con libros y su foto */}
    <g transform="translate(0 50)">
    <rect x="40" y="150" width="380" height="14" rx="5" fill="#24161F" />
    {[[60, 34, 78, "#5C6A86"], [96, 26, 70, C.terra], [124, 30, 84, "#7E4A5C"], [156, 22, 64, "#3E4A66"], [180, 28, 74, C.gold]].map(([x, wd, ht, col]: any, i) => (
      <g key={i}><rect x={x} y={150 - ht} width={wd} height={ht} rx="3" fill={col} opacity="0.85" /><rect x={x + 4} y={150 - ht + 10} width={wd - 8} height="4" fill={C.cream} opacity="0.25" /></g>
    ))}
    <rect x="212" y="90" width="26" height="60" rx="3" fill="#4A3A52" transform="rotate(14 225 150)" />
    <g transform="translate(300 98) rotate(4)">
      <rect x="-50" y="-58" width="100" height="112" rx="6" fill="#2A1A22" />
      <rect x="-42" y="-50" width="84" height="96" rx="3" fill="#2E3550" />
      <clipPath id="photoClip"><rect x="-42" y="-50" width="84" height="96" rx="3" /></clipPath>
      <g clipPath="url(#photoClip)"><ManBust t={T} x={0} y={-6} s={0.26} smile={0.9} look={[0, 0]} rim="rimWarm" /></g>
      <rect x="-42" y="-50" width="84" height="40" fill={C.cream} opacity="0.06" />
    </g>
    <ellipse cx="380" cy="126" rx="22" ry="26" fill="#2E4A3A" /><rect x="368" y="130" width="24" height="20" rx="4" fill={C.terra} />
    </g>
    {/* manta doblada */}
    <path d="M40,560 C120,530 220,540 260,575 L250,600 C200,580 120,575 40,590 Z" fill="#5C6A86" opacity="0.8" />
  </g>
);
const SofaGirl = ({ t }: any) => (
  <g>
    {/* torso con suéter (detrás de las piernas) */}
    <path d="M304,404 C306,370 344,352 404,352 C462,352 498,370 500,404 L512,596 L292,596 Z" fill={C.knit} />
    <path d="M470,380 C490,420 498,500 504,596 L486,596 C484,500 478,430 470,380 Z" fill={C.knitSh} opacity="0.7" />
    <path d="M330,600 C340,520 360,460 400,440 C380,500 370,560 372,600 Z" fill={C.knitSh} opacity="0.6" />
    {/* cabeza apoyada en las rodillas (inclinada hacia él) */}
    <path d="M376,352 C380,390 384,404 404,410 C424,404 430,388 432,352 Z" fill={C.skinSh} />
    <path d="M378,372 C392,386 418,386 430,372 L430,392 C416,404 392,404 378,392 Z" fill={C.skinDk} opacity="0.35" />
    <g transform="translate(398 340) rotate(-13) scale(0.4)"><HeadCloseup t={t} tear={1} mood="sad" look={[4, 13]} /></g>
    <ellipse cx="398" cy="338" rx="56" ry="46" fill={C.coldRim} opacity="0.2" filter="url(#soft6)" />
    {/* piernas: muslos → rodillas → espinillas → pies (rodillas hacia la cámara) */}
    {[[365, -1], [452, 1]].map(([kx, d]: any, i) => (
      <g key={i}>
        <path d={capsule(kx - d * 20, 600, kx, 420, 40, 36)} fill="#2E3350" />
        <g style={{ transformOrigin: `${kx}px 420px` }}>
          <path d={capsule(kx, 420, kx + d * 6, 610, 38, 30)} fill="#353B5C" />
          <ellipse cx={kx} cy="424" rx="34" ry="22" fill="#40466A" />
          <path d={capsule(kx + d * 22, 440, kx + d * 24, 600, 9, 7)} fill="#262B42" opacity="0.7" />
          <ellipse cx={kx + d * 8} cy="628" rx="42" ry="20" fill={C.cream} opacity="0.9" />
          <ellipse cx={kx + d * 8} cy="622" rx="30" ry="8" fill="#E2D6CC" />
        </g>
      </g>
    ))}
    {/* brazos rodeando las espinillas: codos hacia delante, antebrazos cruzados */}
    <Arm sh={[318, 398]} el={[298, 506]} wr={[374, 492]} dir={1} noHand />
    <Arm sh={[492, 398]} el={[514, 508]} wr={[436, 492]} dir={-1} noHand />
    {/* agarre sándwich visto desde delante: pulgares en la pantalla (del lado de ella) → teléfono de espaldas → dedos sobre la tapa */}
    <ellipse cx="372" cy="470" rx="17" ry="22" fill={C.skinSh} />
    <ellipse cx="438" cy="470" rx="17" ry="22" fill={C.skinSh} />
    <ellipse cx="405" cy="400" rx="46" ry="14" fill={C.coldRim} opacity="0.45" filter="url(#soft6)" />
    <g transform="rotate(-3 405 452)">
      <rect x="372" y="398" width="66" height="116" rx="12" fill="#1C1A26" />
      <rect x="374" y="400" width="62" height="5" rx="2.5" fill={C.coldRim} opacity="0.5" />
      <rect x="380" y="408" width="24" height="30" rx="7" fill="#121019" />
      <circle cx="388" cy="416" r="5" fill="#2A2838" /><circle cx="388" cy="430" r="5" fill="#2A2838" /><circle cx="398" cy="422" r="2.5" fill={C.cream} opacity="0.5" />
      <rect x="430" y="404" width="4" height="40" rx="2" fill="#2E2B3A" />
    </g>
    {/* dedos sobre la tapa: cada uno desde su nudillo en el borde, en abanico */}
    {[0, 1, 2, 3].map((i) => <path key={"fl" + i} d={capsule(368, 446 + i * 13, 386 + (i === 0 || i === 3 ? -2 : 2), 444 + i * 14, 5.2, 4.4)} fill={C.skin} />)}
    {[0, 1, 2, 3].map((i) => <path key={"fr" + i} d={capsule(442, 446 + i * 13, 424 - (i === 0 || i === 3 ? -2 : 2), 444 + i * 14, 5.2, 4.4)} fill={C.skin} />)}
    <ellipse cx="368" cy="466" rx="9" ry="24" fill={C.skin} />
    <ellipse cx="442" cy="466" rx="9" ry="24" fill={C.skin} />
  </g>
);

export const EllaEp1Thumb: React.FC = () => {
  const w = 1600, h = 900; // conflicto: ella dolida y cálida, él frío con el celular; grieta dorada entre los dos
  const split = "M760,0 L900,0 L820,300 L880,520 L790,900 L640,900 L720,520 L660,300 Z";
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <div style={{ position: "absolute", width: w, height: h, transform: "scale(0.8)", transformOrigin: "0 0", overflow: "hidden" }}>
        <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
          <Defs /><GreyDefs />
          <defs>
            <linearGradient id="warmSide" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#3A2230" /><stop offset="1" stopColor="#1C1420" /></linearGradient>
            <linearGradient id="coldSide" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1E2A44" /><stop offset="1" stopColor="#10131D" /></linearGradient>
            <clipPath id="leftHalf"><path d="M0,0 L830,0 L760,300 L820,520 L730,900 L0,900 Z" /></clipPath>
            <clipPath id="rightHalf"><path d="M830,0 L1600,0 L1600,900 L730,900 L820,520 L760,300 Z" /></clipPath>
          </defs>
          {/* lado de él: fiesta, ríe con otros; ella no le importa */}
          <g clipPath="url(#rightHalf)">
            <rect width={w} height={h} fill="#1A1230" />
            <ellipse cx="1300" cy="200" rx="520" ry="320" fill="#B0408A" opacity="0.35" filter="url(#soft)" />
            <ellipse cx="900" cy="700" rx="420" ry="260" fill="#2FA4C8" opacity="0.22" filter="url(#soft)" />
            {/* bokeh de luces de fiesta */}
            {Array.from({ length: 26 }, (_, i) => (
              <circle key={i} cx={760 + ((i * 137) % 840)} cy={40 + ((i * 89) % 520)} r={10 + (i % 5) * 8} fill={["#FF6FB5", "#6FD8FF", C.gold, "#B78CFF"][i % 4]} opacity={0.3} filter="url(#soft6)" />
            ))}
            {/* guirnalda de luces */}
            {Array.from({ length: 16 }, (_, i) => {
              const x = 780 + i * 56, y = 40 + Math.sin((i / 15) * Math.PI) * 70;
              return <circle key={"g" + i} cx={x} cy={y} r="7" fill={[C.gold, "#FF6FB5", "#6FD8FF"][i % 3]} filter="url(#goldGlow)" />;
            })}
            {/* gente alrededor (siluetas sin contorno, luz de color en el borde) */}
            {[[900, 300, 0.95, "#FF6FB5"], [1540, 280, 1.0, "#6FD8FF"], [1010, 420, 0.8, "#B78CFF"], [1470, 430, 0.8, C.gold]].map(([px, py, ps, col]: any, i) => (
              <g key={"p" + i} transform={`translate(${px} ${py}) scale(${ps})`}>
                <path d="M-150,420 C-150,250 -90,170 0,170 C90,170 150,250 150,420 Z" fill="#2A2040" />
                <path d="M-26,110 L-30,180 L30,180 L26,110 Z" fill="#2A2040" />
                <ellipse cx="0" cy="60" rx="70" ry="84" fill="#2A2040" />
                <path d="M-60,-6 C-30,-34 30,-34 60,-6 C40,-20 -40,-20 -60,-6 Z" fill="#1A1428" />
                <path d="M60,0 C86,30 88,96 60,130 C80,90 80,40 60,0 Z" fill={col} opacity="0.7" />
                <path d="M120,220 C140,260 148,320 150,420 L136,420 C134,330 128,270 110,230 Z" fill={col} opacity="0.45" />
              </g>
            ))}
            <ManBust t={T} x={1230} y={430} s={1.0} laugh={1} rim="rimWarm" />
            {/* confeti */}
            {Array.from({ length: 34 }, (_, i) => (
              <rect key={"c" + i} x={780 + ((i * 211) % 820)} y={((i * 97) % 700)} width="12" height="6" rx="2" fill={["#FF6FB5", "#6FD8FF", C.gold, C.cream][i % 4]} opacity="0.75" transform={`rotate(${(i * 47) % 180} ${780 + ((i * 211) % 820)} ${(i * 97) % 700})`} />
            ))}
          </g>
          {/* lado de ella: cálido, brilla */}
          <g clipPath="url(#leftHalf)">
            <rect width={w} height={h} fill="url(#warmSide)" />
            <ellipse cx="180" cy="120" rx="460" ry="320" fill="url(#amber)" opacity="0.7" />
            <g transform="translate(390 640) scale(1.18) translate(-400 -600)">
              <Sofa />
              <SofaGirl t={T + 1.75} />
            </g>
            <ellipse cx="410" cy="360" rx="260" ry="240" fill={C.gold} opacity="0.12" filter="url(#soft)" />
          </g>
          {/* grieta dorada kintsugi en la división */}
          <g filter="url(#goldGlow)">
            <path d={crack([[830, 0], [800, 120], [760, 300], [800, 420], [820, 520], [770, 700], [730, 900]], 7)} fill={C.gold} />
            <path d={crack([[760, 300], [700, 330], [660, 380]], 4)} fill={C.gold} />
            <path d={crack([[820, 520], [880, 560], [910, 620]], 4)} fill={C.gold} />
          </g>
          <Dust t={T} n={30} box={[0, 0, 800, 900]} color={C.warmRim} op={0.6} seed={4} />
          <rect y="640" width={w} height="260" fill={C.ink} opacity="0.6" />
        </svg>
        <Vignette />
        {/* sus mensajes largos vs. su «ok» */}
        <div style={{ position: "absolute", left: 830, top: 70, width: 330 }}>
          {["Te lo explico otra vez…", "Lo que me dolió fue…", "¿Sigues ahí?"].map((m, i) => (
            <div key={i} style={{ ...glass, marginBottom: 12, padding: "12px 18px", fontSize: 26, background: "rgba(201,130,142,0.25)", border: "1px solid rgba(243,179,76,0.35)", transform: `rotate(${-2 + i * 1.5}deg)` }}>{m}</div>
          ))}
        </div>
        <div style={{ ...glass, position: "absolute", left: 1170, top: 250, padding: "12px 26px", fontSize: 64, fontFamily: SERIF, color: C.cream, background: "rgba(40,30,70,0.8)", transform: "rotate(5deg)", boxShadow: "0 0 40px rgba(255,111,181,0.35)", whiteSpace: "nowrap" }}><span style={{ display: "block", fontFamily: SANS, fontSize: 18, letterSpacing: ".1em", opacity: 0.6 }}>ÉL · 23:40</span>jajaja ok 🤣</div>
        {/* titular */}
        <div style={{ position: "absolute", left: 50, top: 652, fontFamily: SERIF, color: C.cream, fontSize: 112, lineHeight: 1, letterSpacing: "-0.02em", whiteSpace: "nowrap" }}>
          ¿Te elige o te <span style={{ color: C.gold, fontStyle: "italic", textShadow: `0 0 34px ${C.gold}aa` }}>confunde?</span>
        </div>
        <div style={{ position: "absolute", left: 50, top: 790, fontFamily: SANS, fontSize: 52, fontWeight: 800, padding: "8px 26px", borderRadius: 14, background: C.terra, color: C.ink }}>5 señales · la 4 duele</div>
      </div>
      <Grain w={1280} h={720} />
    </AbsoluteFill>
  );
};

export const EllaEp1Cover: React.FC = () => {
  const w = 1080, h = 1920;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <Defs /><GreyDefs />
        <rect width={w} height={h} fill="url(#bgB)" />
        <ellipse cx="760" cy="760" rx="620" ry="560" fill="url(#amber)" opacity="0.55" />
        <Pair her={[470, 1180, 1.28]} him={[900, 1180, 0.9]} thread={[[640, 1400], [720, 1370], [760, 1410], [830, 1380], [880, 1420]]} />
        <Dust t={T} n={50} box={[100, 500, 900, 1000]} color={C.warmRim} op={0.6} seed={6} />
        <rect y="1640" width={w} height="280" fill={C.ink} opacity="0.55" />
      </svg>
      <Vignette />
      <div style={{ position: "absolute", left: 70, top: 170, width: 940, fontFamily: SERIF, color: C.cream, lineHeight: 0.98, letterSpacing: "-0.02em" }}>
        <div style={{ fontSize: 150 }}>¿Te elige</div>
        <div style={{ fontSize: 150 }}>o te <span style={{ color: C.gold, fontStyle: "italic", textShadow: `0 0 34px ${C.gold}aa` }}>confunde?</span></div>
      </div>
      <div style={{ ...glass, position: "absolute", left: 660, top: 700, padding: "16px 24px", fontSize: 38, transform: "rotate(4deg)" }}>
        <span style={{ opacity: 0.55, fontSize: 20, letterSpacing: ".1em", display: "block" }}>ÉL · 23:40</span>ok
      </div>
      <div style={{ ...glass, position: "absolute", left: 90, top: 680, width: 470, padding: "16px 24px", fontSize: 30, lineHeight: 1.3, transform: "rotate(-3deg)", background: "rgba(201,130,142,0.22)", border: "1px solid rgba(243,179,76,0.35)" }}>
        <span style={{ opacity: 0.6, fontSize: 20, letterSpacing: ".1em", display: "block" }}>TÚ · 23:41</span>Perdón, no quise ser intensa
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1690, textAlign: "center" }}>
        <div style={{ display: "inline-block", fontFamily: SANS, fontSize: 52, fontWeight: 600, padding: "16px 30px", borderRadius: 18, background: C.terra, color: C.ink }}>5 señales · la 4 duele</div>
        <div style={{ marginTop: 22, fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: "rgba(244,239,234,0.8)" }}>Ella Elige</div>
      </div>
      <Grain w={w} h={h} />
    </AbsoluteFill>
  );
};
