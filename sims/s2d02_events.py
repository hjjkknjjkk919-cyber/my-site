"""События механик №1–10 для звука без рендера: прогон симуляции (probe) → out/s2d02/ev/<номер>.npz.
Внутри: t, kind, x, z, p — удары и деления в секундах РОЛИКА; nt, n, ph — счётчик шаров и фаза по времени; T0, HV0 — старт игры;
t_full, t_burst, t_done, t_tr, end — «круг полон», взрыв, цель, люк, конец. Запуск: python3 s2d02_events.py [номера]
wt, wx, wy, wp — удары шаров О СТЕНКУ (круг, треугольник, ступени; после взрыва — край экрана): время с точностью до шага
расчёта (1/180 с), место и сила 0..1. Из них играет вся музыка, поэтому писать их отдельно от ударов шар о шар.
bt, bx, by — КАЖДЫЙ новый шар: когда и где он родился (bx −1..1 от центра кадра, by — пиксели). Приказ пользователя 23.12.2026: у каждого разрезанного,
раздавленного, разделившегося шарика свой хлопок, без пропусков. У капкана ещё bk: 0 — съеден пастью, 1 — вылетел изо рта, 2 — втянут, 3 — разделился в пузыре."""
import importlib, math, sys, time
from pathlib import Path
import numpy as np
import autocam
from camcheck import MODS
from mochi_style import CX, PORTRAIT, W, CoupleFinale

OUT = Path(__file__).parent / "out" / ("shorts" if PORTRAIT else "s2d02") / "ev"
CLS = {"katana": "KatanaSim", 2: "PressSim", 3: "BlenderSim"}


def packw(wl):
    """Удары о стенку → массивы: не больше 4 самых сильных на шаг расчёта."""
    if not wl: return {}
    a = np.array(sorted(wl), float); keep = []; i = 0
    while i < len(a):
        j = i
        while j < len(a) and a[j, 0] - a[i, 0] < 1e-4: j += 1
        keep += (i + np.argsort(-a[i:j, 3])[:4]).tolist(); i = j
    a = a[sorted(keep)]; return dict(wt=a[:, 0], wx=np.clip((a[:, 1] - CX) / 960, -1, 1), wy=a[:, 2], wp=np.clip(a[:, 3] / np.percentile(a[:, 3], 95), 0, 1.2))


def packb(b):
    """Рождения шаров → массивы по времени; b — [(t, x, y[, вид])]."""
    if not b: return {}
    a = np.array(b, float); a = a[np.argsort(a[:, 0], kind="stable")]; return dict(bt=a[:, 0], bx=np.clip((a[:, 1] - CX) / (W / 2), -1, 1), by=a[:, 2], **(dict(bk=a[:, 3].astype(int)) if a.shape[1] > 3 else {}))


def trap():
    """№1 считает всё заранее: события уже лежат в симуляции капкана. Удары о кольцо и челюсти отделяем от ударов шар о шар повторным расчётом (тот же seed)."""
    import s2d02_trap as M
    s = M.sim(); e = sorted(s.ev, key=lambda q: q[0]); f = s.F; OUT.mkdir(parents=True, exist_ok=True); g = [q[0] for q in e if q[1] == "suck"][0]; wl = []
    class Rec(M.Sim):
        def hits(s, t, ne):
            if s.phase not in ("bubble", "suck", "gulp"): wl.extend((float(t + q[0]), float(q[1]), float(q[2]), float(q[3])) for q in s.buf[:ne] if q[4] > 0)
            return super().hits(t, ne)
    r = Rec(); assert r.nf == s.nf and [q[:2] for q in sorted(r.ev, key=lambda q: q[0])] == [q[:2] for q in e], "повторный расчёт капкана разошёлся с роликом"
    rg = np.random.default_rng(4); op = [q[0] for q in e if q[1] == "open"]; b = [(t, x, y, 1) for t, x, y, _ in s.outs] + [(t, x, y, 3) for t, x, y, _ in s.halves] + [(q[0], CX + 960 * float(q[2]), M.THROAT, 2) for q in e if q[1] == "sip"]
    for t, _, k in s.bites: z = min([v for v in op if v > t], default=t + .3) - t; b += [(t + min(z, v), CX + 150 * w, M.THROAT - 120, 0) for v, w in zip(np.where(rg.random(k) < .6, rg.exponential(.035, k), rg.uniform(0, z, k)), rg.uniform(-1, 1, k))]      # зубы сомкнулись: каждый съеденный хрустнул — большинство сразу, остальные, пока жуёт
    np.savez_compressed(OUT / "1.npz", **packb(b), t=np.array([q[0] for q in e]), kind=np.array([q[1] for q in e]), x=np.array([float(q[2]) for q in e]), z=np.full(len(e), .15), p=np.array([float(q[3]) for q in e]), nt=np.array([q["t"] for q in f]), n=np.array([q["n"] for q in f]), ph=np.array([q["phase"] for q in f]),
                        T0=M.T0, HV0=M.HV0, t_full=g, t_burst=s.t_pop, t_done=s.t_done, t_tr=s.t_done + CoupleFinale.HOLD, **packw(wl))
    return f"№1: событий {len(e)}, о стенку {len(wl)}; съедено {sum(q[2] for q in s.bites)}, вылетело {len(s.outs)}, втянуто {sum(q[1] == 'sip' for q in e)}, разделилось {len(s.halves)}; старт {M.T0:.2f}, полон {g:.2f}, хлопок пузыря {s.t_pop:.2f}, цель {s.t_done:.2f}, люк {s.t_done + CoupleFinale.HOLD:.2f}; шаров {f[-1]['n']}"


