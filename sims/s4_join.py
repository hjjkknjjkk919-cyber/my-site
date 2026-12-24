"""Склейка ролика s2d04: сцены встык, без пауз и чёрных экранов. На стыке хвост уходящей сцены летит поверх уже начавшейся следующей.
python3 s4_join.py sheet | make   → out/s2d04/reel_master.mp4 + reel.wav (дальше shrink.py)"""
import importlib, subprocess, sys, time
import numpy as np
import s3_base as B
from s3_base import FPS, HERE
from s3_sound import SR
from s4_kit import ease
from sound_kit import save

D = HERE / "out" / "s2d04"
SC = [("s01", "s4_maw", lambda S: S.burst + .72, "над"), ("s02", "s4_eat", lambda S: S.n / FPS - .20, "под"), ("s03", "s4_wedge", lambda S: S.n / FPS - .36, "вместо"), ("s04", "s4_blades", lambda S: S.n / FPS, "")]      # файл, модуль, с какого мига уже идёт следующая сцена, уходящая над ней или под ней


class Join:
    """Кадры нахлёста: «над» — поверх следующей сцены летят обломки и шары уходящей; «под» — следующая появляется прямо в уходящей (золотой шар в тёмной глотке; круг с лопастями — из оси клина); «вместо» — то же, но прежняя надпись сразу гаснет."""
    def __init__(s, A, Z, cut, how): s.A, s.Z, s.i0, s.how = A, Z, int(round(cut * FPS)), how; s.n = A.n - s.i0
    def frame(s, k):
        if s.how == "над": return s.A.frame(s.i0 + k, s.Z.frame(k))
        f = s.A.frame(s.i0 + k)
        if s.how == "вместо": f[:, :700] *= 1 - ease(k / 7); f *= 1 - ease((k - 9) / 12)      # старая надпись гаснет раньше, чем проступит новая; остатки сцены — к концу нахлёста
        return s.Z.frame(k, f)


def load(): S = [importlib.import_module(m).Scene() for _, m, *_ in SC]; return S, [Join(a, b, c(a), h) for a, b, (_, _, c, h) in zip(S, S[1:], SC)]


def make():
    from scipy.io import wavfile
    S, J = load(); cut = [min(a.n, int(round(c(a) * FPS))) for a, (_, _, c, _) in zip(S, SC)]; parts, inp, start = [], [], 0; at = np.r_[0, np.cumsum(cut)]; L = np.zeros((int(at[-1] / FPS * SR) + SR, 2))
    for k, (f, *_) in enumerate(SC):
        over = S[k - 1].n - cut[k - 1] if k else 0                              # столько первых кадров уже показано в нахлёсте
        if over: B.render(J[k - 1], D / f"j{k:02d}.mp4", over); inp += ["-i", str(D / f"j{k:02d}.mp4")]; parts.append((len(inp) // 2 - 1, 0, over))
        inp += ["-i", str(D / f"{f}_master.mp4")]; parts.append((len(inp) // 2 - 1, over, cut[k])); r, a = wavfile.read(D / f"{f}.wav"); assert r == SR; a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); i = int(at[k] / FPS * SR); m = int(cut[k] / FPS * SR); g = np.ones(len(a)); t = np.arange(len(a) - m); g[m:] = np.clip(1 - t / (.9 * SR), 0, 1) ** 1.5 if len(t) else g[m:]; a = (a * g[:, None])[: len(L) - i]; L[i:i + len(a)] += a
    n = int(at[-1]); q = ";".join(f"[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{k}]" for k, (i, a, b) in enumerate(parts)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", q + ";" + "".join(f"[v{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1[v]", "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(D / "reel_master.mp4")], check=True)
    save(D / "reel.wav", np.clip(L[: int(n / FPS * SR)], -.89, .89)); print("сцены с", (at[:-1] / FPS).round(2), "всего", round(n / FPS, 2), "с")


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "sheet": from s4_kit import sheet; S, J = load(); j = J[int(sys.argv[2]) if len(sys.argv) > 2 else 0]; sheet(j, np.linspace(0, (j.n - 1) / FPS, 12), D / "join_sheet.jpg", w=400)
    if sys.argv[1] == "make": make()
    print(sys.argv[1], round(time.time() - t0, 1), "с")
