#!/usr/bin/env python3
"""Залипалка №1 по гайду: шарик бьётся о кольцо → +1 шарик. 1920×1080, 60 fps, со звуком.
Запуск: python3 sims/ball_multiply.py [--sec 30] [--out out/sims/sim01.mp4] [--preview]
"""
import argparse, colorsys, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree
import memes

W, H, FPS = 1920, 1080, 60
CX, CY, R = 1180, 575, 440          # кольцо правее центра, слева текст-вопрос
BR = 6.5                            # радиус шарика
V0 = 255.0                          # скорость, px/с (держим постоянной — живая картинка)
N_MAX = 3600
SUB = 3
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
SR = 48000
PENTA = [0, 2, 4, 7, 9]


def hue_rgb(i):
    r, g, b = colorsys.hsv_to_rgb((i / N_MAX * 0.85) % 1.0, 0.85, 1.0)
    return (int(r * 255), int(g * 255), int(b * 255))


def make_bg():
    bg = Image.new("RGB", (W, H), (6, 6, 10))
    rng = np.random.default_rng(7)
    d = ImageDraw.Draw(bg)
    for _ in range(260):  # редкие звёзды
        x, y, a = rng.integers(0, W), rng.integers(0, H), int(rng.integers(40, 140))
        d.point((int(x), int(y)), fill=(a, a, a + 10))
    glow = Image.new("RGB", (W, H), 0)
    g = ImageDraw.Draw(glow)
    g.ellipse((CX - R - 4, CY - R - 4, CX + R + 4, CY + R + 4), outline=(90, 140, 255), width=14)
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    bg = Image.fromarray(np.clip(np.asarray(bg, np.int16) + np.asarray(glow, np.int16), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(bg)
    d.ellipse((CX - R - 3, CY - R - 3, CX + R + 3, CY + R + 3), outline=(225, 235, 255), width=5)
    # вопрос-ставка слева (как в роликах канала)
    f1, f2 = ImageFont.truetype(FONT_B, 34), ImageFont.truetype(FONT, 56)
    d.text((110, 175), "01 —", font=f1, fill=(255, 60, 70))
    lines = [("Every bounce", None), ("adds a", "NEW BALL."), ("Will they fill", None), ("the circle?", None)]
    y = 230
    for a, b in lines:
        d.text((110, y), a, font=f2, fill=(245, 245, 250))
        if b:
            d.text((110 + d.textlength(a + " ", font=f2), y), b, font=f2, fill=(255, 60, 70))
        y += 72
    d.text((110, H - 70), "Volume + High Quality RECOMMENDED", font=ImageFont.truetype(FONT_B, 22), fill=(110, 110, 120))
    return bg


def simulate(sec, rng):
    p = np.array([[CX + 120.0, CY - 60.0]]); a = rng.uniform(0, 2 * math.pi)
    v = np.array([[math.cos(a), math.sin(a)]]) * V0
    cols = [0]
    frames, hits_per_frame = [], []
    dt = 1.0 / FPS / SUB
    c = np.array([CX, CY], float)
    for f in range(int(sec * FPS)):
        hits = 0
        for _ in range(SUB):
            p += v * dt
            # шарик ↔ шарик
            if len(p) > 1:
                pr = cKDTree(p).query_pairs(2 * BR, output_type="ndarray")
                if len(pr):
                    i, j = pr[:, 0], pr[:, 1]
                    d = p[j] - p[i]; dist = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
                    n = d / dist[:, None]
                    corr = (0.5 * (2 * BR - dist))[:, None] * n
                    np.add.at(p, i, -corr); np.add.at(p, j, corr)
                    vn = np.einsum("ij,ij->i", v[j] - v[i], n)
                    m = vn < 0
                    imp = (vn[m])[:, None] * n[m]
                    np.add.at(v, i[m], imp); np.add.at(v, j[m], -imp)
            # шарик ↔ кольцо
            d = p - c; dist = np.linalg.norm(d, axis=1)
            out = dist > R - BR
            if out.any():
                n = d[out] / dist[out][:, None]
                vn = np.einsum("ij,ij->i", v[out], n)
                hit = vn > 0
                vv = v[out]; vv[hit] -= 2 * vn[hit][:, None] * n[hit]; v[out] = vv
                p[out] = c + n * (R - BR)
                k = int(hit.sum()); hits += k
                k = min(k, N_MAX - len(p))
                if k > 0:  # новые шарики рождаются в центре
                    ang = rng.uniform(0, 2 * math.pi, k)
                    p = np.vstack([p, c + rng.normal(0, 3, (k, 2))])
                    v = np.vstack([v, np.c_[np.cos(ang), np.sin(ang)] * V0])
                    cols += list(range(len(cols), len(cols) + k))
            sp = np.maximum(np.linalg.norm(v, axis=1), 1e-6)
            v *= (V0 / sp)[:, None]
        frames.append(p.copy()); hits_per_frame.append(hits)
    return frames, hits_per_frame


def render_audio(hits_per_frame, counts, path, events=()):
    n = int(len(hits_per_frame) / FPS * SR) + SR
    buf = np.zeros(n)
    t = np.arange(int(0.22 * SR)) / SR
    env = np.exp(-t * 22) * (1 - np.exp(-t * 900))
    for f, h in enumerate(hits_per_frame):
        if not h:
            continue
        voices = min(h, 3)
        step = int(math.log2(max(counts[f], 1)) * 2.2)  # тон растёт со счётчиком
        for k in range(voices):
            deg = step + k * 2
            midi = 64 + 12 * (deg // 5) % 36 + PENTA[deg % 5]
            fr = 440 * 2 ** ((midi - 69) / 12)
            tone = (np.sin(2 * math.pi * fr * t) + 0.3 * np.sin(4 * math.pi * fr * t)) * env
            s = int(f / FPS * SR) + k * 90
            buf[s:s + len(t)] += tone * (0.5 / (1 + 0.35 * voices))
    buf = np.tanh(buf * 1.4) * 0.8
    buf = np.clip(memes.mix_audio(buf, SR, events), -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sec", type=float, default=30)
    ap.add_argument("--out", default="out/sims/sim01_ball_multiply.mp4")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--preview", action="store_true", help="только контрольный лист кадров")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    frames, hits = simulate(a.sec, rng)
    counts = [len(fr) for fr in frames]
    print("шариков по секундам:", [counts[min(i * FPS, len(counts) - 1)] for i in range(0, int(a.sec) + 1, 3)])
    bg = make_bg()
    fc, fn = ImageFont.truetype(FONT, 76), ImageFont.truetype(FONT, 76)
    palette = [hue_rgb(i) for i in range(N_MAX)]
    events = memes.build_events(counts, FPS, N_MAX)
    print('мемы:', [(round(e[0], 1), e[2] or e[3]) for e in events])

    def frame_img(fi):
        im = bg.copy(); d = ImageDraw.Draw(im)
        for i, (x, y) in enumerate(frames[fi]):
            d.ellipse((x - BR, y - BR, x + BR, y + BR), fill=palette[i])
        lab = "BALLS: "; num = f"{counts[fi]:,}"
        wl, wn = d.textlength(lab, font=fc), d.textlength(num, font=fn)
        x0 = CX - (wl + wn) / 2
        d.text((x0, 18), lab, font=fc, fill=(250, 250, 250))
        d.text((x0 + wl, 18), num, font=fn, fill=(255, 205, 40))
        memes.draw(im, fi / FPS, events)
        return im

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    if a.preview:
        idx = [int(FPS * t) for t in (0.6, 2.9, 4.4, 15.8, 22, 25)]
        sheet = Image.new("RGB", (1200, 3 * 338))
        for k, fi in enumerate(idx[:6]):
            sheet.paste(frame_img(fi).resize((600, 338)), ((k % 2) * 600, (k // 2) * 338))
        sheet.save(out.with_suffix(".jpg"), quality=75); print(out.with_suffix(".jpg")); return
    wav = out.with_suffix(".wav"); render_audio(hits, counts, wav, events)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], stdin=subprocess.PIPE)
    for fi in range(len(frames)):
        ff.stdin.write(frame_img(fi).tobytes())
    ff.stdin.close(); ff.wait(); wav.unlink()
    print(out)


if __name__ == "__main__":
    main()
