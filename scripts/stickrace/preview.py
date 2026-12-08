"""Render a few stills of a storyboard and pack them into one light contact sheet (JPEG ~75%, <=1200 px wide).
usage: python3 preview.py v1_iq out.jpg 0.5,5.2,13.7 [cols]"""
import importlib
import os
import sys
import tempfile

from PIL import Image

import engine

mod = importlib.import_module(sys.argv[1])
out = sys.argv[2]
times = [float(x) for x in sys.argv[3].split(',')]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 2
scene = mod.SCENE()
frames = sorted({min(scene.N - 1, int(round(t * engine.FPS))) for t in times})
tmp = tempfile.mkdtemp(dir=os.environ.get('SCRATCH', '/tmp'))
engine.render(scene, None, stills=set(frames), still_dir=tmp)
tw = 1200 // cols
th = int(tw * 1080 / 1920)
rows = (len(frames) + cols - 1) // cols
sheet = Image.new('RGB', (tw * cols, th * rows), (40, 40, 40))
for i, f in enumerate(frames):
    im = Image.open(os.path.join(tmp, f'{scene.name}_{f:05d}.png')).convert('RGB').resize((tw - 4, th - 4), Image.LANCZOS)
    sheet.paste(im, ((i % cols) * tw + 2, (i // cols) * th + 2))
sheet.save(out, quality=75)
print('frames', frames, '->', out)
