/** MINDSET «3 ДОРОЖКИ»: кадр делится на MOTIVATION / OBSESSION / DISCIPLINE, в финале дорожка победителя
 * раскрывается на весь экран + цитата + «WHICH ONE ARE YOU?». Без голоса: музыка + SFX + кинетический текст. */
import React from "react";
import { AbsoluteFill, Audio, Easing, Sequence, spring, staticFile, useCurrentFrame } from "remotion";
import { C, DAY, FONT, Rich, Theme, ThemeCtx, WearCtx, clamp, lerp, prog, s } from "./kit";

export type LaneProps = { f: number; ex: number };
export type Episode = {
  title: string;
  lanes: [React.FC<LaneProps>, React.FC<LaneProps>, React.FC<LaneProps>];
  winner: 0 | 1 | 2;
  tWin: number; // кадр победы (вспышка)
  focusX: number; // куда наводится камера при раскрытии
  stamps: (string | null)[];
  quote: string;
  motto?: [string, string, string]; // философия героя дорожки — подпись под названием
  theme?: Theme; // day — светлый день, чёрные стикмены
  corner?: (lane: number, f: number) => string | null; // «DAY 12» / часы справа на дорожке
  overlay?: React.FC<{ f: number }>;
  ep: string; // «EP 01»
  progress: (lane: number, f: number) => number; // 0..1 — реальный результат, а не усилия
  score: [number, number, number]; // счёт сезона после этой серии: motivation, obsession, discipline
  music?: string;
  sfx: [string, number, number, number?][]; // файл, кадр, громкость, длительность в кадрах
  fit?: number; // ужать весь кадр в safe-зону Shorts (кнопки справа, подписи снизу, обрезка боков на длинных экранах)
};
export const MS_FRAMES = s(34);
export const Q_AT = s(29.6);
const LANES = [["MOTIVATION", C.gold], ["OBSESSION", C.red], ["DISCIPLINE", C.steel]] as const;
const WEAR = ["cap", "band", "hood"] as const;
const Y0 = 380, LH = 380, GAP = 14, FULL = 3 * LH + 2 * GAP;

