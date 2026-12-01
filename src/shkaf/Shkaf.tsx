import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { DimaFlat, RimCold, RimDefs, ValeraBlack } from "./chars2";
import { Room3D, ppm as roomPpm, proj as roomProj } from "./Room3D";
import { Kitchen3D, kitchenProj, STOOL } from "./Kitchen3D";
import { Film, Gazyava, Kiriki, Phone } from "./ShkafTest";
import VO from "../../public/audio/shkaf/vo.json";

/* «Сосед в шкафу» — полный ролик. Тайминг строится из длительностей реплик (vo.json),
   рты двигаются по огибающей громкости (30 значений в секунду = кадры), позы плавно перетекают. */
export const FPS = 30;
type Line = { id: string; who: string; dur: number; text: string; env: number[] };
const V = VO as Line[];

const SUBS: Record<number, string> = {
  0: "Э, СУКА, ЭТО МОИ КИРИКИ!", 1: "БЫЛИ.", 2: "ТЫ КТО НАХУЙ ТАКОЙ?! ВЫЛЕЗАЙ!",
  3: "ВАЛЕРА. СОСЕД СНИЗУ. У ТЕБЯ В ШКАФУ ТЕПЛЕЕ.", 4: "ТАК ИДИ В ЖЭК!", 5: "ХОДИЛ. ТАМ ТОЖЕ ШКАФ. ЗАНЯТ.",
  6: "И ДАВНО ТЫ ТУТ?!", 7: "С ТВОЕГО ПЕРЕЕЗДА. Я КОРОБКИ ПОМОГАЛ НОСИТЬ.", 8: "ТЫ НЕ ПОМОГАЛ!",
  9: "КОРОБКУ С КИРИКАМИ. К СЕБЕ.", 10: "ТАК ВОТ КУДА ОНА ДЕЛАСЬ!", 11: "ДИМОЧКА, ПОКУШАЛ?",
  12: "МАМ, У МЕНЯ В ШКАФУ МОНСТР!!", 13: "ЗДРАВСТВУЙТЕ, ЛЮДМИЛА ПЕТРОВНА.", 14: "ОЙ, КАКОЙ ВЕЖЛИВЫЙ МАЛЬЧИК! ВОТ С КОГО ПРИМЕР БЕРИ.",
  15: "КИРИКОВ НЕ ОСТАЛОСЬ!!", 16: "Я ТЕБЕ ОСТАВИЛ. С ХРЕНОМ.", 17: "ТАКИХ НЕ БЫВАЕТ!", 18: "В ДЕРЕВНЕ БЫВАЮТ.",
  19: "ЭТО ЛУЧШИЕ КИРИКИ В МОЕЙ ЖИЗНИ, И Я ТЕБЯ НЕНАВИЖУ!", 20: "ОНА… ЖИВАЯ?", 21: "НУ ВСЁ, ВАЛЕРА!",
  22: "АААА, НАХУЙ!!", 23: "ОНА ТЕБЯ ТОЖЕ НЕ ЛЮБИТ.", 24: "КОММУНАЛКУ ПОПОЛАМ.",
  25: "ЧТО ЕСЛИ В ТВОЁМ ШКАФУ ЖИВЁТ МОНСТР… И ЖРЁТ ТВОИ КИРИКИ?", 26: "А КТО ЖИВЁТ В ВАШЕМ ШКАФУ? 👇",
};
const NAME: Record<string, string> = { dima: "ДИМА", valera: "ВАЛЕРА", mama: "МАМА", narrator: "" };

/* ── таймлайн ── */
const ORDER = [25, ...Array.from({ length: 25 }, (_, i) => i), 26];
const gapBefore = (i: number, prevWho: string) => {
  if (i === 25) return 0.3;
  if (i === 0) return 0.25;
  if (i === 11) return 1.0; // звонок
  if (i === 15) return 0.7; // склейка на кухню
  if (i === 22) return 0.35;
  if (i === 26) return 0.8;
  const w = V[i].who;
  if (w === "valera" && prevWho !== "valera") return 0.4; // флегматичная пауза
  return 0.22;
};
type Seg = { i: number; who: string; a: number; b: number };
export const TL: Seg[] = (() => {
  let t = 0, prev = "";
  return ORDER.map((i) => {
    t += gapBefore(i, prev);
    const s = { i, who: V[i].who, a: t, b: t + V[i].dur };
    t = s.b;
    prev = s.who;
    return s;
  });
})();
const at = (i: number) => TL.find((s) => s.i === i)!;
export const SHKAF_FRAMES = Math.ceil((TL[TL.length - 1].b + 1.6) * FPS);
const CUT = at(15).a - 0.45; // переход в кухню
const LIGHT_ON = at(0).a - 0.3;

