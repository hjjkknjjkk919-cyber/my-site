"""Плавное движение: всё, что едет, ставится в дробную точку, а не прыгает по целым пикселям.
Повод (23.12.2026): «подлагивает картинка на всех роликах» — шары в плотной толпе ползут на 1–2 пикселя за кадр, и округление превращало это в рывки.
  blit    — тысячи одинаковых шаров: готовые спрайты в 8×8 сдвигах на доли пикселя;
  squash  — шар, сплющенный разрезом или прессом: считается по формуле спрайта, без пересэмплинга;
  place   — один крупный рисунок (моти, плита, ореол): из копии в K раз крупнее, с любым дробным местом, размером и наклоном.
Фон, на который рисуем, непрозрачный."""
import math
from functools import lru_cache
import numba as nb, numpy as np
from PIL import Image
import cv2

PH = 8                                                                      # сдвигов на пиксель


def _shade(nx, ny, r, col):
    """Формула шарика из mochi_style.mochi: цвет (предумноженный) и прозрачность."""
    d = np.sqrt(nx * nx + ny * ny); body = np.clip((1 - d) * r * 1.3, 0, 1); sh = .78 + .22 * np.clip(-nx * .5 - ny * .8 + .4, -1, 1); sp = np.clip(1 - np.hypot(nx + .36, ny + .42) / .33, 0, 1) ** 2
    rgb = np.where((d > 1)[..., None], col, np.clip(col * sh[..., None] + sp[..., None] * 90, 0, 255)); a = np.clip(body + np.clip(1 - (d - 1) / .35, 0, 1) * (d > 1) * .35, 0, 1); return np.dstack([rgb * a[..., None], a]).astype(np.float32)


@lru_cache(None)
def bank(r, pal):
    """Спрайты шариков радиуса r: [цвет, сдвиг y, сдвиг x, высота, ширина, 4]."""
    n = 2 * r + 12; g = np.arange(n) + .5; out = np.zeros((len(pal), PH, PH, n, n, 4), np.float32)
    for j in range(PH):
        for i in range(PH):
            xx, yy = np.meshgrid((g - n / 2 - (i + .5) / PH) / r, (g - n / 2 - (j + .5) / PH) / r)
            for c, col in enumerate(pal): out[c, j, i] = _shade(xx, yy, r, np.array(col, float))
    return out


@nb.njit(cache=True, fastmath=True)
def _blit(dst, B, col, X, Y, I, J):
    H, W = dst.shape[:2]; n = B.shape[3]
    for k in range(len(col)):
        x0, y0, c, a_, b_ = X[k], Y[k], col[k], J[k], I[k]
        for j in range(max(0, -y0), min(n, H - y0)):
            for i in range(max(0, -x0), min(n, W - x0)):
                a = B[c, a_, b_, j, i, 3]
                if a <= 0: continue
                z = 1 - a
                for g in range(3): dst[y0 + j, x0 + i, g] = np.uint8(min(255.0, dst[y0 + j, x0 + i, g] * z + B[c, a_, b_, j, i, g] + .5))


@nb.njit(cache=True, fastmath=True)
def _squash(dst, cols, X, Y, r, S1, S2, NX, NY):
    """Шар, сжатый в S1 раз вдоль нормали (NX, NY) и растянутый в S2 поперёк; свет остаётся сверху-слева."""
    H, W = dst.shape[:2]
    for k in range(len(X)):
        e = (r + 4) * max(S1[k], S2[k]) + 1; ux, uy = NX[k], NY[k]
        for j in range(max(0, int(Y[k] - e)), min(H, int(Y[k] + e) + 2)):
            for i in range(max(0, int(X[k] - e)), min(W, int(X[k] + e) + 2)):
                dx, dy = i + .5 - X[k], j + .5 - Y[k]; p = (dx * ux + dy * uy) / S1[k]; w = (-dx * uy + dy * ux) / S2[k]; u = (p * ux - w * uy) / r; v = (p * uy + w * ux) / r; d = math.sqrt(u * u + v * v)
                if d >= 1.35: continue
                a = min(1.0, max(0.0, (1 - d) * r * 1.3)) + (min(1.0, 1 - (d - 1) / .35) * .35 if d > 1 else 0.0); sh = 1.0 if d > 1 else .78 + .22 * min(1.0, max(-1.0, -u * .5 - v * .8 + .4)); q = max(0.0, 1 - math.sqrt((u + .36) ** 2 + (v + .42) ** 2) / .33); q = 0.0 if d > 1 else q * q * 90
                for g in range(3): dst[j, i, g] = np.uint8(min(255.0, dst[j, i, g] * (1 - a) + min(255.0, cols[k, g] * sh + q) * a + .5))


