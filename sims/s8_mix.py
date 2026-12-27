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
import aac_check, clean_meta
import s3_base as B
from s3_base import CX, CY, FPS, H, HERE, RED, W, WHITE, YELLOW
from s4_seams import _cells, _fill, _iris, _mix, _sweep, fast, flip, io, mask, soft

D3, D4, D8 = HERE / "out" / "s2d03", HERE / "out" / "s2d04", HERE / "out" / "s2d08"; SR = 48000
TOTAL, HOOK, END = 72000, 210, 720                                               # кадров всего, в начальной и в конечной стене
N = 20                                                                           # кадров в переходе
ROWS = json.load(open(D8 / "rows.json"))                                          # где стоит номер: y строки, начало и конец красного тире, кадров в файле
CUT4 = [int(q.split("_")[2].split(".")[0]) for q in (D4 / "parts.txt").read_text().split("\n") if q]      # до какого кадра шла сцена «Монстра» в готовом ролике
# сцены «Акулы» и «Монстра» входят уже разогнавшись: с этой секунды; финал целый
IN = dict(k01=.45, m11=2.4, m20=1.5, k03=2.5, k04=3.5, k05=17.6, k06=4.1, k07=8.5, k08=5.0, k09=4.2, k10=6.4, k11=3.0, k12=5.0, k13=2.5, k14=5.5, k15=2.9, k16=5.5, k17=6.1)
UP = dict(k01=.9, k02=.5, k03=.9, k04=.7, k05=.8, k06=.6, k07=.7, k08=1.1, k09=1.15, k10=.9, k11=.6, k12=1.3, k13=1.4, k14=1.3, k15=1.1, k16=1.35, k17=1.7)      # хвосты «Акулы», где всё уже решилось и тихо: на стыке до следующей сцены не больше полусекунды
FILL = dict(m20=((2.35, "swing", -9), (2.85, "swing", -8), (3.35, "swing", -6), (4.40, "swing", -9), (4.98, "swing", -6), (6.05, "swing", -9), (6.55, "swing", -6)), k08=((23.75, "heave", -9), (24.25, "heave", -10), (24.75, "heave", -8), (25.95, "heave", -9), (27.10, "heave", -9)))      # тихие взмахи ножа и пролёты большого шара там, где была пустота: секунда в файле, голос, сила к сцене
EARLY = "k03 k04 k05 k07 k08 k09 k11 k12 k13 k14 k16 k17".split()                    # эти могут войти чуть раньше, если не хватает кадров: там с первого мига есть движение и звук
IN8 = dict(gates=.2, sponge=.9); OUT8 = dict(strings=.4, sort=.5, star=.5)                                     # у «струн» последние кадры почти пустые
CTA = {"k02": 2, "k10": 10, "k15": 15}                                            # кнопки SUBSCRIBE и лайк, нарисованные самой механикой: начало, середина, конец (s3_cta.py)

# соседи всегда разные (круг, поле, цветной фон), похожие сцены не ближе 11 номеров, к концу всё спокойнее; слабые по удержанию «Монстра» (9, 16, 18, 21) — во второй половине
ORDER = """paint m20 star k02 sort m22 k13 m05 k04 popcorn m07 gates k01 m10 k16
           merge m17 train k03 m12 domino k07 m13 k12 m01 strings balloons m23 funnel k10
           m04 blackhole k17 m08 k11 jaws k09 m18 m06 panes k14 m03 pebble k08 m19
           organ m14 rocket m24 k06 m21 m02 m15 maze m09 k15 sponge m11 m16 k05""".split()
FLAT = "k04 k09 k10 k12 k13 k14 k15 k16 k17 gates strings train organ sort domino maze rocket star funnel m11 m12 m13 m20".split()      # не круг во весь кадр: монетой не переворачивать
SEAM = "iris sweep cells flip fill flower rim".split()
OFF = dict(balloons=7.5, m23=8, m18=7, panes=8, m21=8, jaws=7.5, m07=7, m10=8, rocket=7, m09=7, m22=8, m20=8, m03=7, train=7.5, m01=7.5, m24=8, k05=7, m13=8)      # у каких сцен кадр для конечной стены раньше самого конца (последний почти пустой), с


