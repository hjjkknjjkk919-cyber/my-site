"""Склейка ролика s2d04: сцены встык, без пауз и чёрных экранов. На стыке хвост уходящей сцены летит поверх уже начавшейся следующей.
python3 s4_join.py sheet | make   → out/s2d04/reel_master.mp4 + reel.wav (дальше shrink.py)"""
import importlib, subprocess, sys, time
import numpy as np
import s3_base as B
from s3_base import FPS, HERE
from s3_sound import SR
from s4_kit import ease
import s4_seams as X
from sound_kit import save

D = HERE / "out" / "s2d04"
SC = [("s01", "s4_maw", lambda S: S.burst + .72, "над"), ("s02", "s4_eat", lambda S: S.n / FPS - .20, "под"), ("s03", "s4_wedge", lambda S: S.n / FPS - .36, "вместо")]      # файл, модуль, с какого мига уже идёт следующая сцена, уходящая над ней или под ней
end = lambda c: (lambda S: S.n / FPS - c)
SC += [("s04", "s4_blades", end(.10), (X.blades, 20)), ("s05", "s4_gear", end(.12), (X.whirl, 22)), ("s06", "s4_snake", end(0), None), ("s07", "s4_clear", end(.12), (X.hoop, 20)), ("s08", "s4_nest", end(.10), (X.flip, 22)), ("s09", "s4_wake", end(.42), (X.over, 25)), ("s10", "s4_spiral", end(.42), (X.over, 25)),
       ("s11", "s4_focus", end(.12), (X.focus, 18)), ("s12", "s4_mower", end(.10), (X.lift, 20)), ("s13", "s4_lift", end(.42), (X.over, 25)), ("s14", "s4_onion", end(.10), (X.core, 18)), ("s15", "s4_wall", end(.10), (X.slime, 20)), ("s16", "s4_stars", end(.10), (X.petals, 18)), ("s17", "s4_mirror", end(.10), (X.candy, 24)),
       ("s18", "s4_chain", end(.10), (X.clock, 22)), ("s19", "s4_domino", end(.10), (X.slice_, 18)), ("s20", "s4_cut", end(.10), (X.rim, 22)), ("s21", "s4_bricks", end(.10), (X.pour, 22)), ("s22", "s4_scoop", end(.40), (X.over, 24)), ("s23", "s4_rings", end(.36), (X.over, 21)), ("s24", "s4_cannon", end(0), None)]      # №5–№24: миг и свой переход (s4_seams.py)


class Join:
    """Кадры нахлёста: «над» — поверх следующей сцены летят обломки и шары уходящей; «под» — следующая появляется прямо в уходящей (золотой шар в тёмной глотке; круг с лопастями — из оси клина); «вместо» — то же, но прежняя надпись сразу гаснет."""
    def __init__(s, A, Z, cut, how): s.A, s.Z, s.i0, s.how = A, Z, int(round(cut * FPS)), how; s.n = A.n - s.i0
    def frame(s, k):
        if s.how == "над": return s.A.frame(s.i0 + k, s.Z.frame(k))
        f = s.A.frame(s.i0 + k)
        if s.how == "вместо": f[:, :700] *= 1 - ease(k / 7); f *= 1 - ease((k - 9) / 12)      # старая надпись гаснет раньше, чем проступит новая; остатки сцены — к концу нахлёста
        return s.Z.frame(k, f)


def seam(a, b, c, h): return None if h is None else X.Seam(a, b, c(a), *h) if isinstance(h, tuple) else Join(a, b, c(a), h)
def load(only=None):
    """only — собрать лишь сцены стыка с этим номером (№k → №k+1)."""
    S = [importlib.import_module(m).Scene() if only is None or i in (only - 1, only) else None for i, (_, m, *_) in enumerate(SC)]; return S, [seam(a, b, c, h) if a and b else None for a, b, (_, _, c, h) in zip(S, S[1:], SC)]


def make():
    from scipy.io import wavfile
    S, J = load(); cut = [min(a.n, int(round(c(a) * FPS))) for a, (_, _, c, _) in zip(S, SC)]; parts, inp, start = [], [], 0; at = np.r_[0, np.cumsum(cut)]; L = np.zeros((int(at[-1] / FPS * SR) + SR, 2))
    for k, (f, *_) in enumerate(SC):
        over = J[k - 1].n if k and J[k - 1] else 0                              # столько первых кадров уже показано в нахлёсте
        if over: B.render(J[k - 1], D / f"j{k:02d}.mp4", over); inp += ["-i", str(D / f"j{k:02d}.mp4")]; parts.append((len(inp) // 2 - 1, 0, over))
        inp += ["-i", str(D / f"{f}_master.mp4")]; parts.append((len(inp) // 2 - 1, over, cut[k])); r, a = wavfile.read(D / f"{f}.wav"); assert r == SR; a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); i = int(at[k] / FPS * SR); m = int(cut[k] / FPS * SR); g = np.ones(len(a)); t = np.arange(len(a) - m); g[m:] = np.clip(1 - t / (.9 * SR), 0, 1) ** 1.5 if len(t) else g[m:]; a = (a * g[:, None])[: len(L) - i]; L[i:i + len(a)] += a
    n = int(at[-1]); q = ";".join(f"[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}]" for k, (i, a, b) in enumerate(parts)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", q + ";" + "".join(f"[v{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1[v]", "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(D / "reel_master.mp4")], check=True)
    save(D / "reel.wav", np.clip(L[: int(n / FPS * SR)], -.89, .89)); print("сцены с", (at[:-1] / FPS).round(2), "всего", round(n / FPS, 2), "с")


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "sheet":                                                  # sheet 4 7 … — по шесть кадров каждого стыка №k → №k+1
        from PIL import Image
        r = []
        for q in map(int, sys.argv[2:]): S, J = load(q); j = J[q - 1]; r.append(np.hstack([np.asarray(Image.fromarray(np.clip(j.frame(k), 0, 255).astype(np.uint8)[:, 420:1880]).resize((264, 196), Image.LANCZOS)) for k in np.linspace(0, j.n - 1, 6).round().astype(int)]))
        im = Image.fromarray(np.vstack(r)); im.resize((1200, round(1200 * im.height / im.width)), Image.LANCZOS).save(D / "join_sheet.jpg", quality=80); print(D / "join_sheet.jpg", im.size)
    if sys.argv[1] == "make": make()
    print(sys.argv[1], round(time.time() - t0, 1), "с")
