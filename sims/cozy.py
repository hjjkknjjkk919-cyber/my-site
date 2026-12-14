#!/usr/bin/env python3
"""Фирменный стиль «Cozy Candy ASMR»: тёплая ночная палитра, стеклянная чаша, конфетки-драже,
маскот-моти с реакциями вместо эмодзи-мемов, мягкие стеклянные «тинь» + эмбиент + калимба.
Физика — из ball_multiply.simulate (правило: удар о стенку → +1 конфетка).
Запуск: python3 sims/cozy.py [--sec 30] [--preview]
"""
import argparse, math, subprocess, wave
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import fftconvolve
import ball_multiply as phys
phys.BR, phys.N_MAX = 8.0, 2400          # крупнее драже — лучше читается и звучит «вкуснее»

W, H, FPS, SR = 1920, 1080, 60, 48000
CX, CY, R, BR, N_MAX = phys.CX, phys.CY, phys.R, phys.BR, phys.N_MAX
FRED = str(Path(__file__).parent / "fonts/Fredoka.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
CREAM, PINK, PLUM = (255, 244, 222), (255, 143, 171), (58, 34, 72)
CANDY = [(255, 143, 171), (126, 224, 195), (185, 165, 255), (255, 179, 138), (255, 224, 122), (143, 211, 255)]
MASCOT_POS = (330, 800)


def font(size, weight="SemiBold"):
    f = ImageFont.truetype(FRED, size)
    f.set_variation_by_name(weight)
    return f


# ---------- картинка ----------
def candy_sprite(col, d):
    s = 8; big = Image.new("RGBA", (d * s, d * s), (0, 0, 0, 0)); g = ImageDraw.Draw(big)
    for k in range(12):  # объём: от тёмного края к светлому центру
        t = k / 11; r = d * s / 2 * (1 - 0.55 * t)
        c = tuple(int(v * (0.72 + 0.28 * t) + 255 * 0.12 * t) for v in col)
        ox, oy = -d * s * 0.08 * t, -d * s * 0.1 * t
        g.ellipse((d * s / 2 - r + ox, d * s / 2 - r + oy, d * s / 2 + r + ox, d * s / 2 + r + oy), fill=c + (255,))
    hr = d * s * 0.14
    g.ellipse((d * s * 0.3 - hr, d * s * 0.28 - hr, d * s * 0.3 + hr, d * s * 0.28 + hr), fill=(255, 255, 255, 210))
    return big.resize((d, d), Image.LANCZOS)


def make_bg():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([27, 16, 46]), np.array([12, 22, 48])
    img = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - CX) ** 2 + (yy - CY) ** 2) / (2 * 520.0 ** 2)))[..., None]
    img += glow * np.array([70, 30, 60])                                   # тёплое свечение за чашей
    rng = np.random.default_rng(1)
    img += rng.normal(0, 3.2, (H, W, 1))                                    # лёгкое зерно
    bg = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # мягкое боке
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b = ImageDraw.Draw(bok)
    for _ in range(26):
        x, yv, r = rng.integers(0, W), rng.integers(0, H), rng.integers(10, 46)
        if abs(x - CX) < R + 60 and abs(yv - CY) < R + 60:
            continue
        c = CANDY[rng.integers(0, 6)]
        b.ellipse((x - r, yv - r, x + r, yv + r), fill=c + (int(rng.integers(14, 34)),))
    bg = Image.alpha_composite(bg.convert("RGBA"), bok.filter(ImageFilter.GaussianBlur(6)))
    inner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(inner).ellipse((CX - R, CY - R, CX + R, CY + R), fill=(200, 190, 255, 22))
    bg = Image.alpha_composite(bg, inner)
    # текст-вопрос
    d = ImageDraw.Draw(bg)
    d.text((112, 150), "#01", font=font(40, "Bold"), fill=PINK)
    y0 = 205
    for parts in [[("every bounce", CREAM)], [("drops a new", CREAM)], [("candy.", PINK)], [("can it fill", CREAM)], [("the bowl?", CREAM)]]:
        x = 110
        for txt, col in parts:
            d.text((x, y0), txt, font=font(62), fill=col); x += d.textlength(txt + " ", font=font(62))
        y0 += 70
    d.text((112, H - 62), "headphones on · relax", font=font(26, "Medium"), fill=(150, 135, 170))
    return bg.convert("RGB")


