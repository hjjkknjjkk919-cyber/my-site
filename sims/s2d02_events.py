"""События механик №1–10 для звука без рендера: прогон симуляции (probe) → out/s2d02/ev/<номер>.npz.
Внутри: t, kind, x, z, p — удары и деления в секундах РОЛИКА; nt, n, ph — счётчик шаров и фаза по времени; T0, HV0 — старт игры;
t_full, t_burst, t_done, t_tr, end — «круг полон», взрыв, цель, люк, конец. Запуск: python3 s2d02_events.py [номера]"""
import importlib, math, sys, time
from pathlib import Path
import numpy as np
from camcheck import MODS
from mochi_style import CoupleFinale

OUT = Path(__file__).parent / "out" / "s2d02" / "ev"
CLS = {"katana": "KatanaSim", 2: "PressSim", 3: "BlenderSim"}


def trap():
    """№1 считает всё заранее: события уже лежат в симуляции капкана."""
    import s2d02_trap as M
    s = M.sim(); e = sorted(s.ev, key=lambda q: q[0]); f = s.F; OUT.mkdir(parents=True, exist_ok=True); g = [q[0] for q in e if q[1] == "suck"][0]
    np.savez_compressed(OUT / "1.npz", t=np.array([q[0] for q in e]), kind=np.array([q[1] for q in e]), x=np.array([float(q[2]) for q in e]), z=np.full(len(e), .15), p=np.array([float(q[3]) for q in e]), nt=np.array([q["t"] for q in f]), n=np.array([q["n"] for q in f]), ph=np.array([q["phase"] for q in f]),
                        T0=M.T0, HV0=M.HV0, t_full=g, t_burst=s.t_pop, t_done=s.t_done, t_tr=s.t_done + CoupleFinale.HOLD)
    return f"№1: событий {len(e)}; старт {M.T0:.2f}, полон {g:.2f}, хлопок пузыря {s.t_pop:.2f}, цель {s.t_done:.2f}, люк {s.t_done + CoupleFinale.HOLD:.2f}; шаров {f[-1]['n']}"


def extract(k):
    if k == 1: return trap()
    m = importlib.import_module(MODS[k]); keep = {}
    def wrap(C):
        class Rec(C):
            def __init__(s, *a, **q): super().__init__(*a, **q); s.log9 = []; keep["s"] = s
            def step(s, dt):
                """Удары о стенки и друг о друга (№7, №9 их сами не пишут): резкая смена скорости у того же шара."""
                w = s.w; p0, v0 = w.p.copy(), w.v.copy(); r = super().step(dt); n = min(len(v0), len(w.v))
                if k in (7, 9) and n:
                    d = np.linalg.norm(w.v[:n] - v0[:n], axis=1); sp = np.linalg.norm(v0[:n], axis=1); ok = (np.abs(w.p[:n] - p0[:n]).max(1) < 25) & (d > .45 * np.maximum(sp, 90)) & (d > 70); i = np.where(ok)[0]
                    for j in i[np.argsort(-d[i])][:5]: s.ev9.append((s.vt, "tap", float((w.p[j, 0] - 960) / 960), .15, float(min(1.0, d[j] / 900))))
                return r
            def update(s, st, *a, **q): r = super().update(st, *a, **q); s.log9.append((st, s.n, s.phase)); return r
        Rec.__name__ = C.__name__; return Rec
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        if k in CLS: setattr(m, CLS[k], wrap(getattr(m, CLS[k]))); m.run(None, 30, probe=True); T0, HV0 = m.T0, m.HV0
        else:
            import s2d02_base as B; m.Sim = wrap(m.Sim); B.run(m, None, 30, probe=True); T0, HV0 = B.T0, B.HV0
    s = keep["s"]; e = sorted(s.ev9, key=lambda q: q[0]); t_tr = s.t_done + T0 + CoupleFinale.HOLD; lg = s.log9
    OUT.mkdir(parents=True, exist_ok=True); f = lambda v: -1.0 if v is None else float(v) + T0
    np.savez_compressed(OUT / f"{k}.npz", t=np.array([q[0] for q in e]) + T0, kind=np.array([q[1] for q in e]), x=np.array([float(q[2]) for q in e]), z=np.array([float(q[3]) for q in e]), p=np.array([float(q[4]) for q in e]),
                        nt=np.array([q[0] for q in lg]) + T0, n=np.array([q[1] for q in lg]), ph=np.array([q[2] for q in lg]), T0=T0, HV0=HV0, t_full=f(s.t_full), t_burst=f(s.t_burst), t_done=f(s.t_done), t_tr=t_tr)
    kinds, cnt = np.unique([q[1] for q in e], return_counts=True)
    return f"№{k}: событий {len(e)} {dict(zip(kinds.tolist(), cnt.tolist()))}; старт {T0:.2f}, полон {f(s.t_full):.2f}, взрыв {f(s.t_burst):.2f}, цель {f(s.t_done):.2f}, люк {t_tr:.2f}; шаров {lg[-1][1]}"


