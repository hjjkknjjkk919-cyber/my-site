"""Стиль «формула конкурента»: чёрный фон, неоновые шарики со свечением, слева номер + вопрос с красным словом
и счётчик BALLS: N, тонкое белое кольцо. Мемы с интернет-звуками — в начале ролика и на развязках."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from engine import W, H, CX, CY, R0

NEON = [(255, 70, 70), (60, 230, 120), (255, 215, 40), (50, 160, 255), (180, 90, 255), (255, 140, 40)]
F_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
RED, WHITE = (255, 59, 59), (245, 245, 245)
GRAY = (245, 245, 245)
ACCENT = (255, 140, 170)   # ключевое слово и цифры — в цвет обводки симуляции (ставит build_long)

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
    "bricks":      [["Every brick it"], [("BREAKS", 1), " becomes"], ["a new ball."]],
    "redline":     [["Every ball that"], ["crosses the ", ("LINE", 1)], ["doubles."]],
    "shooter":     [["Every collision"], ["makes the cannon"], [("FIRE", 1), " again."]],
    "growtouch":   [["Every circle ", ("GROWS", 1)], ["until it touches"], ["another."]],
    "clone":       [["Every bounce"], [("CLONES", 1), " the ball."], ["Will they fill"], ["the circle?"]],
    "katana":      [["Every ball the"], [("KATANA", 1), " cuts"], ["splits in 2."]],
    "spiral":      [["Can ", ("x13", 1), " fill"], ["the entire spiral?"]],
    "spinwalls":   [["Every bounce, the"], ["spinning walls"], [("CLOSE IN", 1), "."]],
    "owngravity":  [["Every ball has"], ["its ", ("OWN", 1), " gravity."]],
    "press":       [["Every ball the"], [("PRESS", 1), " squeezes"], ["pops into 2."]],
    "sword":       [["Every cut"], ["makes ", ("2", 1), "."], ["How many"], ["pieces?"]],
    "saber":       [["Every ball the"], [("LASER", 1), " cuts"], ["splits in 2."]],
    "blades3":     [["Every ball the"], ["blades ", ("CRUSH", 1)], ["splits in 3."]],
    "eatgrow":     [["The ball ", ("GROWS", 1)], ["every time it"], ["eats an orb."]],
    "ellipse":     [["Every time they"], ["meet, balls ", ("DOUBLE", 1), "."], ["Will they ", ("ALL", 1)], ["hit the same"], ["point?"]],
}
LABEL = {"candies": "BALLS", "pieces": "PIECES", "layers": "RINGS", "inside": "INSIDE", "threads": "LINES", "% eaten": "CLEARED %",
         "bounces": "BOUNCES", "cm long": "LENGTH", "% painted": "PAINTED %", "crystals": "CRYSTALS", "biggest level": "LEVEL", "slices": "PIECES", "radius px": "BALL RADIUS", "rings left": "RINGS LEFT", "walls broken": "WALLS BROKEN", "sides": "SIDES", "tiles left": "TILES LEFT", "copies": "COPIES", "circles": "CIRCLES", "tiles": "TILES"}


@lru_cache(None)
def sprite(c, dd):
    """Плоский шар как в референсе: сплошной яркий цвет, ровный край без бликов и свечения."""
    dd = max(3, dd); s = 4; N = dd * s; col = np.array(NEON[c % len(NEON)] if c < 6 else (230, 240, 255), float)
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy)
    a = np.clip((1 - rr) * N / 2, 0, 1)
    im = Image.fromarray(np.dstack([np.broadcast_to(col, (N, N, 3)), a * 255]).astype(np.uint8), "RGBA")
    return im.resize((dd, dd), Image.LANCZOS)


def make_bg(num, q):
    bg = Image.new("RGB", (W, H), (4, 4, 6)); d = ImageDraw.Draw(bg, "RGBA")
    f0, f1 = ImageFont.truetype(F_BOLD, 30), ImageFont.truetype(F_BOLD, 52)
    d.text((110, 300), f"{num:02d} —", font=f0, fill=ACCENT)
    y = 345
    for line in q:
        x = 110
        for part in line:
            txt, hl = (part, 0) if isinstance(part, str) else part
            d.text((x, y), txt, font=f1, fill=ACCENT if hl else GRAY); x += d.textlength(txt, font=f1)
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
    d.text((110, y), lab, font=f, fill=GRAY); d.text((110 + d.textlength(lab, font=f), y), num, font=f, fill=ACCENT)


INTRO = [(0.35, "🤔", "1 ball?", "huh", 1.6, "pop"), (2.1, "🗿", "", "vineboom", 1.5, "zoom"), (3.8, "👀", "wait for it...", "dundundun", 1.9, "pop")]
PUNCH = [("💀", "bruh", "bruh"), ("😳", "", "animewow"), ("🗿", "", "vineboom"), ("❓", "how???", "metalpipe"), ("🤯", "", "airhorn"), ("😭", "", "aww")]


def meme_events(num, done_t=None, rng=None):
    """Только три мема в самом начале ролика."""
    return list(INTRO) if num == 1 else []


# ================= скин «s2d»: оформление как у Satisfying 2D Sims + своя фишка — моти-мордочки на шарах =================
SKIN = None                                   # build_long ставит "s2d" из эпизода
KW = {"o": (255, 150, 40), "c": (60, 205, 255), "m": (255, 80, 200), "y": (255, 215, 40), "r": (255, 70, 70), "g": (70, 225, 120), "p": (175, 115, 255)}
RINGS = [(160, 100, 255), (255, 140, 40), (236, 236, 244), (60, 200, 255), (255, 70, 190), (255, 210, 40), (255, 70, 70), (70, 220, 120)]
PAL2 = [(240, 50, 60), (255, 130, 30), (255, 215, 30), (140, 225, 40), (40, 200, 110), (30, 205, 230), (55, 115, 245), (145, 75, 235), (240, 80, 185), (255, 160, 190)]
WM = "Mochiverse Sims"
# строка 1 — правило, строка 2 — вызов (как у образца); ключевые слова цветные
Q2 = {
    "katana":  [["The ", ("KATANA", "c"), " splits every ball"], ["How many until it ", ("BURSTS", "o"), "?"]],
    "clone":   [["Every bounce ", ("CLONES", "m"), " the ball"], ["Can they ", ("FILL", "y"), " the circle?"]],
    "blades3": [["Every ", ("CRUSHED", "r"), " ball becomes 3"], ["How many until it ", ("BURSTS", "y"), "?"]],
    "saber":   [["The ", ("LASER", "r"), " splits every ball"], ["How many until it ", ("BURSTS", "c"), "?"]],
    "press":   [["The ", ("PRESS", "o"), " pops every ball in 2"], ["Can it ", ("FILL", "g"), " the circle?"]],
    "multiply": [["Every bounce ", ("ADDS", "g"), " a ball"], ["Can they ", ("FILL", "y"), " the circle?"]],
    "redline": [["Every ball that crosses the ", ("LINE", "r")], [("DOUBLES", "y"), ". When does it burst?"]],
    "race":    [["4 colors. Every bounce ", ("CLONES", "m")], ["Which color ", ("WINS", "y"), "?"]],
    "split":   [["Every bounce ", ("SPLITS", "c"), " the ball"], ["How many ", ("PIECES", "o"), "?"]],
    "escape":  [["The circle has a ", ("GAP", "c")], ["Can they all ", ("ESCAPE", "o"), "?"]],
    "bricks":  [["Every brick it ", ("BREAKS", "o")], ["becomes a ", ("NEW BALL", "c")]],
    "shooter": [["Every hit makes the cannon ", ("FIRE", "r")], ["How many until it ", ("BURSTS", "y"), "?"]],
    "gravityspin": [["Gravity ", ("ROTATES", "p"), ". Every hit adds a ball"], ["Can they ", ("FILL", "y"), " it?"]],
    "orbit":   [["A ", ("STAR", "y"), " pulls every ball"], ["What ", ("SHAPE", "c"), " will they make?"]],
    "owngravity": [["Every ball has its ", ("OWN", "g"), " gravity"], ["Will they ", ("CLUMP", "m"), "?"]],
}


def _parts(line):
    return [(p, None) if isinstance(p, str) else p for p in line]


def make_bg2(q):
    """Чистый чёрный фон, вопрос в 2 строки по центру левой колонки, серая подпись канала внизу."""
    bg = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(bg, "RGBA")
    fw = ImageFont.truetype(F_BOLD, 26); d.text((CX - d.textlength(WM, font=fw) / 2, 1032), WM, font=fw, fill=(70, 70, 76))
    if q and not isinstance(q[0][0], tuple) and len(q) > 2:        # старый вопрос в 4 строки — склеить в 2
        flat = [p for line in q for p in _parts(line)]; half = (len(flat) + 1) // 2; q = [flat[:half], flat[half:]]
    size = 34
    while size > 18:
        f = ImageFont.truetype(F_BOLD, size)
        if max(sum(d.textlength(t, font=f) for t, _ in _parts(l)) for l in q) <= 440: break
        size -= 1
    lh = int(size * 1.3); xc = (CX - R0) / 2; y = CY - lh * len(q) / 2
    for line in q:
        ps = _parts(line); x = xc - sum(d.textlength(t, font=f) for t, _ in ps) / 2
        for t, k in ps:
            d.text((x, y), t, font=f, fill=KW.get(k, KW["o"]) if k else (245, 245, 245)); x += d.textlength(t, font=f)
        y += lh
    return bg


def draw_hud2(d, val, label):
    num = f"{val:,}" if isinstance(val, (int, np.integer)) else str(val)
    s = LABEL.get(label, label.upper()).title() + ": " + num; f = ImageFont.truetype(F_BOLD, 40)
    x = (CX + R0 + W) / 2 - d.textlength(s, font=f) / 2
    d.text((x, CY - 24), s, font=f, fill=(245, 245, 245), stroke_width=4, stroke_fill=(0, 0, 0))


@lru_cache(None)
def sprite2(ci, dd):
    """Моти-шарик: плоский яркий цвет, мягкий тёмный край и мордочка (глазки, у крупных — улыбка)."""
    dd = max(4, dd); s = 6; N = dd * s; col = np.array(PAL2[ci % len(PAL2)], float)
    yy, xx = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1; rr = np.sqrt(xx * xx + yy * yy)
    a = np.clip((1 - rr) * N / 2, 0, 1)
    rgb = col * (1 - 0.18 * np.clip((rr - 0.78) / 0.22, 0, 1))[..., None]           # чуть темнее по краю — объём без бликов
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
    er = max(0.062 * N, 0.75 * s); ey = N * 0.5; ink = (28, 18, 30, 255)
    for sx in (-1, 1):
        ex = N / 2 + sx * N * 0.2; d.ellipse((ex - er, ey - er, ex + er, ey + er), fill=ink)
        if dd >= 18: bx = N / 2 + sx * N * 0.3; d.ellipse((bx - N * .07, N * .6 - N * .035, bx + N * .07, N * .6 + N * .035), fill=(255, 120, 150, 110))
    if dd >= 14:
        w_ = N * 0.07; cy_ = N * 0.55; d.arc((N / 2 - w_, cy_ - w_, N / 2 + w_, cy_ + w_), 25, 155, fill=ink, width=max(2, int(N * 0.03)))
    return im.resize((dd, dd), Image.LANCZOS)


_HASH = np.random.default_rng(11).integers(0, 10 ** 6, 1 << 16)


def draw_balls2(im, w, by_rule=False):
    for i, ((x, y), r, c) in enumerate(zip(w.p, w.r, w.col)):
        if not (-20 < x < W + 20 and -20 < y < H + 20): continue
        ci = int(c) if by_rule else int(_HASH[i & 0xFFFF]); s = sprite2(ci % len(PAL2), int(2 * r + 1))
        im.paste(s, (int(x - r), int(y - r)), s)
