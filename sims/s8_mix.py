"""Сборник s2d08: 60 готовых сцен подряд, ровно 20 минут. Сцены: «Монстр» (m01–m24), «Акула» (k01–k17) и 19 старых в новом стиле (s8_old.py, s8_sound.py). «Дракона» здесь нет.
Начало — стена из всех 60 сцен разом, конец — та же стена с номерами: зритель пишет номер. Номер сцены — на месте прежнего, красным.
  python3 s8_mix.py plan               → таблица: номер, сцена, вход, длина, начало в ролике (сумма ровно 72 000 кадров)
  python3 s8_mix.py sound              → out/s2d08/mix.wav: каждая сцена одной громкости, скачков нет, к концу чуть тише
  python3 s8_mix.py walls              → стены начала и конца
  python3 s8_mix.py parts [номера…]    → сжатые куски (что не изменилось, не пересобирается)
  python3 s8_mix.py join имя.mp4       → склейка кусков без пересжатия + звук, без метаданных"""
import json, math, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.io import wavfile
import clean_meta
import s3_base as B
from s3_base import CX, CY, FPS, H, HERE, RED, W, WHITE, YELLOW
from s4_seams import _cells, _fill, _iris, _mix, _sweep, fast, flip, io, mask, soft

D3, D4, D8 = HERE / "out" / "s2d03", HERE / "out" / "s2d04", HERE / "out" / "s2d08"; SR = 48000
TOTAL, HOOK, END = 72000, 210, 600                                               # кадров всего, в начальной и в конечной стене
N = 20                                                                           # кадров в переходе
ROWS = json.load(open(D8 / "rows.json"))                                          # где стоит номер: y строки, начало и конец красного тире, кадров в файле
CUT4 = [int(q.split("_")[2].split(".")[0]) for q in (D4 / "parts.txt").read_text().split("\n") if q]      # до какого кадра шла сцена «Монстра» в готовом ролике
# сцены «Акулы» и «Монстра» входят уже разогнавшись: с этой секунды; финал целый
IN = dict(k03=2.5, k04=3.5, k05=17.6, k06=2.5, k07=8.5, k08=5.0, k09=4.2, k10=7.5, k11=3.0, k12=5.0, k13=2.5, k14=5.5, k15=5.0, k16=5.5, k17=6.1)
IN8 = dict(gates=.4)
CTA = {"k02": 2, "k10": 10, "k15": 15}                                            # кнопки SUBSCRIBE и лайк, нарисованные самой механикой: начало, середина, конец (s3_cta.py)

# соседи всегда разные (круг, поле, цветной фон), похожие сцены не ближе 11 номеров, к концу всё спокойнее; слабые по удержанию «Монстра» (9, 16, 18, 21) — во второй половине
ORDER = """paint m20 star k02 sort m22 k13 m05 k04 popcorn m07 gates k01 m10 k16
           merge m17 train k03 m12 domino k07 m13 k12 m01 strings balloons m23 funnel k10
           m04 blackhole k17 m08 k11 jaws k09 m18 m06 panes k14 m03 pebble k08 m19
           organ m14 rocket m24 k06 m21 m02 m15 maze m09 k15 sponge m11 m16 k05""".split()
FLAT = "k04 k09 k10 k12 k13 k14 k15 k16 k17 gates strings train organ sort domino maze rocket star funnel m11 m12 m13 m20".split()      # не круг во весь кадр: монетой не переворачивать
SEAM = "iris sweep cells flip fill flower rim".split()


@lru_cache(None)
def count(f): return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout.strip().strip(","))


def src(key):
    """Файл картинки, файл звука, с какого по какой кадр, строка номера."""
    if key[0] in "mk" and key[1:].isdigit():
        k = int(key[1:]); D = D4 if key[0] == "m" else D3; n = ROWS[key][3]; b = min(n, CUT4[k - 1]) if key[0] == "m" else n
        return D / f"s{k:02d}_master.mp4", (D / f"s{k:02d}.wav" if key[0] == "m" else D / "snd" / ("s01_glass.wav" if k == 1 else f"s{k:02d}.wav")), int(IN.get(key, 0) * FPS), b, ROWS[key][0]
    n = count(D8 / f"o_{key}.mp4"); return D8 / f"o_{key}.mp4", D8 / f"o_{key}.wav", int(IN8.get(key, 0) * FPS), n, top(key)


