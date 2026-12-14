"""Стиль «формула конкурента»: чёрный фон, неоновые шарики со свечением, слева номер + вопрос с красным словом
и счётчик BALLS: N, тонкое белое кольцо. Мемы с интернет-звуками — в начале ролика и на развязках."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from engine import W, H, CX, CY, R0

NEON = [(255, 92, 122), (70, 226, 166), (255, 210, 90), (90, 170, 255), (190, 125, 255), (255, 150, 90)]
F_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
RED, WHITE = (255, 59, 59), (245, 245, 245)

# вопросы в стиле канала-образца (без «конфет»)
Q = {
    "multiply":    [["Every bounce"], [("ADDS", 1), " a ball."], ["Will they fill"], ["the circle?"]],
    "split":       [["Every bounce"], [("SPLITS", 1), " the ball"], ["in two."], ["How many pieces?"]],
    "race":        [["4 colors. Each"], ["bounce ", ("CLONES", 1)], ["itself. Which"], ["color wins?"]],
    "jawbreaker":  [["Every bounce adds"], ["a ", ("RING", 1), " to the ball."], ["Will it fill"], ["the circle?"]],
    "escape":      [["The circle has"], ["a ", ("GAP", 1), ". Every"], ["bounce adds a ball."], ["Can they escape?"]],
    "stringart":   [["Every bounce"], ["draws a ", ("LINE", 1), "."], ["What will"], ["it draw?"]],
    "eater":       [["Can 1 ball"], [("CLEAR", 1), " the circle?"]],
    "gravityspin": [["Gravity ", ("ROTATES", 1), "."], ["Every hard bounce"], ["adds a ball."], ["Will it fill up?"]],
    "shrink":      [["Every bounce"], [("SHRINKS", 1), " the circle."], ["When will it"], ["get stuck?"]],
    "worm":        [["Every bounce,"], ["the snake"], [("GROWS", 1), "."]],
    "orbit":       [["A ", ("STAR", 1), " pulls"], ["every ball. Every"], ["bounce adds one."], ["What shape?"]],
    "paint":       [["Every bounce"], [("PAINTS", 1), " the wall."], ["How long to"], ["paint it all?"]],
    "crystal":     [["Every bounce"], ["grows a ", ("CRYSTAL", 1), "."], ["Will the balls"], ["get trapped?"]],
    "merge":       [["Same size balls"], [("MERGE", 1), ". Can they"], ["become ONE?"]],
    "trilines":    [["Every bounce"], ["ties a ", ("LINE", 1), "."], ["Can you name"], ["the song?"]],
    "ringescape":  [["Will the ball"], [("ESCAPE", 1), " all"], ["16 rings?"]],
    "mazerace":    [["Every hit ", ("BREAKS", 1)], ["the wall."], ["Which color"], ["escapes first?"]],
    "polygrow":    [["Every bounce"], ["adds a ", ("SIDE", 1), "."], ["Will it become"], ["a circle?"]],
    "sword":       [["Every cut"], ["makes ", ("2", 1), "."], ["How many"], ["pieces?"]],
    "saber":       [["Every ball the"], [("LIGHTSABER", 1)], ["cuts splits in 2."]],
    "blades3":     [["Every ball the"], ["blades ", ("CRUSH", 1)], ["splits in 3."]],
    "eatgrow":     [["The ball ", ("GROWS", 1)], ["every time it"], ["eats an orb."]],
    "ellipse":     [["Every time they"], ["meet, balls ", ("DOUBLE", 1), "."], ["Will they ", ("ALL", 1)], ["hit the same"], ["point?"]],
}
LABEL = {"candies": "BALLS", "pieces": "PIECES", "layers": "RINGS", "inside": "INSIDE", "threads": "LINES", "% eaten": "CLEARED %",
         "bounces": "BOUNCES", "cm long": "LENGTH", "% painted": "PAINTED %", "crystals": "CRYSTALS", "biggest level": "LEVEL", "slices": "PIECES", "radius px": "BALL RADIUS", "rings left": "RINGS LEFT", "walls broken": "WALLS BROKEN", "sides": "SIDES"}


@lru_cache(None)
def sprite(c, dd):
    """Объёмный шар: заливка с освещением сверху-слева, блик, мягкое неоновое свечение."""
    dd = max(3, dd); s = 4; N = dd * s; col = np.array(NEON[c % len(NEON)] if c < 6 else (230, 240, 255), float)
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; Rs = 0.8
    x, y = xx / Rs, yy / Rs; rr = x * x + y * y; z = np.sqrt(np.clip(1 - rr, 0, 1))
    L = np.array([-0.45, -0.55, 0.7]); L /= np.linalg.norm(L); ndl = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
    H = L + [0, 0, 1]; H /= np.linalg.norm(H); spec = np.clip(x * H[0] + y * H[1] + z * H[2], 0, 1) ** 36
    rgb = col * (0.32 + 0.78 * ndl)[..., None] + 255 * 0.75 * spec[..., None] + col * 0.25 * (1 - z)[..., None] ** 3
    inside = np.clip((1 - np.sqrt(rr)) * N * Rs / 2, 0, 1)
    glow = np.clip(1 - (np.sqrt(xx * xx + yy * yy) - Rs) / (1 - Rs), 0, 1) ** 2 * 0.45 * (rr > 1)
    a = np.maximum(inside, glow); rgb = np.where(inside[..., None] > 0, rgb, col)
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    return im.resize((dd, dd), Image.LANCZOS)


def make_bg(num, q):
    bg = Image.new("RGB", (W, H), (4, 4, 6)); d = ImageDraw.Draw(bg, "RGBA")
    f0, f1 = ImageFont.truetype(F_BOLD, 30), ImageFont.truetype(F_BOLD, 52)
    d.text((110, 300), f"{num:02d} —", font=f0, fill=RED)
    y = 345
    for line in q:
        x = 110
        for part in line:
            txt, hl = (part, 0) if isinstance(part, str) else part
            d.text((x, y), txt, font=f1, fill=RED if hl else WHITE); x += d.textlength(txt, font=f1)
        y += 62
    return bg, y + 14


@lru_cache(None)
def ring_overlay():
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((CX - R0 - 4, CY - R0 - 4, CX + R0 + 4, CY + R0 + 4), outline=(150, 170, 255, 160), width=14)
    g = g.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(g)
    d.ellipse((CX - R0 - 3, CY - R0 - 3, CX + R0 + 3, CY + R0 + 3), outline=(240, 244, 255, 255), width=5)
    box = (CX - R0 - 40, CY - R0 - 40, CX + R0 + 40, CY + R0 + 40)
    return g.crop(box), box[:2]


def draw_hud(d, val, label, y):
    num = f"{val:,}" if isinstance(val, (int, np.integer)) else str(val)
    lab = LABEL.get(label, label.upper()) + ": "
    f = ImageFont.truetype(F_BOLD, 40)
    d.text((110, y), lab, font=f, fill=WHITE); d.text((110 + d.textlength(lab, font=f), y), num, font=f, fill=RED)


INTRO = [(0.35, "🤔", "1 ball?", "huh", 1.6, "pop"), (2.1, "🗿", "", "vineboom", 1.5, "zoom"), (3.8, "👀", "wait for it...", "dundundun", 1.9, "pop")]
PUNCH = [("💀", "bruh", "bruh"), ("😳", "", "animewow"), ("🗿", "", "vineboom"), ("❓", "how???", "metalpipe"), ("🤯", "", "airhorn"), ("😭", "", "aww")]


def meme_events(num, done_t, rng):
    ev = list(INTRO) if num == 1 else []
    if done_t is not None:
        e, cap, snd = PUNCH[(num + int(rng.integers(0, 6))) % len(PUNCH)]
        ev.append((done_t + 0.1, e, cap, snd, 1.8, "zoom" if not cap else "pop"))
    return ev


def draw_mascot(im, t, mile_t, done_t):
    """Маленький Моти в правом нижнем углу: моргает, пугается на рубеже, радуется на развязке. Без реплик."""
    from cozy import mochi
    st, k = "calm", t
    if done_t is not None and t >= done_t: st, k = "love", t - done_t
    elif mile_t is not None and mile_t <= t < mile_t + 1.4: st, k = "shock", t - mile_t
    m = _mochi(st, st == "calm" and (t % 3.3) < 0.12)
    sq = 1 + 0.12 * np.exp(-k * 7) * np.cos(k * 28)
    mw, mh = int(m.width / sq), int(m.height * sq); mm = m.resize((mw, mh), Image.BILINEAR)
    im.paste(mm, (1790 - mw // 2, 1040 - mh), mm)


@lru_cache(None)
def _mochi(st, blink):
    from cozy import mochi
    m = mochi(st, blink); return m.resize((150, int(150 * m.height / m.width)), Image.LANCZOS)
