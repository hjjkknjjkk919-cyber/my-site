# contact sheet: python3 sheet.py <prefix> <out.jpg> t1,t2,... (6 per row, 200 px wide tiles, JPEG q75)
import sys
from PIL import Image, ImageDraw
pre, out, T = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
w, h = 200, 356; rows = (len(T) + 5) // 6
im = Image.new('RGB', (w * 6, h * rows))
for k, t in enumerate(T):
    a = Image.open(f'{pre}_{float(t):g}.png').convert('RGB').resize((w, h)); d = ImageDraw.Draw(a)
    d.rectangle([0, 0, 40, 16], fill=(0, 0, 0)); d.text((4, 3), t, fill=(255, 255, 0)); im.paste(a, ((k % 6) * w, (k // 6) * h))
im.save(out, quality=75)
