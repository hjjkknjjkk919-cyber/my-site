"""Мем-вставка в начало s2d01: меч загорается с наездом камеры -> стоп-кадр ->
Вейдер (ПАМ) -> стрелка в меч (ПАМ) -> красный овал вокруг меча (ПАМ) ->
окошко с мемом «Oké let's go» (10-14 с) на стоп-кадре -> ролик продолжается с места стопа.
Запуск: python3 intro_vader.py  (берёт out/s2d01/s2d01_long.mp4, vader.jpg, okletsgo.mp4)."""
import math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent / "out" / "s2d01"
LONG, VADER, CLIP = OUT / "s2d01_long.mp4", OUT / "vader.jpg", OUT / "okletsgo.mp4"
W, H, FPS, SR = 1920, 1080, 60, 48000
TF = 0.5                 # момент стоп-кадра (меч полностью зажжён)
ZMAX, CX, CY = 1.45, 960, 540
P1, P2, P3 = 0.25, 0.85, 1.45                  # ПАМы
M0, M1 = 10.0, 14.0                            # из мема берём только 10-14 с («Oké, let's go!»)
P4 = P3 + 0.6                                  # окошко с мемом
FREEZE = P4 + (M1 - M0) + 0.15                 # длина стопа
ZOUT = 0.45              # отъезд камеры после мема


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def zoom(im, z, punch=0.0, shake=(0, 0)):
    z = z * (1 + punch)
    if z <= 1.0001 and shake == (0, 0):
        return im
    cw, ch = W / z, H / z
    x0, y0 = CX - cw / 2 + shake[0], CY - ch / 2 + shake[1]
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)


