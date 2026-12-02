import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { DimaFlat, RimCold, RimDefs, TEMA_PAL, ValeraBlack } from "./chars2";
import { Room3D, ppm as roomPpm, proj as roomProj, View } from "./Room3D";
import { Hall3D, hallProj } from "./Hall3D";
import { Kitchen3D, kitchenProj, STOOL } from "./Kitchen3D";
import { Film, Gazyava, Kiriki, Phone } from "./ShkafTest";
import { MamaCallScreen } from "./MamaCall";
import VO from "../../public/audio/shkaf/vo.json";

/* «Сосед в шкафу» — полный ролик. Тайминг строится из длительностей реплик (vo.json),
   рты двигаются по огибающей громкости (30 значений в секунду = кадры), позы плавно перетекают. */
export const FPS = 30;
type Line = { id: string; who: string; dur: number; text: string; env: number[] };
const V = VO as Line[];

const SUBS: Record<number, string> = {
  27: "КОРОЧЕ! ПРИШЁЛ Я С РАБОТЫ… Я, СУКА, ЗАЕБАЛСЯ!!", 28: "ТАК! ГДЕ МОИ КИРИКИ?! ТУТ ЖЕ ЛЕЖАЛИ!", 29: "ЧЁ ЗА ХРУСТ?..", 30: "А-А-А-А-А!!",
  31: "НАЧАЛЬНИК — МУДАК! МАРШРУТКА — СЛОМАЛАСЬ! ЕЩЁ И ДОЖДЬ ХУЯРИТ!!", 32: "НО ДОМА МЕНЯ ЖДУТ… КИРИКИ! С БЕКОНОМ! ПОСЛЕДНЯЯ ПАЧКА!",
  33: "В СТОЛЕ НЕТ! ПОД ПОДУШКОЙ НЕТ!!", 34: "Я ЧЁ, ВО СНЕ ИХ ЖРУ, ПО-ТВОЕМУ?!", 35: "ЕСЛИ ЭТО ОПЯТЬ ТАРАКАНЫ… Я СЪЕЗЖАЮ.",
  36: "ТЫ ВСЕГДА ЗАЕБАЛСЯ.", 37: "БЫВАЕТ.", 38: "ПОДЕЛИШЬСЯ?", 39: "ХУЙ ТЕБЕ!", 40: "МОЖЕТ, САМ СОЖРАЛ?", 41: "ТАРАКАНЫ, НАВЕРНОЕ.",
  42: "НУ… ЭТО НЕ ТАРАКАНЫ.", 43: "ЛОГИЧНО.", 44: "ПОМОГАЛ, КСТАТИ. Я ВИДЕЛ.", 45: "ВЕЖЛИВЫЙ.", 46: "БЫВАЮТ.", 47: "КРАСИВО.",
  48: "ЗДАРОВА.", 49: "ЖИЗА.", 50: "ДЕТЕКТИВ, БЛИН.", 51: "О, С ХРЕНОМ. МОИ ЛЮБИМЫЕ.", 52: "ДАЙ ПОПРОБОВАТЬ.", 53: "ЩАС УЗНАЕМ.", 54: "А Я ТОГДА НА АНТРЕСОЛИ.",
  0: "Э, СУКА, ЭТО МОИ КИРИКИ!", 1: "БЫ-ЛИ-И…", 2: "ТЫ КТО НАХУЙ ТАКОЙ?! ВЫЛЕЗАЙ!",
  3: "ВАЛЕРА. СОСЕД СНИЗУ. У ТЕБЯ В ШКАФУ ТЕПЛЕЕ.", 4: "ТАК ИДИ В ЖЭК!", 5: "ХОДИЛ. ТАМ ТОЖЕ ШКАФ. ЗАНЯТ.",
  6: "И ДАВНО ТЫ ТУТ?!", 7: "С ТВОЕГО ПЕРЕЕЗДА. Я КОРОБКИ ПОМОГАЛ НОСИТЬ.", 8: "ТЫ НЕ ПОМОГАЛ!",
  9: "КОРОБКУ С КИРИКАМИ. К СЕБЕ.", 10: "ТАК ВОТ КУДА ОНА ДЕЛАСЬ!", 11: "ДИМОЧКА, ПОКУШАЛ?",
  12: "МАМ, У МЕНЯ В ШКАФУ МОНСТР!!", 13: "ЗДРАВСТВУЙТЕ, ЛЮДМИЛА ПЕТРОВНА.", 14: "ОЙ, КАКОЙ ВЕЖЛИВЫЙ МАЛЬЧИК! ВОТ С КОГО ПРИМЕР БЕРИ.",
  15: "КИРИКОВ НЕ ОСТАЛОСЬ!!", 16: "Я ТЕБЕ ОСТАВИЛ. С ХРЕНОМ.", 17: "ТАКИХ НЕ БЫВАЕТ!", 18: "В ДЕРЕВНЕ БЫВАЮТ.",
  19: "ЭТО ЛУЧШИЕ КИРИКИ В МОЕЙ ЖИЗНИ, И Я ТЕБЯ НЕНАВИЖУ!", 20: "ОНА… ЖИВАЯ?", 21: "НУ ВСЁ, ВАЛЕРА!",
  22: "АААА, НАХУЙ!!", 23: "ОНА ТЕБЯ ТОЖЕ НЕ ЛЮБИТ.", 24: "КОММУНАЛКУ ПОПОЛАМ.",
  25: "ЧТО ЕСЛИ В ТВОЁМ ШКАФУ ЖИВЁТ МОНСТР… И ЖРЁТ ТВОИ КИРИКИ?", 26: "А КТО ЖИВЁТ В ВАШЕМ ШКАФУ? 👇",
};
const NAME: Record<string, string> = { dima: "ДИМА", valera: "ВАЛЕРА", mama: "МАМА", tema: "ТЁМА", narrator: "" };

