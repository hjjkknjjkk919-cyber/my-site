import re
#!/usr/bin/env python3
"""Сборка лонга по эпизоду: python3 sims/build_long.py ep01 [--only 1,2] [--preview] [--jobs 3]
Шаги: проверка каталога → рендер каждой симуляции (видео+звук) → концовка → склейка → превью-обложка + описание с главами."""
import argparse, json, math, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import catalog
from engine import W, H, FPS, SUB, CX, CY, R0
from rules import RULES, COLORS, CANDY, Rule
import refrules, refrules2, refrules3, refrules4, neon, memes, neonfx as FX
from cozy import mochi, heart, font, candy_sprite, glass, pluck, glide, CREAM, PINK, PLUM, EMOJI

SR = 48000
STYLE = "cozy"


def apply_style(style):
    """neon — формула конкурента: чёрный фон, неон-шарики, мемы. Цвета правил меняем на месте (правила держат ссылки на списки)."""
    global STYLE
    STYLE = style
    if style == "neon":
        CANDY[:6] = neon.NEON; COLORS[:6] = neon.NEON; memes.ZONE = (330, 850)
OUT = HERE.parent / "out/sims"
PALETTES = {  # верх, низ, свечение за чашей
    "midnight": ((27, 16, 46), (12, 22, 48), (70, 30, 60)), "rose": ((46, 18, 40), (24, 12, 36), (90, 30, 50)),
    "teal": ((10, 36, 44), (8, 18, 34), (20, 70, 70)), "cocoa": ((42, 24, 20), (20, 12, 16), (80, 45, 25)),
    "navy": ((12, 20, 52), (6, 10, 28), (30, 40, 90)), "indigo": ((26, 18, 60), (10, 8, 30), (55, 40, 110)),
    "berry": ((50, 14, 44), (20, 8, 30), (95, 25, 70)), "forest": ((14, 36, 28), (8, 18, 20), (30, 70, 45)),
    "wine": ((48, 12, 24), (20, 8, 18), (90, 25, 40)), "ocean": ((8, 30, 50), (6, 14, 30), (20, 60, 95)),
    "twilight": ((40, 22, 60), (14, 20, 46), (80, 50, 95)), "slate": ((28, 30, 40), (12, 14, 22), (55, 60, 80)),
    "mocha": ((40, 26, 24), (18, 12, 14), (85, 50, 35)), "frost": ((20, 34, 56), (10, 14, 30), (50, 80, 110)),
}


# ---------------- картинка ----------------
def make_bg(pal, num, q, bowl):
    top, bot, gl = (np.array(c, float) for c in PALETTES[pal])
    y = np.linspace(0, 1, H)[:, None, None]; img = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    img += np.exp(-(((xx - CX) ** 2 + (yy - CY) ** 2) / (2 * 520.0 ** 2)))[..., None] * gl
    rng = np.random.default_rng(num); img += rng.normal(0, 3.2, (H, W, 1))
    bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b = ImageDraw.Draw(bok)
    for _ in range(26):
        x, yv, r = rng.integers(0, W), rng.integers(0, H), rng.integers(10, 46)
        if abs(x - CX) < R0 + 70 and abs(yv - CY) < R0 + 70: continue
        b.ellipse((x - r, yv - r, x + r, yv + r), fill=CANDY[rng.integers(0, 6)] + (int(rng.integers(14, 34)),))
    bg = Image.alpha_composite(bg, bok.filter(ImageFilter.GaussianBlur(6))).convert("RGB")
    d = ImageDraw.Draw(bg, "RGBA")
    if bowl: d.ellipse((CX - R0, CY - R0, CX + R0, CY + R0), fill=(200, 190, 255, 22))
    d.text((112, 150), f"#{num:02d}", font=font(40, "Bold"), fill=PINK)
    y0 = 205
    for line in q:
        x = 110
        for part in line:
            txt, hl = (part, 0) if isinstance(part, str) else part
            d.text((x, y0), txt, font=font(60), fill=PINK if hl else CREAM); x += d.textlength(txt + " ", font=font(60))
        y0 += 68
    d.text((112, H - 62), "headphones on · relax", font=font(26, "Medium"), fill=(150, 135, 170))
    return bg.convert("RGB")


@lru_cache(None)
def glass_overlay():
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((CX - R0 - 6, CY - R0 - 6, CX + R0 + 6, CY + R0 + 6), outline=(235, 230, 255, 150), width=7)
    d.ellipse((CX - R0 - 14, CY - R0 - 14, CX + R0 + 14, CY + R0 + 14), outline=(235, 230, 255, 40), width=6)
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); h = ImageDraw.Draw(hl)
    h.arc((CX - R0 + 34, CY - R0 + 34, CX + R0 - 34, CY + R0 - 34), 200, 250, fill=(255, 255, 255, 120), width=16)
    h.arc((CX - R0 + 60, CY - R0 + 60, CX + R0 - 60, CY + R0 - 60), 32, 52, fill=(255, 255, 255, 60), width=10)
    g = Image.alpha_composite(g, hl.filter(ImageFilter.GaussianBlur(5)))
    box = (CX - R0 - 30, CY - R0 - 30, CX + R0 + 30, CY + R0 + 30)
    return g.crop(box), box[:2]


@lru_cache(None)
def sprite(c, dd): return candy_sprite(COLORS[c], max(3, dd))


