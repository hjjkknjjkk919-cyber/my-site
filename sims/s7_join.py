"""Склейка ролика s2d07 («Удильщик»): каркас — s4_join.py, здесь свои сцены, порядок, номера и стыки.
Номер на экране — место сцены в ролике, а не номер файла: в готовые куски он впечатывается при склейке (patch), сцены перерисовывать не нужно.
python3 s7_join.py sheet 1 2 …            → out/s2d07/join_sheet.jpg (по шесть кадров стыка №k → №k+1)
python3 s7_join.py numbers                → проверить, что место номера в сценах неподвижно
python3 s7_join.py make s2d07_full_vN.mp4 → сжатый ролик целиком, уже без метаданных"""
import os, subprocess, sys
os.environ["NUMBA_THREADING_LAYER"] = "forksafe"      # галактики, лист и Луна считают в несколько потоков: с обычным OpenMP отпочкованные процессы рендера молча умирают, и склейка висит
import cv2
import numpy as np
import s3_base as B
import s4_join as J
import s7_bridge
import s7_cta
import s7_seams as X
from s3_base import FPS, H, HERE, W
from s3_sound import SR
from sound_kit import loudness

D = HERE / "out" / "s2d07"; end = lambda c: (lambda S: S.n / FPS - c)
PLAN = [("s01h", "s7_grow", .04, X.chomp, 32), ("s39", "s7_accrete", .05, X.meteor, 28), ("s35", "s7_kaleido", .05, X.wheel, 28), ("s18", "s7_truck", .05, X.twirl, 26), ("s40", "s7_crash", .05, X.star, 24), ("s03", "s7_states", .05, X.scroll, 26), ("s37", "s7_folds", .05, X.envelope, 26), ("s08", "s7_ship", .05, X.rings, 24), ("s34", "s7_plate", .05, X.unravel, 28), ("s36", "s7_thread", .05, X.harp, 26),
        ("s31", "s7_poly", .05, X.facets, 28), ("s15", "s7_loop", .05, X.rollin, 26), ("s21", "s7_drum", .05, X.squash, 24), ("s38", "s7_times", .05, X.hump, 28), ("s33", "s7_wheels", .05, X.crumble, 28), ("s09", "s7_sand", .05, X.dots, 26), ("s23", "s7_circles", .05, X.shoal, 30), ("s10", "s7_school", .05, X.ink, 26), ("s16", "s7_marble", .05, X.topple, 26), ("s05", "s7_pins", .05, X.lights, 30),
        ("s07", "s7_jam", .05, X.wiper, 26), ("s22", "s7_leaf", .05, X.ripple, 28), ("s32", "s7_lines", .05, X.sorting, 28), ("s20", "s7_hanoi", .05, X.discs, 26), ("s13", "s7_drip", .05, X.pull, 26), ("s12", "s7_magnets", .05, X.tri, 26), ("s24", "s7_sparks", .05, X.gap, 24), ("s17", "s7_rails", .05, X.dive, 30), ("s25", "s7_bigger", 0.0, None, 0)]      # файл, модуль, за сколько до конца уже идёт следующая, переход, кадров
ORDER = [k for k, *_ in PLAN]
J.D, J.SEAMS, J.X, J.SOUND = D, HERE / "s7_seams.py", X, s7_bridge.sound; J.SC = [(f, m, end(c), (h, n) if h else None) for f, m, c, h, n in PLAN]


def renum(s, no):
    """Номер сцены на экране = место в ролике."""
    if s is None or not hasattr(s, "hud"): return
    for size in range(s.SIZE, 44, -2):
        try: s.hud = B.Hud(f"{no:02d}", s.ROWS, label=s.LABEL, size=size, dig=B.MID); break
        except AssertionError: pass
    s.hb = s.hud.bg[:, :s.hx]; s.hm = s.hb.max(2, keepdims=True) / 255


_load = J.load
def load(only=None): S, Q = _load(only); [renum(s, i + 1) for i, s in enumerate(S)]; return S, Q
J.load = load


def spot(s):
    """Где стоит номер: x, y, ширина, высота (чётные)."""
    size = next(z for z in range(s.SIZE, 44, -2) if fits(s, z)); y = 540 - (len(s.ROWS) * int(size * 1.18) + 204 + B.MID) // 2; return 60, (y - 6) // 2 * 2, 210, 74
def fits(s, z):
    try: B.Hud("00", s.ROWS, label=s.LABEL, size=z, dig=B.MID); return True
    except AssertionError: return False


def patch(k, s):
    """Новый номер поверх прежнего: меняются только точки, где цифры разные, остальной кадр сцены не тронут. И кнопки (s7_cta.py), если они в этой сцене."""
    no, f = k + 1, PLAN[k][0]; cta = [s7_cta.clip(f)] if f in s7_cta.WHERE else []
    if not hasattr(s, "hud") or s.NO == no: return cta
    x, y, w, h = spot(s); i = int(.6 * s.n); q = []
    for v in (s.NO, no): renum(s, v); q.append(s.frame(i)[y:y + h, x:x + w].clip(0, 255))
    m = cv2.dilate((np.abs(q[0] - q[1]).max(2) > 3).astype(np.uint8), np.ones((5, 5), np.uint8)); assert m.any() and not (m[0].any() or m[-1].any() or m[:, -1].any()), (no, "номер не помещается в место")
    b = cv2.imencode(".png", np.dstack([q[1][..., ::-1], m * 255.0]).round().astype(np.uint8))[1].tobytes(); o = D / f"no_{no:02d}.png"
    if not o.exists() or o.read_bytes() != b: o.write_bytes(b)
    return [(o, x, y, None)] + cta