/* ── таймлайн ── */
// диалог: Дима + друг Тёма (флегматик) — Тёма вставляет по слову по всему ролику
const ORDER = [27, 36, 31, 37, 32, 38, 39, 28, 33, 40, 34, 29, 41, 35, 30, 42,
  0, 1, 48, 2, 3, 43, 4, 5, 49, 6, 7, 44, 8, 9, 10, 50, 11, 12, 13, 14, 45, 15, 16, 51, 17, 18, 46, 19, 52, 20, 53, 21, 22, 47, 23, 24, 54];
const gapBefore = (i: number, prevWho: string) => {
  if (i === 27) return 2.1; // ключи, дверь медленно открывается, свет из подъезда
  if (i === 28) return 1.45; // склейка: дверь комнаты, входит в темноту
  if (i === 29) return 1.2; // хруст из шкафа
  if (i === 30) return 1.3; // открывает шкаф, рык
  if (i === 33) return 0.3;
  if (i === 42) return 0.35;
  if (i === 0) return 0.35; // щелчок света
  if (i === 3) return 1.0; // тапок, рык, Валера вылезает
  if (i === 11) return 0.7; // звонок
  if (i === 15) return 0.45; // склейка на кухню
  if (i === 22) return 0.2;
  const w = V[i].who;
  if (w === "valera" && prevWho !== "valera") return 0.16; // короткая флегматичная пауза
  return 0.08;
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
const CUT = at(15).a - 0.3; // переход в кухню
const LIGHT_ON = at(0).a - 0.3;
const HALL_END = at(39).b + 0.3; // прихожая → комната

/* ── позы: запястья в локальных координатах ── */
type P2 = [number, number];
type DPose = { R: P2; L: P2; item?: "phone" | "empty" | "pack" | "bottle"; shake?: number };
type VPose = { R: P2; L: P2; item?: "pack"; shake?: number };
const DP: Record<string, DPose> = {
  rest: { R: [104, -306], L: [-104, -306] },
  point: { R: [250, -600], L: [-104, -306] },
  fists: { R: [120, -640], L: [-140, -600], shake: 1 },
  phone: { R: [120, -740], L: [-104, -306], item: "phone" },
  shakePack: { R: [130, -760], L: [-110, -330], item: "empty", shake: 2 },
  eat: { R: [70, -650], L: [-104, -306], item: "pack" },
  holdPack: { R: [90, -470], L: [-104, -306], item: "pack" },
  bottle: { R: [150, -640], L: [-104, -306], item: "bottle", shake: 1.5 },
  open: { R: [110, -680], L: [-20, -700], item: "bottle" },
  wet: { R: [100, -312], L: [-100, -312] },
  search: { R: [210, -470], L: [-40, -460], shake: 0.8 },
  panic: { R: [150, -780], L: [-150, -780], shake: 2 },
};
const VPs: Record<string, VPose> = {
  eatDark: { R: [150, -1180], L: [-118, -470], item: "pack" },
  caught: { R: [140, -1200], L: [-160, -700], item: "pack" },
  hold: { R: [270, -800], L: [-118, -470], item: "pack" },
  hang: { R: [118, -470], L: [-118, -470] },
  wave: { R: [300, -1160], L: [-118, -470] },
  shrug: { R: [260, -760], L: [-260, -760] },
  offer: { R: [420, -720], L: [-118, -470], item: "pack" },
  tremble: { R: [220, -950], L: [-40, -950], shake: 1 },
  roar: { R: [320, -1050], L: [-300, -1050], shake: 0.6 },
};
/** по каждой реплике: поза Димы, поза Валеры, злость Димы, наклон Валеры, удар камерой */
const PLAN: Record<number, { d: string; v: string; rage?: number; lean?: number; punch?: number }> = {
  25: { d: "rest", v: "eatDark", lean: 16 },
  27: { d: "fists", v: "eatDark", rage: 0.85, lean: 3, punch: 0.6 },
  31: { d: "fists", v: "eatDark", rage: 0.95, lean: 3, punch: 0.5 },
  32: { d: "point", v: "eatDark", rage: 0.5, lean: 3 },
  33: { d: "search", v: "eatDark", rage: 0.7, lean: 3 },
  34: { d: "point", v: "eatDark", rage: 0.9, lean: 3 },
  35: { d: "rest", v: "eatDark", lean: 3 },
  36: { d: "rest", v: "eatDark", lean: 3 },
  37: { d: "rest", v: "eatDark", lean: 3 },
  38: { d: "rest", v: "eatDark", lean: 3 },
  39: { d: "point", v: "eatDark", rage: 0.8, lean: 3 },
  40: { d: "search", v: "eatDark", lean: 3 },
  41: { d: "rest", v: "eatDark", lean: 3 },
  42: { d: "panic", v: "caught", lean: 8 },
  43: { d: "rest", v: "wave", lean: 4 },
  44: { d: "rest", v: "hang", lean: 6 },
  45: { d: "phone", v: "wave", lean: 10 },
  46: { d: "holdPack", v: "hang", lean: 8 },
  47: { d: "wet", v: "hang", lean: 6 },
  48: { d: "point", v: "caught", lean: 8 },
  49: { d: "rest", v: "shrug", lean: 5 },
  50: { d: "fists", v: "hold", lean: 8 },
  51: { d: "rest", v: "offer", lean: 12 },
  52: { d: "eat", v: "hang", lean: 8 },
  53: { d: "holdPack", v: "tremble", lean: -4 },
  54: { d: "wet", v: "offer", lean: 10 },
  28: { d: "search", v: "eatDark", rage: 0.7, lean: 3 },
  29: { d: "rest", v: "eatDark", lean: 3 },
  30: { d: "panic", v: "roar", rage: 1, lean: 3, punch: 1.3 },
  0: { d: "point", v: "caught", rage: 0.9, lean: 8, punch: 1 },
  1: { d: "point", v: "caught", lean: 8 },
  2: { d: "fists", v: "hold", rage: 0.9, lean: 12, punch: 1 },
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
const ROOM_D = { x: 0.3, z: -0.8 }; // Дима после палева стоит в центре (x−0.375)
const KIT_V = { x: 0.85, z: -1.0 };

const DimaItem = ({ item }: { item?: string }) => {
  if (item === "phone") return <g transform="scale(-1 1)"><Phone /></g>;
  if (item === "empty") return <Kiriki empty />;
  if (item === "pack") return <Kiriki />;
  if (item === "bottle") return <g transform="scale(0.55) translate(0 110)"><Gazyava x={0} y={0} /></g>;
  return null;
};

/* ── монтаж: план на каждую реплику (крупно говорящий / реакция / общий), внутри плана медленный наезд ── */
type Shot = "wide" | "D" | "V" | "DV" | "eyes" | "call" | "F";
/** план реплики; [план, доля реплики, план] — длинную реплику режем на два плана */
const SHOTS: Record<number, Shot | [Shot, number, Shot]> = {
  27: ["wide", 0.45, "D"], 28: "D", 29: "D", 30: ["eyes", 0.3, "D"],
  31: "D", 32: ["D", 0.55, "wide"], 33: "wide", 34: "D", 35: ["D", 0.5, "wide"], 39: "D",
  36: "F", 37: "F", 38: "F", 40: "F", 41: "F", 42: "F", 43: "F", 44: "F", 45: "F", 46: "F", 47: "F", 48: "F", 49: "F", 50: "F", 51: "F", 52: "F", 53: "F", 54: ["F", 0.5, "wide"],
  25: "eyes", 0: ["wide", 0.3, "D"], 1: "V", 2: "D", 3: "wide", 4: "D", 5: "V", 6: "DV", 7: ["V", 0.6, "D"], 8: "D", 9: "V", 10: "D",
  11: "call", 12: "D", 13: "V", 14: "call",
  15: ["wide", 0.25, "D"], 16: "V", 17: "D", 18: "V", 19: ["D", 0.6, "V"], 20: "V", 21: "D", 22: "D", 23: "V", 24: "DV",
};
const shotAt = (t: number): { shot: Shot; t0: number } => {
  let k = 0;
  for (let j = 0; j < TL.length; j++) if (TL[j].a - 0.1 <= t) k = j;
  const s = TL[k];
  const def = SHOTS[s.i] ?? "wide";
  if (Array.isArray(def)) {
    const split = s.a + (s.b - s.a) * def[1];
    return t < split ? { shot: def[0], t0: s.a - 0.1 } : { shot: def[2], t0: split };
  }
  return { shot: def, t0: s.a - 0.1 };
};
/** сидит ли Дима (1) или стоит (0) на реплике */
const SIT: Record<number, number> = { 48: 0, 49: 0, 50: 0, 51: 1, 52: 1, 53: 1, 54: 1, 31: 0, 32: 0, 33: 0, 34: 0, 35: 0, 36: 0, 37: 0, 38: 0, 39: 0, 40: 0, 41: 0, 42: 0, 43: 0, 44: 0, 45: 0, 46: 1, 47: 0, 27: 0, 28: 0, 29: 0, 30: 0, 25: 1, 0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 13: 0, 14: 0, 15: 0, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 0, 22: 0, 23: 1, 24: 1 };
const sitAt = (t: number) => {
  let k = 0;
  for (let j = 0; j < TL.length; j++) if (TL[j].a - 0.25 <= t) k = j;
  const cur = SIT[TL[k].i] ?? 1, prev = SIT[TL[Math.max(0, k - 1)].i] ?? 1;
  const kk = clamp((t - (TL[k].a - 0.25)) / 0.35);
  return { sit: lerp(prev, cur, ease(kk)), hop: prev !== cur ? Math.sin(kk * Math.PI) : 0 };
};
type Key = [number, number, number];
const pathAt = (K: Key[], t: number, speed = 9) => {
  if (t <= K[0][0]) return { x: K[0][1], z: K[0][2], walk: 0, d: 0 };
  for (let i = 0; i < K.length - 1; i++) {
    const [ta, xa, za] = K[i], [tb, xb, zb] = K[i + 1];
    if (t < tb) {
      const k = (t - ta) / (tb - ta);
      const moving = Math.hypot(xb - xa, zb - za) > 0.01;
      return { x: lerp(xa, xb, k), z: lerp(za, zb, k), walk: moving ? 1 : 0, d: (t - ta) * speed };
    }
  }
  const L = K[K.length - 1];
  return { x: L[1], z: L[2], walk: 0, d: 0 };
};
/** друг Тёма: в прихожей идёт за Димой, в комнате стоит у двери, на кухне — у стены за столом */
const ROOM_F = { x: 0.62, z: -1.0 }; // в зале сидит на краю кровати справа, хорошо видно; Валера слева, Дима в центре
const TEMA_SIT_T = () => HALL_END + 3.6;
const KIT_F = { x: 0.45, z: -1.85 };
const temaHall = (t: number) => {
  const a27 = at(27).a, b27 = at(27).b, a32 = at(32).a, b32 = at(32).b;
  return pathAt([[a27 - 0.35, 0.3, -3.15], [a27 + 0.3, 0.3, -2.5], [b27 + 0.4, 0.32, -2.05], [a32 + 0.3, 0.32, -2.05], [b32 + 0.3, 0.3, -1.4]], t, 7);
};
const temaRoom = (t: number) => pathAt([[HALL_END + 0.75, 1.25, -2.55], [HALL_END + 1.4, 0.9, -2.45], [HALL_END + 2.4, 0.3, -2.0], [HALL_END + 3.4, 0.25, -1.0], [HALL_END + 3.8, ROOM_F.x, ROOM_F.z]], t, 7);
const dimaHall = (t: number) => {
  const a27 = at(27).a, b27 = at(27).b, a32 = at(32).a, b32 = at(32).b;
  return pathAt([[a27 - 0.75, 0, -3.15], [a27 - 0.25, 0, -2.55], [a27 - 0.05, 0, -2.55], [b27, -0.15, -1.7], [a32, -0.15, -1.7], [b32, -0.15, -0.8]], t, 8);
};
const dimaPath = (t: number) => {
  const b29 = at(29).b, a30 = at(30).a, a33 = at(33).a, a34 = at(34).a, b34 = at(34).b;
  const K: Key[] = [
    [HALL_END + 0.15, 1.25, -2.55], [HALL_END + 1.55, 0.0, -1.7], [a33, 0.0, -1.7], [a33 + 1.0, -0.2, -1.0], [a34 + 0.3, -0.2, -1.0], [b34, 0.0, -1.4], [b29 + 0.15, 0.0, -1.4],
    [a30 - 0.8, -0.6, -1.6], [a30 + 0.1, -0.6, -1.6], [a30 + 0.65, ROOM_D.x - 0.375, ROOM_D.z],
  ];
  return pathAt(K, t);
};
/** выпуклая оболочка точек экрана — силуэт кровати, за которой стоит Тёма */
const hull = (pts: P2[]) => {
  const p = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o: P2, a: P2, b: P2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: P2[] = [], up: P2[] = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of [...p].reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  return [...lo.slice(0, -1), ...up.slice(0, -1)];
};
const BED_SIL = (() => {
  const pts: P2[] = [];
  for (const x of [0.5, 1.5]) for (const z of [-1.85, 0.2]) for (const y of [0, z < -1 ? 1.0 : 0.39]) pts.push(roomProj(x, y, z) as P2);
  return hull(pts).map((q) => q.join(",")).join(" ");
})();
const WARD = { x: -1.1, z: -2.52 }; // внутри шкафа в комнате (проём x −1.44…−0.76, z −2.59)

/** надпись-звук */
const Sfx = ({ text, x, y, k, c = "#ffe08a", rot = -8 }: { text: string; x: number; y: number; k: number; c?: string; rot?: number }) => {
  if (k < 0 || k > 1) return null;
  const sc = k < 0.15 ? lerp(0.4, 1.15, k / 0.15) : lerp(1.15, 1, clamp((k - 0.15) / 0.2));
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${sc})`} opacity={k > 0.75 ? (1 - k) / 0.25 : 1}>
      <text textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={96} fill={c} stroke="#16120e" strokeWidth={14} paintOrder="stroke" strokeLinejoin="round">{text}</text>
    </g>
  );
};

export const Shkaf = ({ audioOnly = false }: { audioOnly?: boolean }) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const S = stateAt(t);
  const kitchen = t >= CUT;
  const hall = t < HALL_END;
  // входная дверь в прихожей; в комнате — дверь из коридора, через которую он входит
  const hallDoor = ease(clamp((t - (at(27).a - 2.0)) / 1.6));
  const door = kitchen ? 1 : ease(clamp((t - (HALL_END - 0.05)) / 0.5));
  const ward = kitchen ? 1 : ease(clamp((t - (at(30).a - 0.75)) / 0.4));
  const light = kitchen ? 1 : t < LIGHT_ON ? 0.03 : t < LIGHT_ON + 0.25 ? (Math.sin((t - LIGHT_ON) * 90) > 0 ? 0.8 : 0.15) : 1;
  const dimaSpeaking = S.speaking?.who === "dima";
  const valeraSpeaking = S.speaking?.who === "valera";
  const mouthD = dimaSpeaking ? clamp(S.env * 1.3) : 0;
  const roarK = (t >= at(30).a - 0.4 && t < at(30).a + 1.2) || (t >= at(3).a - 0.75 && t < at(3).a - 0.05);
  const talkV = roarK ? 0.85 + Math.sin(t * 40) * 0.15 : valeraSpeaking ? clamp(S.env * 1.15) : 0;
  const shk = (amp: number, sp: number) => [Math.sin(t * sp) * amp, Math.cos(t * sp * 1.3) * amp * 0.6] as P2;
  const dShake = shk(S.d.shake * 20 * (dimaSpeaking ? 0.5 + S.env : 0.3), 31);
  const vShake = shk(S.v.shake * 12, 43);
  // жесты во время речи: рука «качает» в такт словам; в паузах — живое покачивание
  const gest = (amp: number, e: number) => [Math.sin(t * 7) * amp * e, -Math.abs(Math.sin(t * 5.5)) * amp * e] as P2;
  const dg = dimaSpeaking ? gest(34, S.env) : ([Math.sin(t * 1.7) * 8, Math.sin(t * 2.1) * 6] as P2);
  const vg = valeraSpeaking ? gest(22, S.env) : ([Math.sin(t * 1.1) * 14, Math.sin(t * 0.9) * 10] as P2);
  const hook = [27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41].includes(S.cur.i);
  // жевание: рука с пачкой ходит ко рту (Дима на 19, Валера в темноте на хуке)
  const chew = S.cur.i === 19 ? Math.max(0, Math.sin(t * 6)) * 60 : 0;
  const s2 = at(2);
  const throwK = clamp((t - (s2.b + 0.02)) / 0.45);
  const throwing = t > s2.b - 0.15 && t < s2.b + 0.5;
  const dR: P2 = throwing ? [lerp(60, 280, ease(clamp((t - s2.b + 0.15) / 0.2))), lerp(-560, -800, ease(clamp((t - s2.b + 0.15) / 0.2)))] : [S.d.R[0] + dShake[0] + dg[0], S.d.R[1] + dShake[1] + dg[1] - chew];
  const dL: P2 = [S.d.L[0] + dShake[0] * 0.6 + dg[0] * 0.4, S.d.L[1] + dShake[1] * 0.6];
  const vR: P2 = [S.v.R[0] + vShake[0] + vg[0], S.v.R[1] + vShake[1] + vg[1] + (hook ? Math.sin(t * 6) * 30 : 0)];
  const vL: P2 = [S.v.L[0] - vShake[0] - vg[0] * 0.5, S.v.L[1] + vShake[1]];
  const bobD = dimaSpeaking ? -S.env * 10 : 0;
  // Валера на «Валера. Сосед снизу» вылезает из шкафа и разгибается до потолка
  const s3 = at(3);
  const outK = ease(clamp((t - (s3.a - 0.75)) / 1.1));
  const unbend = t >= s3.a - 0.2 && t < s3.a + 1.4 ? 1 - ease(clamp((t - s3.a) / 1.2)) : t < s3.a ? 1 : 0;
  // в шкафу стоит почти ровно (голова в проёме), снаружи — наклон по плану реплики
  const lean = (kitchen ? S.lean : lerp(3, S.lean, outK)) + Math.sin(t * 0.8) * 2 + unbend * 0;
  const walkBob = outK > 0 && outK < 1 ? Math.abs(Math.sin(outK * Math.PI * 3)) * -14 : 0;
  const blink = t % 2.9 < 0.09 ? 1 : 0;
  // Дима: встаёт, когда орёт, садится в паузах
  const SD = sitAt(t);
  // страх: после хруста и особенно после палева Дима на спокойном лице трясётся
  const fearD = hall ? 0 : kitchen ? 0.75 : t < at(29).a ? 0.1 : t < at(30).a ? 0.6 : 1;
  const trem = fearD * (1 - Math.min(1, S.rage * 1.4)) * (dimaSpeaking ? 0.6 : 1);
  const tr = shk(trem * 9, 67);

  // проекции (в координатах полного кадра)
  let vx: number, vy: number, sV: number, dx: number, dy: number, sD: number;
  let walkA = 0, walkPh = 0;
  // Тёма
  const FP = hall ? temaHall(t) : kitchen ? { x: KIT_F.x, z: KIT_F.z, walk: 0, d: 0 } : temaRoom(t);
  const fProj = hall ? hallProj : kitchen ? kitchenProj : { proj: roomProj, ppm: roomPpm };
  const sF = (fProj.ppm(FP.x, FP.z) * 1.8) / 830;
  const [fx, fy0] = fProj.proj(FP.x, 0, FP.z);
  const fy = fy0 + (FP.walk ? -Math.abs(Math.sin(FP.d)) * 8 * sF : 0);
  const fSit = !hall && !kitchen ? ease(clamp((t - TEMA_SIT_T()) / 0.45)) : 0;
  const fShow = kitchen || (hall ? t > at(27).a - 0.35 : t > HALL_END + 0.7);
  const fHead: P2 = [fx - 6 * sF, fy + (-690 + fSit * 150) * sF];
  if (hall) {
    // прихожая: входит с лестницы, ставит пакет и идёт на камеру
    const H = dimaHall(t);
    sD = (hallProj.ppm(H.x, H.z) * 1.75) / 830;
    [dx, dy] = hallProj.proj(H.x, 0, H.z);
    walkA = H.walk * 0.8; walkPh = H.d;
    sV = 0; vx = -9999; vy = 0;
  } else if (kitchen) {
    const { proj: kp, ppm: kppm } = kitchenProj;
    sV = (kppm(KIT_V.x, KIT_V.z) * 2.4) / 1500;
    [vx, vy] = kp(KIT_V.x, 0, KIT_V.z);
    sD = (kppm(STOOL.x, STOOL.z) * 1.75) / 830;
    const [hx] = kp(STOOL.x, 0.32, STOOL.z);
    const [fx, fy] = kp(STOOL.x + 0.375, 0, STOOL.z);
    dx = lerp(fx, hx, SD.sit);
    dy = fy;
    // на «Ну всё, Валера» и фонтане Валера пятится к проёму
    const back = ease(clamp((t - at(21).a) / 1.0)) * (1 - ease(clamp((t - at(23).a) / 1.0)));
    vx += back * 70;
  } else {
    const vxz = { x: lerp(WARD.x, ROOM_V.x, outK), z: lerp(WARD.z, ROOM_V.z, outK) };
    sV = (roomPpm(vxz.x, vxz.z) * 2.4) / 1500;
    [vx, vy] = roomProj(vxz.x, 0, vxz.z);
    // в шкафу сидит сложившись (ниже на 0.75 м), вылезая — распрямляется
    vy += (1 - outK) * 0.75 * roomPpm(vxz.x, vxz.z);
    const P = dimaPath(t);
    sD = (roomPpm(P.x, P.z) * 1.75) / 830;
    const [hx] = roomProj(ROOM_D.x, 0.32, ROOM_D.z);
    const [fx, fy] = roomProj(P.x, 0, P.z);
    dx = lerp(fx, hx, SD.sit);
    dy = fy;
    walkA = P.walk;
    walkPh = P.d;
  }
  vy += walkBob * sV;
  vx += Math.sin(t * 1.3) * 4;
  dy -= SD.hop * 40 * sD;
  const flipD = !kitchen; // в комнате Дима справа и смотрит влево
  const dir = flipD ? -1 : 1;
  const drop = SD.sit * 150;
  const head: P2 = [dx + dir * 6 * sD, dy + (-690 + drop) * sD + bobD];
  const hand: P2 = [dx + dir * dR[0] * sD, dy + (dR[1] + drop) * sD];
  const vdir = kitchen ? -1 : 1;
  const vHead: P2 = [vx + vdir * Math.sin((lean * Math.PI) / 180) * 900 * sV, vy - 1380 * sV];

  // фонтан и мокрое лицо
  const s22 = at(22);
  const sprayK = (t - (s22.a + 0.15)) / 1.7;
  const wet = t > s22.a + 0.4;

  // кадрирование плана: крупно говорящий / реакция / общий; медленный наезд внутри плана + удар на криках
  const st = shotAt(t);
  // рык из шкафа — сразу крупно на глаза и зубы
  const roarShot = !kitchen && t >= at(30).a - 0.45 && t < at(30).a + 0.5;
  // тапок летит в Валеру — общий план, чтобы было видно попадание
  const throwShot = !kitchen && t >= at(2).b - 0.1 && t < at(3).a;
  // вход в тёмную комнату из коридора — общий план
  const entryShot = !hall && !kitchen && t < at(28).a - 0.1;
  const shot: Shot = entryShot ? "wide" : roarShot ? "eyes" : throwShot ? "wide" : st.shot;
  const t0 = entryShot ? HALL_END : roarShot ? at(30).a - 0.45 : throwShot ? at(2).b - 0.1 : st.t0;
  const push = 1 + Math.min(t - t0, 4) * 0.025;
  const punchZ = 1 + S.punch * 0.08;
  let cx = 540, cy = 880, z = 1.12;
  if (shot === "D") { cx = head[0]; cy = head[1] + 170 * sD * 1.2; z = 2.0; }
  else if (shot === "V") { cx = vHead[0]; cy = vHead[1] + 260 * sV; z = kitchen ? 1.7 : 1.9; }
  else if (shot === "DV") { cx = (head[0] + vHead[0]) / 2; cy = (head[1] + vHead[1]) / 2 + 160; z = 1.3; }
  else if (shot === "F") { cx = fHead[0]; cy = fHead[1] + 170 * sF * 1.2; z = 2.0; }
  else if (shot === "eyes") { cx = vHead[0]; cy = vHead[1] + 160 * sV; z = 2.3; }
  z *= push * punchZ;
  const vw = 1080 / z, vh = 1920 / z;
  const view: View = [clamp(cx - vw / 2, 0, 1080 - vw), clamp(cy - vh * 0.42, 0, 1920 - vh), vw, vh];

  // тряска на криках
  const scream = dimaSpeaking ? S.rage * S.env : 0;
  const camX = Math.sin(t * 47) * 9 * scream + Math.sin(t * 61) * 12 * (sprayK > 0 && sprayK < 0.6 ? 1 : 0);
  const camY = Math.cos(t * 53) * 7 * scream;
  // склейка: короткий «вжух» затемнением
  const cutFade = Math.max(clamp(1 - Math.abs(t - CUT) / 0.15), clamp(1 - Math.abs(t - HALL_END) / 0.12));

  const call = at(11);
  const sub = S.speaking;
  // видеозвонок: на репликах мамы — полноэкранный экран звонка (её кухня, окошко с Димой)
  const s11 = at(11), s14 = at(14);
  const callFull = shot === "call" || (t >= s11.a - 0.35 && t <= s11.b + 0.2) || (t >= s14.a - 0.25 && t <= s14.b + 0.25);
  const surprise = Math.exp(-Math.pow((t - (s14.a + 0.25)) / 0.45, 2));
  const smileM = t >= s14.a ? 1 : 0.6;
  // Дима косится в камеру на флегматичных репликах Валеры
  // взгляд: зрачки тянутся к объекту внимания (в зале после палева — только на монстра, на кухне — на кирики, когда речь о них)
  const temaSpk = S.speaking?.who === "tema";
  const gz = (from: P2, to: P2 | null, fl: boolean): P2 => {
    if (!to) return [0, 0];
    const ax = to[0] - from[0], ay = to[1] - from[1], dd = Math.hypot(ax, ay) || 1;
    return [clamp((ax / dd) * (fl ? -1 : 1) * 1.2, -1, 1), clamp((ay / dd) * 1.2, -1, 1)];
  };
  const vHand: P2 = [vx + vdir * vR[0] * sV, vy + vR[1] * sV];
  const packPos: P2 | null = S.v.item === "pack" ? vHand : S.d.item === "pack" || S.d.item === "empty" ? hand : null;
  const kirFocus = kitchen && [16, 51, 17, 18, 46, 19, 52].includes(S.cur.i) && packPos;
  const revealed = !hall && t >= at(30).a - 0.4;
  const wardC = roomProj(-1.1, 1.6, -2.59) as P2;
  const dTarget: P2 | null = hall ? (temaSpk ? fHead : null)
    : kitchen ? (kirFocus ? packPos : temaSpk ? fHead : vHead)
    : revealed ? vHead : t >= at(29).a - 1.05 ? wardC : temaSpk ? fHead : null;
  const fTarget: P2 | null = kitchen ? (kirFocus ? packPos : valeraSpeaking ? vHead : temaSpk ? vHead : head) : revealed ? vHead : head;
  const vTarget: P2 = temaSpk ? fHead : head;
  const dGaze = gz(head, dTarget, flipD), fGaze = gz(fHead, fTarget, true), vGaze = gz(vHead, vTarget, kitchen);

  // пыль в свете лампы
  const hallLamp = hallProj.proj(0, 2.27, -0.8);
  const lampX = hall ? hallLamp[0] : kitchen ? kitchenProj.proj(0, 2.2, -0.9)[0] : roomProj(0.2, 2.2, -0.4)[0];
  const lampY = hall ? hallLamp[1] : kitchen ? kitchenProj.proj(0, 2.2, -0.9)[1] : roomProj(0.2, 2.2, -0.4)[1];
  const crumbs = (S.cur.i === 19 && dimaSpeaking) || (S.cur.i === 15 && dimaSpeaking);

  return (
    <AbsoluteFill style={{ background: "#080806", overflow: "hidden" }}>
      {!audioOnly && (<>
      <AbsoluteFill style={{ transform: `translate(${camX}px, ${camY}px)` }}>
        {hall ? <Hall3D door={hallDoor} view={view} /> : kitchen ? <Kitchen3D light={light} view={view} /> : <Room3D light={light} view={view} door={door} ward={ward} />}
        <AbsoluteFill>
          <svg viewBox={view.join(" ")} width={1080} height={1920} preserveAspectRatio="none">
            <RimDefs />
            <RimCold />
            {Array.from({ length: 18 }, (_, i) => {
              const ph = (t * (0.03 + (i % 5) * 0.01) + i * 0.173) % 1;
              const x = lampX - 380 + ((i * 97) % 760) + Math.sin(t * 0.7 + i) * 30;
              const y = lampY + 40 + ph * 900;
              return <circle key={i} cx={x} cy={y} r={1.2 + (i % 3) * 0.7} fill="#e8d2a0" opacity={0.12 * light * Math.sin(ph * Math.PI)} />;
            })}
            {!kitchen && outK < 1 && (
              <defs>
                <clipPath id="wardClip">
                  {(() => {
                    const [x0, y0] = roomProj(-1.444, 2.08, -2.59);
                    const [x1, y1] = roomProj(-0.756, 0.0, -2.59);
                    return <rect x={x0} y={y0} width={(x1 - x0) * ward + outK * 900} height={y1 - y0 + outK * 300} />;
                  })()}
                </clipPath>
              </defs>
            )}
            {fShow && (() => {
              const temaSpeaking = S.speaking?.who === "tema";
              const fe = temaSpeaking ? S.env : 0;
              const share = (S.cur.i === 38 || S.cur.i === 52) && temaSpeaking;
              const fR: P2 = share ? [230, -500] : [102 + Math.sin(t * 6) * 16 * fe, -306 - fe * 80];
              const fL: P2 = [-102, -306];
              return (
                <g style={{ filter: `brightness(${hall ? 0.75 + 0.2 * hallDoor : 0.2 + 0.8 * Math.max(light, door * 0.65)})` }} mask={!hall && !kitchen && FP.z < -1.85 && FP.x > 0.45 ? "url(#bedOcc)" : undefined}>
                  <defs>
                    <mask id="bedOcc" maskUnits="userSpaceOnUse" x={-2000} y={-2000} width={6000} height={6000}>
                      <rect x={-2000} y={-2000} width={6000} height={6000} fill="#fff" />
                      <polygon points={BED_SIL} fill="#000" />
                    </mask>
                  </defs>
                  <DimaFlat x={fx + Math.sin(t * 0.9) * 3} y={fy} s={sF} t={t + 1.7} walk={FP.walk * 0.7} phase={FP.d} flip R={{ w: fR }} L={{ w: fL }}
                    mouth={temaSpeaking ? clamp(S.env * 1.2) : 0} look={fGaze[0]} lookY={fGaze[1]} pal={TEMA_PAL} round={1} iris="#3d8fe0" messy={1} sit={fSit} />
                </g>
              );
            })()}
            {!hall && <g clipPath={!kitchen && outK < 1 ? "url(#wardClip)" : undefined}>
            <ValeraBlack id="v" x={vx} y={vy} s={sV} t={t} flip={kitchen} lean={lean} talk={talkV} look={vGaze[0]} lookY={vGaze[1]} squint={blink}
              R={{ w: vR, item: S.v.item === "pack" ? (kitchen ? <g transform="scale(-1 1)"><Kiriki s={1.3} /></g> : <Kiriki s={1.3} />) : undefined }} L={{ w: vL }} />
            </g>}
            <g style={{ filter: `brightness(${hall ? 0.75 + 0.2 * hallDoor : 0.2 + 0.8 * Math.max(light, door * 0.65)})` }} opacity={kitchen || (hall ? t > at(27).a - 0.75 : t > HALL_END + 0.1) ? 1 : 0}>
              <DimaFlat x={dx + tr[0] * sD} y={dy + tr[1] * sD + (walkA ? -Math.abs(Math.sin(walkPh)) * 8 * sD : 0)} s={sD} t={t} sit={SD.sit} walk={walkA} phase={walkPh} flip={flipD} R={{ w: [dR[0] + tr[0] * 2.5, dR[1] + tr[1] * 2.5], item: <DimaItem item={S.d.item} /> }} L={{ w: [dL[0] - tr[0] * 2.5, dL[1] + tr[1] * 2] }} fear={fearD}
                mouth={S.cur.i === 21 && dimaSpeaking ? Math.max(mouthD, 0.3) : mouthD} rage={S.rage} look={dGaze[0]} lookY={dGaze[1]} />
            </g>
            {crumbs && Array.from({ length: 10 }, (_, i) => {
              const ph = (t * 1.8 + i * 0.29) % 1;
              return <rect key={i} x={head[0] + dir * (40 + ph * 160 + i * 6) * sD} y={head[1] + (60 + ph * ph * 260 - i * 4) * sD} width={7} height={6} rx={1.5} fill="#d8a02a" stroke="#16120e" strokeWidth={1.5} opacity={1 - ph} transform={`rotate(${i * 40 + t * 200} ${head[0]} ${head[1]})`} />;
            })}
            {wet && Array.from({ length: 9 }, (_, i) => {
              const ph = (t * 0.8 + i * 0.37) % 1;
              return <ellipse key={i} cx={head[0] - 60 * sD + ((i * 37) % 120) * sD} cy={head[1] - 40 * sD + ph * 160 * sD} rx={5} ry={8} fill="#bfe8ff" opacity={0.8 * (1 - ph)} />;
            })}
            <Spray from={[hand[0], hand[1] - 70 * sD]} to={head} k={sprayK} />
            {!kitchen && throwK > 0 && throwK < 1 && (() => {
              const x = lerp(hand[0], vHead[0], throwK), y = lerp(hand[1], vHead[1], throwK) - Math.sin(throwK * Math.PI) * 120;
              return (
                <g transform={`translate(${x} ${y}) rotate(${throwK * 720}) scale(${Math.max(0.5, sD * 1.4)})`}>
                  <ellipse rx={46} ry={20} fill="#3a6aa8" stroke="#16120e" strokeWidth={5} />
                  <path d="M-10 -18 Q10 -34 26 -16" stroke="#e8e0d0" strokeWidth={9} fill="none" strokeLinecap="round" />
                </g>
              );
            })()}
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
      {callFull && (
        <AbsoluteFill style={{ background: "#000" }}>
          <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
            <g transform={`translate(540 960) scale(${1 + Math.min(t - t0, 4) * 0.015}) translate(-540 -960)`}>
              <MamaCallScreen t={t} k={t - (s11.a - 0.35) + 1} mouth={S.speaking?.who === "mama" ? clamp(S.env * 1.2) : 0} surprise={surprise} smile={smileM} valera={t >= s14.a ? 1 : 0} dimaRage={S.rage} />
            </g>
          </svg>
        </AbsoluteFill>
      )}
      <Film />
      <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <Sfx text="ХРУСЬ" x={300} y={620} k={(t - (at(29).a - 1.05)) / 1.0} rot={-10} />
          <Sfx text="СКРИИИП" x={330} y={520} k={(t - (at(30).a - 0.78)) / 0.6} c="#e8d8b8" rot={-6} />
          <Sfx text="ЩЁЛК" x={540} y={420} k={(t - LIGHT_ON) / 0.8} c="#fff" />
          <Sfx text="БОНЬК!" x={360} y={460} k={(t - (at(2).b + 0.47)) / 0.8} c="#ffb0c0" rot={-12} />
          <Sfx text="БАМ!" x={540} y={460} k={(t - at(15).a) / 0.9} c="#ff7a5a" />
          <Sfx text="ПШШШ!" x={560} y={520} k={(t - s22.a - 0.1) / 1.4} c="#c8f0c0" rot={6} />
          {sub && <Sub text={SUBS[sub.i]} who={NAME[sub.who]} k={t - sub.a} />}
          <rect width={1080} height={1920} fill="#000" opacity={cutFade} />
        </svg>
      </AbsoluteFill>

      </>)}
      {/* звук */}
      <Audio src={staticFile("audio/shkaf/sfx_hum.mp3")} loop volume={0.22} />
      <Sequence from={Math.max(0, Math.round((at(27).a - 2.1) * FPS))}><Audio src={staticFile("audio/shkaf/sfx_door.mp3")} volume={0.75} /></Sequence>
      <Sequence from={Math.round((at(27).a - 0.35) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_bag.mp3")} volume={0.6} /></Sequence>
      <Sequence from={Math.round((HALL_END - 0.05) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_creak.mp3")} volume={0.45} /></Sequence>
      <Sequence from={Math.round(at(28).a * FPS)} durationInFrames={Math.round(V[28].dur * FPS)}><Audio src={staticFile("audio/shkaf/sfx_search.mp3")} volume={0.45} /></Sequence>
      <Sequence from={Math.round(at(33).a * FPS)} durationInFrames={Math.round((at(40).b - at(33).a) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_search.mp3")} loop volume={0.4} /></Sequence>
      <Sequence from={Math.round((at(29).a - 1.05) * FPS)} durationInFrames={27}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} volume={0.85} /></Sequence>
      <Sequence from={Math.round((at(30).a - 0.8) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_creak.mp3")} volume={0.7} /></Sequence>
      <Sequence from={Math.round((at(30).a - 0.42) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_roar.mp3")} volume={0.95} /></Sequence>
      <Sequence from={Math.round((at(2).b + 0.45) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_bonk.mp3")} volume={0.8} /></Sequence>
      <Sequence from={Math.round((at(3).a - 0.8) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_roar.mp3")} volume={0.6} /></Sequence>
      <Sequence from={Math.round(LIGHT_ON * FPS)}><Audio src={staticFile("audio/shkaf/sfx_switch.mp3")} volume={0.8} /></Sequence>
      <Sequence from={Math.round((call.a - 0.7) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_call.mp3")} volume={0.55} /></Sequence>
      <Sequence from={Math.round((CUT - 0.25) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_pop.mp3")} volume={0.6} /></Sequence>
      <Sequence from={Math.round(at(15).a * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.7} /></Sequence>
      <Sequence from={Math.round(at(19).a * FPS)} durationInFrames={Math.round(V[19].dur * FPS)}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.35} /></Sequence>
      <Sequence from={Math.round(at(20).a * FPS)} durationInFrames={Math.round((s22.a - at(20).a) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_fizz.mp3")} loop volume={0.5} /></Sequence>
      <Sequence from={Math.round((s22.a + 0.1) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_spray.mp3")} volume={0.9} /></Sequence>
      {/* фон хрущёвки: газовая плита, трубы, соседи, собака, чайник — тихо, на заднем плане */}
      {([
        ["gas", at(9).a, 0.16], ["pipes", at(33).a, 0.2], ["dog", at(41).a - 0.4, 0.14], ["neighbors", at(5).a, 0.12], ["kettle", at(13).a, 0.1],
        ["gas", CUT + 0.6, 0.32], ["pipes", at(19).a, 0.18], ["neighbors", at(46).a, 0.12], ["dog", at(23).a, 0.12], ["gas", at(24).a - 1.5, 0.22], ["pipes", at(36).a, 0.12],
      ] as [string, number, number][]).map(([k, tt, vol], i) => (
        <Sequence key={`amb${i}`} from={Math.max(0, Math.round(tt * FPS))}><Audio src={staticFile(`audio/shkaf/sfx_${k}.mp3`)} volume={vol} /></Sequence>
      ))}
      {TL.map((s) => (
        <Sequence key={s.i} from={Math.round(s.a * FPS)} durationInFrames={Math.ceil(V[s.i].dur * FPS) + 2}>
          <Audio src={staticFile(`audio/shkaf/v${s.i}.mp3`)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
