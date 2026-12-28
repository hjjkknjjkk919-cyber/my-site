"""Мягкое свечение фона для одного кадра (для листов); для ролика то же самое делает s7_glow.py. Слова пользователя 28.12.2026: «сделай еще свечение на задных фонах приятное не навязчивое»."""
import cv2
import numpy as np

NEAR, FAR = 75.0, 62.0                                                             # сила света у края предмета и вдали (из 255): вид 2 из трёх проб


def _g(v, s): return cv2.GaussianBlur(np.pad(v, ((40, 40), (40, 40)) + ((0, 0),) * (v.ndim - 2)), (0, 0), s)[40:-40, 40:-40]


def light(q, near=NEAR, far=FAR):
    """q — кадр 120×68 (0…1), где надпись уже вычеркнута → свет того же размера (0…255). Цвет берётся от ближнего края картины, поэтому слева и справа он разный; внутри плотной картины света почти нет: чёрное между линиями остаётся чёрным."""
    w = (q.max(2) - q.min(2)) * np.sqrt(q.max(2)); m = np.clip(w * 4, 0, 1); I = near * np.minimum(1, 1.9 * _g(m, 6)) ** 1.3 + far * np.minimum(1, 2.2 * _g(m, 24)); c = _g(q * w[..., None], 10) / (_g(w, 10)[..., None] + 1e-4); c = c - .82 * c.min(2, keepdims=True); c = c / (c.max(2, keepdims=True) + 1e-4); full = np.clip(_g(m, 4) * 1.15, 0, 1); return ((I * (1 - .86 * full ** 1.6))[..., None] * c).astype(np.float32)


def halo(f, box=(0, 12, 46, 52)):
    """box — где надпись (в клетках 16 пикселей): она свет не даёт."""
    q = cv2.resize(np.clip(f, 0, 255).astype(np.float32), (120, 68), interpolation=cv2.INTER_AREA) / 255; x0, y0, x1, y1 = box; q[y0:y1, x0:x1] = 0; g = cv2.resize(light(q), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC); return 255 - (255 - np.clip(f, 0, 255)) * (255 - np.clip(g, 0, 255)) / 255