def blit(dst, r, pal, col, x, y):
    """Шары радиуса r цветов col палитры pal с центрами (x, y) → на массив dst (uint8, RGB или RGBA)."""
    if not len(x): return
    B = bank(r, pal); n = B.shape[3]; fx, fy = np.asarray(x, float) - n / 2, np.asarray(y, float) - n / 2; X, Y = np.floor(fx).astype(np.int64), np.floor(fy).astype(np.int64); _blit(dst, B, np.asarray(col, np.int64), X, Y, ((fx - X) * PH).astype(np.int64), ((fy - Y) * PH).astype(np.int64))


def squash(dst, r, pal, col, x, y, s1, s2, nx, ny):
    if len(x): f = lambda v: np.ascontiguousarray(np.broadcast_to(np.asarray(v, float), len(x))); _squash(dst, np.array(pal, float)[np.asarray(col, int)], f(x), f(y), float(r), f(s1), f(s2), f(nx), f(ny))


def pre(im, K=1):
    """PIL RGBA → предумноженный float32; K > 1 — заранее сглажен окном K×K, чтобы уменьшать без ряби."""
    a = np.asarray(im, np.float32).copy(); a[..., :3] *= a[..., 3:] / 255; return cv2.blur(a, (K, K), borderType=cv2.BORDER_CONSTANT) if K > 1 else a


def blend(im, lay, x0, y0, al=1.0):
    """Предумноженный слой → на непрозрачную PIL-картинку im (на месте)."""
    h, w = lay.shape[:2]; a0, b0, a1, b1 = max(0, x0), max(0, y0), min(im.width, x0 + w), min(im.height, y0 + h)
    if a1 <= a0 or b1 <= b0: return
    s = lay[b0 - y0:b1 - y0, a0 - x0:a1 - x0]; d = np.array(im.crop((a0, b0, a1, b1)), np.float32); d[..., :3] = d[..., :3] * (1 - s[..., 3:] * (al / 255)) + s[..., :3] * al; im.paste(Image.fromarray(np.clip(d + .5, 0, 255).astype(np.uint8), im.mode), (a0, b0))


def place(im, big, K, ax, ay, x, y, k=1.0, ang=0.0, al=1.0):
    """Рисунок big (pre(…, K)) точкой (ax, ay) — в (x, y) картинки im. k — доп. масштаб, ang — наклон против часовой, градусы."""
    f = k / K; c, s = math.cos(math.radians(ang)) * f, math.sin(math.radians(ang)) * f; h, w = big.shape[:2]; px = [c * (u - ax) + s * (v - ay) for u in (0, w) for v in (0, h)]; py = [-s * (u - ax) + c * (v - ay) for u in (0, w) for v in (0, h)]
    x0, y0, x1, y1 = math.floor(x + min(px)) - 1, math.floor(y + min(py)) - 1, math.ceil(x + max(px)) + 1, math.ceil(y + max(py)) + 1
    if x1 <= 0 or y1 <= 0 or x0 >= im.width or y0 >= im.height: return
    M = np.array([[c, s, x - x0 - c * (ax - .5) - s * (ay - .5) - .5], [-s, c, y - y0 + s * (ax - .5) - c * (ay - .5) - .5]]); blend(im, cv2.warpAffine(big, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR), x0, y0, al)


def shifts(im, n=4):
    """Широкий слой пыли в n сдвигах на доли пикселя влево: ползёт ровно, а не ступеньками."""
    a = pre(im); out = []
    for i in range(n):
        q = a if i == 0 else cv2.warpAffine(a, np.array([[1, 0, -i / n], [0, 1, 0.0]]), (a.shape[1], a.shape[0]), flags=cv2.INTER_CUBIC); al = np.clip(q[..., 3:], 0, 255); o = np.dstack([np.clip(np.where(al > .5, q[..., :3] * 255 / np.maximum(al, .5), 0), 0, 255), al]); out.append(Image.fromarray(np.round(o).astype(np.uint8), "RGBA"))
    return out


@lru_cache(12)
def _halo(w, h, x, y, r): yy, xx = np.mgrid[0:h:4, 0:w:4]; return cv2.resize(np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2.0 * r * r)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)[..., None]


