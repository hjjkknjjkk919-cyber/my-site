"""Цветокор кадра s2d02: «приятно и насыщенно» (пожелание пользователя). Живость (vibrance: тусклое насыщается сильнее
яркого, кожа моти не краснеет), мягкая S-кривая контраста, тонировка теней/светов под механику — везде чуть разная.
grade(im, preset) → RGB-кадр (PIL). Пресеты — по механикам; None — без изменений."""
import numpy as np
from PIL import Image

PRESETS = {
    # vib — живость, con — контраст, sh/hi — цвет теней/светов (0..255) и сила, gam — гамма
    "katana":   dict(vib=0.38, con=0.22, sh=(30, 40, 90), shk=0.10, hi=(255, 214, 230), hik=0.06),
    "press":    dict(vib=0.34, con=0.24, sh=(40, 30, 80), shk=0.10, hi=(255, 222, 190), hik=0.07),
    "blender":  dict(vib=0.40, con=0.20, sh=(30, 50, 80), shk=0.10, hi=(220, 230, 255), hik=0.06),
    "gear":     dict(vib=0.36, con=0.20, sh=(60, 30, 80), shk=0.09, hi=(255, 226, 190), hik=0.07),
    "road":     dict(vib=0.34, con=0.16, sh=(70, 40, 90), shk=0.08, hi=(255, 236, 214), hik=0.08),
    "geode":    dict(vib=0.40, con=0.22, sh=(60, 30, 100), shk=0.10, hi=(240, 220, 255), hik=0.07),
    "triangle": dict(vib=0.36, con=0.20, sh=(10, 60, 70), shk=0.10, hi=(255, 240, 200), hik=0.07),
    "polygon":  dict(vib=0.36, con=0.20, sh=(20, 50, 80), shk=0.10, hi=(255, 236, 214), hik=0.07),
    "circle":   dict(vib=0.38, con=0.20, sh=(10, 50, 90), shk=0.10, hi=(230, 255, 240), hik=0.06),
}


def grade(im, preset):
    if not preset: return im.convert("RGB")
    P = PRESETS[preset]; a = np.asarray(im.convert("RGB"), np.float32) / 255.0
    L = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    mx = a.max(-1, keepdims=True); mn = a.min(-1, keepdims=True); sat = (mx - mn) / np.maximum(mx, 1e-3)
    a = L + (a - L) * (1 + P["vib"] * (1 - sat) * np.clip(mx * 2.5, 0, 1))        # живость; в глубокой тени не шумим
    s = a * a * (3 - 2 * a); a = a + (s - a) * P["con"]                              # мягкая S-кривая
    sh = np.array(P["sh"], np.float32) / 255; hi = np.array(P["hi"], np.float32) / 255
    a = a + (sh - a) * P["shk"] * (1 - L) ** 3 + (hi - a) * P["hik"] * L ** 3          # тонировка теней и светов
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