@lru_cache(None)
def candy_icon():
    im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((8, 8), "🍬", font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return im.crop(im.getbbox()).resize((64, 64), Image.LANCZOS)


def draw_mascot(im, d, st, cap, k, t, cap_alpha):
    pos = (330, 800)
    blink = st in ("calm", "curious", "excited") and (t % 3.1) < 0.12
    m = mochi(st, blink)
    sq = 1 + 0.12 * math.exp(-k * 7) * math.cos(k * 28)
    if st == "sleep": sq = 1 + 0.025 * math.sin(t * 3.5)
    mw, mh = int(m.width / sq), int(m.height * sq); mm = m.resize((mw, mh), Image.BILINEAR)
    im.paste(mm, (pos[0] - mw // 2, pos[1] + 130 - mh), mm)
    if st == "sleep":
        for j in range(3):
            ph = (t * 0.7 + j / 3) % 1
            d.text((pos[0] + 90 + ph * 50, pos[1] - 90 - ph * 90), "z", font=font(40 + j * 10, "Bold"), fill=(205, 190, 255, int(255 * (1 - ph))))
    if st == "love":
        for j in range(4):
            ph = (k * 0.5 + j / 4) % 1
            heart(d, pos[0] - 90 + j * 60, pos[1] - 80 - ph * 140, 14, (255, 130, 160, int(255 * (1 - ph))))
    if cap and cap_alpha > 0:
        f = font(40); tw = d.textlength(cap, font=f); bx, by = pos[0] + 70, pos[1] - 200; a = int(240 * cap_alpha)
        d.rounded_rectangle((bx - 20, by - 8, bx + tw + 20, by + 56), 26, fill=CREAM + (a,))
        d.polygon([(bx + 4, by + 50), (bx + 34, by + 50), (bx - 6, by + 80)], fill=CREAM + (a,))
        d.text((bx, by), cap, font=f, fill=PLUM + (int(255 * cap_alpha),))


def draw_hud(im, d, val, label):
    num = f"{val:,}" if isinstance(val, (int, np.integer)) else str(val)
    fn, fl = font(78, "Bold"), font(30, "Medium")
    wn, wl = d.textlength(num, font=fn), d.textlength(label, font=fl); pw = wn + wl + 150
    d.rounded_rectangle((CX - pw / 2, 14, CX + pw / 2, 104), 45, fill=(255, 255, 255, 26), outline=(255, 255, 255, 70), width=2)
    ic = candy_icon(); im.paste(ic, (int(CX - pw / 2 + 24), 27), ic)
    d.text((CX - pw / 2 + 102, 12), num, font=fn, fill=(255, 224, 122))
    d.text((CX - pw / 2 + 112 + wn, 52), label, font=fl, fill=(205, 190, 220))


# ---------------- звук ----------------
PENTA = [0, 2, 4, 7, 9]
# мелодии в общественном достоянии: каждый удар — следующая нота («угадай песню» в комментах)
TUNES = {
    "elise": [76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 68, 71, 72, 64, 76, 75, 76, 75, 76, 71, 74, 72, 69, 60, 64, 69, 71, 64, 72, 71, 69],
    "joy": [76, 76, 77, 79, 79, 77, 76, 74, 72, 72, 74, 76, 76, 74, 74, 76, 76, 77, 79, 79, 77, 76, 74, 72, 72, 74, 76, 74, 72, 72],
    "king": [69, 71, 72, 74, 76, 72, 76, 75, 71, 75, 74, 70, 74, 69, 71, 72, 74, 76, 72, 76, 81, 79, 76, 72, 76, 79],
    "cancan": [72, 72, 74, 77, 76, 74, 79, 79, 79, 81, 76, 77, 74, 74, 74, 77, 76, 74, 72, 84, 83, 81, 79, 77, 76, 74],
}
TUNES.update({   # узнаваемые мелодии (общественное достояние) — у каждой симуляции своя
    "tetris": [76, 71, 72, 74, 72, 71, 69, 69, 72, 76, 74, 72, 71, 72, 74, 76, 72, 69, 69, 74, 77, 81, 79, 77, 76, 72, 76, 74, 72, 71, 71, 72, 74, 76, 72, 69, 69],
    "twinkle": [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60, 67, 67, 65, 65, 64, 64, 62, 67, 67, 65, 65, 64, 64, 62],
    "canon": [78, 76, 74, 73, 71, 69, 71, 73, 74, 73, 71, 69, 67, 66, 67, 64, 66, 67, 69, 71, 73, 74, 76, 78],
    "jingle": [64, 64, 64, 64, 64, 64, 64, 67, 60, 62, 64, 65, 65, 65, 65, 65, 64, 64, 64, 64, 62, 62, 64, 62, 67],
    "morning": [67, 64, 62, 60, 62, 64, 67, 64, 62, 60, 62, 64, 62, 64, 67, 64, 67, 69, 64, 69, 67, 64, 62, 60],
    "frere": [60, 62, 64, 60, 60, 62, 64, 60, 64, 65, 67, 64, 65, 67, 67, 69, 67, 65, 64, 60, 67, 69, 67, 65, 64, 60, 60, 55, 60, 60, 55, 60],
    "greensleeves": [57, 60, 62, 64, 65, 64, 62, 59, 55, 57, 59, 60, 57, 57, 56, 57, 59, 56, 52],
    "macdonald": [67, 67, 67, 62, 64, 64, 62, 71, 71, 69, 69, 67],
    "wishxmas": [62, 67, 67, 69, 67, 66, 64, 64, 64, 69, 69, 71, 69, 67, 66, 62, 62, 71, 71, 72, 71, 69, 67, 64, 62, 62, 64, 69, 66, 67],
    "lamb": [64, 62, 60, 62, 64, 64, 64, 62, 62, 62, 64, 67, 67, 64, 62, 60, 62, 64, 64, 64, 64, 62, 62, 64, 62, 60],
    "london": [67, 69, 67, 65, 64, 65, 67, 62, 64, 65, 64, 65, 67, 67, 69, 67, 65, 64, 65, 67, 62, 67, 64, 60],
})


def tune_notes(name, key=0):
    """Мелодия, сдвинутая октавой в регистр образца (A3–E5, центр ~F#4)."""
    tn = TUNES[name]; sh = 12 * round((66 - sum(tn) / len(tn)) / 12)
    return [m + sh + key for m in tn]


@lru_cache(None)
def inst(name, m, var=0):
    """Мягкие тембры в духе образца (250–1000 Гц, долгий хвост): piano / marimba / kalimba / musicbox / bell / vibes / harp."""
    f = hz(m); t = np.arange(int(1.5 * SR)) / SR; r = np.random.default_rng(m * 31 + var)
    att = 1 - np.exp(-t * 900); det = 1 + 0.003 * r.uniform(-1, 1)
    P = {"piano": [(1, 1, 2.6), (2, .42, 4.2), (3, .2, 6), (4, .1, 8), (5, .05, 11)],
         "marimba": [(1, 1, 4.5), (3.93, .3, 14), (9.2, .06, 30)],
         "kalimba": [(1, 1, 3.0), (6.27, .18, 16), (2, .08, 9)],
         "musicbox": [(2, 1, 3.2), (4, .28, 6), (6.05, .1, 10)],
         "bell": [(1, 1, 2.0), (2.76, .32, 3.6), (5.4, .12, 7), (2, .2, 3)],
         "vibes": [(1, 1, 1.9), (4, .16, 7), (3, .05, 5)]}
    if name == "harp": sig = pluck(f, 1.2); sig = np.r_[sig, np.zeros(max(0, len(t) - len(sig)))][: len(t)]
    else:
        sig = sum(a * np.sin(2 * math.pi * f * k * det * t * (1 + 0.0004 * (k - 1) ** 2)) * np.exp(-t * dc) for k, a, dc in P.get(name, P["piano"]))
        if name == "vibes": sig *= 1 + 0.22 * np.sin(2 * math.pi * 5.5 * t)
        if name in ("piano", "kalimba"): sig += r.normal(0, 1, len(t)) * np.exp(-t * 600) * 0.06
    sig = sig * att
    return sig / (np.abs(sig).max() + 1e-9)


def tune_track(sec, kit, key, events):
    """Как у образца: ~3–4 ноты в секунду, каждый удар — следующая нота мелодии; без тишины; финал — быстрый пробег по мелодии."""
    _, name, tb = (kit.split("-") + ["piano"])[:3]; notes = tune_notes(name, key % 5 - 2)
    n = int(sec * SR); buf = np.zeros(n + SR * 3); last = -1.0; k = 0; gap = 0.24
    def add(sig, t0, g):
        s0 = int(t0 * SR)
        if s0 >= len(buf) or s0 < 0: return
        e = min(len(buf), s0 + len(sig)); buf[s0:e] += sig[: e - s0] * g
    ev = sorted(events, key=lambda e: e[0]); hits = [e[0] for e in ev if e[1] not in ("boom", "chime")]
    for t, kind, val in ev:
        if kind == "chime":                             # круг заполнен — аккорд-подъём
            for i in range(4): add(inst(tb, notes[(k + i) % len(notes)] + 12), t + i * 0.07, 0.16)
            continue
        if kind == "boom":
            add(whomp(), t, 0.45)
            for i in range(14): add(inst(tb, notes[(k + i) % len(notes)] + (12 if i > 6 else 0)), t + 0.05 + i * 0.11, 0.2 * (1 - i / 18))
            k += 14; last = t + 1.6; continue
        if t - last < gap: continue
        last = t; add(inst(tb, notes[k % len(notes)], k % 3), t, 0.24); k += 1
    if hits:                                            # без тишины в начале: если первый удар позже 0.4 с — вступление нотой
        if hits[0] > 0.4: add(inst(tb, notes[-1]), 0.02, 0.18)
    ir_t = np.arange(int(1.6 * SR)) / SR
    ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.42); ir /= np.abs(ir).sum() ** 0.5 * 8
    buf = lowpass(buf * 0.8 + fftconvolve(buf, ir)[: len(buf)] * 0.42, 3200)
    return buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.25, 0, 1)


def hz(m): return 440 * 2 ** ((m - 69) / 12)


@lru_cache(None)
def voice(kit, m):
    f = hz(m); t = np.arange(int(1.0 * SR)) / SR; att = 1 - np.exp(-t * 700)
    if kit == "piano": return sum(np.sin(2 * math.pi * k * f * t) * np.exp(-t * (2.5 + 2.2 * k)) / k ** 1.3 for k in range(1, 7)) * att * 0.8
    if kit == "sine": return (np.sin(2 * math.pi * f * t) + 0.12 * np.sin(4 * math.pi * f * t) * np.exp(-t * 12)) * np.exp(-t * 6) * att
    if kit == "glass": return glass(f)
    if kit == "bell": return glass(f, 1.6) * 0.8
    if kit == "kalimba": return pluck(f, 1.0) * 1.3
    if kit == "marimba": return (np.sin(2 * math.pi * f * t) + 0.25 * np.sin(2 * math.pi * 4 * f * t) * np.exp(-t * 30)) * np.exp(-t * 9) * att
    if kit == "wood": return (np.sin(2 * math.pi * f * t) * np.exp(-t * 26) + 0.3 * np.sin(2 * math.pi * 2.3 * f * t) * np.exp(-t * 40)) * att
    if kit == "bubble":
        tt = t[: int(0.12 * SR)]; ff = f * (1 + 1.2 * tt / 0.12)
        return np.sin(2 * math.pi * np.cumsum(ff) / SR) * np.sin(math.pi * tt / 0.12) ** 2
    raise ValueError(kit)


@lru_cache(None)
def shing(m):
    """Металлический «дзынь» разреза: высокий тон с биением + короткий шорох."""
    t = np.arange(int(0.5 * SR)) / SR; f = hz(m)
    tone = (np.sin(2 * math.pi * f * t) + 0.6 * np.sin(2 * math.pi * f * 1.503 * t) + 0.3 * np.sin(2 * math.pi * f * 2.41 * t)) * np.exp(-t * 9)
    nz = np.random.default_rng(m).normal(0, 1, len(t)); nz = np.diff(nz, prepend=0) * np.exp(-t * 60)
    return (tone * 0.6 + nz * 0.25) * (1 - np.exp(-t * 2000))


@lru_cache(None)
def boom():
    """Взрыв: щелчок + шумовой хвост с падающим тоном."""
    t = np.arange(int(0.9 * SR)) / SR; nz = np.random.default_rng(3).normal(0, 1, len(t))
    nz = np.convolve(nz, np.ones(6) / 6, mode="same") * np.exp(-t * 7)
    tone = np.sin(2 * math.pi * np.cumsum(180 * np.exp(-t * 6) + 50) / SR) * np.exp(-t * 5)
    return (nz * 0.8 + tone * 0.9) * (1 - np.exp(-t * 3000))


@lru_cache(None)
def swish():
    """Мягкий взмах: шум с плавной огибающей."""
    t = np.arange(int(0.35 * SR)) / SR; nz = np.random.default_rng(7).normal(0, 1, len(t))
    nz = np.convolve(nz, np.ones(24) / 24, mode="same")
    return nz * np.sin(math.pi * t / t[-1]) ** 2 * 2.5


def build_audio(sec, kit, key, events, mascot_t, done_t, meme_ev=()):
    n = int(sec * SR); buf = np.zeros(n + SR * 2)
    def add(sig, t0, g):
        s = int(t0 * SR); e = min(len(buf), s + len(sig)); buf[s:e] += sig[: e - s] * g
    rng = np.random.default_rng(key + 11); walk = 7; base = 72 + key - 12 * (kit == "marimba")
    per = {}
    for t, kind, val in events:
        per.setdefault((int(t * FPS), kind), [t, 0, val]); per[(int(t * FPS), kind)][1] += 1
        per[(int(t * FPS), kind)][2] = max(per[(int(t * FPS), kind)][2], val)
    last_crunch = -1; mel = 0
    for (f, kind), (t, cnt, val) in sorted(per.items()):
        if kind == "hit" and kit.startswith("melody"):
            tune = TUNES[kit.split("-")[1]]; m = tune[mel % len(tune)] + key; mel += 1
            add(voice("piano", m), t, 0.26); continue
        if kind == "boom": add(boom(), t, 0.32); continue
        if kind == "hit":
            vo = min(int(val) if val else cnt, 3)
            for k in range(max(1, vo)):
                walk = int(np.clip(walk + rng.choice([-2, -1, 1, 2]), 0, 14)); m = base + 12 * (walk // 5) + PENTA[walk % 5]
                add(voice(kit, m), t + k * 0.012, 0.16 / math.sqrt(max(1, vo)))
        elif kind == "pop": add(voice("bubble", base + 12 + PENTA[int(rng.integers(0, 5))]), t, 0.12)
        elif kind == "crunch" and f - last_crunch >= 4:
            last_crunch = f; add(voice("bubble", base + 19 + PENTA[int(rng.integers(0, 5))]), t, 0.06)
        elif kind == "merge": add(voice("kalimba", base - 12 + 12 * (val // 5) + PENTA[val % 5]), t, 0.35)
        elif kind == "tink": add(voice("bell", base + 12 + PENTA[int(rng.integers(0, 5))]), t, 0.06)
        elif kind == "glide": add(glide(700, 380, .25), t, 0.08)
        elif kind == "slice" and f - last_crunch >= 2:
            last_crunch = f; add(shing(base + 24 + PENTA[int(rng.integers(0, 5))]), t, 0.13)
        elif kind == "swish": add(swish(), t, 0.10)
    for t in mascot_t: add(glide(520, 880, .2), t, .22)
    if done_t is not None:
        for i, m in enumerate((84, 88, 91, 95, 98)): add(glass(hz(m + key - 12), 1.6), done_t + i * .08, .25)
    if STYLE == "neon":
        ir_t = np.arange(int(1.0 * SR)) / SR
        ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.25); ir /= np.abs(ir).sum() ** 0.5 * 8
        buf = buf * 0.85 + fftconvolve(buf, ir)[: len(buf)] * 0.35
        buf = memes.mix_audio(buf, SR, meme_ev, gain=0.7)
        return buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.4, 0, 1)
    tt = np.arange(len(buf)) / SR
    pad = sum(np.sin(2 * math.pi * hz(m + key) * tt * (1 + 0.0015 * np.sin(tt * .3 + m))) for m in (48, 55, 64, 71, 74)) / 5
    buf += pad * 0.045 * np.minimum(1, tt / 1.0) * np.clip((sec - tt) / 1.0, 0, 1)
    ir_t = np.arange(int(1.6 * SR)) / SR
    ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.42); ir /= np.abs(ir).sum() ** 0.5 * 8
    buf = buf * 0.75 + fftconvolve(buf, ir)[: len(buf)] * 0.6
    buf = buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.4, 0, 1)
    return buf


def write_wav(path, buf):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())


