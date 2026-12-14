"""Мем-слой для залипалок: эмодзи Noto + мем-звуки с freesound.org (см. public/audio/sims/CREDITS.md).
Мемы идут поверх симуляции (первый кадр = превью), в свободной левой зоне под вопросом."""
import math, subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
CAP_FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
SFX_DIR = Path(__file__).resolve().parent.parent / "public/audio/sims"
ZONE = (330, 790)
MAX_SFX = {"dundundun": 2.2, "metalpipe": 1.8, "vineboom": 2.0}   # центр мем-зоны слева под вопросом


@lru_cache(None)
def emoji(ch, size):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 8), ch, font=ImageFont.truetype(EMOJI_FONT, 109), embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def build_events(counts, fps, n_max):
    """(t, emoji, подпись, sfx, длительность, стиль). Первые 5 с — серия мемов, дальше — по событиям счётчика."""
    ev = [(0.35, "🤔", "1 ball?", "huh", 1.6, "pop"),
          (2.1, "🗿", "", "vineboom", 1.5, "zoom"),
          (3.8, "👀", "wait for it...", "dundundun", 1.9, "pop")]
    first = lambda n: next((i / fps for i, c in enumerate(counts) if c >= n), None)
    t100, tfull = first(100), first(n_max)
    if t100 and t100 > 6:
        ev.append((t100, "😳", "100?!", "animewow", 1.8, "pop"))
    t1000 = first(1000)
    if t1000 and (not tfull or tfull - t1000 > 2):
        ev.append((t1000, "❓", "how???", "metalpipe", 1.6, "shake"))
    if tfull:
        ev.append((tfull, "💀", "IT'S FULL", "airhorn", 2.4, "zoom"))
        ev.append((tfull + 0.05, "", "", "vineboom", 0, "none"))
        ev.append((tfull + 2.7, "😐", "bruh", "bruh", 1.6, "pop"))
    return ev


def draw(im, t, events):
    for t0, ch, cap, _, dur, style in events:
        if not ch or not (t0 <= t < t0 + dur):
            continue
        k = t - t0
        s = min(1.0, k / 0.18); s = 1 + 2.70158 * (s - 1) ** 3 + 1.70158 * (s - 1) ** 2  # ease-out-back
        fade = min(1.0, (t0 + dur - t) / 0.25)
        base = 200 if style == "zoom" else 170
        if style == "zoom":
            base = int(base * (1 + 0.15 * k))
        size = max(8, int(base * s))
        e = emoji(ch, size)
        if fade < 1:
            e = e.copy(); e.putalpha(e.getchannel("A").point(lambda a: int(a * fade)))
        dx = int(10 * math.sin(k * 60)) if style == "shake" and k < 0.6 else 0
        x, y = ZONE[0] - e.width // 2 + dx, ZONE[1] - e.height // 2 - (40 if cap else 0)
        im.paste(e, (x, y), e)
        if cap:
            f = ImageFont.truetype(CAP_FONT, 54); d = ImageDraw.Draw(im)
            w = d.textlength(cap, font=f); col = (int(255 * fade), int(230 * fade), int(60 * fade))
            d.text((ZONE[0] - w / 2, y + e.height + 8), cap, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))


def mix_audio(buf, sr, events, gain=0.9):
    for t0, _, _, sfx, _, _ in events:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(SFX_DIR / f"{sfx}.mp3"), "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.int16) / 32768.0
        a = a / (np.abs(a).max() + 1e-9) * gain
        cut = int(min(len(a) / sr, MAX_SFX.get(sfx, 9)) * sr)   # длинные звуки обрезаем с фейдом
        a = a[:cut] * np.minimum(1, (cut - np.arange(cut)) / (0.15 * sr))
        s = int(t0 * sr); e = min(len(buf), s + len(a))
        buf[s:e] = buf[s:e] * 0.45 + a[:e - s]   # плинки приглушаем под мем
    return buf
