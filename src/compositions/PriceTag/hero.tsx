import React from "react";
import { DimaFace } from "../../train/GostOld";
import { LINE, SKIN } from "../AvitoWardrobe/rig";
import { ArmIK, GlowDefs, HumanHand, LegIK, type P2, S3, Shoe } from "../NuansEp3/body";
import { MONT } from "../../pelmeni/kit";

/* ══ ГГ «Ценника»: маленький Дима из «Электрички» (лицо DimaFace) в образе из ТЗ — бини с рожками, неоновый визор, пластырь, треснувший телефон; 3 скина ══ */
export type Skin = "hoodie" | "bomber" | "boss";
export type Emo = "tired" | "panic" | "scheming" | "smug" | "rich" | "shocked";

/** Голова: DimaFace (без капюшона) + аксессуары в его координатах (центр лица 540,900). */
export const HeroHead = ({ t, emo, amp, skin, look = [0, 0] }: { t: number; emo: Emo; amp: number; skin: Skin; look?: [number, number] }) => {
  const mouth = emo === "shocked" ? "open" : amp > 0.22 ? "open" : amp > 0.08 ? "o" : emo === "panic" ? "grit" : "closed";
  const eyes = emo === "tired" ? 0.62 : emo === "smug" || emo === "scheming" ? 0.7 : emo === "panic" ? 1.3 : emo === "shocked" ? 1.3 : 0.95;
  return (
    <g>
      <defs><clipPath id="hhClip"><rect x={0} y={380} width={1080} height={860} /></clipPath></defs>
      <g clipPath="url(#hhClip)">
        <DimaFace t={t} fear={emo === "panic" ? 1 : emo === "shocked" ? 1 : 0.25} eyes={eyes} look={emo === "scheming" ? [0.6, 0.2] : look} mouth={mouth} sweat={emo === "panic" ? 1 : 0} tremble={emo === "panic" || emo === "shocked" ? 0.6 : 0} bulge={emo === "shocked" ? 1.12 : 1} />
      </g>
      {/* хитрая кривая ухмылка */}
      {(emo === "scheming" || emo === "smug" || emo === "rich") && amp < 0.08 && <path d="M470 1118 C520 1126 580 1118 630 1092" stroke={LINE} strokeWidth={8} fill="none" strokeLinecap="round" />}
      {/* значки $ в глазах */}
      {emo === "rich" && [395, 685].map((cx) => <text key={cx} x={cx} y={884} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={72} fill="#ffd21f" stroke={LINE} strokeWidth={4} paintOrder="stroke">$</text>)}
      {/* шок: белые глаза без зрачков */}
      {emo === "shocked" && [395, 685].map((cx) => <ellipse key={cx} cx={cx} cy={858} rx={70} ry={56} fill="#fbf7f3" />)}
      {/* белый пластырь на переносице */}
      <g transform="translate(540 930) rotate(-12)">
        <rect x={-62} y={-20} width={124} height={40} rx={12} fill="#f4f1ea" stroke={LINE} strokeWidth={5} />
        {[-30, -10, 10, 30].map((x) => <circle key={x} cx={x} cy={0} r={3.5} fill="#cfc8b8" />)}
      </g>
      {/* шапка-бини с двумя рожками */}
      <path d="M200 760 C180 480 900 480 880 760 C760 700 320 700 200 760 Z" fill="#141518" stroke={LINE} strokeWidth={8} />
      <path d="M196 760 C320 712 760 712 884 760 L880 800 C760 752 320 752 200 800 Z" fill="#23252b" stroke={LINE} strokeWidth={6} />
      {[-1, 1].map((d) => <path key={d} d={`M${540 + d * 170} 560 C${540 + d * 200} 470 ${540 + d * 240} 440 ${540 + d * 270} 430 C${540 + d * 250} 480 ${540 + d * 230} 530 ${540 + d * 220} 580 Z`} fill="#141518" stroke={LINE} strokeWidth={7} strokeLinejoin="round" />)}
      {/* асимметричная графитовая чёлка блоками из-под шапки */}
      <path d="M250 770 L300 840 L330 780 L380 860 L420 785 L470 850 L520 790 L560 870 L600 790 L650 840 L700 780 L760 830 L820 770 Z" fill="#2e3036" stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
      {/* неоновый визор, сдвинутый на лоб */}
      <g>
        <rect x={290} y={640} width={500} height={92} rx={46} fill="#0a2a33" stroke={LINE} strokeWidth={7} />
        <rect x={306} y={654} width={468} height={64} rx={32} fill="#00f0ff" opacity={0.55 + 0.25 * Math.sin(t * 6)} />
        <path d="M330 676 H560" stroke="#e6ffff" strokeWidth={8} strokeLinecap="round" opacity={0.8} />
      </g>
      {/* парящая мини-корона босса */}
      {skin === "boss" && (
        <g transform={`translate(540 ${420 + Math.sin(t * 3) * 14})`}>
          <path d="M-110 40 L-120 -50 L-55 0 L0 -70 L55 0 L120 -50 L110 40 Z" fill="#ffd21f" stroke={LINE} strokeWidth={7} strokeLinejoin="round" />
          {[-60, 0, 60].map((x) => <circle key={x} cx={x} cy={14} r={11} fill={x ? "#e63946" : "#00f0ff"} stroke={LINE} strokeWidth={4} />)}
        </g>
      )}
    </g>
  );
};