def read_frames(src, ss, dur):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", str(src), "-t", str(dur),
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(p) // (W * H * 3)
    return [Image.frombuffer("RGB", (W, H), p[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(n)]


# --- геометрия в кадре после наезда -----------------------------------------
def zpt(x, y):
    return (CX + (x - CX) * ZMAX, CY + (y - CY) * ZMAX)

S0, S1 = zpt(600, 732), zpt(1322, 346)          # концы меча (замер кадра 0.5 с)
ANG = math.atan2(S1[1] - S0[1], S1[0] - S0[0])
SEMI_A, SEMI_B = math.dist(S0, S1) / 2 + 70, 120


def vader_card():
    v = Image.open(VADER).convert("RGB")
    w = 640; v = v.resize((w, round(v.height * w / v.width)), Image.LANCZOS)
    card = Image.new("RGBA", (v.width + 16, v.height + 16), (255, 255, 255, 255))
    card.paste(v, (8, 8))
    return card

CARD = vader_card()
CARD_XY = (60, 50)                                # левый верх
CARD_C = (CARD_XY[0] + CARD.width / 2, CARD_XY[1] + CARD.height / 2)


def ell_pt(t):
    x, y = SEMI_A * math.cos(t), SEMI_B * math.sin(t)
    c, s = math.cos(ANG), math.sin(ANG)
    return (CX + x * c - y * s, CY + x * s + y * c)


ARROW_A = (CARD_XY[0] + CARD.width + 14, CARD_XY[1] + 200)   # от меча Вейдера на карточке
ARROW_B = ell_pt(-math.pi / 2 - 0.12)             # верхний край овала над рукоятью
ARROW_B = (ARROW_B[0] - 8, ARROW_B[1] - 16)


def arrow_poly(a, b, k):
    """Толстая острая стрелка, растёт от a к b (k=0..1)."""
    bx, by = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
    dx, dy = bx - a[0], by - a[1]; L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    hl, hw, sw0, sw1 = min(110, L * 0.45), 64, 9, 24   # голова, полуширина, хвост узкий
    hx, hy = bx - ux * hl, by - uy * hl
    return [(a[0] + nx * sw0, a[1] + ny * sw0), (hx + nx * sw1, hy + ny * sw1), (hx + nx * hw, hy + ny * hw),
            (bx, by), (hx - nx * hw, hy - ny * hw), (hx - nx * sw1, hy - ny * sw1), (a[0] - nx * sw0, a[1] - ny * sw0)]


MEME = []                                       # кадры мема 10-14 с (уже в размере окошка)
MEME_XY = (1920 - 60 - 656, 1080 - 50 - 376)    # правый низ, как карточка Вейдера


def meme_card(fr):
    c = Image.new("RGBA", (656, 376), (255, 255, 255, 255)); c.paste(fr.resize((640, 360), Image.LANCZOS), (8, 8)); return c


def overlay(base, t):
    """Слои стоп-кадра в момент t (с начала стопа)."""
    im = base.convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
    G = t < P4 - 0.04                               # Вейдер, стрелка и овал исчезают перед мемом
    if G and t >= P3:                                     # овал: обводится за 0.14 с
        k = ease((t - P3) / 0.14)
        pts = [ell_pt(-math.pi * 0.85 + 2 * math.pi * k * i / 180) for i in range(181)]
        for dd, col, wd in ((g, (255, 20, 20, 200), 34), (d, (0, 0, 0, 255), 22), (d, (235, 18, 18, 255), 14)):
            dd.line(pts, fill=col, width=wd, joint="curve")
    if G and t >= P2:                                     # стрелка: вылетает за 0.12 с
        k = ease((t - P2) / 0.12)
        poly = arrow_poly(ARROW_A, ARROW_B, k)
        g.polygon(poly, fill=(255, 20, 20, 190))
        d.line(poly + [poly[0]], fill=(0, 0, 0, 255), width=12, joint="curve")
        d.polygon(poly, fill=(235, 18, 18, 255))
        d.line(poly + [poly[0]], fill=(255, 255, 255, 255), width=4, joint="curve")
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(16)))
    im = Image.alpha_composite(im, top)
    if G and t >= P1:                                     # карточка Вейдера: поп с перелётом
        x = (t - P1) / 0.22
        s = 1.0 if x >= 1 else max(0.05, 1.12 * math.sin(min(x, 1) * math.pi * 0.62) / math.sin(math.pi * 0.62))
        c = CARD.resize((max(1, round(CARD.width * s)), max(1, round(CARD.height * s))), Image.BICUBIC)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([CARD_C[0] - c.width / 2 + 10, CARD_C[1] - c.height / 2 + 14,
                                      CARD_C[0] + c.width / 2 + 10, CARD_C[1] + c.height / 2 + 14], fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
        im.alpha_composite(c, (round(CARD_C[0] - c.width / 2), round(CARD_C[1] - c.height / 2)))
    if t >= P4 and MEME:                            # окошко с мемом: поп + видео 10-14 с
        x = (t - P4) / 0.22
        s = 1.0 if x >= 1 else max(0.05, 1.12 * math.sin(min(x, 1) * math.pi * 0.62) / math.sin(math.pi * 0.62))
        c = MEME[min(len(MEME) - 1, int((t - P4) * 30))]
        if s != 1.0: c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.BICUBIC)
        mc = (MEME_XY[0] + 328, MEME_XY[1] + 188)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([mc[0] - c.width / 2 + 10, mc[1] - c.height / 2 + 14, mc[0] + c.width / 2 + 10, mc[1] + c.height / 2 + 14], fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
        im.alpha_composite(c, (round(mc[0] - c.width / 2), round(mc[1] - c.height / 2)))
    return im.convert("RGB")


def punch(t):
    """Толчок камеры на каждом ПАМе."""
    p, sx, sy = 0.0, 0.0, 0.0
    for i, pt in enumerate((P1, P2, P3)):
        u = t - pt
        if 0 <= u < 0.35:
            e = math.exp(-u * 13)
            p += 0.035 * e
            sx += 9 * e * math.sin(u * 95 + i); sy += 7 * e * math.cos(u * 80 + i)
    return p, (sx, sy)


# --- звук -------------------------------------------------------------------
def pam(pitch=1.0):
    n = int(0.75 * SR); t = np.arange(n) / SR
    f = 55 * pitch + 140 * pitch * np.exp(-t * 28)               # удар-«бочка» с падающим тоном
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
    sub = np.sin(2 * np.pi * 42 * pitch * t) * np.exp(-t * 4.0) * 0.6
    rng = np.random.default_rng(int(pitch * 100))
    noise = rng.standard_normal(n) * np.exp(-t * 55) * 0.55          # щелчок атаки
    noise = np.convolve(noise, np.ones(6) / 6, "same")
    x = np.tanh((body + sub + noise) * 2.2)                           # плотная сатурация
    rev = np.zeros(n); dl = int(0.045 * SR)
    for k in range(1, 6):
        rev[dl * k:] += x[:n - dl * k] * (0.33 ** k)
    return (x + rev) * 0.9


def read_audio(src, ss, dur, ch=2):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", str(src)] + (["-t", str(dur)] if dur else []) +
                       ["-f", "s16le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.int16).astype(np.float32).reshape(-1, ch) / 32768


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((a * 32767).astype(np.int16).tobytes())


def load_meme():
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(M0), "-i", str(CLIP), "-t", str(M1 - M0), "-vf", "scale=640:360",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(p) // (640 * 360 * 3)
    MEME[:] = [meme_card(Image.frombuffer("RGB", (640, 360), p[i * 640 * 360 * 3:(i + 1) * 640 * 360 * 3])) for i in range(n)]


def main():
    tmp = OUT / "intro_tmp"; tmp.mkdir(exist_ok=True); load_meme()
    # 1) видео: наезд 0..TF, стоп FREEZE, (мем), отъезд ZOUT
    pre = read_frames(LONG, 0, TF + 1 / FPS)[: int(round(TF * FPS))]
    last = read_frames(LONG, TF, 1 / FPS)[0]
    post = read_frames(LONG, TF, ZOUT)
    enc = lambda name: subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                                         "-pix_fmt", "yuv420p", str(tmp / name)], stdin=subprocess.PIPE)
    pa = enc("a.mp4")
    for i, f in enumerate(pre):
        pa.stdin.write(zoom(f, 1 + (ZMAX - 1) * ease(i / (len(pre) - 1))).tobytes())
    fz = zoom(last, ZMAX)
    for i in range(int(round(FREEZE * FPS))):
        t = i / FPS; p, sh = punch(t)
        fr = overlay(fz, t)
        pa.stdin.write(zoom(fr, 1.0, p, sh).tobytes() if p > 1e-4 else fr.tobytes())
    pa.stdin.close(); pa.wait()
    pc = enc("c.mp4")
    for i, f in enumerate(post):
        pc.stdin.write(zoom(f, 1 + (ZMAX - 1) * (1 - ease(i / (len(post) - 1)))).tobytes())
    pc.stdin.close(); pc.wait()

    # 2) звук части A: оригинал 0..TF (зажигание) с коротким хвостом + ПАМы
    la = read_audio(LONG, 0, TF + FREEZE)
    na = int(round((TF + FREEZE) * SR)); a = np.zeros((na, 2), np.float32)
    k0 = int(TF * SR); a[:k0] = la[:k0]
    tail = la[k0:k0 + int(0.5 * SR)] * np.exp(-np.arange(min(len(la) - k0, int(0.5 * SR))) / SR * 9)[:, None]
    a[k0:k0 + len(tail)] += tail                                   # меч не обрывается щелчком
    for pt, pi in ((P1, 1.0), (P2, 1.08), (P3, 1.17)):
        s = pam(pi); i0 = int((TF + pt) * SR); seg = s[: na - i0]
        a[i0:i0 + len(seg)] += seg[:, None] * 0.62
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(M0), "-t", str(M1 - M0), "-i", str(CLIP), "-af",
                    f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR},afade=t=in:d=0.02,afade=t=out:st={M1 - M0 - 0.08}:d=0.08",
                    "-ac", "2", "-ar", str(SR), str(tmp / "m.wav")], check=True)
    mm = read_audio(tmp / "m.wav", 0, None); i0 = int((TF + P4) * SR); mm = mm[: na - i0]
    a[i0:i0 + len(mm)] += mm
    write_wav(tmp / "a.wav", a)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "a.mp4"), "-i", str(tmp / "a.wav"), "-c:v", "copy",
                    "-c:a", "pcm_s16le", "-shortest", str(tmp / "A.mov")], check=True)

    # 4) часть C: отъезд + звук оригинала с TF; дальше ролик как есть
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "c.mp4"), "-ss", str(TF), "-t", str(ZOUT), "-i", str(LONG),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2",
                    str(tmp / "C.mov")], check=True)
    rest = TF + ZOUT
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "A.mov"), "-i", str(tmp / "C.mov"),
                    "-ss", str(rest), "-i", str(LONG), "-filter_complex",
                    "[2:v]setpts=PTS-STARTPTS[dv];[2:a]aresample=48000,asetpts=PTS-STARTPTS[da];"
                    "[0:v][0:a][1:v][1:a][dv][da]concat=n=3:v=1:a=1[v][a];"
                    "[a]alimiter=limit=0.89:level=false[ao]",
                    "-map", "[v]", "-map", "[ao]", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-ar", str(SR), "-movflags", "+faststart", str(OUT / "s2d01_vader_hq.mp4")], check=True)
    print("ok", OUT / "s2d01_vader_hq.mp4")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "preview":       # быстрый лист кадров стопа
        load_meme(); last = read_frames(LONG, TF, 1 / FPS)[0]; fz = zoom(last, ZMAX)
        ts = [P1 + 0.4, P2 + 0.4, P3 + 0.4, P4 + 0.08, P4 + 0.5, P4 + 1.8, P4 + 3.0, FREEZE - 0.05]
        sheet = Image.new("RGB", (1200, 340 * 2 // 1), (0, 0, 0))
        for i, t in enumerate(ts):
            p, sh = punch(t); fr = zoom(overlay(fz, t), 1.0, p, sh) if p > 1e-4 else overlay(fz, t)
            sheet.paste(fr.resize((300, 169)), ((i % 4) * 300, (i // 4) * 170))
        sheet.save(sys.argv[2], quality=75)
        overlay(fz, FREEZE - 0.05).save(sys.argv[2].replace(".jpg", "_full.jpg"), quality=85)
    else:
        main()