@lru_cache(None)
def count(f): return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout.strip().strip(","))


def src(key):
    """Файл картинки, файл звука, с какого по какой кадр, строка номера."""
    if key[0] in "mk" and key[1:].isdigit():
        k = int(key[1:]); D = D4 if key[0] == "m" else D3; n = ROWS[key][3]; b = min(n - 12, CUT4[k - 1]) if key[0] == "m" else n - max(N, int(UP.get(key, 0) * FPS))      # под переходом уходящая сцена ещё движется, а не стоит
        return D / f"s{k:02d}_master.mp4", (D / f"s{k:02d}.wav" if key[0] == "m" else D / "snd" / ("s01_glass.wav" if k == 1 else f"s{k:02d}.wav")), int(IN.get(key, 0) * FPS), b, ROWS[key][0]
    n = count(D8 / f"o_{key}.mp4") - max(N, int(OUT8.get(key, 0) * FPS)); return D8 / f"o_{key}.mp4", D8 / f"o_{key}.wav", int(IN8.get(key, 0) * FPS), n, top(key)


@lru_cache(None)
def top(key):
    from s8_old import SC, Head
    return Head(SC[key][2], SC[key][3]).top


@lru_cache(None)
def plan():
    """Длины подогнаны до кадра: лишнее снято поровну с разгона сцен, у которых он есть."""
    assert len(ORDER) == 60 == len(set(ORDER)), (len(ORDER), [q for q in ORDER if ORDER.count(q) > 1]); Q = [dict(no=i + 1, key=k, video=v, wav=w, a=a, b=b, y=y) for i, k in enumerate(ORDER) for v, w, a, b, y in [src(k)]]
    room = TOTAL - HOOK - END; over = sum(q["b"] - q["a"] for q in Q) - room; free = [q for q in Q if q["key"] not in ("k02", "gates", "k01", "m01", "m11", "m20", "k06")]; each, rest = divmod(over, len(free))
    for i, q in enumerate(free): q["a"] = max(0, q["a"] + each + (i < rest))
    gap = sum(q["b"] - q["a"] for q in Q) - room; at = HOOK
    for q in Q[::-1]:                                                             # кто уже стоял в нуле, раньше не начнёт: остаток — тем, у кого запас есть
        if gap < 0 and q["key"] in EARLY: d = min(-gap, q["a"], 45); q["a"] -= d; gap += d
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


def seam(kind, a, z, u, seed, whole=False):
    """a — уходящая, z — следующая (float32), u — доля от 0 до 1. whole — стена во весь кадр: левая колонка тоже под переходом."""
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
    if whole: return o
    w = np.float32(io(u * N / 8)); o[:, :712] = old * (1 - w) + left * w; return o


def ss(a): return ["-ss", f"{a / FPS - .004:.4f}"] if a else []                    # быстро к кадру a: декодировать только от ближайшего ключевого


def frames(f, a, b):
    """Кадры a…b−1 файла. Кончился файл — держится последний."""
    a0 = min(a, count(f) - 1); p = subprocess.Popen(["ffmpeg", "-v", "error", *ss(a0), "-i", str(f), "-frames:v", str(b - a), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); last = None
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
        e.stdin.write(np.clip(seam(kind(i), a, z, (k + 1) / (N + 1), i, i in (0, 60)) + .5, 0, 255).astype(np.uint8).tobytes())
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
    # норма на полбалла мягче обычной: 20 минут должны пройти во вложение
    shrink.NORM["VMAF"] = (94.5, 86.0); x = o.with_suffix(".tmp.mp4"); shrink.shrink(m, x, crf=26, extra=STITCH)
    x.rename(o); m.unlink(); j.unlink()
    return o


def head_part():
    """Начальная стена — первый кусок."""
    import shrink
    from s4_join import STITCH
    (D8 / "tmp").mkdir(exist_ok=True); w = D8 / "wall_a.mp4"; o = D8 / "tmp" / "f_00.mp4"; m = D8 / "tmp" / "p_00.mp4"
    if o.exists() and o.stat().st_mtime > w.stat().st_mtime: return o
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w), "-frames:v", str(HOOK), "-c:v", "libx264", "-preset", "veryfast", "-crf", "11", *BT, "-video_track_timescale", "15360", str(m)], check=True); shrink.shrink(m, o, crf=26, extra=STITCH); return o