def ffmpeg_video(path):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS), str(path)], stdin=subprocess.PIPE)


# ---------------- одна симуляция ----------------
BURST = {"orbit", "split", "clone", "multiply", "redline", "shooter", "bricks", "saber", "blades3", "gravityspin", "race", "press", "katana", "owngravity", "escape", "cog"}
LOOKS = ("neon", "white", "disc")


def plan(entry):
    """Своя длина у каждой механики: идёт почти в реальном темпе до финала + хвост на взрыв."""
    dn = find_done(entry, 60.0)
    if dn is None: return 1.0, 20.0
    warp = min(3.5, max(0.8, dn / entry.get("_T", 15.3))) * entry.get("warp_mul", 1.0)
    tail = getattr(RULES[entry["rule"]], "tail", 6.5 if entry["rule"] in BURST else 2.6)
    if neon.SKIN == "s2d": tail = entry.get("tail", 5.5 if entry["rule"] in BURST else 2.2)
    return warp, round((dn / warp + tail) * FPS) / FPS


def apply_phys(entry, w):
    """Гравитация как у Satisfying 2D Sims: задаётся в эпизоде (gravity, e_wall, e_ball), одинаково в plan и в рендере."""
    g = entry.get("gravity")
    if g:
        w.gravity = lambda t, g=g: (0, g); w.normalize = entry.get("normalize", False)
        w.e_wall = entry.get("e_wall", w.e_wall); w.e_ball = entry.get("e_ball", w.e_ball)


def find_done(entry, limit=45.0):
    rule = RULES[entry["rule"]](); w = rule.make_world(np.random.default_rng(entry["seed"])); apply_phys(entry, w); rule.setup(w)
    for fi in range(int(limit * FPS)):
        for _ in range(SUB): w.step(rule, 1 / FPS / SUB)
        rule.update(w, 1 / FPS)
        if rule.done(w): return fi / FPS
    return None


def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def zoom(im, s, a):
    """Масштаб кадра вокруг центра круга + затемнение (переходы между механиками)."""
    if abs(s - 1) > 1e-3:
        iv = 1 / s; im = im.transform(im.size, Image.AFFINE, (iv, 0, CX - CX * iv, 0, iv, CY - CY * iv), Image.BILINEAR, fillcolor=(4, 4, 6))
    if a < 1: im = Image.blend(Image.new("RGB", (W, H), (4, 4, 6)), im, max(0.0, a))
    return im