/** Треснувший смартфон со светящимся экраном (точка хвата 0,0). */
export const CrackedPhone = ({ glow = 0, s = 1 }: { glow?: number; s?: number }) => (
  <g transform={`scale(${s}) translate(-22 -64)`}>
    <rect x={0} y={0} width={46} height={86} rx={8} fill="#111" stroke={LINE} strokeWidth={3} />
    <rect x={4} y={6} width={38} height={72} rx={5} fill={glow > 0.5 ? "#00f0ff" : "#3fa9c9"} opacity={0.9} />
    <path d="M8 20 L22 34 L18 48 L30 60 M22 34 L36 30" stroke="#e8ffff" strokeWidth={2} fill="none" />
    {glow > 0 && <circle cx={23} cy={42} r={60} fill="#00f0ff" opacity={0.18 * glow} />}
  </g>
);

const SKINS = {
  hoodie: { top: "#5b6b82", sh: "#46546a", arm: "#5b6b82", pants: "#5d6470", shoe: "#e9e9e9" },
  bomber: { top: "#121317", sh: "#08090b", arm: "#121317", pants: "#1b1d22", shoe: "#111" },
  boss: { top: "#f4f0e4", sh: "#d9d2bd", arm: "#f4f0e4", pants: "#f4f0e4", shoe: "#c9a24a" },
};

export type HeroPose = { wL?: P2; wR?: P2; aL?: P2; aR?: P2; itemL?: React.ReactNode; itemR?: React.ReactNode; head?: number; lift?: number };