/* ── позы: запястья в локальных координатах ── */
type P2 = [number, number];
type DPose = { R: P2; L: P2; item?: "phone" | "empty" | "pack" | "bottle"; shake?: number };
type VPose = { R: P2; L: P2; item?: "pack"; shake?: number };
const DP: Record<string, DPose> = {
  rest: { R: [80, -360], L: [-100, -340] },
  point: { R: [250, -600], L: [-100, -340] },
  fists: { R: [120, -640], L: [-140, -600], shake: 1 },
  phone: { R: [120, -740], L: [-100, -340], item: "phone" },
  shakePack: { R: [130, -760], L: [-110, -330], item: "empty", shake: 2 },
  eat: { R: [70, -650], L: [-100, -340], item: "pack" },
  holdPack: { R: [90, -470], L: [-100, -340], item: "pack" },
  bottle: { R: [150, -640], L: [-100, -340], item: "bottle", shake: 1.5 },
  open: { R: [110, -680], L: [-20, -700], item: "bottle" },
  wet: { R: [60, -380], L: [-90, -360] },
};
const VPs: Record<string, VPose> = {
  eatDark: { R: [150, -1180], L: [-118, -470], item: "pack" },
  hold: { R: [270, -800], L: [-118, -470], item: "pack" },
  hang: { R: [118, -470], L: [-118, -470] },
  wave: { R: [300, -1160], L: [-118, -470] },
  shrug: { R: [260, -760], L: [-260, -760] },
  offer: { R: [420, -720], L: [-118, -470], item: "pack" },
  tremble: { R: [220, -950], L: [-40, -950], shake: 1 },
};
/** по каждой реплике: поза Димы, поза Валеры, злость Димы, наклон Валеры, удар камерой */
const PLAN: Record<number, { d: string; v: string; rage?: number; lean?: number; punch?: number }> = {
  25: { d: "rest", v: "eatDark", lean: 16 },
  0: { d: "point", v: "hold", rage: 0.9, lean: 14, punch: 1 },
  1: { d: "point", v: "hold", lean: 14 },
  2: { d: "fists", v: "hold", rage: 0.9, lean: 14, punch: 1 },
  3: { d: "rest", v: "wave", lean: 3 },
  4: { d: "point", v: "hang", rage: 0.9, lean: 5 },
  5: { d: "rest", v: "shrug", lean: 5 },
  6: { d: "point", v: "hang", rage: 0.8, lean: 6 },
  7: { d: "rest", v: "shrug", lean: 6 },
  8: { d: "fists", v: "hang", rage: 0.9, lean: 6 },
  9: { d: "rest", v: "hold", lean: 8 },
  10: { d: "fists", v: "hold", rage: 1, lean: 8, punch: 1 },
  11: { d: "phone", v: "hang", lean: 6 },
  12: { d: "phone", v: "hang", rage: 0.6, lean: 6, punch: 0.7 },
  13: { d: "phone", v: "wave", lean: 18 },
  14: { d: "phone", v: "hang", lean: 8 },
  15: { d: "shakePack", v: "hang", rage: 1, lean: 8, punch: 1.2 },
  16: { d: "rest", v: "offer", lean: 12 },
  17: { d: "point", v: "offer", rage: 0.7, lean: 12 },
  18: { d: "holdPack", v: "hang", lean: 8 },
  19: { d: "eat", v: "hang", rage: 0.5, lean: 8 },
  20: { d: "holdPack", v: "tremble", lean: -4 },
  21: { d: "bottle", v: "tremble", rage: 0.3, lean: -6 },
  22: { d: "open", v: "hang", rage: 1, lean: -8, punch: 1.3 },
  23: { d: "wet", v: "hang", lean: 6 },
  24: { d: "wet", v: "offer", lean: 10 },
  26: { d: "wet", v: "offer", lean: 10 },
};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (k: number) => k * k * (3 - 2 * k);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp2 = (a: P2, b: P2, k: number): P2 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const envAt = (s: Seg, t: number) => {
  if (t < s.a || t > s.b) return 0;
  const e = V[s.i].env;
  const k = (t - s.a) * FPS;
  const i0 = Math.floor(k);
  return lerp(e[Math.min(i0, e.length - 1)] ?? 0, e[Math.min(i0 + 1, e.length - 1)] ?? 0, k - i0);
};