def transition(im, t, sec, num):
    """Вход: круг «выпрыгивает» из центра (0.45 с). Выход: камера влетает в круг (0.4 с)."""
    if num > 1 and t < 0.45:
        k = ease(t / 0.45); return zoom(im, 0.55 + 0.45 * k + 0.06 * math.sin(k * math.pi), min(1, t / 0.2))
    if sec - t < 0.4:
        k = 1 - (sec - t) / 0.4; return zoom(im, 1 + 0.9 * k * k, 1 - k ** 1.5)
    return im


def like_badge(d, t, at):
    """Кнопка «Like» как у референса: появляется, нажимается, краснеет."""
    if at is None or not (at <= t < at + 4.2): return
    k = t - at; s = ease(k / 0.3) * (1 if k < 3.8 else max(0, (at + 4.2 - t) / 0.4))
    x, y = 1790, 880; wd, ht = 230 * s, 84 * s
    liked = k > 1.4; col = (232, 40, 60) if liked else (245, 245, 248); tc = (255, 255, 255) if liked else (20, 20, 24)
    if liked and k < 1.9:
        r = 60 + 200 * (k - 1.4); d.ellipse((x - r, y - r, x + r, y + r), outline=(232, 40, 60, int(255 * (1.9 - k) * 2)), width=5)
    d.rounded_rectangle((x - wd / 2, y - ht / 2, x + wd / 2, y + ht / 2), int(ht / 2), fill=col + (255,))
    if s > 0.6:
        f = ImageFont.truetype(neon.F_BOLD, int(40 * s)); txt = "Liked" if liked else "Like"
        tw = d.textlength(txt, font=f); d.text((x - tw / 2 + 22 * s, y - 24 * s), txt, font=f, fill=tc)
        hx = x - tw / 2 - 26 * s; d.ellipse((hx - 16 * s, y - 16 * s, hx + 16 * s, y + 16 * s), fill=tc)
        if not liked and 1.0 < k < 1.4:
            cx, cy = x + 40, y + 30 - 30 * (1.4 - k); d.polygon([(cx, cy), (cx + 14, cy + 40), (cx + 20, cy + 26), (cx + 34, cy + 30)], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))


def overflow_start(w, rule):
    """По гайду: круг полон — стенка пропадает, шары продолжают множиться и выдавливаются за кольцо."""
    rule.walls = lambda w_: None; w.R = 1e7; w.gap = None; w.gravity = lambda tt: (0, 0); w.normalize = False
    w.attract = 0; w.e_ball = 0.0; w.v *= 0.2; w.static[:] = False
    rule.substep = lambda w_, dt: None; rule.update = lambda w_, dt: None; rule.on_pairs = lambda w_, i, j: np.ones(len(i), bool)
    rule.ovf = True
    for nm in ("draw_over", "draw_under"):                 # рисовка правила может ждать стенку/щель — без неё просто молчит
        f0 = getattr(rule, nm)
        def safe(im, d, w_, f0=f0):
            try: f0(im, d, w_)
            except Exception: pass
        setattr(rule, nm, safe)


def overflow_step(w, rng, dt, rate=0.19):
    """Шары внутри кольца делятся (×1.9 за 3.5 с), давление выталкивает их наружу; скорости гасятся — без «взрыва» раньше времени."""
    inside = np.where(np.linalg.norm(w.p - np.array([CX, CY]), axis=1) < R0 * 0.92)[0]
    m = int(rng.poisson(rate * len(inside) * dt)) if len(inside) else 0
    if m:
        pick = rng.choice(inside, min(m, len(inside)), replace=False); off = rng.normal(0, 1, (len(pick), 2))
        off /= np.maximum(np.linalg.norm(off, axis=1), 1e-6)[:, None]
        w.add(w.p[pick] + off * w.r[pick][:, None] * 0.7, np.zeros((len(pick), 2)), w.r[pick], w.col[pick]); w.ev("hit", len(pick))
    w.v *= max(0.0, 1 - 5 * dt); sp = np.linalg.norm(w.v, axis=1); k = sp > 200; w.v[k] *= (200 / sp[k])[:, None]


def render_neon(job):
    """Неон v2: своя градиентная обводка, ускорение физики под 20-секундный формат, «лопание» полного круга."""
    num, entry, lines, sec, outdir, preview, style, mascot_on = job
    apply_style(style); FX.set_pal(entry.get("pal", num - 1)); neon.ACCENT = neon.RED
    burst = entry["rule"] in BURST; warp = entry["_warp"]; look = entry.get("look", "white")
    rule = RULES[entry["rule"]](); rng = np.random.default_rng(entry["seed"]); w = rule.make_world(rng); apply_phys(entry, w); rule.setup(w)
    s2d = neon.SKIN == "s2d"
    if s2d:
        bg = neon.make_bg2(neon.Q2.get(entry["rule"]) or neon.Q.get(entry["rule"], rule.q)); hud_y = 0; mev = []; mascot_on = False
        ring_col = neon.RINGS[entry.get("ring", num - 1) % len(neon.RINGS)]
        own_draw = type(rule).draw_balls not in (Rule.draw_balls, refrules4.Katana2.draw_balls)
    else:
        bg, hud_y = neon.make_bg(num, neon.Q.get(entry["rule"], rule.q)); mev = neon.meme_events(num)
    if look == "disc" and rule.static_bowl:
        dd = ImageDraw.Draw(bg); dd.ellipse((CX - R0, CY - R0, CX + R0, CY + R0), fill=(20, 21, 27))
    txt_mask = None
    if burst:            # текст поверх шаров, когда они заливают экран
        a_ = np.asarray(bg).astype(int); m_ = (np.abs(a_ - a_[5, 5]).sum(2) > 40).astype(np.uint8) * 255; m_[:, 620:] = 0
        txt_mask = Image.fromarray(m_, "L")
    trail = FX.Trail(); mile = done = pop = full_t = gen_ovf = None; ringpop = None; fx_ev = []; acc = 0.0
    frames_out = []; ff = None if preview else ffmpeg_video(outdir / f"sim{num:02d}.mp4")
    pv_t = {int(x * FPS) for x in (0.4, sec * 0.35, sec * 0.7, sec - 0.6)}
    t_of = {}
    for fi in range(int(sec * FPS)):
        t = fi / FPS; acc += warp * SUB
        while acc >= 1: w.step(rule, 1 / FPS / SUB); acc -= 1
        rule.update(w, warp / FPS)
        if mile is None and rule.milestone(w): mile = t
        if done is None and rule.done(w): done = t; fx_ev.append((t, "chime", 0))
        ovr = getattr(rule, "overflow", False)
        if ovr and done is not None and not getattr(rule, "ovf", False): rule.start_overflow(w)
        if ovr and rule.full(w) and full_t is None: full_t = t
        if not ovr and burst and done is not None and gen_ovf is None:
            gen_ovf = t; overflow_start(w, rule)
        if gen_ovf is not None and pop is None: overflow_step(w, rng, warp / FPS)
        if (ovr and full_t is not None and pop is None and t >= full_t + 1.0) or (not ovr and burst and gen_ovf is not None and pop is None and t >= gen_ovf + 3.5):
            pop = t; ringpop = FX.RingPop(rng, t); rule.popped = True; fx_ev.append((t, "boom", 0))
            rule.walls = lambda w_: None; w.R = 1e7; w.gap = None; w.normalize = False; w.attract = 0
            w.gravity = lambda tt: (0, 420); w.e_ball = 0.3
            dv = w.p - w.c; dist = np.linalg.norm(dv, axis=1); n = dv / np.maximum(dist, 1)[:, None]
            w.v = w.v * 0.2 + n * (rng.uniform(500, 1100, len(w.p)) * (0.5 + dist / R0))[:, None]; w.static[:] = False
        if preview and fi not in pv_t: continue
        im = bg.copy(); d = ImageDraw.Draw(im, "RGBA")
        rule.draw_under(im, d, w); trail.draw(im, d, w, t)
        if s2d and not own_draw: neon.draw_balls2(im, w, entry.get("colors") == "rule")
        else: rule.draw_balls(im, d, w, neon.sprite)
        if rule.static_bowl and pop is None:
            sw = 0 if done is None or not burst or getattr(rule, "overflow", False) else min(1, (t - done) / 0.5)
            R = R0 * (1 + 0.05 * sw + 0.012 * sw * math.sin((t - (done or 0)) * 42))
            if s2d:
                for wd, a in ((16, 34), (4, 255)): d.ellipse((CX - R, CY - R, CX + R, CY + R), outline=ring_col + (a,), width=wd)
            elif look == "neon": FX.ring_frame(im, t, int(R))
            else:
                col = (236, 238, 245) if look == "white" else FX.gcol(t * FX.SPIN)
                for wd, a in ((22, 22), (12, 50), (5, 255)): d.ellipse((CX - R, CY - R, CX + R, CY + R), outline=col + (a,), width=wd)
        if ringpop: ringpop.draw(d, t)
        rule.draw_over(im, d, w)
        if txt_mask is not None: im.paste(bg, (0, 0), txt_mask)
        if s2d: neon.draw_hud2(d, rule.value(w), rule.hud)
        else:
            neon.draw_hud(d, rule.value(w), rule.hud, hud_y); memes.draw(im, t, mev)
            if mascot_on: FX.mascot(d, t, mile, done)
            like_badge(d, t, entry.get("like"))
            im = transition(im, t, sec, num)
        if preview: frames_out.append(im.resize((300, 169), Image.LANCZOS))
        else: ff.stdin.write(im.tobytes())
    if preview: return num, frames_out, done, rule.value(w)
    ff.stdin.close(); ff.wait()
    ev = [(te / warp, k, v) for te, k, v in w.events] + fx_ev
    write_wav(outdir / f"sim{num:02d}.wav", build_audio_neon(sec, entry["sound"], entry["key"], ev, mev))
    return num, None, done, rule.value(w)