/** Полный рост: ноги на полу (AnatomicalRig2D), дыхание, голова Димы, телефон в левой руке. */
export const Hero = ({ x, y, s = 1, t, flip = false, skin, emo, amp = 0, pose = {}, look }: { x: number; y: number; s?: number; t: number; flip?: boolean; skin: Skin; emo: Emo; amp?: number; pose?: HeroPose; look?: [number, number] }) => {
  const K = SKINS[skin];
  const br = 2.5 * (0.5 + 0.5 * Math.sin(t * 2.4));
  const by = -br - (pose.lift ?? 0);
  const aL = pose.aL ?? [-30, -26];
  const aR = pose.aR ?? [30, -26];
  const wL = pose.wL ?? [-60, -420];
  const wR = pose.wR ?? [74, -300];
  const shoe = skin === "hoodie" ? (
    <g>
      <path d="M-16 0 C-18 16 -14 22 -8 22 L46 22 C56 22 54 6 40 4 C24 0 6 -6 -16 0 Z" fill="#e9e9e9" stroke={LINE} strokeWidth={S3} />
      <path d="M-12 18 H50" stroke="#c1121f" strokeWidth={4} />
    </g>
  ) : (
    <Shoe c={K.shoe} />
  );
  const trim = skin === "bomber" ? <path d="M-12 112 H12" stroke="#00f0ff" strokeWidth={6} /> : undefined;
  const patch = skin === "hoodie" ? <rect x={-12} y={40} width={22} height={26} rx={3} fill="#8a6a3a" stroke={LINE} strokeWidth={2} strokeDasharray="4 3" /> : undefined;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {skin === "boss" && <GlowDefs id="heroGold" color="#ffd21f" r={4} o={0.8} />}
      {[aL, aR].map((a, i) => <ellipse key={i} cx={a[0] + 14} cy={0} rx={36} ry={8} fill="#000" opacity={0.3} />)}
      <g filter={skin === "boss" ? "url(#heroGold)" : undefined}>
        {[[-24, aL], [24, aR]].map(([hx, a], i) => (
          <LegIK key={i} hip={[hx as number, -350 + by * 0.3]} ankle={a as P2} l1={170} l2={160} r={skin === "hoodie" ? [28, 24, 20] : [24, 20, 16]} c1={K.pants} c2={K.pants} foot={shoe} decor1={skin === "hoodie" ? <rect x={-22} y={70} width={22} height={40} rx={4} fill="#4d535e" stroke={LINE} strokeWidth={2} /> : undefined} />
        ))}
        <g transform={`translate(0 ${by})`}>
          {skin === "hoodie" && (
            <g>
              <path d="M-100 -300 C-112 -420 -104 -520 -92 -550 C-80 -584 -40 -594 0 -594 C40 -594 80 -584 92 -550 C104 -520 112 -420 100 -300 C40 -288 -40 -288 -100 -300 Z" fill={K.top} stroke={LINE} strokeWidth={S3} />
              <path d="M-60 -594 C-70 -640 70 -640 60 -594 C40 -576 -40 -576 -60 -594 Z" fill={K.sh} stroke={LINE} strokeWidth={S3} />
              <path d="M-56 -420 H56 L48 -340 H-48 Z" fill={K.sh} stroke={LINE} strokeWidth={2} />
              <path d="M-14 -580 V-500 M14 -580 V-500" stroke="#e8e8e8" strokeWidth={4} />
              <path d="M70 -520 C100 -440 104 -360 96 -300" stroke="#000" strokeWidth={12} opacity={0.18} fill="none" />
            </g>
          )}
          {skin === "bomber" && (
            <g>
              <path d="M-92 -318 C-102 -420 -96 -514 -86 -540 C-76 -574 -40 -586 0 -586 C40 -586 76 -574 86 -540 C96 -514 102 -420 92 -318 Z" fill={K.top} stroke={LINE} strokeWidth={S3} />
              <path d="M-40 -580 C-20 -560 20 -560 40 -580" stroke="#00f0ff" strokeWidth={8} fill="none" />
              <path d="M-92 -326 H92" stroke="#00f0ff" strokeWidth={8} />
              <path d="M0 -580 V-326" stroke="#2a2c33" strokeWidth={5} />
              <path d="M-60 -540 C-74 -460 -70 -400 -60 -340" stroke="#ffffff" strokeWidth={6} opacity={0.18} fill="none" />
              {/* массивная золотая цепь */}
              <path d="M-42 -570 C-40 -500 40 -500 42 -570" stroke="#ffd21f" strokeWidth={12} fill="none" strokeDasharray="12 6" />
              <circle cx={0} cy={-496} r={16} fill="#ffd21f" stroke={LINE} strokeWidth={3} />
              <text x={0} y={-490} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={16} fill="#7a5a00">$</text>
            </g>
          )}
          {skin === "boss" && (
            <g>
              <path d="M-92 -318 C-102 -420 -96 -514 -86 -540 C-76 -574 -40 -586 0 -586 C40 -586 76 -574 86 -540 C96 -514 102 -420 92 -318 Z" fill={K.top} stroke={LINE} strokeWidth={S3} />
              <path d="M-26 -584 L0 -460 L26 -584 Z" fill="#111" />
              <path d="M-30 -584 L-8 -440 L-60 -380 M30 -584 L8 -440 L60 -380" stroke="#c9a24a" strokeWidth={8} fill="none" />
              {[-420, -380].map((yy) => <circle key={yy} cx={0} cy={yy} r={7} fill="#c9a24a" stroke={LINE} strokeWidth={2} />)}
              <path d="M50 -480 h26 v14 h-26 Z" fill="#c9a24a" />
            </g>
          )}
          <g transform={`translate(0 14) rotate(${pose.head ?? 0} 0 -578)`}>
            <rect x={-16} y={-626} width={32} height={56} fill="#cf9f84" stroke={LINE} strokeWidth={S3} />
            <g transform="translate(0 -692) scale(0.215) translate(-540 -880)">
              <HeroHead t={t} emo={emo} amp={amp} skin={skin} look={look} />
            </g>
          </g>
        </g>
        <ArmIK sh={[-62, -548 + by]} wrist={[wL[0], wL[1] - (pose.lift ?? 0)]} l1={140} l2={128} r={[18, 15, 12]} c1={K.arm} c2={K.arm} hand={(w) => <HumanHand world={w} item={pose.itemL} skin={SKIN} />} decor1={patch} decor2={trim} />
        <ArmIK sh={[62, -548 + by]} wrist={[wR[0], wR[1] - (pose.lift ?? 0)]} l1={140} l2={128} r={[18, 15, 12]} c1={K.arm} c2={K.arm} hand={(w) => <HumanHand world={w} item={pose.itemR} skin={SKIN} />} decor2={trim} />
      </g>
    </g>
  );
};

/** Ценник над головой: светящаяся плашка. */
export const Tag = ({ x, y, text, color, s = 1, blink = 0, t = 0, spark = false }: { x: number; y: number; text: string; color: string; s?: number; blink?: number; t?: number; spark?: boolean }) => {
  const on = blink ? Math.floor(t * blink) % 2 === 0 : true;
  const w = 40 + text.length * 26;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={on ? 1 : 0.35}>
      <rect x={-w / 2 - 10} y={-40} width={w + 20} height={80} rx={20} fill={color} opacity={0.25} />
      <rect x={-w / 2} y={-32} width={w} height={64} rx={14} fill="#0b0d12" stroke={color} strokeWidth={6} />
      <text x={0} y={14} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={40} fill={color}>{text}</text>
      {spark && [0, 1, 2, 3, 4].map((i) => {
        const ph = (t * 3 + i * 0.2) % 1;
        return <circle key={i} cx={-w / 2 + ((i * 53) % w)} cy={-36 - ph * 60} r={5 * (1 - ph)} fill="#ffd166" />;
      })}
    </g>
  );
};