def extract(k):
    if k == 1: return trap()
    m = importlib.import_module(MODS[k]); keep = {}
    def wrap(C):
        class Rec(C):
            def __init__(s, *a, **q): s.wl = []; s.b9 = []; s.sub = 0; super().__init__(*a, **q); s.log9 = []; keep["s"] = s
            def wlog(s, i, x, y, d): t = s.vt + s.sub / 180; s.wl += [(t, float(a), float(b), float(c)) for a, b, c in sorted(zip(x[i], y[i], d[i]), key=lambda q: -q[2])[:8]]
            def walls(s, w):
                """Кто сменил скорость внутри walls() — тот ударился о стенку."""
                v0, p0 = w.v.copy(), w.p.copy(); r = super().walls(w); n = min(len(v0), len(w.v)); d = np.linalg.norm(w.v[:n] - v0[:n], axis=1); i = np.where((d > 60) & (np.abs(w.p[:n] - p0[:n]).max(1) < 60))[0]      # прыжок дальше 60 px — это новый шар вместо вылетевшего (№7, №9), а не стук
                if len(i): s.wlog(i, w.p[:n, 0], w.p[:n, 1], d)
                return r
            def step(s, dt):
                """Удары о стенки и друг о друга (№7, №9 их сами не пишут): резкая смена скорости у того же шара."""
                w = s.w; p0, v0 = w.p.copy(), w.v.copy(); t9 = s.vt + s.sub / 180
                if k == 10: A = np.where(~w.static)[0]; s.A9 = A[[not (i < 2 and s.out[i] is not None) for i in A]] if len(A) else A
                r = super().step(dt); s.sub += 1; n = min(len(v0), len(w.v)); s.b9 += [(t9, float(a), float(b)) for a, b in w.p[len(p0):]]
                if k in (7, 9) and n:
                    d = np.linalg.norm(w.v[:n] - v0[:n], axis=1); sp = np.linalg.norm(v0[:n], axis=1); ok = (np.abs(w.p[:n] - p0[:n]).max(1) < 25) & (d > .45 * np.maximum(sp, 90)) & (d > 70); i = np.where(ok)[0]
                    for j in i[np.argsort(-d[i])][:5]: s.ev9.append((s.vt, "tap", float((w.p[j, 0] - CX) / 960), .15, float(min(1.0, d[j] / 900))))
                return r
            def update(s, st, *a, **q): s.sub = 0; m = len(s.w.p); r = super().update(st, *a, **q); s.log9.append((st, s.n, s.phase)); s.b9 += [(st, float(a_), float(b_)) for a_, b_ in s.w.p[m:]]; return r
            if hasattr(C, "_con"):
                def _con(s, i, nn, V, *a):
                    """№10: удар о ступень (уснувший шар) или о стенку круга."""
                    d = -(V[i] * nn).sum(1); g = np.where(d > 150)[0]; P = s.w.p[s.A9[i]]
                    if len(g): s.wlog(g, P[:, 0], P[:, 1], d)
                    return super()._con(i, nn, V, *a)
        Rec.__name__ = C.__name__; return Rec
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        if k in CLS: setattr(m, CLS[k], wrap(getattr(m, CLS[k]))); m.run(None, autocam.VFPS, probe=True); T0, HV0 = m.T0, m.HV0
        else:
            import s2d02_base as B; m.Sim = wrap(m.Sim); B.run(m, None, 30, probe=True); T0, HV0 = B.T0, B.HV0
    s = keep["s"]; e = sorted(s.ev9, key=lambda q: q[0]); t_tr = s.t_done + T0 + CoupleFinale.HOLD; lg = s.log9
    OUT.mkdir(parents=True, exist_ok=True); f = lambda v: -1.0 if v is None else float(v) + T0
    np.savez_compressed(OUT / f"{k}.npz", t=np.array([q[0] for q in e]) + T0, kind=np.array([q[1] for q in e]), x=np.array([float(q[2]) for q in e]), z=np.array([float(q[3]) for q in e]), p=np.array([float(q[4]) for q in e]),
                        nt=np.array([q[0] for q in lg]) + T0, n=np.array([q[1] for q in lg]), ph=np.array([q[2] for q in lg]), T0=T0, HV0=HV0, t_full=f(s.t_full), t_burst=f(s.t_burst), t_done=f(s.t_done), t_tr=t_tr, **packw([(a + T0, b, c, d) for a, b, c, d in s.wl]), **packb([(a + T0, b, c) for a, b, c in s.b9]))
    kinds, cnt = np.unique([q[1] for q in e], return_counts=True)
    return f"№{k}: событий {len(e)} {dict(zip(kinds.tolist(), cnt.tolist()))}; о стенку {len(s.wl)}; родилось шаров {len(s.b9)}; старт {T0:.2f}, полон {f(s.t_full):.2f}, взрыв {f(s.t_burst):.2f}, цель {f(s.t_done):.2f}, люк {t_tr:.2f}; шаров {lg[-1][1]}"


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
