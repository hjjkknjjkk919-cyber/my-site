// Prototipo: reloj rAF, autoplay y botones. Los componentes viven en lib.jsx.
import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { W, H, SCENES, seg, Scene1, Scene2, Scene3, Grain } from "../../src/nocturnal/lib.jsx";

/* ═════════ APP: reloj rAF, autoplay, botones ═════════ */
function App() {
  const reduce = typeof matchMedia !== "undefined" && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const [st, setSt] = useState({ scene: 0, lt: reduce ? SCENES[0].dur * 0.9 : 0, t: 0, playing: !reduce });
  const [scale, setScale] = useState(0.6);
  const wrap = useRef(null);
  const mouse = useRef({ x: 0, y: 0, sx: 0, sy: 0 });

  useEffect(() => {
    let raf, last = performance.now();
    const loop = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      const m = mouse.current; m.sx += (m.x - m.sx) * 0.05; m.sy += (m.y - m.sy) * 0.05;
      setSt((s) => {
        if (!s.playing) return { ...s, t: reduce ? s.t : s.t + dt };
        let lt = s.lt + dt, scene = s.scene;
        if (lt >= SCENES[scene].dur) { lt = 0; scene = (scene + 1) % SCENES.length; }
        return { ...s, lt, scene, t: s.t + dt };
      });
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    window.__seek = (scene, lt, t = lt) => setSt({ scene, lt, t, playing: false });
    return () => cancelAnimationFrame(raf);
  }, []);

  useEffect(() => {
    const el = wrap.current;
    const ro = new ResizeObserver(() => setScale(el.clientWidth / W));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const go = (i) => setSt((s) => ({ ...s, scene: i, lt: reduce ? SCENES[i].dur * 0.9 : 0 }));
  const S = st.scene, sc = SCENES[S];
  const m = mouse.current;
  const cam = {
    x: Math.sin(st.t * 0.21) * 10 + m.sx * -22,
    y: Math.cos(st.t * 0.17) * 6 + m.sy * -14,
    push: seg(st.lt, 0, sc.dur) * 0.06,
  };
  const fade = Math.min(seg(st.lt, 0, 0.55), 1 - seg(st.lt, sc.dur - 0.45, sc.dur));
  const props = { t: st.t, lt: st.lt, cam };

  return (
    <div className="shell">
      <div ref={wrap} className="frame" onPointerMove={(e) => {
        const r = e.currentTarget.getBoundingClientRect();
        mouse.current.x = ((e.clientX - r.left) / r.width) * 2 - 1;
        mouse.current.y = ((e.clientY - r.top) / r.height) * 2 - 1;
      }} onPointerLeave={() => { mouse.current.x = 0; mouse.current.y = 0; }}>
        <div className="stage" style={{ width: W, height: H, transform: `scale(${scale})` }}>
          <div style={{ position: "absolute", inset: 0, opacity: reduce ? 1 : fade }}>
            {S === 0 && <Scene1 {...props} />}
            {S === 1 && <Scene2 {...props} />}
            {S === 2 && <Scene3 {...props} />}
          </div>
          <div className="vignette" />
          <Grain t={st.t} />
          <div className="cam">{String(S + 1).padStart(2, "0")} · {sc.cam}</div>
        </div>
      </div>
      <div className="controls">
        <button className="g play" onClick={() => setSt((s) => ({ ...s, playing: !s.playing }))} aria-label={st.playing ? "Pausa" : "Reproducir"}>
          {st.playing ? "❚❚" : "▶"}
        </button>
        {SCENES.map((s, i) => (
          <button key={s.id} className={"g scene" + (i === S ? " on" : "")} onClick={() => go(i)}>
            <span className="n">{String(i + 1).padStart(2, "0")}</span>
            <span className="tt">{s.title}</span>
            <span className="bar"><span style={{ width: `${i === S ? (st.lt / s.dur) * 100 : i < S ? 100 : 0}%` }} /></span>
          </button>
        ))}
      </div>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