@lru_cache(None)
def top(key):
    from s8_old import SC, Head
    return Head(SC[key][2], SC[key][3]).top


@lru_cache(None)
def plan():
    """Длины подогнаны до кадра: лишнее снято поровну с разгона сцен, у которых он есть."""
    assert len(ORDER) == 60 == len(set(ORDER)), (len(ORDER), [q for q in ORDER if ORDER.count(q) > 1]); Q = [dict(no=i + 1, key=k, video=v, wav=w, a=a, b=b, y=y) for i, k in enumerate(ORDER) for v, w, a, b, y in [src(k)]]
    room = TOTAL - HOOK - END; over = sum(q["b"] - q["a"] for q in Q) - room; free = [q for q in Q if q["key"] not in ("k02", "gates", "k01", "m01")]; each, rest = divmod(over, len(free))
    for i, q in enumerate(free): q["a"] = max(0, q["a"] + each + (i < rest))
    gap = sum(q["b"] - q["a"] for q in Q) - room; at = HOOK
    for q in Q[::-1]:                                                             # кто уже стоял в нуле, раньше не начнёт: остаток — тем, у кого запас есть
        if gap < 0 and q["a"] > 0 and q["key"] not in CTA: d = min(-gap, q["a"], 40); q["a"] -= d; gap += d
    assert gap == 0, gap
    for q in Q: q["at"] = at; at += q["b"] - q["a"]
    assert at == TOTAL - END; return Q


# ---------------- номер ----------------
@lru_cache(None)
def number(no, old):
    """Полоска с новым номером: поверх прежнего номера чёрное ровно по его точкам. old — номер в файле («07») или None."""
    h, w = 84, 330; al = np.zeros((h, w, 3), np.float32); new = np.zeros((h, w, 3), np.float32)
    def row(dst, t, col, tail=None):
        a = B.text(t, B.F2, 60, col); B.over(dst, a, 66, 4); x = 66 + a.shape[1]
        if tail: b = B.text(tail, B.F2, 60, (118, 34, 40) if col != WHITE else WHITE); B.over(dst, b, x + 3, 4); x += b.shape[1] + 3
        dst[32:40, x + 12: x + 70] = col
    row(new, f"{no}", RED, "/60"); m = np.zeros_like(new); row(m, f"{no}", WHITE, "/60"); al = m[..., 0] / 255
    if old:
        o = np.zeros_like(new); row(o, old, WHITE); q = Image.fromarray(o[..., 0].clip(0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)); al = np.maximum(al, np.asarray(q, np.float32) / 255 > .02)
    return new, al.astype(np.float32)


def stamp(f, q):
    """Номер на кадр (float32 на месте)."""
    old = q["key"][1:] if q["key"][1:].isdigit() else None; new, al = number(q["no"], old); y = q["y"] - 4; r = f[y: y + new.shape[0], : new.shape[1]]; r *= 1 - al[..., None]; r += new * np.minimum(1, 1); return f


# ---------------- переходы: 20 кадров, следующая сцена уже идёт ----------------
class Mem:
    mem = None; k0 = 0


def seam(kind, a, z, u, seed):
    """a — уходящая, z — следующая (float32), u — доля от 0 до 1."""
    left, old = z[:, :712].copy(), a[:, :712].copy()
    if kind == "flip": o = flip(None, a, z, 0, u)
    else:
        M, E = mask(); col = (255, 255, 255)
        if kind == "iris": _iris(M, E, CX, CY, 6 + 1150 * fast(u), 0.0, 0, 0.0, 8.0 * (1 - u) + 1, False)
        if kind == "flower": _iris(M, E, CX, CY, 6 + 1300 * fast(u), .16, 6, 2.2 * u, 8.0 * (1 - u) + 1, False); col = YELLOW
        if kind == "rim": _iris(M, E, CX, CY, 1160 * (1 - soft(u)) - 4, 0.0, 0, 0.0, 8.0 * (1 - u) + 1, True)
        if kind == "sweep": _sweep(M, E, CX, CY, -math.pi / 2, io(u) * 2 * math.pi / 3 + 1e-6, 3, np.zeros(1400), 1.0, 7.0 * min(1.0, (1 - u) * 5)); col = (70, 206, 196)
        if kind == "fill": _fill(M, E, 1110 - 1190 * io(u), 26 * (1 - u) + 6, 9 * u, 7.0); col = (120, 200, 255)
        if kind == "cells":
            g = np.random.default_rng(seed); y, x = np.mgrid[0:13, 0:15]; X = 712 + (x + .5 * (y % 2)).ravel() * 88; Y = y.ravel() * 88 + 10.0; d = np.hypot(X - CX, Y - CY) / 900 * .55 + g.uniform(0, .18, len(X)); _cells(M, X.astype(float), Y.astype(float), np.clip((u - d) / .27, 0, 1) * 70.0)
        o = _mix(a, z, M, E, np.array(col, np.float32))
    w = np.float32(io(u * N / 8)); o[:, :712] = old * (1 - w) + left * w; return o