/** состояние сцены в момент t */
const stateAt = (t: number) => {
  let k = 0;
  for (let j = 0; j < TL.length; j++) if (TL[j].a - 0.18 <= t) k = j;
  const cur = TL[k], prev = TL[Math.max(0, k - 1)];
  const bl = ease(clamp((t - (cur.a - 0.18)) / 0.32));
  const pc = PLAN[cur.i], pp = PLAN[prev.i];
  const dA = DP[pp.d], dB = DP[pc.d], vA = VPs[pp.v], vB = VPs[pc.v];
  const speaking = TL.find((s) => t >= s.a && t <= s.b);
  const env = speaking ? envAt(speaking, t) : 0;
  // злость Димы держится на реплике и плавно сходит за 0.5 с после неё — потом обычное лицо
  let rage = 0;
  for (const s of TL) {
    if (s.who !== "dima") continue;
    const r = PLAN[s.i].rage ?? 0;
    if (t >= s.a - 0.1 && t <= s.b) rage = Math.max(rage, r);
    else if (t > s.b && t < s.b + 0.5) rage = Math.max(rage, r * (1 - (t - s.b) / 0.5));
  }
  // удар камерой
  let punch = 0;
  for (const s of TL) {
    const p = PLAN[s.i].punch ?? 0;
    if (p && t >= s.a) punch = Math.max(punch, p * Math.exp(-(t - s.a) * 4));
  }
  return {
    cur, speaking, env, rage, punch,
    d: { R: lerp2(dA.R, dB.R, bl), L: lerp2(dA.L, dB.L, bl), item: bl > 0.5 ? dB.item : dA.item, shake: lerp(dA.shake ?? 0, dB.shake ?? 0, bl) },
    v: { R: lerp2(vA.R, vB.R, bl), L: lerp2(vA.L, vB.L, bl), item: bl > 0.5 ? vB.item : vA.item, shake: lerp(vA.shake ?? 0, vB.shake ?? 0, bl) },
    lean: lerp(pp.lean ?? 6, pc.lean ?? 6, bl),
  };
};

/* ── оверлеи ── */
const wrap = (text: string, max: number) => {
  const words = text.split(" ");
  const lines: string[] = [];
  let cur = "";
  for (const w of words) {
    if (cur && (cur + " " + w).length > max) { lines.push(cur); cur = w; } else cur = cur ? cur + " " + w : w;
  }
  if (cur) lines.push(cur);
  return lines;
};
const Sub = ({ text, who, k }: { text: string; who: string; k: number }) => {
  const lines = wrap(text, 22);
  const fs = Math.min(68, 1330 / Math.max(...lines.map((l) => l.length)));
  const pop = 1 + 0.08 * Math.exp(-k * 10);
  return (
    <g transform={`translate(540 1200) scale(${pop}) translate(-540 -1200)`}>
      {who && (
        <g>
          <rect x={540 - who.length * 9 - 14} y={1096} width={who.length * 18 + 28} height={34} rx={6} fill="#f4f1e6" />
          <text x={540} y={1120} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#16120e">{who}</text>
        </g>
      )}
      {lines.map((l, i) => (
        <text key={i} x={540} y={1196 + i * fs * 1.08} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={fs} fill={who ? "#fff" : "#ffe08a"} stroke="#000" strokeWidth={12} paintOrder="stroke" strokeLinejoin="round">{l}</text>
      ))}
    </g>
  );
};

