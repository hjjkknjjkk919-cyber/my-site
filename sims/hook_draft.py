"""Знакомый формат и наши герои, новая интрига: шесть грубых коллажей из готовых обложек. python3 hook_draft.py -> out/next/plan_hook.jpg"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)) + '/'; O = H + 'out/'
def half(p, i): return Image.open(O + p).convert('RGB').crop((960 * i, 0, 960 * i + 960, 1080))
ML, MR = half('s2d04/cover_v2.jpg', 0), half('s2d04/cover_v2.jpg', 1); SR = half('s2d03/cover_shark_v4.jpg', 1); AL, AR = half('s2d07/cover_angler_v6.jpg', 0), half('s2d07/cover_angler_v6.jpg', 1)
F = lambda s, b='LuckiestGuy': ImageFont.truetype(FONT if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', s)
import glob; FONT = (glob.glob(H + '**/LuckiestGuy*.ttf', recursive=True) + glob.glob('/home/user/my-site/**/LuckiestGuy*.ttf', recursive=True))[0]
Y, W = '#ffd92e', '#fff'; rg = random.Random(3); C = (480, 617)
def cap(m, t, c=W):
    d = ImageDraw.Draw(m); d.rectangle((0, 0, 960, 152), fill='#000'); s = 130
    while d.textlength(t, font=F(s)) > 900: s -= 4
    d.text((480, 85), t, font=F(s), fill=c, anchor='mm', stroke_width=5, stroke_fill='#000'); return m
def ball(d, x, y, r, c='#ff7a30'): d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline='#000', width=3); d.ellipse((x - r * .5, y - r * .6, x - r * .05, y - r * .15), fill='#fff')
def rain(y): k = max(0, min(1, y)) * .8; return tuple(int(255 * max(0, min(1, abs((k * 6 + o) % 6 - 3) - 1))) for o in (0, 4, 2))
def eyes(m, shut): 
    d = ImageDraw.Draw(m)
    for x in (282, 670):
        if shut: d.ellipse((x - 72, 172, x + 72, 316), fill='#7a35d8', outline='#2b0d57', width=8); d.arc((x - 50, 200, x + 50, 285), 20, 160, fill='#2b0d57', width=12)
def toothless(m):
    d = ImageDraw.Draw(m); r = 352; d.ellipse((C[0] - r, C[1] - r, C[0] + r, C[1] + r), fill='#16040c')
    for i in range(40): x = C[0] + rg.uniform(-190, 190); y = C[1] + 325 - abs(x - C[0]) ** 2 / 420 - rg.uniform(0, 80); t = rg.uniform(0, 6); d.polygon([(x + 48 * math.cos(t), y + 48 * math.sin(t)), (x + 17 * math.cos(t + 1.9), y + 17 * math.sin(t + 1.9)), (x + 17 * math.cos(t - 1.9), y + 17 * math.sin(t - 1.9))], fill='#f4f4fa', outline='#222')
    ball(d, C[0], C[1] - 60, 48); return m
def p1(): return cap(ML.copy(), '28 TEETH'), cap(toothless(ML.copy()), '0 TEETH', Y)
def p2():
    b = ML.copy(); d = ImageDraw.Draw(b); r = 352; k = AR.crop((0, 380, 760, 1080)).resize((390, 360)); g = k.convert('L').point(lambda v: 255)
    a = AL.crop((0, 540, 440, 1000)).resize((420, 440)); q = Image.new('L', a.size, 0); ImageDraw.Draw(q).ellipse((-60, 20, 440, 430), fill=255); b.paste(a, (270, 420), q)
    return cap(AL.copy(), 'EATS 1 BALL'), cap(b, 'EATS HIM', Y)
def p3():
    a = ML.copy(); eyes(a, True); d = ImageDraw.Draw(a); [d.text((760 + i * 45, 300 - i * 50), 'Z', font=F(60 + i * 20), fill=W) for i in range(3)]
    return cap(a, '0 BOUNCES'), cap(ML.copy(), 'IT WOKE UP', Y)
def p4(): return cap(SR.copy(), 'SHARK'), cap(MR.copy(), 'MONSTER', Y)
def p5():
    b = Image.new('RGB', (960, 1080)); d = ImageDraw.Draw(b); r = 440; d.arc((40, 177, 920, 1057), -20, 200, fill=W, width=9)
    for t in (-28, -52, 208, 232): x, y = C[0] + 470 * math.cos(math.radians(t)), C[1] + 450 * math.sin(math.radians(t)); d.line((x - 40, y - 30, x + 40, y + 30), fill=W, width=9)
    for j in range(36):
        for i in range(34):
            x, y = i * 29 + (j % 2) * 14.5, 1060 - j * 25.5
            if math.hypot(x - C[0], y - C[1]) < 425 or (y < 420 and rg.random() < .8 - (420 - y) / 520): ball(d, x, y, 13.5, rain((y - 150) / 900))
    return cap(AL.copy().crop((0, 0, 960, 1080)) if 0 else cap_ball(), '1 BALL'), cap(b, 'TOO MANY', Y)
def cap_ball(): a = Image.new('RGB', (960, 1080)); d = ImageDraw.Draw(a); d.ellipse((40, 177, 920, 1057), outline=W, width=9); ball(d, 480, 560, 48); return a
def p6():
    b = MR.copy(); d = ImageDraw.Draw(b); r = 60; ball(d, 480, 235, 46); d.ellipse((400, 155, 560, 315), outline='#ff2b2b', width=10); return cap(ML.copy(), '1 BALL'), cap(b, '1 DID NOT FIT', Y)
T = [(p1, 'Шары выбивают монстру зубы'), (p2, 'Рыба ест шары, монстр съест рыбу'), (p3, 'Не разбуди монстра'), (p4, 'Кто съест больше: акула или монстр'), (p5, 'Круг не выдержал и лопнул'), (p6, 'Один шар не влез. Что с ним будет?')]
S = Image.new('RGB', (1200, 1230), '#1b1b1b'); D = ImageDraw.Draw(S)
for n, (f, t) in enumerate(T):
    x, y = n % 2 * 600 + 8, n // 2 * 410 + 6; a, b = f(); m = Image.new('RGB', (1920, 1080)); m.paste(a, (0, 0)); m.paste(b, (960, 0)); ImageDraw.Draw(m).line((960, 0, 960, 1080), fill=W, width=10)
    S.paste(m.resize((584, 328), Image.LANCZOS), (x, y + 34)); D.text((x, y), str(n + 1), font=F(34), fill=Y); D.text((x + 34, y + 4), t, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20), fill=W)
S.save(O + 'next/plan_hook.jpg', quality=80)