def make_glass():
    """Стекло поверх конфет: ободок + блики."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((CX - R - 6, CY - R - 6, CX + R + 6, CY + R + 6), outline=(235, 230, 255, 150), width=7)
    d.ellipse((CX - R - 14, CY - R - 14, CX + R + 14, CY + R + 14), outline=(235, 230, 255, 40), width=6)
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); h = ImageDraw.Draw(hl)
    h.arc((CX - R + 34, CY - R + 34, CX + R - 34, CY + R - 34), 200, 250, fill=(255, 255, 255, 120), width=16)
    h.arc((CX - R + 60, CY - R + 60, CX + R - 60, CY + R - 60), 32, 52, fill=(255, 255, 255, 60), width=10)
    g = Image.alpha_composite(g, hl.filter(ImageFilter.GaussianBlur(5)))
    box = (CX - R - 30, CY - R - 30, CX + R + 30, CY + R + 30)
    return g.crop(box), box[:2]


# ---------- маскот-моти ----------
@lru_cache(None)
def mochi(state, blink):
    S = 2; w, h = 300 * S, 270 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((60 * S, 236 * S, 240 * S, 262 * S), fill=(0, 0, 0, 70))                       # тень
    d.ellipse((30 * S, 70 * S, 270 * S, 250 * S), fill=(255, 236, 242, 255), outline=(232, 176, 196, 255), width=5 * S)
    d.ellipse((80 * S, 88 * S, 160 * S, 116 * S), fill=(255, 250, 252, 255))                # блик
    for cx in (95, 205):
        d.ellipse(((cx - 24) * S, 168 * S, (cx + 24) * S, 190 * S), fill=(255, 190, 208, 255))  # щёчки
    ey, ex = 150, (115, 185)
    K = (52, 34, 58, 255)
    if state == "sleep" or blink:
        for x in ex:
            d.arc(((x - 16) * S, (ey - 8) * S, (x + 16) * S, (ey + 14) * S), 20, 160, fill=K, width=5 * S)
    elif state == "love":
        for x in ex:
            d.arc(((x - 16) * S, (ey - 4) * S, (x + 16) * S, (ey + 22) * S), 200, 340, fill=K, width=6 * S)
    elif state == "shock":
        for x in ex:
            d.ellipse(((x - 20) * S, (ey - 24) * S, (x + 20) * S, (ey + 20) * S), fill=(255, 255, 255, 255), outline=K, width=4 * S)
            d.ellipse(((x - 6) * S, (ey - 6) * S, (x + 6) * S, (ey + 6) * S), fill=K)
        d.ellipse((246 * S, 100 * S, 266 * S, 132 * S), fill=(140, 200, 255, 230))            # капля пота
    else:
        big = state in ("excited", "curious")
        rx, ry = (17, 21) if big else (13, 17)
        for x in ex:
            d.ellipse(((x - rx) * S, (ey - ry) * S, (x + rx) * S, (ey + ry) * S), fill=K)
            d.ellipse(((x - rx + 5) * S, (ey - ry + 4) * S, (x - rx + 14) * S, (ey - ry + 13) * S), fill=(255, 255, 255, 255))
            if state == "excited":
                d.ellipse(((x + 3) * S, (ey + 5) * S, (x + 8) * S, (ey + 10) * S), fill=(255, 255, 255, 255))
    my = 192
    if state in ("shock", "curious"):
        rr = (9, 13) if state == "curious" else (13, 20)
        d.ellipse(((150 - rr[0]) * S, (my - rr[1] + 6) * S, (150 + rr[0]) * S, (my + rr[1] + 6) * S), fill=K)
    elif state in ("excited", "love"):
        d.chord((126 * S, (my - 14) * S, 174 * S, (my + 22) * S), 0, 180, fill=K)
        d.chord((138 * S, (my + 4) * S, 162 * S, (my + 22) * S), 0, 180, fill=(255, 130, 150, 255))
    elif state == "sleep":
        d.ellipse((143 * S, (my - 2) * S, 157 * S, (my + 10) * S), outline=K, width=3 * S)
    else:  # calm: «w»
        d.arc((132 * S, (my - 10) * S, 150 * S, (my + 6) * S), 20, 160, fill=K, width=4 * S)
        d.arc((150 * S, (my - 10) * S, 168 * S, (my + 6) * S), 20, 160, fill=K, width=4 * S)
    return im.resize((int(w / S * 1.3), int(h / S * 1.3)), Image.LANCZOS)


def heart(d, x, y, s, col):
    d.ellipse((x - s, y - s * 0.6, x, y + s * 0.4), fill=col); d.ellipse((x, y - s * 0.6, x + s, y + s * 0.4), fill=col)
    d.polygon([(x - s * 0.95, y), (x + s * 0.95, y), (x, y + s * 1.1)], fill=col)


def build_timeline(counts):
    first = lambda n: next((i / FPS for i, c in enumerate(counts) if c >= n), None)
    t100, t1000, tfull = first(100), first(1000), first(N_MAX)
    ev = [(0.0, "sleep", "psst... 1 candy", None), (1.8, "curious", "oh?", "boop_up"), (4.2, "calm", "", None)]
    if t100: ev += [(t100, "excited", "ooh, 100!", "kalimba"), (t100 + 2.2, "calm", "", None)]
    if t1000 and (not tfull or tfull - t1000 > 1.8): ev += [(t1000, "shock", "wait... WHAT", "boop_down"), (t1000 + 2.0, "calm", "", None)]
    if tfull: ev += [(tfull, "love", "so full...", "chimes")]
    return ev


def state_at(t, ev):
    cur = ev[0]
    for e in ev:
        if e[0] <= t: cur = e
    return cur


# ---------- звук ----------
PENTA = [0, 2, 4, 7, 9]


def midi_hz(m): return 440 * 2 ** ((m - 69) / 12)


def glass(f, dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * math.pi * f * p * t) * np.exp(-t * dcy) for p, a, dcy in [(1, 1, 7), (2.756, .35, 12), (5.404, .12, 20)])
    return s * (1 - np.exp(-t * 600))


def pluck(f, dur=1.4):  # Karplus-Strong калимба
    n = int(dur * SR); p = max(2, int(SR / f)); rng = np.random.default_rng(int(f))
    buf = rng.uniform(-1, 1, p) * np.hanning(p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def glide(f0, f1, dur):
    t = np.arange(int(dur * SR)) / SR; f = f0 + (f1 - f0) * (t / dur) ** 0.7
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * t / dur) ** 1.5


def render_audio(hits, counts, ev, path):
    n = int(len(hits) / FPS * SR) + SR; buf = np.zeros(n)
    add = lambda sig, t0, g: buf.__setitem__(slice(int(t0 * SR), int(t0 * SR) + len(sig)), buf[int(t0 * SR):int(t0 * SR) + len(sig)] + sig[:max(0, n - int(t0 * SR))] * g)
    cache = {}; walk = 7; rng = np.random.default_rng(5)
    for f, h in enumerate(hits):
        if not h: continue
        full = counts[f] >= N_MAX
        for k in range(min(h, 4)):
            walk = int(np.clip(walk + rng.choice([-2, -1, 1, 2]), 0, 14))   # мелодичная «прогулка» по пентатонике
            m = 72 + 12 * (walk // 5) + PENTA[walk % 5]
            if m not in cache: cache[m] = glass(midi_hz(m))
            g = 0.16 / math.sqrt(min(h, 4)) * (0.55 if full else 1.0)
            add(cache[m], f / FPS + k * 0.011, g)
    # эмбиент-пэд Cmaj9
    t = np.arange(n) / SR
    pad = sum(np.sin(2 * math.pi * midi_hz(m) * t * (1 + 0.0015 * np.sin(t * .3 + m))) for m in (48, 55, 64, 71, 74)) / 5
    buf += pad * 0.05 * np.minimum(1, t / 2.5) * np.minimum(1, (t[-1] - t) / 2)
    for t0, _, _, snd in ev:
        if snd == "boop_up": add(glide(520, 880, .22), t0, .35)
        if snd == "boop_down": add(glide(900, 380, .4), t0, .35)
        if snd == "kalimba":
            for i, m in enumerate((72, 76, 79, 84)): add(pluck(midi_hz(m)), t0 + i * .09, .5)
        if snd == "chimes":
            for i, m in enumerate((84, 88, 91, 95, 98, 103)): add(glass(midi_hz(m), 1.6), t0 + i * .08, .3)
            for i, m in enumerate((60, 64, 67, 72)): add(pluck(midi_hz(m), 2.0), t0 + .5 + i * .12, .45)
    ir_t = np.arange(int(1.8 * SR)) / SR
    ir = np.random.default_rng(2).normal(0, 1, len(ir_t)) * np.exp(-ir_t / 0.42); ir /= np.abs(ir).sum() ** 0.5 * 8
    buf = buf * 0.75 + fftconvolve(buf, ir)[:n] * 0.6
    buf = np.tanh(buf / (np.abs(buf).max() + 1e-9) * 1.2) * 0.85
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())


# ---------- сборка ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sec", type=float, default=30); ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", default="out/sims/sim01_cozy.mp4"); ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    frames, hits = phys.simulate(a.sec, rng); counts = [len(f) for f in frames]
    ev = build_timeline(counts); print("реакции:", [(round(e[0], 1), e[1], e[2]) for e in ev])
    bg, (glass_im, gpos) = make_bg(), make_glass()
    sprites = [candy_sprite(c, int(2 * BR + 1)) for c in CANDY]
    kinds = np.random.default_rng(9).integers(0, 6, N_MAX)
    off = int(BR + 0.5)
    candy_emoji = Image.new("RGBA", (160, 160)); ImageDraw.Draw(candy_emoji).text((8, 8), "🍬", font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    candy_emoji = candy_emoji.crop(candy_emoji.getbbox()).resize((64, 64), Image.LANCZOS)
    f_num, f_lab, f_cap = font(78, "Bold"), font(30, "Medium"), font(40, "SemiBold")

    def frame_img(fi):
        t = fi / FPS; im = bg.copy()
        for i, (x, y) in enumerate(frames[fi]):
            s = sprites[kinds[i]]; im.paste(s, (int(x) - off, int(y) - off), s)
        im.paste(glass_im, gpos, glass_im)
        d = ImageDraw.Draw(im, "RGBA")
        # счётчик-плашка
        num = f"{counts[fi]:,}"; wn = d.textlength(num, font=f_num); wl = d.textlength("candies", font=f_lab); pw = wn + wl + 150
        d.rounded_rectangle((CX - pw / 2, 14, CX + pw / 2, 104), 45, fill=(255, 255, 255, 26), outline=(255, 255, 255, 70), width=2)
        im.paste(candy_emoji, (int(CX - pw / 2 + 24), 27), candy_emoji)
        d.text((CX - pw / 2 + 102, 12), num, font=f_num, fill=(255, 224, 122))
        d.text((CX - pw / 2 + 112 + wn, 52), "candies", font=f_lab, fill=(205, 190, 220))
        # маскот + реакция
        t0, st, cap, _ = state_at(t, ev); k = t - t0
        blink = st in ("calm", "curious", "excited") and (t % 3.1) < 0.12
        m = mochi(st, blink)
        sq = 1 + 0.12 * math.exp(-k * 7) * math.cos(k * 28)                 # пружинка при смене эмоции
        if st == "sleep": sq = 1 + 0.025 * math.sin(t * 3.5)                 # дыхание во сне
        mw, mh = int(m.width / sq), int(m.height * sq)
        mm = m.resize((mw, mh), Image.BILINEAR)
        im.paste(mm, (MASCOT_POS[0] - mw // 2, MASCOT_POS[1] + 130 - mh), mm)
        if st == "sleep":
            for j in range(3):
                ph = (t * 0.7 + j / 3) % 1
                d.text((MASCOT_POS[0] + 90 + ph * 50, MASCOT_POS[1] - 90 - ph * 90), "z", font=font(40 + j * 10, "Bold"), fill=(205, 190, 255, int(255 * (1 - ph))))
        if st == "love":
            for j in range(4):
                ph = (k * 0.5 + j / 4) % 1
                heart(d, MASCOT_POS[0] - 90 + j * 60, MASCOT_POS[1] - 80 - ph * 140, 14, (255, 130, 160, int(255 * (1 - ph))))
        if cap and k < (3.5 if st != "love" else 99):
            a_ = min(1, k / 0.15, (3.5 - k) / 0.3) if st != "love" else min(1, k / 0.15)
            tw = d.textlength(cap, font=f_cap); bx, by = MASCOT_POS[0] + 70, MASCOT_POS[1] - 200
            d.rounded_rectangle((bx - 20, by - 8, bx + tw + 20, by + 56), 26, fill=(255, 244, 222, int(240 * a_)))
            d.polygon([(bx + 4, by + 50), (bx + 34, by + 50), (bx - 6, by + 80)], fill=(255, 244, 222, int(240 * a_)))
            d.text((bx, by), cap, font=f_cap, fill=PLUM + (int(255 * a_),))
        return im

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    if a.preview:
        sheet = Image.new("RGB", (1200, 3 * 338))
        for k, ts in enumerate((0.8, 2.4, 9, 15.8, 21.8, 25.5)):
            sheet.paste(frame_img(int(ts * FPS)).resize((600, 338), Image.LANCZOS), ((k % 2) * 600, (k // 2) * 338))
        sheet.save(out.with_suffix(".jpg"), quality=75); print(out.with_suffix(".jpg")); return
    wav = out.with_suffix(".wav"); render_audio(hits, counts, ev, wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], stdin=subprocess.PIPE)
    for fi in range(len(frames)):
        ff.stdin.write(frame_img(fi).tobytes())
    ff.stdin.close(); ff.wait(); wav.unlink(); print(out)


if __name__ == "__main__":
    main()