def lift(a, v, under=5.0, q=.72, top=10.0):
    """Тихое начало сцены слышно и в телефоне: места, которые тише сцены больше чем на under дБ, медленно (за пару секунд) подняты; рост к концу остаётся."""
    w, s = int(1.2 * SR), int(.4 * SR); T = np.arange(0, len(a), s); L = np.array([max(-46.0, float(np.nan_to_num(loudness(a[max(0, i - w):i + w]), neginf=-46.0))) for i in T]); g = np.clip(q * (v - under - L), 0, top); g = np.convolve(np.pad(g, 3, mode="edge"), np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), "valid"); return a * 10 ** (np.interp(np.arange(len(a)), T, g) / 20)[:, None], float(g.max())


def level(a, f, lo=-16.6, hi=-15.4):
    """Сцены одной громкости: тихие подняты, громкие опущены; острые удары придержаны ограничителем на пару децибел, не больше; первый удар новой сцены на стыке не громче соседних."""
    v0 = loudness(a); a, up = lift(a, v0); v = loudness(a); d = float(np.clip(v, lo, hi)) - v; o = a * 10 ** (d / 20); q = np.sqrt(np.convolve((o[:SR] ** 2).max(1), np.ones(960) / 960, "same"))[:int(.45 * SR)].max(); t = np.arange(len(o)) / SR; soft = f != ORDER[0] and q > .36; o = o * np.interp(t, [.45, .80], [.36 / q, 1.0])[:, None] if soft else o; w = int(.003 * SR); pk = np.abs(o).max(1); e = np.maximum.reduceat(pk, np.arange(0, len(pk), w)); g = np.minimum(1, .84 / np.maximum(e, 1e-9)); g = np.minimum(np.minimum(g, np.r_[g[1:], 1]), np.r_[1, g[:-1]])
    for i in range(1, len(g)): g[i] = min(g[i], g[i - 1] + (1 - g[i - 1]) * .06)
    o = np.clip(o * np.interp(np.arange(len(o)), (np.arange(len(g)) + .5) * w, g)[:, None], -.88, .88); c = s7_cta.sound(f) if f in s7_cta.WHERE else []; print(f"  {f}: {v0:.1f} → {v + d:.1f} LUFS, тихие места подняты до {up:.1f} дБ, удары придержаны на {-20 * np.log10(g.min()):.1f} дБ", "+ нажатия кнопок" if c else "", f"первый удар × {.36 / q:.2f}" if soft else "")
    for t, q, m, x in c: i = int(t * SR); th = (x * .8 + 1) * np.pi / 4; o[i:i + len(q)] += np.outer(q * m, (np.cos(th), np.sin(th)))
    return o


def shine(k, p, cut):
    """Мягкое свечение фона (приказ 28.12.2026): светящаяся копия куска. Свет разогрет концом прошлой сцены, поэтому на стыке не прыгает; надпись и кнопки в нём не участвуют."""
    o = p.with_name("g" + p.name[1:]); f = PLAN[k][0]; prev = D / f"{PLAN[k - 1][0]}_master.mp4"
    if not J.fresh(o, p, *([prev] if k else []), HERE / "s7_glow.py", HERE / "glow_view.py"): t = o.with_suffix(".tmp.mp4"); subprocess.run([sys.executable, str(HERE / "s7_glow.py"), str(p), str(t), "box=" + ("0,0,52,24" if f == "s01h" else "0,12,46,66"), *([f"warm={prev},{cut[k - 1] - 90},{cut[k - 1]}"] if k else []), "stitch"], check=True, stdout=subprocess.DEVNULL); t.rename(o)
    return o


J.PATCH, J.LEVEL, J.GLOW = patch, level, shine
J.START = {f: dict(crf=float(c), peak=28 + 4 * (25 - c)) for c, F in {22: "s05 s12", 23: "s22", 24: "s37 s16"}.items() for f in F.split()}      # на чём остановилась мерка в прошлых версиях: лишние пробы не нужны
J.START |= {f: dict(crf=c, peak=int(28 + 4 * (25 - c)), norm=(93.0, 86.0)) for c, F in {22.0: "s39", 23.5: "s34 s31", 24.0: "s40 s38 s10 s24 s09"}.items() for f in F.split()}      # самые тяжёлые сцены (тысячи точек): 93–94 вместо 95, иначе ролик в 9 минут больше 400 МБ и не прикрепляется к ответу


def numbers():
    """Стоит ли картинка вокруг номера неподвижно: где под ним что-то движется, накладка была бы видна."""
    S, _ = load(); bad = []
    for k, (s, (f, *_)) in enumerate(zip(S, PLAN)):
        if not hasattr(s, "hud"): continue
        x, y, w, h = spot(s); b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.6", "-i", str(D / f"{f}_master.mp4"), "-vf", f"crop={w}:{h}:{x}:{y},fps=6", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(b, np.uint8).reshape(-1, h, w).astype(int); d = a.max(0) - a.min(0); print(f"№{k + 1:02d} {f} номер {s.NO} → {k + 1}, место {x},{y}: движение {d.max()} (средний фон {np.median(a):.0f})", "← движется" if d.max() > 45 else ""); d.max() > 45 and bad.append(k + 1)      # до 45 — дрожь сжатия на краю цифры
    print("под номером движется:", bad or "нигде"); return bad


if __name__ == "__main__": numbers() if sys.argv[1] == "numbers" else J.run()
