"""Эскизы обложки «зубастая пасть V» в шаблоне ниши: чёрный фон, белый круг, 1 BALL | N BALLS. Число = сколько шаров реально нарисовано и сколько
обязана дать первая механика. Запуск: python3 thumbs_jaws.py  →  out/s2d03/jaws_sketch.jpg (4 персонажа), или одно имя — полная обложка 1920×1080."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from thumbs_trap import C0, H, HW, RC, W, beads, fat, heap, mochi
import trap_art as TA

OUT = Path(__file__).parent / "out" / "s2d03"; K = 3; N = 8192                    # каждый съеденный шар становится двумя: 13 удвоений = 8 192
HX, HY = C0[0], 962.0; TIP = (405.0, 775.0); SAG = 34.0                          # ось пасти, конец челюсти, прогиб
U = np.linspace(0, 1, 90)
CAST = {
    "crocplant": dict(skin=(62, 190, 74), dark=(18, 92, 40), lite=(150, 236, 110), gum=(255, 62, 112), tooth="needle", eye=(255, 214, 40), back="scales", base="plant"),
    "shark": dict(skin=(70, 138, 214), dark=(20, 52, 110), lite=(226, 240, 252), gum=(240, 70, 100), tooth="saw", eye=(255, 255, 255), back="fin", base="nose"),
    "dragon": dict(skin=(226, 48, 44), dark=(108, 12, 26), lite=(255, 176, 60), gum=(255, 120, 60), tooth="fang", eye=(255, 224, 50), back="spikes", base="horns"),
    "hippo": dict(skin=(158, 128, 214), dark=(74, 50, 128), lite=(206, 186, 246), gum=(255, 120, 160), tooth="peg", eye=(255, 255, 255), back="none", base="ears"),
}


def curve(s):
    """Внутренний край челюсти s=±1 и нормаль внутрь (вверх, к шарам)."""
    p = np.stack([HX + s * U * TIP[0], HY + U * (TIP[1] - HY) + SAG * 4 * U * (1 - U) * .5], 1); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1) * s; return p, n


def floor(q):
    y = np.interp(np.abs(q[:, 0] - HX), U * TIP[0], curve(1)[0][:, 1]); f = y - 40 - q[:, 1]; e = curve(1)[0][16]
    return np.minimum(f, np.hypot(np.abs(q[:, 0] - HX) - (e[0] - HX), q[:, 1] - e[1] - 4) - 58)


def animal(im, c, full):
    d = ImageDraw.Draw(im); P = lambda a: [(x * K, y * K) for x, y in a]; poly = lambda a, col: d.polygon(P(a), fill=col); dot = lambda x, y, r, col: d.ellipse(((x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K), fill=col)
    white, ink = (255, 253, 244), (22, 14, 26)
    if c["base"] == "plant":                                                   # стебель и листья мухоловки
        poly([(HX - 13, HY), (HX + 13, HY), (HX + 17, 1078), (HX - 17, 1078)], c["dark"])
        for s in (-1, 1):
            a = np.linspace(0, 1, 30); u = [(HX + s * 215 * t, 1052 - 60 * t - 40 * math.sin(math.pi * t)) for t in a]; v = [(HX + s * 215 * t, 1052 - 60 * t + 26 * math.sin(math.pi * t)) for t in a[::-1]]; poly(u + v, c["dark"]); g = [(HX + s * (12 + 188 * t), 1049 - 56 * t - 31 * math.sin(math.pi * t)) for t in a]; h = [(HX + s * (12 + 188 * t), 1049 - 56 * t + 17 * math.sin(math.pi * t)) for t in a[::-1]]; poly(g + h, c["skin"])
    for s in (-1, 1):
        p, n = curve(s); th = 50 - 20 * U + 9 * np.sin(math.pi * U); o = p - n * th[:, None]; B = lambda k, ex=0: p[k] - n[k] * (th[k] + ex)
        if c["back"] in ("scales", "spikes"):                                    # гребень по внешнему краю
            m = 9 if c["back"] == "scales" else 7
            for i in range(m): k = int(24 + i * 62 / m); w = 4 if m == 9 else 5; tip = B(min(k + 2, 89), 20 if m == 9 else 38); poly([B(k - w, -8), tip, B(min(k + w, 89), -8)], c["dark"] if m == 9 else c["lite"])
        if c["back"] == "fin": k = 50; poly([B(k - 15, -8), B(k + 6, 74), B(k + 13, -8)], c["dark"]); poly([B(k - 11, -10), B(k + 5, 58), B(k + 10, -10)], c["skin"])
        # зубы: сначала они, потом десна прикроет корни
        kind = c["tooth"]; m, w, h = dict(needle=(11, 2.7, 58), saw=(10, 3.4, 54), fang=(8, 3.6, 62), peg=(3, 6.5, 64))[kind]; k0 = 27 if kind != "peg" else 36
        for i in range(m):
            k = k0 + i * (86 - k0) / (m - 1 if m > 1 else 1); k = min(k, 86); hh = h * ((1.0 if i % 2 == 0 else .68) if kind in ("needle", "fang") else 1); a, b = int(max(0, k - w)), int(min(89, k + w)); m0 = int(k); L, R, T = p[a] - n[a] * 9, p[b] - n[b] * 9, p[m0] + n[m0] * hh
            if kind == "peg":
                q = [L, p[a] + n[a] * hh * .72, T + (p[a] - p[m0]) * .45, T + (p[b] - p[m0]) * .45, p[b] + n[b] * hh * .72, R]; ctr = np.mean(q, 0); poly([ctr + (z - ctr) * 1.12 for z in q], c["dark"]); poly(q, white)
            else: ctr = (L + R + T) / 3; poly([ctr + (z - ctr) * 1.22 for z in (L, T, R)], ink); poly([L, T, R], white); poly([L * .25 + R * .75, T, R], (214, 208, 214))
        poly(list(p + n * 5) + list(o[::-1] - n[::-1] * 6), c["dark"]); poly(list(p) + list(o[::-1]), c["skin"]); poly(list(p - n * (th * .60)[:, None]) + list((o + n * 7)[::-1]), c["lite"] if c["base"] == "nose" else TA.mix(c["skin"], c["dark"], .28)); poly(list(p + n * 6) + list((p - n * 13)[::-1]), c["gum"])
        dot(*(p[89] - n[89] * th[89] / 2), th[89] / 2 + 6, c["dark"]); dot(*(p[89] - n[89] * th[89] / 2), th[89] / 2, c["skin"])
        for k in (38, 56, 74): dot(*(p[k] - n[k] * th[k] * .42), 6.5, c["lite"] if c["base"] != "nose" else c["dark"])
    if c["base"] == "horns":
        for s in (-1, 1): poly([(HX + s * 20, HY + 34), (HX + s * 92, HY + 104), (HX + s * 56, HY + 22)], c["dark"]); poly([(HX + s * 27, HY + 36), (HX + s * 82, HY + 92), (HX + s * 53, HY + 28)], c["lite"])
    if c["base"] == "ears":
        for s in (-1, 1): e = curve(s)[0][16]; dot(e[0] + s * 46, e[1] + 46, 27, c["dark"]); dot(e[0] + s * 46, e[1] + 46, 21, c["skin"]); dot(e[0] + s * 46, e[1] + 46, 12, c["gum"])
    dot(HX, HY + 12, 66, c["dark"]); dot(HX, HY + 12, 59, c["skin"]); dot(HX - 18, HY - 10, 21, c["lite"])                     # морда — ось
    for s in (-1, 1): dot(HX + s * 19, HY + 8, 7.5, ink)
    if full: dot(HX, HY + 40, 13, ink)
    else: d.arc(((HX - 26) * K, (HY + 8) * K, (HX + 26) * K, (HY + 50) * K), 20, 160, fill=ink, width=5 * K)
    for s in (-1, 1):                                                          # глаза: слева хитро смотрят на добычу, справа вытаращены
        x, y = curve(s)[0][16] + (0, 4); dot(x, y, 53, c["dark"]); dot(x, y, 45, c["skin"]); dot(x, y, 38, c["eye"]); g = (0, 0) if full else (-s * 9, -13); pr = 10 if full else 17
        if c["base"] in ("horns", "plant") and not full: d.ellipse(((x + g[0] - 9) * K, (y + g[1] - 21) * K, (x + g[0] + 9) * K, (y + g[1] + 21) * K), fill=ink)
        else: dot(x + g[0], y + g[1], pr, ink)
        dot(x + g[0] - 5, y + g[1] - 8, 5 if full else 6.5, (255, 255, 255))
        if not full: poly([(x - s * 52, y - 14), (x + s * 50, y - 50), (x + s * 46, y - 34), (x - s * 48, y + 2)], c["dark"])                # злая бровь


def cover(who, pile):
    half = []
    for full in (0, 1):
        im = Image.new("RGBA", (HW * K, H * K), (0, 0, 0, 255)); x, y, q = C0[0] * K, C0[1] * K, RC * K; ImageDraw.Draw(im).ellipse((x - q, y - q, x + q, y + q), outline=(255, 255, 255), width=int(4.6 * K))
        if full: beads(im, *pile, K)
        animal(im, CAST[who], full); a = np.asarray(im.resize((HW, H), Image.LANCZOS).convert("RGB"), np.float32).copy()
        if not full: mochi(a, C0[0], 470, 44, (0, .8))
        half.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    im = Image.new("RGB", (W, H), (255, 255, 255)); im.paste(half[0], (0, 0)); im.paste(half[1], (W - HW, 0)); fat(im, C0[0], 32, "1 BALL", 150, (255, 255, 255)); fat(im, W - C0[0], 34, f"{N:,} BALLS", 128, (255, 219, 74)); return im


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); f = OUT / f"pile_{N}.npz"
    if f.exists(): z = np.load(f); pile = z["P"], float(z["r"])
    else: pile = heap(N, floor); np.savez(f, P=pile[0], r=pile[1])
    if sys.argv[1:]: cover(sys.argv[1], pile).save(OUT / f"cover_{sys.argv[1]}.jpg", quality=92)
    else:
        sh = Image.new("RGB", (1200, 690), (70, 70, 78))
        for i, w in enumerate(CAST):
            c = cover(w, pile).resize((590, 332), Image.LANCZOS); fat(c, 24, 288, str(i + 1), 44, (255, 255, 255)); sh.paste(c, (5 + i % 2 * 600, 8 + i // 2 * 342))
        sh.save(OUT / "jaws_sketch.jpg", quality=80)
    print("шаров нарисовано:", len(pile[0]))