@lru_cache(None)
def bpop(m, var=0):
    """Мягкий «пупырчатый» щелчок: короткий пузырёк с подъёмом тона + еле слышный клик."""
    f = hz(m); t = np.arange(int(0.11 * SR)) / SR
    ff_ = f * (1 + 0.55 * (1 - np.exp(-t * 70)))
    env = np.exp(-t * 48) * (1 - np.exp(-t * 2500))
    tone = np.sin(2 * math.pi * np.cumsum(ff_) / SR) * env
    nz = np.random.default_rng(m * 7 + var).normal(0, 1, len(t)); nz = np.diff(nz, prepend=0) * np.exp(-t * 900) * 0.18
    return tone + nz


@lru_cache(None)
def whomp():
    """Мягкий «пумф» лопнувшего круга."""
    t = np.arange(int(1.0 * SR)) / SR
    tone = np.sin(2 * math.pi * np.cumsum(140 * np.exp(-t * 9) + 46) / SR) * np.exp(-t * 6)
    nz = np.convolve(np.random.default_rng(5).normal(0, 1, len(t)), np.ones(40) / 40, mode="same") * np.exp(-t * 10) * 2
    return (tone + nz) * (1 - np.exp(-t * 800))


SCALES = {"major": [0, 2, 4, 7, 9], "minor": [0, 3, 5, 7, 10], "japan": [0, 2, 3, 7, 8], "lydian": [0, 2, 4, 6, 7, 9, 11],
          "dorian": [0, 2, 3, 5, 7, 9, 10], "ryukyu": [0, 4, 5, 7, 11]}


@lru_cache(None)
def drop(m):
    """Капля: тон, скользящий вверх, мягкий хвост."""
    f = hz(m); t = np.arange(int(0.22 * SR)) / SR; ff_ = f * (0.7 + 0.6 * (1 - np.exp(-t * 30)))
    return np.sin(2 * math.pi * np.cumsum(ff_) / SR) * np.exp(-t * 18) * (1 - np.exp(-t * 1500))


@lru_cache(None)
def timbre(name, m, var=0):
    if name == "bubble": sig = bpop(m, var)
    elif name == "kalimba": sig = pluck(hz(m), 0.7)
    elif name == "glass": sig = glass(hz(m), 0.9)
    elif name == "harp": sig = voice("piano", m)
    elif name == "drop": sig = drop(m)
    else: sig = voice(name, m)                 # marimba / wood / sine
    return sig / (np.abs(sig).max() + 1e-9)


@lru_cache(None)
def refnote(m, var=0):
    """Нота как в референсе: чистый тон 500–1000 Гц с лёгким спадом высоты + мягкий низкий «тук» 60–140 Гц."""
    f = hz(m); t = np.arange(int(0.5 * SR)) / SR; r = np.random.default_rng(m * 13 + var)
    ff_ = f * (1 + 0.035 * np.exp(-t * 22)) * (1 + 0.004 * r.uniform(-1, 1))
    ph = 2 * math.pi * np.cumsum(ff_) / SR
    tone = (np.sin(ph) + 0.16 * np.sin(2 * ph) * np.exp(-t * 18)) * np.exp(-t * 8.5) * (1 - np.exp(-t * 700))
    thump = np.sin(2 * math.pi * np.cumsum(150 * np.exp(-t * 32) + 62) / SR) * np.exp(-t * 26) * (1 - np.exp(-t * 900))
    out = tone * 0.8 + thump * 0.55
    return out / (np.abs(out).max() + 1e-9)


def lowpass(x, fc=2600):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, fc, fs=SR, output="sos"), x)


@lru_cache(None)
def softpop(seed):
    """«Лопнул пузырик»: короткий тон 280–520 Гц с подскоком высоты + мягкий щелчок, без верхов."""
    r = np.random.default_rng(seed); n = int(0.09 * SR); t = np.arange(n) / SR; f = r.uniform(280, 520)
    ph = 2 * math.pi * np.cumsum(f * (1 + 0.9 * (1 - np.exp(-t * 90)))) / SR
    out = np.sin(ph) * np.exp(-t * 55) * (1 - np.exp(-t * 3000)) + r.normal(0, 1, n) * np.exp(-t * 700) * 0.25
    return lowpass(out / (np.abs(out).max() + 1e-9), 2400)


def build_audio_neon(sec, kit, key, events, meme_ev):
    """Без каши: не больше одного звука на 60 мс (мелодия — 85 мс), ноты по пентатонике, всё мягкое."""
    n = int(sec * SR); buf = np.zeros(n + SR * 2); rng = np.random.default_rng(abs(key) + 3)
    def add(sig, t0, g):
        s0 = int(t0 * SR)
        if s0 >= len(buf): return
        e = min(len(buf), s0 + len(sig)); buf[s0:e] += sig[: e - s0] * g
    if kit == "crunch": return crunch_track(sec, events)
    if kit == "glass": return glass_track(sec, events)
    if kit == "saber": return saber_track(sec, events, meme_ev)
    if kit.startswith("tune-"): return tune_track(sec, kit, key, events)
    melody = kit.startswith("melody"); gap = 0.085 if melody else 0.06; last = -1.0; walk = 6; mel = 0
    base = 64 + key
    for t, kind, val in sorted(events, key=lambda e: e[0]):
        if kind in ("boom", "chime"):
            if kind == "boom": add(whomp(), t, 0.5)
            else:
                for i, m in enumerate((72, 76, 79, 84)): add(refnote(m + key % 5), t + i * 0.08, 0.2)
            continue
        if t - last < gap: continue
        last = t
        if melody:
            tune = TUNES[kit.split("-")[1]]; m = tune[mel % len(tune)] + key; mel += 1; add(refnote(m), t, 0.2)
        else:                                   # kit = "soft-<тембр>-<лад>[-<октава>]": у каждой симуляции свой звук
            parts = kit.split("-"); tb = parts[1] if len(parts) > 1 else "bubble"; sc = SCALES[parts[2] if len(parts) > 2 else "major"]
            octv = int(parts[3]) if len(parts) > 3 else 0; nn = len(sc)
            walk = int(np.clip(walk + rng.choice([-2, -1, 1, 2]), 0, 2 * nn)); m = base + 12 * octv + 12 * (walk // nn) + sc[walk % nn]
            m = m + 12
            while m > 86: m -= 12
            while m < 70: m += 12
            add(refnote(m, int(rng.integers(0, 3))), t, 0.2 * rng.uniform(0.8, 1.0))
    ir_t = np.arange(int(0.8 * SR)) / SR
    ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.18); ir /= np.abs(ir).sum() ** 0.5 * 8
    buf = lowpass(buf * 0.85 + fftconvolve(buf, ir)[: len(buf)] * 0.3)
    buf = memes.mix_audio(buf, SR, meme_ev, gain=0.45)
    return buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.35, 0, 1)


