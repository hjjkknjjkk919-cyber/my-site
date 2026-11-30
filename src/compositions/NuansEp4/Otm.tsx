import React from "react";
import { MONT } from "../../pelmeni/kit";
import { MouthCtx, NuanceHead } from "../AvitoWardrobe/rig";
import { AngerFace, ArmIK, DemonHand, LegIK, S3, Valenok, type Anger, type P2 } from "../NuansEp3/body";
import { LINE } from "../AvitoWardrobe/rig";

/* ══ Отморозок — симметричный риг по оси x=0: пуховик, треники с лампасами, валенки, ушанка с опущенными ушами и сосульками на рожках.
   Стопы в (0,0), +X вперёд. Руки и ноги — LimbChain2D через ArmIK/LegIK (локти и колени гнутся вперёд). ══ */
const COAT = "#26406b";
const COAT_SH = "#1b2f50";
const PANTS = "#1f4fa8";
const HIP_X = 44;
const HIP_Y = -410;
const SH_X = 96;
const SH_Y = -760;

export type OtmPose = { wL?: P2; wR?: P2; aL?: P2; aR?: P2; head?: number; lean?: number; itemR?: React.ReactNode };

export const Otmorozok = ({ x, y, s, t, flip = false, pose = {}, amp = 0, anger, tremble = 0 }: { x: number; y: number; s: number; t: number; flip?: boolean; pose?: OtmPose; amp?: number; anger?: Anger; tremble?: number }) => {
  const br = Math.sin(t * 1.6) * 3; // сверхмедленное дыхание корпуса
  const tx = tremble * 2.5 * Math.sin(t * 61) / s; // микро-дрожь только корпуса/головы (в пикселях экрана)
  const ty = tremble * 2.5 * Math.cos(t * 53) / s;
  const by = -br;
  const aL = pose.aL ?? [-HIP_X - 6, -24];
  const aR = pose.aR ?? [HIP_X + 6, -24];
  const wL = pose.wL ?? [-SH_X - 26, -420];
  const wR = pose.wR ?? [SH_X + 26, -420];
  const shL: P2 = [-SH_X + tx, SH_Y + by + ty];
  const shR: P2 = [SH_X + tx, SH_Y + by + ty];
  const stripe = <path d="M14 6 V176" stroke="#f4f4f4" strokeWidth={8} />;
  const arm = (sh: P2, w: P2, item?: React.ReactNode, mir = false) => (
    <ArmIK sh={sh} wrist={w} l1={190} l2={172} r={[26, 22, 17]} c1={COAT} c2={COAT} hand={(world) => <DemonHand world={world} item={item} s={1.25} mirror={mir} />} />
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {[aL, aR].map((a, i) => <ellipse key={i} cx={a[0] + 16} cy={2} rx={50} ry={10} fill="#000" opacity={0.35} />)}
      <g transform={`rotate(${pose.lean ?? 0} 0 ${HIP_Y})`}>
        {/* ноги: треники с лампасами, валенки */}
        {[[-HIP_X, aL], [HIP_X, aR]].map(([hx, a], i) => (
          <LegIK key={i} hip={[hx as number, HIP_Y]} ankle={a as P2} l1={200} l2={186} r={[32, 27, 22]} c1={PANTS} c2={PANTS} decor1={stripe} decor2={stripe} foot={<Valenok />} />
        ))}
        <g transform={`translate(${tx} ${by + ty})`}>
          {/* пуховик: строго симметричный силуэт */}
          <path d="M-112 -380 C-126 -520 -130 -690 -108 -766 Q0 -806 108 -766 C130 -690 126 -520 112 -380 Q0 -360 -112 -380 Z" fill={COAT} stroke={LINE} strokeWidth={S3} strokeLinejoin="round" />
          {[0, 1, 2, 3].map((i) => <path key={i} d={`M${-118 + i * 2} ${-470 - i * 80} Q0 ${-452 - i * 80} ${118 - i * 2} ${-470 - i * 80}`} stroke={COAT_SH} strokeWidth={6} fill="none" />)}
          <path d="M0 -792 V-368" stroke="#c9ced6" strokeWidth={6} />
          <path d="M-60 -790 Q0 -770 60 -790 L48 -812 Q0 -796 -48 -812 Z" fill="#5a6f8f" stroke={LINE} strokeWidth={S3} />
          <rect x={-104} y={-660} width={92} height={32} rx={6} fill="#fff" stroke={LINE} strokeWidth={S3} />
          <text x={-58} y={-637} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={19} fill="#1e5bd8">СТАЖЁР</text>
          {/* голова по центру оси */}
          <g transform={`translate(0 ${-850 + 1150}) rotate(${pose.head ?? 0} 0 -1100)`}>
            <MouthCtx.Provider value={{ dima: 0, nuance: amp }}>
              <NuanceHead squint={0.4} t={t} />
            </MouthCtx.Provider>
            {anger && <AngerFace irr={anger.irr} rage={anger.rage} demon t={t} />}
            {/* ушанка: макушка, меховой отворот, симметричные опущенные уши */}
            {[-1, 1].map((d) => (
              <g key={d}>
                <path d={`M${d * 70} -1206 C${d * 96} -1180 ${d * 100} -1110 ${d * 92} -1060 C${d * 84} -1046 ${d * 70} -1050 ${d * 66} -1066 C${d * 64} -1110 ${d * 64} -1160 ${d * 60} -1196 Z`} fill="#6b4a2e" stroke={LINE} strokeWidth={S3} strokeLinejoin="round" />
                <path d={`M${d * 74} -1180 C${d * 86} -1150 ${d * 86} -1110 ${d * 80} -1076`} stroke="#8a6a48" strokeWidth={6} fill="none" />
                {/* рожки сквозь шапку + сосульки */}
                <path d={`M${d * 40} -1290 C${d * 60} -1330 ${d * 84} -1348 ${d * 100} -1366 C${d * 94} -1330 ${d * 76} -1300 ${d * 58} -1278 Z`} fill="#3a3d46" stroke={LINE} strokeWidth={S3} strokeLinejoin="round" />
                {[0, 1, 2].map((i) => <path key={i} d={`M${d * (58 + i * 14)} ${-1296 - i * 20} l${d * 4} 24 l${d * 5} -22 Z`} fill="#dff3ff" stroke="#5dade2" strokeWidth={1.5} />)}
              </g>
            ))}
            <path d="M-78 -1220 C-80 -1320 80 -1320 78 -1220 Z" fill="#7a5636" stroke={LINE} strokeWidth={S3} />
            <path d="M-86 -1196 C-90 -1238 90 -1238 86 -1196 C60 -1186 -60 -1186 -86 -1196 Z" fill="#8a6a48" stroke={LINE} strokeWidth={S3} />
            <path d="M-60 -1216 h18 M-20 -1220 h18 M22 -1220 h18 M58 -1216 h-14" stroke="#a8875a" strokeWidth={4} />
            <circle cx={0} cy={-1212} r={7} fill="#c1121f" stroke={LINE} strokeWidth={2} />
          </g>
        </g>
        {arm(shL, wL)}
        {arm(shR, wR, pose.itemR, true)}
      </g>
    </g>
  );
};
