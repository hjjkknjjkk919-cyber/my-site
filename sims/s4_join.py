"""Склейка ролика s2d04: сцены встык, без пауз и чёрных экранов. На стыке хвост уходящей сцены летит поверх уже начавшейся следующей.
python3 s4_join.py sheet 4 5 …            → out/s2d04/join_sheet.jpg
python3 s4_join.py make s2d04_full_vN.mp4 → сжатый ролик целиком, уже без метаданных: на каждую сцену свой кусок, поэтому правка одной сцены не пересобирает остальные"""
import importlib, subprocess, sys, time
import numpy as np
import aac_check, clean_meta
from motion_check import runs
import s3_base as B
from s3_base import FPS, HERE
from s3_sound import SR
from s4_kit import ease
import s4_seams as X
from sound_kit import save

D = HERE / "out" / "s2d04"; SEAMS = HERE / "s4_seams.py"                       # другой ролик на том же каркасе подставляет свои D, SEAMS, SC, X (s6_join.py)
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


def fresh(out, *src): return out.exists() and out.stat().st_size > 1000 and all(out.stat().st_mtime > q.stat().st_mtime for q in src)
STITCH = ("-x264-params", "stitchable=1")                                         # одинаковые заголовки: куски склеиваются без пересжатия


SOUND = None                                                                      # звук стыка: SOUND(№) → (начало от стыка, с; стерео) или None
PATCH = None                                                                      # накладки на готовые кадры сцены: PATCH(№ с нуля, сцена) → [(файл с прозрачностью, x, y, кадр сцены или None — вся сцена)]
LEVEL = None                                                                      # громкость сцены: LEVEL(стерео, файл) → стерео
LID = None                                                                        # потолок общей дорожки: LID(стерео) → стерео; хвост сцены, начало следующей и звук стыка складываются выше потолка каждой из них
START = {}                                                                         # с какого сжатия начинать сцену, если оно известно по прошлой сборке: {файл: dict(crf=…, peak=…)}; мерка качества та же
GLOW = None                                                                       # свет фона: GLOW(№ с нуля, готовый кусок, длины сцен в кадрах) → его светящаяся копия