def crunch(seed):
    """Щелчок-хруст плитки как в референсе: шумовой удар 25 мс с резонансами ~500 и ~1000 Гц."""
    from scipy.signal import lfilter
    r = np.random.default_rng(seed); n = int(0.03 * SR); t = np.arange(n) / SR
    x = r.normal(0, 1, n) * np.exp(-t / 0.0045); out = x * 0.35
    for f0, q, g in ((r.uniform(440, 560), 9, 1.0), (r.uniform(900, 1100), 12, 0.7), (r.uniform(2500, 4200), 4, 0.35)):
        w0 = 2 * math.pi * f0 / SR; al = math.sin(w0) / (2 * q)
        b = [al, 0, -al]; a = [1 + al, -2 * math.cos(w0), 1 - al]; out = out + g * lfilter(b, a, x) * 3
    return out / (np.abs(out).max() + 1e-9)


def crunch_track(sec, events):
    n = int(sec * SR); buf = np.zeros(n + SR * 2); bank = [crunch(i) for i in range(24)]; last = -1.0
    def add(sig, t0, g):
        s0 = int(t0 * SR)
        if s0 >= len(buf): return
        e = min(len(buf), s0 + len(sig)); buf[s0:e] += sig[: e - s0] * g
    rng = np.random.default_rng(5)
    for t, kind, val in sorted(events, key=lambda e: e[0]):
        if kind == "tile":
            if t - last < 0.022: continue
            last = t; add(bank[int(rng.integers(0, 24))], t, 0.32 * rng.uniform(0.8, 1.0))
        elif kind == "refill": add(swish(), t, 0.25)
        elif kind == "boom":
            add(whomp(), t, 0.7); g = np.random.default_rng(9).normal(0, 1, int(0.9 * SR)) * np.exp(-np.arange(int(0.9 * SR)) / SR / 0.18)
            for k in range(14): add(crunch(100 + k), t + k * 0.03, 0.3 * (1 - k / 14))
            add(g * 0.15, t, 1.0)
    return buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.35, 0, 1)


def glass_click(seed):
    """Звон бьющегося стекла (как в x13): яркий шумовой треск 2–7 кГц, 10–40 мс."""
    from scipy.signal import lfilter
    r = np.random.default_rng(seed); n = int(0.06 * SR); t = np.arange(n) / SR
    x = r.normal(0, 1, n) * np.exp(-t / r.uniform(0.006, 0.016)); out = np.zeros(n)
    for _ in range(4):
        f0 = r.uniform(2000, 7500); q = r.uniform(6, 20); w0 = 2 * math.pi * f0 / SR; al = math.sin(w0) / (2 * q)
        out += lfilter([al, 0, -al], [1 + al, -2 * math.cos(w0), 1 - al], x) * r.uniform(0.5, 1)
    out += np.diff(x, prepend=0) * 0.25
    return out / (np.abs(out).max() + 1e-9)


def ding(f=2349.3, dur=0.5):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * math.pi * f * t) + 0.35 * np.sin(2 * math.pi * f * 2.76 * t) * np.exp(-t / 0.05)) * np.exp(-t / 0.16) * np.minimum(1, t / 0.002)


def glass_track(sec, events):
    n = int(sec * SR); buf = np.zeros(n + SR * 2); bank = [softpop(i) for i in range(32)]; last = -1.0
    def add(sig, t0, g):
        s0 = int(t0 * SR)
        if s0 >= len(buf): return
        e = min(len(buf), s0 + len(sig)); buf[s0:e] += sig[: e - s0] * g
    rng = np.random.default_rng(7)
    for t, kind, val in sorted(events, key=lambda e: e[0]):
        if kind == "glass":
            if t - last < 0.03: continue
            last = t; add(bank[int(rng.integers(0, 32))], t, 0.3 * rng.uniform(0.7, 1.0))
        elif kind == "gate": add(refnote(72 + min(val, 13)), t, 0.22)
        elif kind == "orb":
            for i, m in enumerate((0, 4, 7, 12)): add(refnote(76 + m), t + i * 0.05, 0.16)
        elif kind in ("clear", "win"):
            add(whomp(), t, 0.5)
            for i, m in enumerate((0, 4, 7, 12, 16)): add(refnote(72 + m), t + i * 0.08, 0.18)
    buf = lowpass(buf, 2800)
    return buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.35, 0, 1)


def zap(seed):
    """Разрез клинком как у светового меча в рефе: низкий гудящий «вжж» 80–250 Гц + треск."""
    from scipy.signal import lfilter
    r = np.random.default_rng(seed); n = int(0.22 * SR); t = np.arange(n) / SR
    f0 = r.choice([82.4, 92.5, 98.0, 110.0, 123.5]) * (1 + 0.15 * np.exp(-t / 0.03))
    ph = 2 * math.pi * np.cumsum(f0) / SR; saw = sum(np.sin(ph * k) / k for k in range(1, 12))
    env = np.exp(-t / 0.075) * np.minimum(1, t / 0.003); crack = r.normal(0, 1, n) * np.exp(-t / 0.012)
    w0 = 2 * math.pi * 3200 / SR; al = math.sin(w0) / 2
    crack = lfilter([al, 0, -al], [1 + al, -2 * math.cos(w0), 1 - al], crack)
    out = saw * env * 0.5 + crack * 0.6
    return out / (np.abs(out).max() + 1e-9)


def swing(dur, seed, big=1.0):
    """Взмах светового меча как в рефе: гул 80–250 Гц с «вжух»-подъёмом и тихое шипение; длина растёт с кучей."""
    r = np.random.default_rng(seed); n = int((dur + 0.4) * SR); t = np.arange(n) / SR
    f0 = r.choice([88.0, 92.5, 98.0]) * (1 + 0.22 * np.exp(-t / 0.09)) * (1 + 0.01 * np.sin(2 * math.pi * 6 * t))
    ph = 2 * math.pi * np.cumsum(f0) / SR
    hum = np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph + 0.3)
    env = np.minimum(1, t / 0.012) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.12)) * np.exp(-t / (0.6 + dur))
    hiss = lowpass(r.normal(0, 1, n), 1800) * 0.25
    return lowpass((hum * 0.55 + hiss) * env * big, 900)


def saber_track(sec, events, meme_ev):
    n = int(sec * SR); buf = np.zeros(n + SR * 3)
    def add(sig, t0, g):
        s0 = int(t0 * SR)
        if s0 >= len(buf): return
        e = min(len(buf), s0 + len(sig)); buf[s0:e] += sig[: e - s0] * g
    passes = []
    for t, kind, val in sorted(events, key=lambda e: e[0]):
        if kind == "slice":
            if passes and t - passes[-1][1] < 0.3: passes[-1][1] = t; passes[-1][2] += val
            else: passes.append([t, t, val])
        elif kind == "boom": add(whomp(), t, 0.4)
    for i, (t0, t1, c) in enumerate(passes):
        dur = max(0.12, t1 - t0) + 0.05 * math.log2(1 + c)
        add(swing(dur, i, 1.0), t0, min(0.5, 0.2 + 0.025 * math.log2(1 + c)))
    buf = memes.mix_audio(buf, SR, meme_ev, gain=0.45)
    return buf[:n] * np.clip((sec - np.arange(n) / SR) / 0.35, 0, 1)


RESUME = False