def flash(im, x, y, r, a, col=(1.0, .86, .93)):
    """Вспышка удара: свет разливается из точки удара и гаснет к краям. Весь экран не мигает — мигание целого кадра выглядит как рывок картинки."""
    v = np.asarray(im.convert("RGB"), np.float32); return Image.fromarray(np.clip(v + (255 - v) * np.array(col, np.float32) * (_halo(im.width, im.height, int(x), int(y), int(r)) * a), 0, 255).astype(np.uint8)).convert("RGBA")


@nb.njit(cache=True, fastmath=True)
def _near(p, n, f, cell, out):
    """Среднее значение f у соседей каждого шара (окно ≈ 1.5 cell, без скачков: и раскладка, и чтение — билинейные)."""
    GX, GY = 64, 96; S = np.zeros((GX, GY, 3)); m = f.shape[1]
    for ps in range(2):
        for j in range(n):
            a = min(max(p[j, 0] / cell + 8, 0.0), GX - 2.0); b = min(max(p[j, 1] / cell + 8, 0.0), GY - 2.0); i, k = int(a), int(b); a -= i; b -= k; W = 0.0; X = 0.0; Y = 0.0
            for q in range(4):
                u, v = i + (q & 1), k + (q >> 1); w = (a if q & 1 else 1 - a) * (b if q >> 1 else 1 - b)
                if ps == 0: S[u, v, 0] += w; S[u, v, 1] += w * f[j, 0]; S[u, v, 2] += w * f[j, 1]
                else: W += w * S[u, v, 0]; X += w * S[u, v, 1]; Y += w * S[u, v, 2]
            if ps: out[j, 0] = X / W; out[j, 1] = Y / W


@nb.njit(cache=True, fastmath=True)
def _calm(P, born, sg, tau, cell):
    T, N = P.shape[0], P.shape[1]; K = int(3 * sg); w = np.exp(-(np.arange(K + 1) / sg) ** 2 / 2); O = P.copy(); V = np.zeros((T, N, 2), np.float32); tmp = np.zeros((N, 2)); n = 0
    for t in range(1, T):                                                      # ход шара относительно соседей: общий ход толпы не трогаем
        while n < N and born[n] < t: n += 1
        for j in range(n): V[t, j, 0] = P[t, j, 0] - P[t - 1, j, 0]; V[t, j, 1] = P[t, j, 1] - P[t - 1, j, 1]
        _near(P[t], n, V[t], cell, tmp)
        for j in range(n): V[t, j, 0] -= tmp[j, 0]; V[t, j, 1] -= tmp[j, 1]
    for j in range(N):
        for t in range(born[j], T):
            a = 1.0; X = Y = 0.0
            for d in (1, -1):                                                  # вперёд и назад по времени: где этот шар был среди соседей; далеко ушёл — значит, правда сдвинулся, а не дрожит
                x = y = 0.0
                for k in range(1, K + 1):
                    q = t + k if d > 0 else t - k + 1
                    if q >= T or q <= born[j]: break
                    x += d * V[q, j, 0]; y += d * V[q, j, 1]; e = w[k] * math.exp(-(x * x + y * y) / (2 * tau * tau)); a += e; X += e * x; Y += e * y
            O[t, j, 0] += X / a; O[t, j, 1] += Y / a
    return O


def calm(rec, sg=3.0, tau=6.0, cell=60.0):
    """Толпа без дрожи. В тесноте расчёт каждый шаг толкает шар туда-сюда на пиксель: на глаз это рябь, картинка будто подлагивает (замер 23.12.2026:
    соседние шаги шара в толпе похожи на −0.8…0.6, а у летящего — на 1). rec — места всех шаров по кадрам (шары только добавляются). Шар рисуется в своём среднем
    месте среди соседей за ±sg кадров; общий ход соседей остаётся как в расчёте — толпа идёт за плитой и клинком без отставания. В среднее берутся только места
    ближе tau px: настоящий сдвиг не смазывается, и шары не наезжают друг на друга (первый вариант — простое среднее за ±0.1 с — наезжал). Одиночный шар
    рисуется ровно там, где он есть."""
    n = len(rec[-1]); born = np.array([0] * len(rec[0]) + [i for i in range(1, len(rec)) for _ in range(len(rec[i]) - len(rec[i - 1]))]); P = np.zeros((len(rec), n, 2), np.float32)
    for i, p in enumerate(rec): P[i, : len(p)] = p
    return _calm(P, born, sg, tau, cell)