/** большой экран видеозвонка с мамой: рот по огибающей */
const MamaCall = ({ k, mouth }: { k: number; mouth: number }) => {
  const y = lerp(-700, 0, ease(clamp(k)));
  return (
    <g transform={`translate(330 ${y - 40}) scale(0.72) translate(-300 0)`}>
      <rect x={300} y={150} width={480} height={640} rx={42} fill="#121418" stroke="#16120e" strokeWidth={8} />
      <rect x={324} y={190} width={432} height={572} rx={22} fill="#d9c3a6" />
      <rect x={324} y={190} width={432} height={572} rx={22} fill="#6a8a6a" opacity={0.35} />
      <path d="M364 762 C380 600 700 600 716 762 Z" fill="#7b4fa0" stroke="#16120e" strokeWidth={5} />
      <ellipse cx={540} cy={470} rx={112} ry={128} fill="#f0c2a0" stroke="#16120e" strokeWidth={6} />
      <path d="M420 470 C410 300 670 300 660 470 C640 400 560 380 540 390 C510 380 440 400 420 470 Z" fill="#8a4b2a" stroke="#16120e" strokeWidth={5} />
      {[-1, 1].map((d) => (
        <g key={d}>
          <ellipse cx={540 + d * 42} cy={470} rx={16} ry={18} fill="#fff" stroke="#16120e" strokeWidth={4} />
          <circle cx={540 + d * 42} cy={474} r={7} fill="#16120e" />
          <path d={`M${540 + d * 42 - 18} 444 Q${540 + d * 42} 434 ${540 + d * 42 + 18} 444`} stroke="#16120e" strokeWidth={4} fill="none" />
        </g>
      ))}
      <ellipse cx={498} cy={520} rx={18} ry={10} fill="#e89a86" opacity={0.6} />
      <ellipse cx={582} cy={520} rx={18} ry={10} fill="#e89a86" opacity={0.6} />
      <ellipse cx={540} cy={545} rx={26} ry={4 + mouth * 22} fill="#5a1a1a" stroke="#16120e" strokeWidth={4} />
      <text x={540} y={232} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={30} fill="#fff" stroke="#000" strokeWidth={6} paintOrder="stroke">МАМА ❤ 00:{String(Math.max(0, Math.floor(k * 0.4))).padStart(2, "0")}</text>
    </g>
  );
};

/** фонтан газявы из бутылки в лицо */
const Spray = ({ from, to, k }: { from: P2; to: P2; k: number }) => {
  if (k <= 0 || k > 1) return null;
  return (
    <g>
      {Array.from({ length: 46 }, (_, i) => {
        const ph = (i * 0.137 + k * 2.4) % 1;
        const x = lerp(from[0], to[0], ph) + Math.sin(i * 7.1) * 30 * ph;
        const y = lerp(from[1], to[1], ph) - Math.sin(ph * Math.PI) * 90 + Math.cos(i * 3.3) * 18 * ph;
        return <circle key={i} cx={x} cy={y} r={5 + (i % 4) * 3.5 * (1 - ph * 0.5)} fill={i % 3 ? "#e8f8e0" : "#9be08a"} opacity={0.85 * (1 - k * 0.4)} />;
      })}
    </g>
  );
};

/* ── сцены ── */
const ROOM_V = { x: -0.75, z: -1.95 };
const ROOM_D = { x: 0.6, z: -0.6 };
const KIT_V = { x: 0.85, z: -1.0 };

const DimaItem = ({ item }: { item?: string }) => {
  if (item === "phone") return <g transform="scale(-1 1)"><Phone /></g>;
  if (item === "empty") return <Kiriki empty />;
  if (item === "pack") return <Kiriki />;
  if (item === "bottle") return <g transform="scale(0.55) translate(0 110)"><Gazyava x={0} y={0} /></g>;
  return null;
};