def render_sim(job):
    num, entry, lines, sec, outdir, preview, style, mascot_on = job
    if RESUME and not preview and (outdir / f"sim{num:02d}.mp4").exists() and (outdir / f"sim{num:02d}.wav").exists():
        return num, None, entry.get("done_hint", 15.6), 0
    if style == "neon": return render_neon(job)
    apply_style(style); nz = style == "neon"
    rule = RULES[entry["rule"]](); rng = np.random.default_rng(entry["seed"])
    w = rule.make_world(rng); rule.setup(w)
    if nz:
        bg, hud_y = neon.make_bg(num, neon.Q.get(entry["rule"], rule.q)); gl, gpos = neon.ring_overlay(); spr = neon.sprite
        lines = [("calm", None)] * 3; mrng = np.random.default_rng(entry["seed"] + 5); mev = neon.meme_events(num, None, mrng)
    else:
        bg = make_bg(entry["palette"], num, rule.q, rule.static_bowl); gl, gpos = glass_overlay(); spr = sprite; mev = []
    tl = [(0.0, "calm", None, 99), (0.35, lines[0][0], lines[0][1], 3.4)]; mile = done = None; mascot_t = [0.35] if num > 1 else [1.8]
    if num == 1: tl = [(0.0, "sleep", lines[0][1], 1.8), (1.8, "curious", "oh?", 2.2)]
    frames_out = []; ff = None if preview else ffmpeg_video(outdir / f"sim{num:02d}.mp4")
    pv_t = {int(x * FPS) for x in (0.5, 10, 20, sec - 1)}
    for fi in range(int(sec * FPS)):
        t = fi / FPS
        for _ in range(SUB): w.step(rule, 1 / FPS / SUB)
        rule.update(w, 1 / FPS)
        if mile is None and done is None and rule.milestone(w):
            mile = t; tl.append((t, lines[1][0], lines[1][1], 3.2)); mascot_t.append(t)
        if done is None and rule.done(w):
            done = t; txt = lines[2][1] or rule.end_text(w); tl.append((t, lines[2][0], txt, 99)); mascot_t.append(t)
            if nz: mev = neon.meme_events(num, done, np.random.default_rng(entry["seed"] + 5))
        if preview and fi not in pv_t: continue
        im = bg.copy(); d = ImageDraw.Draw(im, "RGBA")
        rule.draw_under(im, d, w); rule.draw_balls(im, d, w, spr)
        if rule.static_bowl: im.paste(gl, gpos, gl)
        if nz:
            rule.draw_over(im, d, w); neon.draw_hud(d, rule.value(w), rule.hud, hud_y); memes.draw(im, t, mev)
            if mascot_on: neon.draw_mascot(im, t, mile, done)
            fade = min(1.0, (sec - t) / 0.4, 1.0 if num == 1 else t / 0.3 + 0.0001)
            if fade < 1: im = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), im, max(0, fade))
            if preview: frames_out.append(im.resize((300, 169), Image.LANCZOS))
            else: ff.stdin.write(im.tobytes())
            continue
        rule.draw_over(im, d, w); draw_hud(im, d, rule.value(w), rule.hud)
        cur = [e for e in tl if e[0] <= t][-1]; k = t - cur[0]
        st = cur[1] if (k < cur[3] or cur[3] == 99) else "calm"
        ca = 0 if not cur[2] else (min(1, k / 0.15, (cur[3] - k) / 0.3) if cur[3] != 99 else min(1, k / 0.15))
        draw_mascot(im, d, st, cur[2], k, t, max(0, ca))
        fade = min(1.0, (sec - t) / 0.4, 1.0 if num == 1 else t / 0.3 + 0.0001)
        if fade < 1: im = Image.blend(Image.new("RGB", (W, H), (8, 8, 16)), im, max(0, fade))
        if preview: frames_out.append(im.resize((300, 169), Image.LANCZOS))
        else: ff.stdin.write(im.tobytes())
    if preview:
        return num, frames_out, done, rule.value(w)
    ff.stdin.close(); ff.wait()
    kit, key = entry["sound"], entry["key"]
    write_wav(outdir / f"sim{num:02d}.wav", build_audio(sec, kit, key, w.events, [] if nz else mascot_t, done, mev))
    return num, None, done, rule.value(w)


# ---------------- концовка ----------------
def render_end_neon(sec, outdir):
    f1, f2 = ImageFont.truetype(neon.F_BLACK, 84), ImageFont.truetype(neon.F_BOLD, 42)
    rng = np.random.default_rng(9); P = rng.uniform([60, 60], [W - 60, H - 60], (90, 2)); V = rng.normal(0, 60, (90, 2)); C = rng.integers(0, 6, 90)
    ff = ffmpeg_video(outdir / "end.mp4")
    for fi in range(int(sec * FPS)):
        t = fi / FPS; im = Image.new("RGB", (W, H), (4, 4, 6)); d = ImageDraw.Draw(im, "RGBA")
        for p, c in zip(P + V * t, C):
            x, y = p[0] % W, p[1] % H; s = neon.sprite(int(c), 16); im.paste(s, (int(x), int(y)), s)
        d.text((110, 300), "THANKS FOR", font=f1, fill=neon.WHITE); d.text((110, 395), "WATCHING", font=f1, fill=FX.PALS[0][0])
        d.text((112, 520), "Which one was your favorite?", font=f2, fill=neon.WHITE)
        d.text((112, 575), "Comment the number below", font=f2, fill=(170, 170, 180))
        for k in range(2):
            d.rounded_rectangle((1080, 220 + k * 340, 1780, 220 + k * 340 + 300), 20, fill=(0, 0, 0, 255), outline=(255, 255, 255, 60), width=3)
        fade = min(1.0, t / 0.4, (sec - t) / 1.2)
        if fade < 1: im = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), im, max(0, fade))
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    n = int(sec * SR); buf = np.zeros(n + SR * 3)
    for i, m in enumerate([72, 76, 79, 84, 79, 76, 72, 67, 72, 76]):
        s = int((0.5 + i * 1.2) * SR); sig = voice("sine", m); buf[s:s + len(sig)] += sig[: len(buf) - s] * 0.3
    buf = buf[:n] * np.clip((sec - np.arange(n) / SR) / 2.0, 0, 1)
    write_wav(outdir / "end.wav", buf)


def render_end(sec, outdir):
    bg = make_bg("midnight", 0, [], False)
    d0 = ImageDraw.Draw(bg); d0.rectangle((100, 140, 700, 230), fill=bg.getpixel((100, 300)))
    ff = ffmpeg_video(outdir / "end.mp4")
    for fi in range(int(sec * FPS)):
        t = fi / FPS; im = bg.copy(); d = ImageDraw.Draw(im, "RGBA")
        d.text((110, 200), "goodnight...", font=font(84, "Bold"), fill=CREAM)
        d.text((112, 310), "mochi finally got the giant candy.", font=font(40, "Medium"), fill=(205, 190, 220))
        d.text((112, 365), "more cozy sims →", font=font(40, "SemiBold"), fill=PINK)
        big = sprite(4, 150); im.paste(big, (470, 700), big)
        draw_mascot(im, d, "sleep", None, 5, t, 0)
        for k in range(2):  # места под конечную заставку YouTube
            d.rounded_rectangle((1080, 220 + k * 340, 1780, 220 + k * 340 + 300), 28, outline=(255, 255, 255, 40), width=3)
        fade = min(1.0, t / 0.4, (sec - t) / 1.5)
        if fade < 1: im = Image.blend(Image.new("RGB", (W, H), (8, 8, 16)), im, max(0, fade))
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    n = int(sec * SR); buf = np.zeros(n + SR * 3); tt = np.arange(len(buf)) / SR
    for i, m in enumerate([72, 76, 79, 84, 79, 76, 72, 67, 72, 76, 79, 76]):
        s = int((0.6 + i * 1.3) * SR); sig = pluck(hz(m), 1.6); buf[s:s + len(sig)] += sig[: len(buf) - s] * 0.35
    buf += sum(np.sin(2 * math.pi * hz(m) * tt) for m in (48, 55, 64, 71)) / 4 * 0.05
    buf = buf[:n] * np.clip((sec - np.arange(n) / SR) / 2.0, 0, 1) * np.minimum(1, np.arange(n) / SR / 0.5)
    write_wav(outdir / "end.wav", buf)