export const MindsetEp: React.FC<{ ep: Episode }> = ({ ep }) => {
  const f = useCurrentFrame();
  const ex = prog(f, ep.tWin + s(0.7), ep.tWin + s(1.5));
  const push = Easing.inOut(Easing.cubic)(clamp((f - s(25)) / s(9), 0, 1)); // финальный наезд 0:25–0:34, 1.0 → 1.28
  const sAge = f - ep.tWin - 8, sAmp = sAge >= 0 && sAge < 6 ? 7 * (1 - sAge / 6) : 0; // удар камеры от штампа
  const shx = sAmp * (f % 2 ? 1 : -1), shy = sAmp * 0.6 * (f % 2 ? -1 : 1);
  const fall = prog(f, ep.tWin, ep.tWin + 10);
  const O = ep.overlay, day = ep.theme === "day";
  const laneC = (i: number) => (day ? ["#B45309", "#B91C1C", "#334155"][i] : LANES[i][1]);
  return (
    <ThemeCtx.Provider value={ep.theme ?? "night"}>
    <AbsoluteFill style={{ background: day ? "#e8edf1" : C.bg, fontFamily: FONT }}>
      <AbsoluteFill style={ep.fit ? { transformOrigin: "540px 820px", transform: `translate(0px, 50px) scale(${ep.fit})` } : undefined}>
      <AbsoluteFill style={{ transform: `translate(${shx}px, ${shy}px)` }}>
      {ep.lanes.map((Lane, i) => {
        const win = i === ep.winner, top0 = Y0 + i * (LH + GAP);
        const top = win ? lerp(top0, Y0, ex) : top0, H = win ? lerp(LH, FULL, ex) : LH;
        const z = win ? 1 + 0.28 * push : 1, fx = win ? lerp(540, ep.focusX, Math.max(ex, push)) : 540;
        const vbW = 1080 / z, vbH = H / z, vbX = clamp(fx - vbW / 2, 0, 1080 - vbW), vbY = 380 - vbH;
        const corner = ep.corner?.(i, f);
        return (
          <div key={i} style={{ position: "absolute", left: 0, top, width: 1080, height: H, overflow: "hidden", zIndex: win ? 2 : 1,
            opacity: win ? 1 : 1 - ex, filter: win ? undefined : `brightness(${1 - 0.55 * fall}) grayscale(${0.8 * fall})`,
            boxShadow: day ? "inset 0 0 0 1px rgba(0,0,0,0.1)" : "inset 0 0 0 1px rgba(255,255,255,0.07)" }}>
            <svg width={1080} height={H} viewBox={`${vbX} ${vbY} ${vbW} ${vbH}`} style={{ display: "block" }}>
              <WearCtx.Provider value={WEAR[i]}><Lane f={f} ex={ex} /></WearCtx.Provider>
            </svg>
            <div style={{ position: "absolute", left: 26, top: 16, display: "flex", alignItems: "center", gap: 10, opacity: 1 - ex,
              fontWeight: 700, fontSize: 26, letterSpacing: 3, color: day ? DAY.text : "#d5dce4" }}>
              <span style={{ width: 13, height: 13, borderRadius: 7, background: laneC(i), boxShadow: day ? undefined : `0 0 10px ${LANES[i][1]}` }} />
              <span style={{ color: laneC(i) }}>{i + 1}</span>{LANES[i][0]}
            </div>
            {ep.motto && (
              <div style={{ position: "absolute", left: 49, top: 50, opacity: 0.85 * (1 - ex), fontWeight: 500, fontSize: 19, letterSpacing: 2.5, color: laneC(i) }}>
                “{ep.motto[i]}”
              </div>
            )}
            {corner && (
              <div style={{ position: "absolute", left: 0, width: 1080, textAlign: "center", top: 16, fontWeight: 700, fontSize: 26, letterSpacing: 2, opacity: 1 - ex,
                color: corner.startsWith("!") ? C.red : day ? DAY.sub : "#8d99a6" }}>{corner.replace("!", "")}</div>
            )}
            {(() => {
              const p = clamp(ep.progress(i, f), 0, 1);
              return (
                <div style={{ position: "absolute", right: 24, top: 18, display: "flex", alignItems: "center", gap: 10, opacity: 1 - ex }}>
                  <div style={{ width: 150, height: 14, borderRadius: 7, background: day ? "rgba(255,255,255,0.7)" : "#1a2029", boxShadow: day ? "inset 0 0 0 2px #94a3b8" : "inset 0 0 0 2px #2c3541", overflow: "hidden" }}>
                    <div style={{ width: `${p * 100}%`, height: "100%", background: laneC(i), boxShadow: day ? undefined : `0 0 12px ${LANES[i][1]}` }} />
                  </div>
                  <span style={{ width: 66, fontWeight: 700, fontSize: 26, color: p > 0 ? (day ? DAY.text : "#e7edf3") : day ? "#64748b" : "#5d6672", textAlign: "right" }}>{Math.round(p * 100)}%</span>
                </div>
              );
            })()}
          </div>
        );
      })}
      {ep.stamps.map((t, i) => {
        if (!t || f < ep.tWin + 8) return null;
        const lf = f - ep.tWin - 8, k = 1.35 - 0.35 * spring({ frame: lf, fps: 30, config: { damping: 12, stiffness: 300 } });
        return (
          <div key={i} style={{ position: "absolute", left: 0, width: 1080, top: Y0 + i * (LH + GAP) + LH / 2 - 52, zIndex: 3,
            display: "flex", justifyContent: "center", opacity: clamp(lf / 4, 0, 1) * clamp(1 - ex * 2.5, 0, 1) }}>
            <div style={{ transform: `rotate(-7deg) scale(${k})`, border: `7px solid ${C.red}`, color: C.red, fontWeight: 700, fontSize: 58,
              letterSpacing: 3, padding: "4px 26px", background: day ? "rgba(255,255,255,0.82)" : "rgba(10,0,0,0.55)", boxShadow: day ? undefined : `0 0 24px ${C.red}66` }}>{t}</div>
          </div>
        );
      })}
      {/* название серии */}
      <div style={{ position: "absolute", top: 96, width: 1080, textAlign: "center", zIndex: 4, fontWeight: 700, fontSize: 26, letterSpacing: 8, color: day ? "#7c6a48" : "#8a7650" }}>
        3 LANES · {ep.ep}
      </div>
      {/* счёт сезона — сквозной гэг «мотивация: 0 побед» */}
      {f >= Q_AT + s(1) && (
        <div style={{ position: "absolute", top: 690, width: 1080, textAlign: "center", zIndex: 4, fontWeight: 700, fontSize: 34, letterSpacing: 2,
          opacity: clamp((f - Q_AT - s(1)) / 8, 0, 1), color: day ? DAY.text : "#c9d2dc" }}>
          <div style={{ fontSize: 24, letterSpacing: 8, color: "#8a7650", marginBottom: 8 }}>SEASON SCORE</div>
          {LANES.map(([n, c], i) => (
            <span key={n} style={{ margin: "0 16px", color: i === 0 && ep.score[0] === 0 ? C.red : day ? DAY.text : "#dfe6ee" }}>
              <span style={{ color: day ? laneC(i) : c }}>{i + 1}</span> {n} {ep.score[i]}
            </span>
          ))}
        </div>
      )}
      {/* заголовок-вопрос весь ролик (с 0-го кадра, без чёрного кадра) */}
      <div style={{ position: "absolute", top: 150, width: 1080, textAlign: "center", zIndex: 4, fontWeight: 700, letterSpacing: 1, whiteSpace: "nowrap",
        fontSize: Math.min(80, 1010 / (ep.title.replace(/[*^]/g, "").length * 0.5)),
        color: day ? DAY.text : C.white, lineHeight: 1 }}>
        <Rich text={ep.title} f={f} a={-3} perWord={2} day={day} />
      </div>
      {f >= Q_AT && (
        <div style={{ position: "absolute", top: 256, width: 1080, textAlign: "center", zIndex: 4, fontWeight: 700, fontSize: 72, letterSpacing: 1, lineHeight: 1 }}>
          <Rich text="WHICH ONE ARE *YOU?*" f={f} a={Q_AT} perWord={5} day={day} />
        </div>
      )}
      {f >= ep.tWin + s(3) && (
        <div style={{ position: "absolute", top: 470, left: 70, width: 940, textAlign: "center", zIndex: 4, fontWeight: 700, fontSize: 64,
          lineHeight: 1.12, letterSpacing: 0.5, opacity: 1 - prog(f, MS_FRAMES - 4, MS_FRAMES) }}>
          <Rich text={ep.quote} f={f} a={ep.tWin + s(3)} perWord={4} day={day} />
        </div>
      )}
      </AbsoluteFill>
      </AbsoluteFill>
      {O && <O f={f} />}
      <AbsoluteFill style={{ zIndex: 5, pointerEvents: "none", background: `radial-gradient(ellipse at 50% 55%, transparent 55%, rgba(0,0,0,${day ? 0.16 : 0.55}) 100%)` }} />
      {ep.music && <Audio src={staticFile(`audio/mindset/${ep.music}`)} volume={0.9} />}
      {ep.sfx.map(([file, at, vol, dur], i) => (
        <Sequence key={i} from={Math.round(at)} durationInFrames={Math.max(1, Math.round(dur ?? s(4)))}>
          <Audio src={staticFile(`sfx/mindset/${file.includes(".") ? file : `${file}.mp3`}`)} volume={vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
    </ThemeCtx.Provider>
  );
};