# ---------------- звук: одна громкость на весь ролик ----------------
def kw(o):
    from scipy.signal import lfilter
    return lfilter([1.0, -2.0, 1.0], [1.0, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, .73248077421585], o, axis=0), axis=0)


def curve(o, win, hop=.05):
    """Громкость окнами win секунд, шаг hop: LUFS."""
    p = np.r_[0, np.cumsum((kw(o) ** 2).sum(1))]; c = (np.arange(0, len(o), int(hop * SR)) + int(hop * SR) // 2); a, b = np.clip(c - int(win * SR / 2), 0, len(o)), np.clip(c + int(win * SR / 2), 0, len(o)); return -.691 + 10 * np.log10((p[b] - p[a]) / np.maximum(b - a, 1) + 1e-9), c


def ear(o):
    """Громкость для любого слушателя: середина между наушниками и телефоном (его динамик ниже 350 Гц почти молчит)."""
    from scipy.signal import butter, sosfilt
    from sound_kit import loudness
    return (loudness(o) + loudness(sosfilt(butter(4, 350, "highpass", fs=SR, output="sos"), o, axis=0))) / 2


def level(o, target):
    """Сцена к одной громкости. Три шага: общая сила; громкие и тихие места сцены подтянуты к середине наполовину; отдельный удар не громче середины на 6 единиц."""
    from scipy.ndimage import gaussian_filter1d, minimum_filter1d
    o = o * 10 ** ((target - ear(o)) / 20); s, c = curve(o, 3.0); g = np.clip((target - np.maximum(s, target - 14)) * .55, -7, 6); g = gaussian_filter1d(g, 14, mode="nearest"); o = o * 10 ** (np.interp(np.arange(len(o)), c, g) / 20)[:, None]; o = o * 10 ** ((target - ear(o)) / 20)
    for _ in range(3):
        m, c = curve(o, .4, .02); over = np.maximum(0, m - (target + 6)); g = -over * .9; g = gaussian_filter1d(minimum_filter1d(g, 13), 4, mode="nearest"); o = o * 10 ** (np.interp(np.arange(len(o)), c, g) / 20)[:, None]
    o = o * 10 ** (np.clip(target - ear(o), -3, 3) / 20); w = int(.003 * SR); pk = np.maximum.reduceat(np.abs(o).max(1), np.arange(0, len(o), w)); need = np.minimum(1, .70 / np.maximum(pk, 1e-9)); need = np.minimum(np.minimum(need, np.r_[need[1:], 1]), np.r_[1, need[:-1]])
    for i in range(1, len(need)): need[i] = min(need[i], need[i - 1] + (1 - need[i - 1]) * .06)
    return o * np.interp(np.arange(len(o)), (np.arange(len(need)) + .5) * w, need)[:, None]


def wav(f):
    r, a = wavfile.read(f); assert r == SR, f; a = a.astype(np.float64) / (32768 if a.dtype == np.int16 else 2147483648 if a.dtype == np.int32 else 1); return a if a.ndim == 2 else np.repeat(a[:, None], 2, 1)


TAIL = .7
def scene_sound(q):
    """Кусок звука сцены от её входа; хвост после среза гаснет поверх следующей."""
    t = np.interp(q["no"], [1, 20, 60], [-18.0, -19.0, -22.0]); a = wav(q["wav"])[int(q["a"] / FPS * SR): int((q["b"] / FPS + TAIL) * SR)].copy(); n = int((q["b"] - q["a"]) / FPS * SR); k = min(len(a), int((.05 if q["a"] else .004) * SR)); a[:k] *= np.linspace(0, 1, k)[:, None]
    if len(a) < 2 * SR: raise SystemExit(f"нет звука: {q['key']}")
    for m, (s, voice, d) in enumerate(FILL.get(q["key"], ())):
        import s6_voice as V
        V.rg.bit_generator.state = np.random.default_rng(870 + m).bit_generator.state; o = getattr(V, voice)(); r = .5 + .22 * (-1) ** m; o = np.outer(o, [math.cos(r * math.pi / 2), math.sin(r * math.pi / 2)]) if o.ndim == 1 else o; i = int((s - q["a"] / FPS) * SR); e = lambda z: 10 * np.log10((kw(z) ** 2).sum(1).max() if len(z) < 4800 else np.convolve((kw(z) ** 2).sum(1), np.ones(4800) / 4800, "valid").max() + 1e-12) - .691
        if 0 <= i < len(a) - len(o): a[i: i + len(o)] += o * 10 ** ((ear(a) + d - e(o)) / 20)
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
    from s3_sound import lp
    from s4_sound import Track
    n = int((HOOK / FPS + .5) * SR); w = np.zeros((n, 2))
    for a in S[::5]: c = a[int(len(a) * .55):][:n]; w[: len(c)] += c                # стена звучит вся сразу, как дождь, но тихо: впереди — счёт
    w = level(w * 10 ** ((-25 - loudness(w)) / 20), -25); V.rg.bit_generator.state = np.random.default_rng(860).bit_generator.state; M = Track(n / SR, (.4, .4))
    for k, t in enumerate(TICK): M.add("счёт", t, V.bamboo(330 * 2 ** (1.5 * k / 59), .8), .62 + .30 * k / 59, .7 * math.sin(k * 1.1))      # плитка загорелась — бамбуковая трубочка, каждая чуть выше
    M.add("шестьдесят", TICK[-1] + .02, V.gate_in(2, 1.0), 1.0); M.add("вопрос", ASK, V.tube(330, 1.0), .8); M.add("вопрос", ASK + .14, V.tube(440, .9), .6); h = M.out(-17.5)[:n]; w[: len(h)] += h; t = np.arange(n) / SR; w *= (np.clip(t / .05, 0, 1) * np.clip((n / SR - t) / .45, 0, 1))[:, None]; L[:n] += w
    i = (TOTAL - END) * SR // FPS; n = END * SR // FPS; z = [ORDER.index(k) for k in ("sponge", "pebble", "blackhole", "m10")]; e = np.zeros((n, 2)); f = int(FIN * SR)
    for m, k in enumerate(z): a = S[k]; a = a[-(f + int(TAIL * SR)):] * (.8 if m else 1.0); a[-int(TAIL * SR):] *= np.linspace(1, 0, int(TAIL * SR))[:, None]; e[: len(a)] += a      # финалы четырёх тихих сцен — в тот же миг, что и на стене
    e[: f + SR] = level(e[: f + SR], -24.5); M = Track(n / SR, (.4, .5)); M.add("колпак", CAPT, V.cushion(1.0), 1.0, .5); t = SHUT - .55; k = 0
    while t < n / SR - 1.1: u = np.arange(int(1.15 * SR)) / (1.15 * SR); q = lp(lp(V.rg.normal(0, 1, len(u)), 520 if k % 2 else 760), 1100); q = (q - lp(q, 170)) * np.sin(np.pi * u) ** 2; M.add("дыхание", t, q / np.abs(q).max() * .10, .9 if k % 2 else .7, .45); t += 1.2; k += 1      # спит: вдох, выдох
    h = M.out(-31.0)[:n]; e[: len(h)] += h; t = np.arange(n) / SR; e *= (np.clip(t / .5, 0, 1) * np.clip((n / SR - .15 - t) / .6, 0, 1))[:, None]; L[i: i + n] += e; L = L[: TOTAL * SR // FPS]
    F = [round(float(ear(L[q["at"] * SR // FPS: (q["at"] + q["b"] - q["a"]) * SR // FPS])), 1) for q in Q]; m, c = curve(L, .4, .05); big = float((m[: -40] - np.interp(c[: -40] / SR, [(q["at"] + 300) / FPS for q in Q], F)).max()); jump = max(abs(b - a) for a, b in zip(F, F[1:]))
    c2 = np.r_[0, np.cumsum((L ** 2).max(1))]; quiet = runs(np.sqrt(np.maximum(0, c2[960:] - c2[:-960]) / 960) < .0022, .9 * SR); print("громкость сцен:", *F); print(f"самый большой скачок между соседями {jump:.1f}; самый громкий миг выше своей сцены на {big:.1f}; пик {np.abs(L).max():.2f}; всего {loudness(L):.1f} LUFS; тишина дольше 0,9 с: {[(round(a / SR, 1), round(k / SR, 1)) for a, k in quiet] or 'нигде'}")
    save(D8 / "mix.wav", L); return jump, big


# ---------------- стены ----------------
def tile(i, sec, dur, w, h):
    """Маленькая копия сцены: dur секунд, начиная с sec от её входа, без надписи слева."""
    q = plan()[i]; o = D8 / "tmp" / f"t_{q['key']}_{sec:.2f}_{dur:.1f}_{w}x{h}.mp4"; o.parent.mkdir(exist_ok=True); a = q["a"] + int(sec * FPS); n = int(dur * FPS); s = round(h * 1022 / 1080 / 2) * 2
    if not o.exists(): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ss(a), "-i", str(q["video"]), "-vf", f"setpts=N/(60*TB),crop=1022:1080:724:0,scale={s}:{h}:flags=area,pad={w}:{h}:{(w - s) // 2}:0:black", "-frames:v", str(n), "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-threads", "1", *BT, str(o)], check=True)
    return o


def grid(files, at, out, n):
    """Плитки на свои места (at — левый верхний угол каждой) одним проходом ffmpeg."""
    lay = "|".join(f"{x}_{y}" for x, y in at); g = "".join(f"[{k}:v]tpad=stop_mode=clone:stop=-1[t{k}];" for k in range(len(files))) + "".join(f"[t{k}]" for k in range(len(files))) + f"xstack=inputs={len(files)}:layout={lay}[s];[s]pad={W}:{H}:0:0:black[o]"      # всегда полный кадр: frames() читает только такой
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum((["-i", str(f)] for f in files), []), "-filter_complex", g, "-map", "[o]", "-frames:v", str(n), "-r", "60", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", *BT, str(out)], check=True)


# Монстр с обложки: в начале бодрый, в пасти счёт до 60; в конце засыпает в колпаке. Место и радиус: в первой стене и в последней
MA_, MZ = (520, 585, 345), (1628, 742, 246)
def ring_order(x, y, cx, cy):
    """Плитки загораются от Монстра наружу по спирали. x, y — середины плиток."""
    dx, dy = np.asarray(x) - cx, np.asarray(y) - cy; return np.argsort(np.round(np.hypot(dx, dy) / 200, 0) * 10 + (np.arctan2(dy, dx) + math.pi) / 7)


TICK = np.sort(.10 + 1.35 * (np.arange(60) / 59) ** .82)                          # миг, когда загорается каждая из 60 плиток; здесь же звучит её щелчок
ASK, FIN, SHUT, CAPT = 1.62, 5.4, 6.55, 7.1                                        # вопрос в начале; в конце: все финалы пришли, глаза закрылись, колпак сел
def lines(rows, x, y, mid=False):
    """Строки текста с тонкой чёрной каймой, левый край x (или середина) → (картинка, прозрачность)."""
    f = np.zeros((H, W, 3), np.float32)
    for size, parts in rows:
        A = [B.text(t, B.F1, size, c) for t, c in parts]; g = int(size * .26); w = sum(a.shape[1] for a in A) + g * (len(A) - 1); u = x - w // 2 if mid else x; m = max(a.shape[0] for a in A)
        for a in A: B.over(f, a, u, y + m - a.shape[0]); u += a.shape[1] + g
        y += int(size * 1.16)
    q = Image.fromarray((f.max(-1) > 24).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(9)); return f, np.asarray(q.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255


def lay(f, p, u=1.0): c, a = p; f *= 1 - a * np.float32(u); f += c * np.float32(u)


def hero(f, place, full, eyes, hat=None, breath=1.0):
    """Монстр поверх стены."""
    import s8_cover as C
    cx, cy, R = place; w, h, t = 2 * R + 60, int(2.02 * R + 40 + (R * .62 if full > 0 else R * .16)), int(R + 20); a = C.monster(w, h, w // 2, h - t, R, full, eyes, hat, 2, breath, True); x, y = cx - w // 2, cy - (h - t); q = max(0, -y); a = a[q: q + H - max(0, y)]; B.over(f, a, x, max(0, y))


# стена начала (она же обложка): 12×7 клеток, все 60 сцен. Крупно, 2×2, — сцены с наших обложек («Акула», «Монстр», световые мечи) и самые яркие. Ключ: столбец, строка, с какой секунды сцены играет плитка — к 2,4 с в ней самый красивый миг
GW, GH, SOFT, SEEN = 160, 154, 4.6, 2.4
BIG = dict(k01=(6, 0, 16.4), k03=(8, 0, 14.65), m01=(10, 0, 13.7), m20=(6, 5, 11.6), m02=(8, 5, 10.4), m17=(10, 5, 18.0), m19=(0, 0, 17.8), paint=(0, 5, 14.9))
@lru_cache(1)
def mosaic():
    """Где стоит каждая из 60 плиток: x, y, ширина, высота, начало в сцене. Чем виднее клетка, тем ярче сцена."""
    P = plan(); cx, cy, R = MA_; busy = {(c + i, r + j) for c, r, _ in BIG.values() for i in (0, 1) for j in (0, 1)}; free = [(c, r) for r in range(7) for c in range(12) if (c, r) not in busy]; start = {q["key"]: BIG[q["key"]][2] if q["key"] in BIG else .60 * (q["b"] - q["a"]) / FPS for q in P}
    def seen(c, r):
        x, y = np.meshgrid((c + np.linspace(.05, .95, 9)) * GW, (r + np.linspace(.05, .95, 9)) * GH); return float(((np.hypot(x - cx, y - cy) > R + 18) * np.where((x > 890) & (np.abs(y - 563) < 250), .3, 1.0)).mean())
    rest = [q["no"] - 1 for q in P if q["key"] not in BIG]; bright = [vivid(i, start[ORDER[i]]) for i in rest]; put = dict(zip([rest[k] for k in np.argsort(bright)[::-1]], sorted(free, key=lambda c: -seen(*c))))
    return [(BIG[k][0] * GW, BIG[k][1] * GH, 2 * GW, 2 * GH, start[k]) if k in BIG else (put[i][0] * GW, put[i][1] * GH, GW, GH, start[k]) for i, k in enumerate(ORDER)]


def vivid(i, sec):
    """Насколько цветна плитка в миг, который виден на обложке."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{SEEN}", "-i", str(tile(i, sec, (HOOK + N) / FPS, GW, GH)), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(r, np.uint8).reshape(-1, 3).astype(float); return float((a.max(1) - a.min(1)).mean())


def sign(rows, dark=.75):
    """Надписи стены: жирные, с чёрным кантом и мягкой тенью → (картинка, прозрачность). rows — (строка, x, y, размер, цвет, якорь, кант); место считается по рамке самих букв."""
    import s8_cover as C
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for s, x, y, size, col, anchor, e in rows: C.fat(im, (x - (e if anchor[0] == "l" else 0), y), s, size, col, anchor, e)
    q = np.asarray(im, np.float32) / 255; a = q[..., 3:]; d = np.asarray(im.getchannel("A").filter(ImageFilter.GaussianBlur(20)), np.float32)[..., None] / 255; return q[..., :3] * a * 255, 1 - (1 - a) * (1 - np.minimum(1, 1.3 * d) * dark)


def wall_a(only=None, out="wall_a.mp4", soft_=SOFT, dim=(1.0, .42)):
    """Начало: 60 сцен идут сразу все, плитки загораются вокруг Монстра, в пасти счёт добегает до 60; потом вопрос. Стена чуть размыта, под текстом темнее. Кадр 2,4 с — обложка."""
    dur = (HOOK + N) / FPS
    with ThreadPoolExecutor(3) as p: list(p.map(lambda i: tile(i, BIG[ORDER[i]][2] if ORDER[i] in BIG else .60 * (plan()[i]["b"] - plan()[i]["a"]) / FPS, dur, *((2 * GW, 2 * GH) if ORDER[i] in BIG else (GW, GH))), range(60)))
    M = mosaic(); G = D8 / "tmp" / "grid_a.mp4"; files = [tile(i, m[4], dur, m[2], m[3]) for i, m in enumerate(M)]
    if not G.exists() or G.stat().st_mtime < max(f.stat().st_mtime for f in files) or not only: grid(files, [m[:2] for m in M], G, HOOK + N)
    cx, cy, R = MA_; X, Y = [m[0] + m[2] / 2 for m in M], [m[1] + m[3] / 2 for m in M]; o = ring_order(X, Y, cx, cy); at = np.empty(60); at[o] = TICK; idx = np.full((H, W), 60)
    for i, (x, y, w, h, _) in enumerate(M): idx[y + 1: y + h - 1, x + 1: x + w - 1] = i                                    # между плитками тонкая чёрная щель
    e = writer(D8 / out) if not only else None; x, y = np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32); under = np.minimum(np.clip((x - 850) / 130, 0, 1)[None], np.clip((330 - np.abs(y - 563)) / 110, 0, 1)[:, None])[..., None]; light = dim[0] + (dim[1] - dim[0]) * under * under * (3 - 2 * under); keep = []
    num = lru_cache(None)(lambda n: sign([(str(n), cx, cy, int(R * .86), YELLOW, "mm", 13)], .55)); big = sign([("SIMULATIONS", 938, 386, 148, WHITE, "lm", 13)]); ask = sign([("CAN YOU STAY", 940, 560, 112, WHITE, "lm", 11), ("AWAKE?", 940, 719, 188, YELLOW, "lm", 15)]); L = np.zeros(2)
    for k, f in enumerate(frames(G, 0, HOOK + N)):
        t = k / FPS; w = t - at; n = int((w >= 0).sum()); q = o[max(0, n - 1)]; d = np.array([X[q] - cx, Y[q] - cy]); d = d / max(1.0, np.hypot(*d)); aim = d * .9 if n < 60 else np.array([.95, -.05]) if t < 2.75 else np.array([.0, .12]); L += (aim - L) * .22
        if only and k not in only: continue
        m = np.r_[np.where(w < 0, .42, 1.0 + .9 * np.exp(-np.maximum(w, 0) / .09)), 0].astype(np.float32); f *= m[idx][..., None]; f = np.asarray(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft_)), np.float32) * light
        blink = math.exp(-((t - 2.62) / .055) ** 2); hero(f, MA_, -1, (tuple(L), float(min(1, blink + .28 * io((t - 3.0) / .6))), .55 + .35 * io((t - 1.45) / .12), .6)); lay(f, num(max(1, n))); lay(f, big); lay(f, ask, io((t - ASK) / .16)); f = np.clip(f + .5, 0, 255).astype(np.uint8)
        if e: e.stdin.write(f.tobytes())
        else: keep.append(f)
    if e: e.stdin.close(); assert e.wait() == 0
    return keep


def drowsy(t):
    """Веко засыпающего Монстра: моргает всё дольше, вздрогнул и заснул. → (веко, выпучены)."""
    p = [(0, .30), (1.0, .34), (1.45, .97), (1.7, .97), (2.15, .40), (3.0, .52), (3.6, 1.0), (4.4, 1.0), (4.55, .04), (5.1, .06), (5.6, .50), (SHUT, 1.0)]; return float(np.interp(t, *zip(*p))), float(np.interp(t, [4.4, 4.53, 5.05, 5.35], [0, 1, 1, 0]))


def wall_z(only=None):
    """Конец: все 60 финалов приходят в один миг, у каждой плитки номер, вопрос сверху. Монстр справа борется со сном и засыпает, стена темнеет."""
    import s8_cover as C
    with ThreadPoolExecutor(3) as p: T = list(p.map(lambda i: tile(i, (plan()[i]["b"] - plan()[i]["a"]) / FPS - FIN - .02 - OFF.get(plan()[i]["key"], 0), FIN, 130, 122), range(60)))
    G = D8 / "tmp" / "grid_z.mp4"; grid(T, [(k % 10 * 130, k // 10 * 122) for k in range(60)], G, END); e = writer(D8 / "wall_z.mp4"); x0, y0 = 26, 312; head = lines([(100, [("WHICH ONE WAS THE", WHITE), ("BEST?", RED)]), (76, [("WRITE THE NUMBER", YELLOW)])], 30, 62); lab = np.zeros((H, W, 4), np.float32); Z = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); C.fat(Z, (130, 130), "Z", 190, (255, 255, 255))
    for k in range(60): a = B.text(str(k + 1), B.F2, 32, YELLOW, 3); x, y = x0 + (k % 10) * 130 + 4, y0 + (k // 10) * 122 + 3; lab[y: y + a.shape[0], x: x + a.shape[1]] = a
    cx, cy, R = MZ
    for k, f in enumerate(frames(G, 0, END)):
        if only and k not in only: continue
        t = k / FPS; g = np.zeros((H, W, 3), np.float32); w = f[:732, :1300] * np.float32(1 - .62 * io((t - SHUT) / 1.6)); w[:, ::130] = 0; w[::122] = 0; g[y0: y0 + 732, x0: x0 + 1300] = w; B.over(g, lab, 0, 0); lay(g, head)
        lid, big = drowsy(t); nap = t > SHUT + .02; q = (t - CAPT + .34) / .34; hat = None if q <= 0 else 0 if q >= 1 else 330 * (1 - q * q); b = 1 + .011 * math.sin((t - CAPT) * 2 * math.pi / 2.4) * io((t - CAPT) / .8); hero(g, MZ, 1, None if nap else ((-.55 * (1 - lid), .15 + .5 * lid), lid, .8, big), hat, b)
        for j in range(8):                                                         # Z z z: рождаются у колпака, растут и тают
            s = t - CAPT - .55 - .62 * j; v = s / 2.5
            if 0 < v < 1: d = int(34 + 92 * v); z = Z.rotate(10 * math.sin(2.1 * j + 3 * v), Image.BICUBIC).resize((d, d), Image.LANCZOS); a = np.asarray(z, np.float32) / 255; a[..., :3] *= a[..., 3:]; B.over(g, a * np.float32(min(1, v * 7) * min(1, (1 - v) * 3.5)), int(cx + 118 + 118 * v + 14 * math.sin(4 * v + j) - d / 2), int(cy - R - 96 - 285 * v - d / 2))
        e.stdin.write(np.clip(g * np.float32(1 - io((k - (END - 30)) / 28)) + .5, 0, 255).astype(np.uint8).tobytes())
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
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(l), "-i", str(D8 / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", *aac_check.AAC, *clean_meta.NO_META, "-movflags", "+faststart", "-video_track_timescale", "15360", str(o)], check=True); clean_meta.hush(o); clean_meta.check(o); assert not aac_check.check(o, D8 / "mix.wav"), "сжатие добавило щелчок"
        t = sorted(int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", str(o)], capture_output=True, text=True, check=True).stdout.replace(",", " ").split()); print(o.name, "кадров", len(t), "из", TOTAL, "шаг", {b - a for a, b in zip(t, t[1:])}, f"{o.stat().st_size / 2 ** 20:.0f} МБ")