# ---------------- обложка ----------------
def thumbnail(outdir, total):
    a = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(outdir / "sim01.mp4"), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "30", "-i", str(outdir / "sim01.mp4"), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    import io
    box = (CX - R0 - 40, CY - R0 - 40, CX + R0 + 40, CY + R0 + 40)
    A = Image.open(io.BytesIO(a)).convert("RGB").crop(box).resize((640, 640), Image.LANCZOS)
    B = Image.open(io.BytesIO(b)).convert("RGB").crop(box).resize((640, 640), Image.LANCZOS)
    th = Image.new("RGB", (1280, 720), (20, 14, 36)); th.paste(A, (0, 80)); th.paste(B, (640, 80))
    d = ImageDraw.Draw(th, "RGBA"); d.rectangle((636, 0, 644, 720), fill=(255, 255, 255, 255))
    f = font(92, "Bold")
    for txt, x, col in (("1 CANDY", 320, CREAM), (f"{total:,} CANDIES", 960, (255, 214, 60))):
        tw = d.textlength(txt, font=f); d.text((x - tw / 2, 6), txt, font=f, fill=col, stroke_width=6, stroke_fill=(30, 18, 40))
    for st, x in (("sleep", 120), ("shock", 1150)):
        m = mochi(st, False).resize((230, 207), Image.LANCZOS); th.paste(m, (x - 115, 520), m)
    th.save(outdir / "thumbnail.jpg", quality=92)


def thumb_from_video(outdir, done_t, total, label=("BALL", "BALLS")):
    """Обложка = кадры самого ролика: начало первой симуляции и момент «полного» круга перед взрывом."""
    import io
    def grab(ts):
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(outdir / "sim01.mp4"), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        return Image.open(io.BytesIO(b)).convert("RGB")
    box = (CX - R0 - 60, CY - R0 - 60, CX + R0 + 60, CY + R0 + 60); S = 2; TW, TH = 1280 * S, 720 * S; size = 600 * S
    A = grab(1.2).crop(box).resize((size, size), Image.LANCZOS); B = grab(max(0.5, (done_t or 15) + 0.4)).crop(box).resize((size, size), Image.LANCZOS)
    th = Image.new("RGB", (TW, TH), (4, 4, 6)); th.paste(A, ((TW // 2 - size) // 2, 118 * S)); th.paste(B, (TW // 2 + (TW // 2 - size) // 2, 118 * S))
    d = ImageDraw.Draw(th); f = ImageFont.truetype(neon.F_BLACK, 74 * S)
    for txt, x, col in ((f"1 {label[0]}", TW / 4, (255, 255, 255)), (f"{total:,} {label[1]}", 3 * TW / 4, (255, 210, 30))):
        tw = d.textlength(txt, font=f); d.text((x - tw / 2, 12 * S), txt, font=f, fill=col, stroke_width=5 * S, stroke_fill=(0, 0, 0))
    d.rectangle((TW / 2 - 5 * S, 0, TW / 2 + 5 * S, TH), fill=(255, 255, 255))
    th.resize((1280, 720), Image.LANCZOS).save(outdir / "thumbnail.jpg", quality=92)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("episode"); ap.add_argument("--only"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--jobs", type=int, default=3); ap.add_argument("--resume", action="store_true")
    a = ap.parse_args(); global RESUME; RESUME = a.resume
    errs = [] if a.episode.startswith("x-") else catalog.check(a.episode)
    if errs: sys.exit("каталог не пропускает:\n- " + "\n- ".join(errs))
    ep = json.loads((HERE / "episodes" / f"{a.episode}.json").read_text()); style = ep.get("style", "cozy"); apply_style(style)
    cat = {s["id"]: s for s in catalog.load()}; neon.SKIN = ep.get("skin")
    outdir = OUT / a.episode; outdir.mkdir(parents=True, exist_ok=True); sec = ep["sim_sec"]
    nums = [int(x) for x in a.only.split(",")] if a.only else list(range(1, len(ep["sims"]) + 1))
    with Pool(a.jobs) as pool:
        ents = [dict(cat[ep["sims"][k - 1]["id"]], **{kk: v for kk, v in ep["sims"][k - 1].items() if kk not in ("id", "lines")}) for k in nums]
        for i_, e_ in enumerate(ents): e_.setdefault("_T", (17, 12, 15, 19, 13, 16)[(nums[i_] - 1) % 6])
        plans = pool.map(plan, ents) if style == "neon" else [(1.0, sec)] * len(nums)
        for e_, (wp, sc) in zip(ents, plans): e_["_warp"] = wp; e_["_sec"] = sc
        jobs = [(k, e_, ep["sims"][k - 1]["lines"], e_["_sec"], outdir, a.preview, style, ep.get("mascot", False)) for k, e_ in zip(nums, ents)]
        (outdir / "plan.json").write_text(json.dumps({k: [e_["rule"], e_["_warp"], e_["_sec"]] for k, e_ in zip(nums, ents)}, indent=1))
        res = sorted(pool.map(render_sim, jobs), key=lambda r: r[0])
    for num, _, done, val in res:
        print(f"#{num:02d} {cat[ep['sims'][num - 1]['id']]['rule']:12} финал={done if done is None else round(done, 1)} значение={val}")
    if a.preview:
        sheet = Image.new("RGB", (300 * 4, 169 * len(res)))
        for r_, (num, fr, _, _) in enumerate(res):
            for c, im in enumerate(fr[:4]): sheet.paste(im, (c * 300, r_ * 169))
        sheet.save(outdir / "preview_sheet.jpg", quality=75); print(outdir / "preview_sheet.jpg"); return
    if a.only: return
    (render_end_neon if style == "neon" else render_end)(ep["endscreen_sec"], outdir)
    parts = [f"sim{k:02d}" for k in range(1, len(ep["sims"]) + 1)] + ["end"]
    (outdir / "list.txt").write_text("".join(f"file '{p}.mp4'\n" for p in parts))
    wav = np.concatenate([np.frombuffer(wave.open(str(outdir / f"{p}.wav")).readframes(10 ** 9), np.int16) for p in parts])
    with wave.open(str(outdir / "all.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(wav.tobytes())
    final = outdir / f"{a.episode}_long.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(outdir / "list.txt"), "-i", str(outdir / "all.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(final)], check=True)
    import thumb; first = cat[ep["sims"][0]["id"]]
    if style == "neon":
        thumb_from_video(outdir, res[0][2], res[0][3], label=ep.get("thumb_label", ("BALL", "BALLS")))
    else:
        thumb.make(first, sec, outdir / "thumbnail.jpg"); thumb.make(first, sec, outdir / "thumbnail_mochi.jpg", with_mochi=True)
    def qtxt(r):
        q = (neon.Q.get(r) or RULES[r].q) if style == "neon" else RULES[r].q
        return " ".join(p if isinstance(p, str) else p[0] for line in q for p in line).replace("  ", " ").strip()
    starts = np.r_[0, np.cumsum([j[3] for j in jobs])].astype(int)
    ch = [f"{starts[k] // 60}:{starts[k] % 60:02d} {k + 1:02d} — {qtxt(cat[s['id']]['rule'])}" for k, s in enumerate(ep["sims"])]
    end = f"{starts[-1] // 60}:{starts[-1] % 60:02d}"
    if style == "neon":
        body = (f"{len(ep['sims'])} satisfying physics simulations, every one with its own rule. Coded from scratch.\n"
                "Which one was your favorite? Comment the number 👇\n\n" + "\n".join(ch) + f"\n{end} end\n\n"
                "Sound effects: freesound.org (CC0); \"dun dun dun\" by freesound #146434 (CC BY 4.0).\n\n#satisfying #simulation #physics #asmr\n")
    else:
        body = ("15 cozy candy simulations, coded from scratch — original physics, original sound design.\n"
                "Mochi can't sleep and goes on a midnight candy hunt. Headphones on, relax.\n\n" + "\n".join(ch) +
                f"\n{end} goodnight\n\nWhich simulation should Mochi try next? 👇\n")
    (outdir / "description.txt").write_text(re.sub(r"(\w) ([.,?!])", r"\1\2", ep["title"] + "\n\n" + body))
    print(final)


if __name__ == "__main__":
    main()
