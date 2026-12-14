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
    "saber":       [["Every ball the"], [("LIGHTSABER", 1)], ["cuts splits in 2."]],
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