WATER = Path("/tmp/claude-0/s/436718148641/scratchpad/w8")                    # расчёт воды черновика №11 (ход.npz)


def harvest(k):
    """№11, 12, 14, 16 считают события сами и отдают их старому микшеру asmr.Mix: подставляем вместо него записывающий —
    получаем те же удары (время, сила, панорама, вид), а новый звук кладём уже своим движком."""
    import asmr, contextlib, io
    got = []; mk = {}
    class Rec:
        def __init__(s, sec): s.sec = sec; mk["end"] = float(sec)
        def add(s, _s, t, g=1.0, x=0.0, w=.18, tag="?"): g > 0 and got.append((float(t), tag, float(np.clip(x, -1, 1)), float(g)))
        def save(s, path, *a, **q): return {}
    asmr.Mix = Rec
    with contextlib.redirect_stdout(io.StringIO()):
        if k == 11: import water_box as M; M.sound(str(WATER), None); mk.update(T0=float(M.TK[1]) if hasattr(M, "TK") else .3, peak=float(M.TK[-1]), kiss=float(M.KISS)); mk["steps"] = np.array(M.TK, float)
        if k == 12: import shadow_garden as M; M.warm(); M.audio(None); mk.update(T0=.3, peak=float(M.TW + 1.15), kiss=float(M.BEATS[0])); mk["steps"] = np.array(M.BEATS, float)
        if k == 14: import kintsugi_tree as M; M.BK = M.bake(); M.audio(None); mk.update(T0=float(M.C[1]["imp"]), peak=float(M.Z["clang"]), kiss=float(M.Z["land"])); mk["steps"] = np.array([c["imp"] for c in M.C[1:]], float)
        if k == 16: import sun_hourglass as M; M.warm(); M.audio(None); m = M.BK["marks"]; mk.update(T0=float(m["start"][0]), peak=float(M.BK["t_end"] + M.KISS), kiss=float(M.BK["t_end"] + M.KISS)); mk["steps"] = np.array([q for q, _ in m["split"]], float)
    e = sorted(got); OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"{k}.npz", t=np.array([q[0] for q in e]), kind=np.array([q[1] for q in e]), x=np.array([q[2] for q in e]), p=np.array([q[3] for q in e]), **mk)
    kinds, cnt = np.unique([q[1] for q in e], return_counts=True); return f"№{k}: событий {len(e)} {dict(zip(kinds.tolist(), cnt.tolist()))}; {dict((a, np.round(b, 2).tolist()) for a, b in mk.items())}"


if __name__ == "__main__":
    for k in [int(a) if a.isdigit() else a for a in sys.argv[1:]] or MODS: a = time.time(); print((extract if isinstance(k, str) or k <= 10 else harvest)(k), f"({time.time() - a:.0f} с)", flush=True)
