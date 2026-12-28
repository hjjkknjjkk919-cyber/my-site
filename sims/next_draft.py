"""Черновики-обложки следующего ролика: везде считается что-то своё (не только шары). python3 next_draft.py -> out/next/plan_mix.jpg"""
import math, random, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); A = 2
def F(s, b='DejaVuSans-Bold'): return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{b}.ttf', s * A)
W, Y, G = '#fff', '#ffd92e', '#777'; R = 88
hue = lambda k: tuple(int(255 * max(0, min(1, abs((k * 6 + o) % 6 - 3) - 1))) for o in (0, 4, 2))
S = Image.new('RGB', (1200 * A, 795 * A)); D = ImageDraw.Draw(S)
class P:
    def __init__(s, ox, oy): s.o = (ox, oy); s.m = Image.new('RGB', (190 * A, 190 * A)); s.d = ImageDraw.Draw(s.m)
    def q(s, x, y): return ((95 + x) * A, (95 + y) * A)
    def L(s, p, c=W, w=2): s.d.line([s.q(*a) for a in p], fill=c, width=int(w * A), joint='curve')
    def C(s, x, y, r, c=None, f=None, w=2): a, b = s.q(x, y); s.d.ellipse((a - r * A, b - r * A, a + r * A, b + r * A), outline=c, fill=f, width=int(w * A))
    def G(s, p, c=None, f=None, w=2): s.d.polygon([s.q(*a) for a in p], outline=c, fill=f, width=int(w * A))
    def end(s, ring=True):
        k = Image.new('L', s.m.size, 0)
        if ring: ImageDraw.Draw(k).ellipse((7 * A, 7 * A, 183 * A, 183 * A), fill=255); S.paste(s.m, (s.o[0] * A, s.o[1] * A), k); x, y = s.o; D.ellipse(((x + 7) * A, (y + 7) * A, (x + 183) * A, (y + 183) * A), outline=W, width=2 * A)
        else: S.paste(s.m, (s.o[0] * A, s.o[1] * A))
def poly(n, r, a=0): return [(r * math.cos(a + 2 * math.pi * i / n), r * math.sin(a + 2 * math.pi * i / n)) for i in range(n)]
rg = random.Random(4)
def sticks(p, e):
    if not e: p.L([(-55, 20), (45, -30)], Y, 7); p.C(20, -62, 6, None, W); return
    for i in range(520):
        x, y, t = rg.uniform(-88, 88), rg.uniform(-60, 88), rg.uniform(0, 3.2); p.L([(x, y), (x + 11 * math.cos(t), y + 11 * math.sin(t))], hue((y + 60) / 175), 2.6)
def walls(p, e):
    if not e:
        for k, n in enumerate(range(10, 2, -1)): p.G(poly(n, 86 - k * 9.6, k * .5), hue(k / 8), None, 3)
        p.C(0, 0, 4, None, W); return
    for i in range(80): x, t = rg.uniform(-75, 75), rg.uniform(-.5, .5); y = 80 - abs(rg.gauss(0, 20)); p.L([(x, y), (x + 22 * math.cos(t), y + 22 * math.sin(t))], hue(rg.random()), 3)
    p.C(0, -45, 8, None, W)
def squares(p, e):
    def f(x, y, s, k):
        if k and (rg.random() < .86 or s > 50): s /= 2; [f(x + i * s, y + j * s, s, k - 1) for i in (0, 1) for j in (0, 1)]
        else: p.G([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], '#000', hue(rg.random()), 1)
    if e: f(-88, -88, 176, 4)
    else: p.G([(-70, 88), (-18, 88), (-18, 36), (-70, 36)], None, hue(.6)); p.G(poly(4, 22, .3), None, hue(.05)); p.G([(x + 40, y - 45) for x, y in poly(4, 12, .9)], None, hue(.3))
def bounce(p, e):
    v = [(86 * math.cos(2 * math.pi * k * 49 / 120), 86 * math.sin(2 * math.pi * k * 49 / 120)) for k in range(121 if e else 5)]
    for i in range(len(v) - 1): p.L(v[i:i + 2], hue(i / 120) if e else hue(.5), 1.4 if e else 3)
    if not e: p.C(*v[-1], 7, None, W)
def tiles(p, e):
    for j in range(-9, 10):
        for i in range(-10, 11):
            x, y = i * 10.4 + (j % 2) * 5.2, j * 9; r = math.hypot(x, y)
            eye = min(math.hypot(x + 32, y + 30), math.hypot(x - 32, y + 30)); m = y > 8 and r < 72
            c = '#ffe14a' if eye < 17 else ('#fff' if m and (y < 24 or y > 52) and i % 2 else '#7a1030' if m else '#7a35d8')
            if eye < 7: c = '#000'
            on = e or math.hypot(x - 32, y + 30) < 24
            p.G([(x + a, y + b) for a, b in poly(6, 5.6, math.pi / 6)], None if on else '#333', c if on else None, 1)
def rings(p, e):
    if not e: p.C(-8, 10, 46, hue(.55), None, 6); p.C(40, -52, 6, None, W); return
    q = []
    for _ in range(9000):
        r = rg.choice((30, 22, 15, 11, 8)); x, y = rg.uniform(-86, 86), rg.uniform(-86, 86)
        if math.hypot(x, y) + r < 87 and all(math.hypot(x - u, y - v) > r + w for u, v, w in q): q.append((x, y, r))
    for x, y, r in q:
        for k in range(int(r // 5)): p.C(x, y, r - k * 5, hue(rg.random()), None, 2.6)
T = [("1 STICK", "4,096 STICKS", "Палочки", "каждый удар ломает их все пополам", sticks),
     ("8 WALLS", "0 WALLS", "Комнаты", "от треугольника до 10 углов, шар рушит стены", walls),
     ("3 SQUARES", "1,177 SQUARES", "Квадраты", "сыплются, а тряска укладывает их ровно", squares),
     ("4 BOUNCES", "120 BOUNCES", "Отскоки", "один шар рисует узор, шаров не прибавляется", bounce),
     ("8 %", "100 %", "Плитки", "удар переворачивает плитку, под ними монстр", tiles),
     ("1 RING", "1,340 RINGS", "Кольца", "удар добавляет кольцо, меньшие ложатся в большие", rings)]
for n, (a, b, t, u, f) in enumerate(T):
    x, y = 10 + n % 3 * 400, 8 + n // 3 * 395
    D.rectangle((x * A, y * A, (x + 384) * A, (y + 382) * A), outline='#444', width=A)
    for e in (0, 1):
        p = P(x + 1 + e * 191, y + 90); f(p, e); p.end(); s = 19 if len((a, b)[e]) < 11 else 17
        D.text(((x + 96 + e * 191) * A, (y + 66) * A), (a, b)[e], font=F(s), fill=(W, Y)[e], anchor='mm')
    D.text(((x + 12) * A, (y + 8) * A), str(n + 1), font=F(32), fill=Y); D.line(((x + 192) * A, (y + 50) * A, (x + 192) * A, (y + 290) * A), fill=W, width=2 * A)
    D.text(((x + 192) * A, (y + 325) * A), t, font=F(17), fill=W, anchor='mm'); D.text(((x + 192) * A, (y + 356) * A), u, font=F(14, 'DejaVuSans'), fill='#bbb', anchor='mm')
os.makedirs(H + '/out/next', exist_ok=True); S.resize((1200, 795), Image.LANCZOS).save(H + '/out/next/plan_mix.jpg', quality=85)