export const Shkaf = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const S = stateAt(t);
  const kitchen = t >= CUT;
  // свет в комнате: темно на хуке, щелчок с миганием
  const light = kitchen ? 1 : t < LIGHT_ON ? 0.03 : t < LIGHT_ON + 0.25 ? (Math.sin((t - LIGHT_ON) * 90) > 0 ? 0.8 : 0.15) : 1;
  const dimaSpeaking = S.speaking?.who === "dima";
  const valeraSpeaking = S.speaking?.who === "valera";
  const mouthD = dimaSpeaking ? clamp(S.env * 1.25) : 0;
  const talkV = valeraSpeaking ? clamp(S.env * 1.1) : 0;
  const shk = (amp: number, sp: number) => [Math.sin(t * sp) * amp, Math.cos(t * sp * 1.3) * amp * 0.6] as P2;
  const dShake = shk(S.d.shake * 18 * (dimaSpeaking ? 0.5 + S.env : 0.3), 31);
  const vShake = shk(S.v.shake * 10, 43);
  // жесты во время речи: рука «качает» в такт словам
  const gest = (amp: number, e: number) => [Math.sin(t * 7) * amp * e, -Math.abs(Math.sin(t * 5.5)) * amp * e] as P2;
  const dg = dimaSpeaking ? gest(26, S.env) : ([0, 0] as P2);
  const vg = valeraSpeaking ? gest(16, S.env) : ([0, 0] as P2);
  // жевание: рука с пачкой ходит ко рту
  const chew = S.cur.i === 19 ? Math.max(0, Math.sin(t * 6)) * 60 : 0;
  const dR: P2 = [S.d.R[0] + dShake[0] + dg[0], S.d.R[1] + dShake[1] + dg[1] - chew];
  const dL: P2 = [S.d.L[0] + dShake[0] * 0.6, S.d.L[1] + dShake[1] * 0.6];
  const vR: P2 = [S.v.R[0] + vShake[0] + vg[0], S.v.R[1] + vShake[1] + vg[1] + (S.cur.i === 25 ? Math.sin(t * 5) * 26 : 0)];
  const vL: P2 = [S.v.L[0] - vShake[0], S.v.L[1] + vShake[1]];
  const bobD = dimaSpeaking ? -S.env * 8 : 0;
  // Валера на «Валера. Сосед снизу» разгибается до потолка
  const s3 = at(3);
  const unbend = t >= s3.a - 0.2 && t < s3.a + 1.2 ? 1 - ease(clamp((t - s3.a + 0.2) / 1.0)) : 0;
  const lean = S.lean + unbend * 24;

  // проекции
  let vx: number, vy: number, sV: number, dx: number, dy: number, sD: number;
  if (kitchen) {
    const { proj: kp, ppm: kppm } = kitchenProj;
    sV = (kppm(KIT_V.x, KIT_V.z) * 2.4) / 1500;
    [vx, vy] = kp(KIT_V.x, 0, KIT_V.z);
    sD = (kppm(STOOL.x, STOOL.z) * 1.75) / 830;
    [dx] = kp(STOOL.x, 0.32, STOOL.z);
    [, dy] = kp(STOOL.x + 0.375, 0, STOOL.z);
    // на «Ну всё, Валера» и фонтане Валера пятится к проёму
    const back = ease(clamp((t - at(21).a) / 1.2)) * (1 - ease(clamp((t - at(23).a) / 1.0)));
    vx += back * 60;
  } else {
    sV = (roomPpm(ROOM_V.x, ROOM_V.z) * 2.4) / 1500;
    [vx, vy] = roomProj(ROOM_V.x, 0, ROOM_V.z);
    sD = (roomPpm(ROOM_D.x, ROOM_D.z) * 1.75) / 830;
    [dx] = roomProj(ROOM_D.x, 0.32, ROOM_D.z);
    [, dy] = roomProj(ROOM_D.x - 0.375, 0, ROOM_D.z);
  }
  vx += Math.sin(t * 1.3) * 4;
  const flipD = !kitchen; // в комнате Дима справа и смотрит влево
  const dir = flipD ? -1 : 1;
  const head: P2 = [dx + dir * 6 * sD, dy - 540 * sD + bobD];
  const hand: P2 = [dx + dir * (dR[0]) * sD, dy + (dR[1] + 150) * sD];

  // фонтан и мокрое лицо
  const s22 = at(22);
  const sprayK = (t - (s22.a + 0.15)) / 1.7;
  const wet = t > s22.a + 0.4;

  // удар камерой + тряска на криках
  const scream = dimaSpeaking ? S.rage * S.env : 0;
  const zoom = 1 + S.punch * 0.06;
  const camX = Math.sin(t * 47) * 7 * scream + Math.sin(t * 61) * 10 * (sprayK > 0 && sprayK < 0.6 ? 1 : 0);
  const camY = Math.cos(t * 53) * 6 * scream;
  // склейка: короткий «вжух» затемнением
  const cutFade = clamp(1 - Math.abs(t - CUT) / 0.18);

  const call = at(11), callEnd = at(14).b;
  const callK = t >= call.a - 0.9 && t <= callEnd + 0.4 ? (t - (call.a - 0.9)) / 0.4 : -1;
  const mamaMouth = S.speaking?.who === "mama" ? clamp(S.env * 1.2) : 0;
  const callOut = t > callEnd ? 1 - (t - callEnd) / 0.4 : 1;

  const sub = S.speaking ?? (t > at(26).b ? at(26) : undefined);
  const outro = t >= at(26).a - 0.1;

  return (
    <AbsoluteFill style={{ background: "#080806", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${camX}px, ${camY}px) scale(${zoom})`, transformOrigin: "50% 45%" }}>
        {kitchen ? <Kitchen3D light={light} /> : <Room3D light={light} />}
        <AbsoluteFill>
          <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
            <RimDefs />
            <RimCold />
            <ValeraBlack id="v" x={vx} y={vy} s={sV} t={t} flip={kitchen} lean={lean} talk={talkV} look={1}
              R={{ w: vR, item: S.v.item === "pack" ? (kitchen ? <g transform="scale(-1 1)"><Kiriki s={1.3} /></g> : <Kiriki s={1.3} />) : undefined }} L={{ w: vL }} />
            <g style={{ filter: `brightness(${0.2 + 0.8 * light})` }}>
              <DimaFlat x={dx} y={dy} s={sD} t={t} sit={1} flip={flipD} R={{ w: dR, item: <DimaItem item={S.d.item} /> }} L={{ w: dL }}
                mouth={S.cur.i === 21 && dimaSpeaking ? Math.max(mouthD, 0.3) : mouthD} rage={S.rage} look={1} />
            </g>
            {wet && Array.from({ length: 9 }, (_, i) => {
              const ph = (t * 0.8 + i * 0.37) % 1;
              return <ellipse key={i} cx={head[0] - 60 * sD + (i * 37 % 120) * sD} cy={head[1] - 40 * sD + ph * 160 * sD} rx={5} ry={8} fill="#bfe8ff" opacity={0.8 * (1 - ph)} />;
            })}
            <Spray from={[hand[0], hand[1] - 70 * sD]} to={head} k={sprayK} />
            {callK > 0 && <g opacity={clamp(callOut)}><MamaCall k={callK} mouth={mamaMouth} /></g>}
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
      <Film />
      <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          {sub && !outro && <Sub text={SUBS[sub.i]} who={NAME[sub.who]} k={t - sub.a} />}
          {outro && (
            <g opacity={clamp((t - at(26).a + 0.1) / 0.3)}>
              <rect x={90} y={760} width={900} height={300} rx={36} fill="#f4f1e6" stroke="#16120e" strokeWidth={8} />
              <text x={540} y={880} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={64} fill="#16120e">А КТО ЖИВЁТ</text>
              <text x={540} y={970} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={64} fill="#16120e">В ВАШЕМ ШКАФУ? 👇</text>
            </g>
          )}
          <rect width={1080} height={1920} fill="#000" opacity={cutFade} />
        </svg>
      </AbsoluteFill>

      {/* звук */}
      <Audio src={staticFile("audio/shkaf/sfx_hum.mp3")} loop volume={0.22} />
      <Sequence from={Math.round(0.2 * FPS)} durationInFrames={Math.round((LIGHT_ON - 0.2) * FPS)}>
        <Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.7} />
      </Sequence>
      <Sequence from={Math.round(LIGHT_ON * FPS)}><Audio src={staticFile("audio/shkaf/sfx_switch.mp3")} volume={0.8} /></Sequence>
      <Sequence from={Math.round((call.a - 0.95) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_call.mp3")} volume={0.55} /></Sequence>
      <Sequence from={Math.round((CUT - 0.25) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_pop.mp3")} volume={0.6} /></Sequence>
      <Sequence from={Math.round(at(15).a * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.7} /></Sequence>
      <Sequence from={Math.round(at(19).a * FPS)} durationInFrames={Math.round(V[19].dur * FPS)}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.35} /></Sequence>
      <Sequence from={Math.round(at(20).a * FPS)} durationInFrames={Math.round((s22.a - at(20).a) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_fizz.mp3")} loop volume={0.5} /></Sequence>
      <Sequence from={Math.round((s22.a + 0.1) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_spray.mp3")} volume={0.9} /></Sequence>
      {TL.map((s) => (
        <Sequence key={s.i} from={Math.round(s.a * FPS)} durationInFrames={Math.ceil(V[s.i].dur * FPS) + 2}>
          <Audio src={staticFile(`audio/shkaf/v${s.i}.mp3`)} volume={s.who === "narrator" ? 1.0 : 1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