def make(name, only=()):
    """Кусок на сцену (нахлёст + её кадры): почти без потерь → сжатый с меркой качества (shrink.py) → склейка без пересжатия. Переделывается только то, что изменилось."""
    import shrink
    from concurrent.futures import ThreadPoolExecutor
    from scipy.io import wavfile
    S, J = load(); cut = [min(a.n, int(round(c(a) * FPS))) for a, (_, _, c, _) in zip(S, SC)]; at = np.r_[0, np.cumsum(cut)]; n = int(at[-1]); L = np.zeros((int(n / FPS * SR) + SR, 2)); jobs = []
    print("сцены с", " ".join(f"{v / FPS:.2f}" for v in at[:-1]), "всего", round(n / FPS, 2), "с", flush=True)
    for k, (f, *_) in enumerate(SC):
        over = J[k - 1].n if k and J[k - 1] else 0; j, m = D / f"j{k:02d}.mp4", D / f"{f}_master.mp4"      # столько первых кадров сцены показано в нахлёсте
        if over and not fresh(j, m, D / f"{SC[k - 1][0]}_master.mp4", SEAMS): B.render(J[k - 1], j, over)
        jobs.append((k, f, over, cut[k], j, m, PATCH(k, S[k]) if PATCH else [])); r, a = wavfile.read(D / f"{f}.wav"); assert r == SR; a = a.astype(float) / (32768 if a.dtype == np.int16 else 1); a = LEVEL(a, f) if LEVEL else a; i = int(at[k] / FPS * SR); e = int(cut[k] / FPS * SR); g = np.ones(len(a)); t = np.arange(len(a) - e); g[e:] = np.clip(1 - t / (.9 * SR), 0, 1) ** 1.5 if len(t) else g[e:]; a = (a * g[:, None])[: len(L) - i]; L[i:i + len(a)] += a
    for k in range(1, len(SC)):
        q = SOUND(k) if SOUND else None
        if q: i = int((at[k] / FPS + q[0]) * SR); L[i:i + len(q[1])] += q[1]
    L = LID(L) if LID else L
    hush = runs(np.sqrt(np.convolve((L[: int(n / FPS * SR)] ** 2).max(1), np.ones(960) / 960, "same")) < .01, .9 * SR); print("тишина дольше 0,9 с:", [(round(a / SR, 1), round(k / SR, 2)) for a, k in hush] or "нигде", flush=True)      # хвост одной сцены и начало другой складываются: по одной сцене этого не видно
    assert not hush, "в звуке дыры"; assert np.abs(L).max() < .99, "звук упёрся в потолок"; save(D / "reel.wav", L[: int(n / FPS * SR)])

    def part(q):
        k, f, over, b, j, m, n = q; p, o = D / f"p{k + 1:02d}_{over}_{b}.mp4", D / f"f{k + 1:02d}_{over}_{b}.mp4"
        if not fresh(p, m, *([j] if over else []), *[v[0] for v in n]):
            w = 2 if over else 1; lay = "".join(f"[c{i}];[{w + i}:v]{'' if a is None else f'setpts=(N+{a - over})/({FPS}*TB),'}scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[n{i}];[c{i}][n{i}]overlay={x}:{y}:format=yuv420:eof_action={'repeat' if a is None else 'pass'},format=yuv420p" for i, (_, x, y, a) in enumerate(n)); assert all(a is None or a >= over for *_, a in n); v = f"[0:v]trim=start_frame={over}:end_frame={b},setpts=PTS-STARTPTS" + lay + ("[b];[1:v]setpts=PTS-STARTPTS,format=yuv420p[a];[a][b]concat=n=2:v=1[v]" if over else "[v]"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(m), *(["-i", str(j)] if over else []), *[e for v_ in n for e in ("-i", str(v_[0]))], "-filter_complex", v, "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", *STITCH, str(p)], check=True)
        assert int(shrink.probe(p)["streams"][0]["nb_frames"]) == b, (f, "не то число кадров")
        if GLOW: p = GLOW(k, p, cut)
        if not fresh(o, p): t = o.with_suffix(".tmp.mp4"); shrink.shrink(p, t, extra=STITCH, **START.get(f, {})); t.rename(o)
        return o
    with ThreadPoolExecutor(2) as x: F = list(x.map(part, [q for q in jobs if not only or q[0] + 1 in only]))
    if only: return print("готовы куски", *only)                                 # остальные ещё в работе: только куски, без склейки
    l = D / "parts.txt"; l.write_text("".join(f"file '{q.name}'\n" for q in F)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(l), "-i", str(D / "reel.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", *aac_check.AAC, *clean_meta.NO_META, "-movflags", "+faststart", "-video_track_timescale", "15360", str(D / name)], check=True); clean_meta.check(D / name)
    q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", str(D / name)], capture_output=True, text=True, check=True).stdout.replace(",", " ").split(); q = np.sort(np.array(q, int)); print(name, "кадров", len(q), "из", n, "шаг", set(np.diff(q).tolist()), f"{(D / name).stat().st_size / 2 ** 20:.0f} МБ")


def run():
    t0 = time.time()
    if sys.argv[1] == "sheet":                                                  # sheet 4 7 … — по шесть кадров каждого стыка №k → №k+1
        from PIL import Image
        r = []
        for q in map(int, sys.argv[2:]): S, J = load(q); j = J[q - 1]; r.append(np.hstack([np.asarray(Image.fromarray(np.clip(j.frame(k), 0, 255).astype(np.uint8)[:, 420:1880]).resize((264, 196), Image.LANCZOS)) for k in np.linspace(0, j.n - 1, 6).round().astype(int)]))
        im = Image.fromarray(np.vstack(r)); im.resize((1200, round(1200 * im.height / im.width)), Image.LANCZOS).save(D / "join_sheet.jpg", quality=80); print(D / "join_sheet.jpg", im.size)
    if sys.argv[1] == "make": make(sys.argv[2], tuple(map(int, sys.argv[3:])))
    print(sys.argv[1], round(time.time() - t0, 1), "с")


if __name__ == "__main__": run()