def frames(f, a, b):
    """Кадры a…b−1 файла. Кончился файл — держится последний."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); last = None
    for _ in range(b - a):
        q = p.stdout.read(W * H * 3)
        if len(q) == W * H * 3: last = np.frombuffer(q, np.uint8).reshape(H, W, 3)
        yield last.astype(np.float32)
    p.stdout.close(); p.wait()


BT = ["-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
def writer(out, size=(W, H)): return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-threads", "2", *BT, "-video_track_timescale", "15360", str(out)], stdin=subprocess.PIPE)


def kind(i):
    """Свой переход на каждом стыке, один и тот же не раньше чем через шесть; круг, как монета, — только между чёрными круглыми сценами."""
    flat = lambda k: k in FLAT; q = SEAM[i % len(SEAM)]
    if q == "flip" and (i in (0, 60) or flat(ORDER[i - 1]) or flat(ORDER[i])): q = "sweep" if SEAM[(i + 1) % len(SEAM)] != "sweep" else "iris"
    return q


def before(i):
    """Что уходит на стыке перед сценой i: файл, кадр среза, сцена."""
    return (D8 / "wall_a.mp4", HOOK, None) if i == 0 else (plan()[i - 1]["video"], plan()[i - 1]["b"], plan()[i - 1])


def tag(i):
    q = plan()[i] if i < 60 else None; f, c, p = before(i); s = lambda v: f"{v['key']}_{v['a']}_{v['b']}" if v else "wall"; return f"{i + 1:02d}_{s(q)}_{kind(i)}_{s(p)}"


def join_clip(i, out):
    """Кадры перехода: конец прежней сцены и начало следующей."""
    f, c, p = before(i); q = plan()[i] if i < 60 else None; e = writer(out)
    for k, (a, z) in enumerate(zip(frames(f, c, c + N), frames(q["video"], q["a"], q["a"] + N) if q else frames(D8 / "wall_z.mp4", 0, N))):
        if p: stamp(a, p)
        if q: stamp(z, q)
        e.stdin.write(np.clip(seam(kind(i), a, z, (k + 1) / (N + 1), i) + .5, 0, 255).astype(np.uint8).tobytes())
    e.stdin.close(); assert e.wait() == 0


def png(q):
    """Номер картинкой с прозрачностью — для ffmpeg."""
    old = q["key"][1:] if q["key"][1:].isdigit() else None; new, al = number(q["no"], old); o = D8 / "tmp" / f"no_{q['no']:02d}.png"; c = np.where(al[..., None] > 0, new / np.maximum(al[..., None], 1e-3), 0).clip(0, 255); Image.fromarray(np.dstack([c, al * 255]).round().astype(np.uint8), "RGBA").save(o); return o


def cta(q):
    """Кнопки поверх сцены: кадры вставки с прозрачностью, в сцене «Акулы» — на прежнем месте."""
    import s3_cta as A
    k = CTA[q["key"]]; o = D8 / "tmp" / f"cta_{k}.mov"; a = round(A.t0(k) * FPS) - q["a"]
    if not o.exists():
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{A.BW}x{A.BH}", "-r", "60", "-i", "-", "-c:v", "qtrle", str(o)], stdin=subprocess.PIPE); [p.stdin.write(A.frame((k, n)).tobytes()) for n in range(A.LEN)]; p.stdin.close(); assert p.wait() == 0
    assert a > N + 6, (q["key"], a); return o, a, A.X0, A.Y0


def part(i):
    """Кусок ролика: переход к сцене + сама сцена с номером → сжатый, склеивается с соседями без пересжатия."""
    import shrink
    from s4_join import STITCH
    (D8 / "tmp").mkdir(exist_ok=True); t = tag(i); o = D8 / "tmp" / f"f_{t}.mp4"
    if o.exists(): return o
    j, m = D8 / "tmp" / f"j_{t}.mp4", D8 / "tmp" / f"p_{t}.mp4"; join_clip(i, j)
    if i < 60:
        q = plan()[i]; n = q["b"] - q["a"]; inp = ["-i", str(q["video"]), "-i", str(j), "-loop", "1", "-r", "60", "-i", str(png(q))]; g = f"[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[n];[0:v]trim=start_frame={q['a'] + N}:end_frame={q['b']},setpts=N/(60*TB)[v];[v][n]overlay=0:{q['y'] - 4}:shortest=1:format=yuv420[s]"; last = "s"
        if q["key"] in CTA: f, a, x, y = cta(q); inp += ["-i", str(f)]; g += f";[3:v]setpts=(N+{a - N})/(60*TB),scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[c];[s][c]overlay={x}:{y}:eof_action=pass:format=yuv420[s2]"; last = "s2"
        g += f";[1:v]setpts=N/(60*TB),format=yuv420p[a];[{last}]format=yuv420p[b];[a][b]concat=n=2:v=1[o]"
    else: n = END; inp = ["-i", str(D8 / "wall_z.mp4"), "-i", str(j)]; g = f"[0:v]trim=start_frame={N}:end_frame={END},setpts=N/(60*TB)[b];[1:v]setpts=N/(60*TB)[a];[a][b]concat=n=2:v=1[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", g, "-map", "[o]", "-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", *BT, "-video_track_timescale", "15360", str(m)], check=True); assert int(shrink.probe(m)["streams"][0]["nb_frames"]) == n, (i, "не то число кадров")
    r = shrink.shrink(m, o.with_suffix(".tmp.mp4"), extra=STITCH); o.with_suffix(".tmp.mp4").rename(o); m.unlink(); j.unlink(); return o


def head_part():
    """Начальная стена — первый кусок."""
    import shrink
    from s4_join import STITCH
    (D8 / "tmp").mkdir(exist_ok=True); w = D8 / "wall_a.mp4"; o = D8 / "tmp" / "f_00.mp4"; m = D8 / "tmp" / "p_00.mp4"
    if o.exists() and o.stat().st_mtime > w.stat().st_mtime: return o
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-frames:v", str(HOOK), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", *BT, "-video_track_timescale", "15360", str(m)], check=True); shrink.shrink(m, o, extra=STITCH); return o


# ---------------- звук: одна громкость на весь ролик ----------------
def kw(o):
    from scipy.signal import lfilter
    return lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, .73248077421585], o, axis=0), axis=0)


def curve(o, win, hop=.05):
    """Громкость окнами win секунд, шаг hop: LUFS."""
    p = np.r_[0, np.cumsum((kw(o) ** 2).sum(1))]; c = (np.arange(0, len(o), int(hop * SR)) + int(hop * SR) // 2); a, b = np.clip(c - int(win * SR / 2), 0, len(o)), np.clip(c + int(win * SR / 2), 0, len(o)); return -.691 + 10 * np.log10((p[b] - p[a]) / np.maximum(b - a, 1) + 1e-9), c


def level(o, target):
    """Сцена к одной громкости. Три шага: общая сила; громкие и тихие места сцены подтянуты к середине наполовину; отдельный удар не громче середины на 6 единиц."""
    from sound_kit import loudness
    from scipy.ndimage import gaussian_filter1d, minimum_filter1d
    o = o * 10 ** ((target - loudness(o)) / 20); s, c = curve(o, 3.0); g = np.clip((target - np.maximum(s, target - 14)) * .55, -7, 6); g = gaussian_filter1d(g, 14, mode="nearest"); o = o * 10 ** (np.interp(np.arange(len(o)), c, g) / 20)[:, None]; o = o * 10 ** ((target - loudness(o)) / 20)
    for _ in range(3):
        m, c = curve(o, .4, .02); over = np.maximum(0, m - (target + 6)); g = -over * .9; g = gaussian_filter1d(minimum_filter1d(g, 13), 4, mode="nearest"); o = o * 10 ** (np.interp(np.arange(len(o)), c, g) / 20)[:, None]
    o = o * 10 ** (np.clip(target - loudness(o), -3, 3) / 20); w = int(.003 * SR); pk = np.maximum.reduceat(np.abs(o).max(1), np.arange(0, len(o), w)); need = np.minimum(1, .70 / np.maximum(pk, 1e-9)); need = np.minimum(np.minimum(need, np.r_[need[1:], 1]), np.r_[1, need[:-1]])
    for i in range(1, len(need)): need[i] = min(need[i], need[i - 1] + (1 - need[i - 1]) * .06)
    return o * np.interp(np.arange(len(o)), (np.arange(len(need)) + .5) * w, need)[:, None]


def wav(f):
    r, a = wavfile.read(f); assert r == SR, f; a = a.astype(np.float64) / (32768 if a.dtype == np.int16 else 2147483648 if a.dtype == np.int32 else 1); return a if a.ndim == 2 else np.repeat(a[:, None], 2, 1)


TAIL = .7
def scene_sound(q):
    """Кусок звука сцены от её входа; хвост после среза гаснет поверх следующей."""
    t = np.interp(q["no"], [1, 20, 60], [-18.0, -19.0, -22.0]); a = wav(q["wav"])[int(q["a"] / FPS * SR): int((q["b"] / FPS + TAIL) * SR)].copy(); n = int((q["b"] - q["a"]) / FPS * SR); k = min(len(a), int((.05 if q["a"] else .004) * SR)); a[:k] *= np.linspace(0, 1, k)[:, None]
    if len(a) < 2 * SR: raise SystemExit(f"нет звука: {q['key']}")
    a = level(a, t); e = np.arange(max(0, len(a) - n)) / SR; a[n:] *= (np.clip(1 - e / TAIL, 0, 1) ** 1.6)[:, None]; return a


def sound():
    """Все сцены на своих местах + звук стен. Проверка: громкость сцен ровная, скачков и дыр нет."""
    from multiprocessing import Pool
    from motion_check import runs
    from sound_kit import loudness, save
    Q = plan(); L = np.zeros((TOTAL * SR // FPS + SR, 2))
    with Pool(4) as p: S = p.map(scene_sound, Q, 2)
    for q, a in zip(Q, S): i = q["at"] * SR // FPS; a = a[: len(L) - i]; L[i: i + len(a)] += a
    import s6_voice as V
    from s4_sound import Track
    n = int((HOOK / FPS + .5) * SR); w = np.zeros((n, 2))
    for a in S[::5]: c = a[int(len(a) * .55):][:n]; w[: len(c)] += c                # стена звучит вся сразу, как дождь, но тихо: впереди — счёт
    w = level(w * 10 ** ((-25 - loudness(w)) / 20), -25); V.rg.bit_generator.state = np.random.default_rng(860).bit_generator.state; M = Track(n / SR, (.4, .4))
    for k, t in enumerate(TICK): M.add("счёт", t, V.bamboo(330 * 2 ** (1.5 * k / 59), .8), .62 + .30 * k / 59, .7 * math.sin(k * 1.1))      # плитка загорелась — бамбуковая трубочка, каждая чуть выше
    M.add("шестьдесят", TICK[-1] + .02, V.gate_in(2, 1.0), 1.0); M.add("вопрос", 1.62, V.tube(330, 1.0), .8); M.add("вопрос", 1.76, V.tube(440, .9), .6); h = M.out(-17.5)[:n]; w[: len(h)] += h; t = np.arange(n) / SR; w *= (np.clip(t / .05, 0, 1) * np.clip((n / SR - t) / .45, 0, 1))[:, None]; L[:n] += w
    i = (TOTAL - END) * SR // FPS; n = END * SR // FPS; z = [ORDER.index(k) for k in ("sponge", "pebble", "blackhole", "m10")]; e = np.zeros((n, 2))
    for m, k in enumerate(z): a = S[k]; a = a[-(n + int(.7 * SR)): -int(.7 * SR)]; e[-len(a):] += a * (.7 if m else 1.0)
    e = level(e, -24.0); t = np.arange(n) / SR; e *= (np.clip(t / .5, 0, 1) * np.clip((n / SR - .3 - t) / 3.5, 0, 1) ** 1.3)[:, None]; L[i: i + n] += e; L = L[: TOTAL * SR // FPS]
    F = [round(float(loudness(L[q["at"] * SR // FPS: (q["at"] + q["b"] - q["a"]) * SR // FPS])), 1) for q in Q]; m, c = curve(L, .4, .05); big = float((m[: -40] - np.interp(c[: -40] / SR, [(q["at"] + 300) / FPS for q in Q], F)).max()); jump = max(abs(b - a) for a, b in zip(F, F[1:]))
    quiet = runs(np.sqrt(np.convolve((L ** 2).max(1), np.ones(960) / 960, "same")) < .0022, .9 * SR); print("громкость сцен:", *F); print(f"самый большой скачок между соседями {jump:.1f}; самый громкий миг выше своей сцены на {big:.1f}; пик {np.abs(L).max():.2f}; всего {loudness(L):.1f} LUFS; тишина дольше 0,9 с: {[(round(a / SR, 1), round(k / SR, 1)) for a, k in quiet] or 'нигде'}")
    save(D8 / "mix.wav", L); return jump, big


# ---------------- стены ----------------
def tile(i, sec, dur, w, h):
    """Маленькая копия сцены: dur секунд, начиная с sec от её входа, без надписи слева."""
    q = plan()[i]; o = D8 / "tmp" / f"t_{q['key']}_{sec:.2f}_{dur:.1f}_{w}x{h}.mp4"; o.parent.mkdir(exist_ok=True); a = q["a"] + int(sec * FPS); n = int(dur * FPS); s = round(h * 1022 / 1080 / 2) * 2
    if not o.exists(): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(q["video"]), "-vf", f"trim=start_frame={a}:end_frame={a + n},setpts=N/(60*TB),crop=1022:1080:724:0,scale={s}:{h}:flags=area,pad={w}:{h}:{(w - s) // 2}:0:black", "-frames:v", str(n), "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-threads", "1", *BT, str(o)], check=True)
    return o


def grid(files, cols, w, h, out, n):
    """Плитки в сетку одним проходом ffmpeg."""
    lay = "|".join(f"{(k % cols) * w}_{(k // cols) * h}" for k in range(len(files))); g = "".join(f"[{k}:v]tpad=stop_mode=clone:stop=-1[t{k}];" for k in range(len(files))) + "".join(f"[t{k}]" for k in range(len(files))) + f"xstack=inputs={len(files)}:layout={lay}[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum((["-i", str(f)] for f in files), []), "-filter_complex", g, "-map", "[o]", "-frames:v", str(n), "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", *BT, str(out)], check=True)


def spiral(cols, rows):
    """Плитки загораются от середины наружу по спирали."""
    y, x = np.mgrid[0:rows, 0:cols]; dx, dy = x.ravel() - (cols - 1) / 2, (y.ravel() - (rows - 1) / 2) * 1.35; return np.argsort(np.round(np.hypot(dx, dy), 1) * 10 + (np.arctan2(dy, dx) + math.pi) / 7)


TICK = np.sort(.10 + 1.35 * (np.arange(60) / 59) ** .82)                          # миг, когда загорается каждая из 60 плиток; здесь же звучит её щелчок
def banner(rows, y, back):
    """Строки по середине экрана на тёмной полосе → (картинка, чёрное под ней)."""
    f = np.zeros((H, W, 3), np.float32)
    for size, parts in rows:
        A = [B.text(t, B.F1, size, c) for t, c in parts]; w = sum(a.shape[1] for a in A) + int(size * .26) * (len(A) - 1); x = (W - w) // 2; m = max(a.shape[0] for a in A)
        for a in A: B.over(f, a, x, y + m - a.shape[0]); x += a.shape[1] + int(size * .26)
        y += int(size * 1.16)
    q = Image.fromarray((f.max(-1) > 24).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(9)); al = np.asarray(q.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255; return f, al * back


def wall_a():
    """Начало: 60 сцен идут сразу все, плитки загораются по одной, счётчик добегает до 60; потом вопрос."""
    with ThreadPoolExecutor(3) as p: T = list(p.map(lambda i: tile(i, max(0.0, .60 * (plan()[i]["b"] - plan()[i]["a"]) / FPS), (HOOK + N) / FPS, 192, 180), range(60)))
    G = D8 / "tmp" / "grid_a.mp4"; grid(T, 10, 192, 180, G, HOOK + N); o = spiral(10, 6); at = np.empty(60); at[o] = TICK; e = writer(D8 / "wall_a.mp4"); band = np.ones((H, 1, 1), np.float32); y = np.arange(H); band[:, 0, 0] = 1 - .90 * np.clip((195 - np.abs(y - 540)) / 24, 0, 1)
    num = [banner([(210, [(str(n), YELLOW), ("SIMULATIONS", WHITE)])], 368 if n else 0, 1.0) for n in range(1, 61)]; ask = banner([(86, [("CAN YOU", WHITE), ("STAY AWAKE?", RED)])], 600, 1.0)
    for k, f in enumerate(frames(G, 0, HOOK + N)):
        t = k / FPS; w = t - at; m = np.where(w < 0, .30, 1.0 + .9 * np.exp(-np.maximum(w, 0) / .09)); f *= np.kron(m.reshape(6, 10), np.ones((180, 192), np.float32)).astype(np.float32)[..., None]; f[:, ::192] = 0; f[::180] = 0; f[:, 191::192] = 0; f[179::180] = 0
        np.clip(f, 0, 255, out=f); f *= band; n = int((w >= 0).sum()); c, a = num[max(1, n) - 1]; f = f * (1 - a) + c; u = io((t - 1.62) / .16); f = f * (1 - ask[1] * u) + ask[0] * u; e.stdin.write(np.clip(f + .5, 0, 255).astype(np.uint8).tobytes())
    e.stdin.close(); assert e.wait() == 0


def wall_z():
    """Конец: все 60 финалов приходят в один миг, у каждой плитки номер; вопрос сверху, ниже место для конечной заставки YouTube."""
    d = END / FPS
    with ThreadPoolExecutor(3) as p: T = list(p.map(lambda i: tile(i, (plan()[i]["b"] - plan()[i]["a"]) / FPS - min(d - .6, (plan()[i]["b"] - plan()[i]["a"]) / FPS), min(d - .6, (plan()[i]["b"] - plan()[i]["a"]) / FPS), 160, 150), range(60)))
    G = D8 / "tmp" / "grid_z.mp4"; grid(T, 12, 160, 150, G, END); e = writer(D8 / "wall_z.mp4"); head, _ = banner([(128, [("WHICH ONE WAS THE", WHITE), ("BEST?", RED)]), (76, [("WRITE THE NUMBER", YELLOW)])], 46, 1.0); lab = np.zeros((H, W, 4), np.float32)
    for k in range(60):
        a = B.text(str(k + 1), B.F2, 30, YELLOW, 3); x, y = (k % 12) * 160 + 6, 330 + (k // 12) * 150 + 5; r = lab[y: y + a.shape[0], x: x + a.shape[1]]; r[:] = a[: r.shape[0], : r.shape[1]]
    for k, f in enumerate(frames(G, 0, END)):
        g = np.zeros((H, W, 3), np.float32); g[330:1080] = f[:750]; g[330:, ::160] = 0; g[330::150] = 0; g = g * (1 - lab[..., 3:]) + lab[..., :3] * 255; g = np.maximum(g, head); u = 1 - io((k - (END - 36)) / 34); e.stdin.write(np.clip(g * np.float32(u) + .5, 0, 255).astype(np.uint8).tobytes())
    e.stdin.close(); assert e.wait() == 0


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "walls": {"a": wall_a, "z": wall_z}[sys.argv[2]]()
    if c == "plan":
        Q = plan(); [print(f"{q['no']:>2} {q['key']:<10} вход {q['a'] / FPS:5.2f} длина {(q['b'] - q['a']) / FPS:5.2f}  в ролике {int(q['at'] / FPS) // 60}:{q['at'] / FPS % 60:05.2f}  {kind(q['no'] - 1)}") for q in Q]
    if c == "sound": sound()
    if c == "parts":
        want = [int(v) for v in sys.argv[2:]] or range(62)
        with ThreadPoolExecutor(2) as p: list(p.map(lambda i: head_part() if i == 0 else part(i - 1), want))
    if c == "join":
        F = [head_part()] + [part(i) for i in range(61)]; l = D8 / "tmp" / "parts.txt"; l.write_text("".join(f"file '{q.name}'\n" for q in F)); o = D8 / sys.argv[2]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(l), "-i", str(D8 / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", *clean_meta.NO_META, "-movflags", "+faststart", "-video_track_timescale", "15360", str(o)], check=True); clean_meta.hush(o); clean_meta.check(o)
        t = sorted(int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", str(o)], capture_output=True, text=True, check=True).stdout.replace(",", " ").split()); print(o.name, "кадров", len(t), "из", TOTAL, "шаг", {b - a for a, b in zip(t, t[1:])}, f"{o.stat().st_size / 2 ** 20:.0f} МБ")
