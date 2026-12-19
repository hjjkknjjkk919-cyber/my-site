"""«Liquid Glass» для любой круглой арены: фон внутри круга преломляется к краю (линза),
по кромке лёгкая радужная дисперсия, сверху блики-кромки и мягкий блик-полумесяц.
g = LiquidGlass(cx, cy, R, W, H); g.refract(im) — до шариков; im.alpha_composite(g.shine) — поверх."""
import math
import numpy as np
from PIL import Image


class LiquidGlass:
    def __init__(self, cx, cy, R, W, H, strength=0.2, disp=0.007, light=-2.3):
        self.W, self.H = W, H
        x0, y0, x1, y1 = int(cx - R), int(cy - R), int(cx + R) + 1, int(cy + R) + 1
        self.box = (x0, y0, x1, y1)
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
        dx, dy = xx - cx, yy - cy; rho = np.hypot(dx, dy); r = rho / R
        self.mask = r < 1.0
        self.maps = []
        for k in (-1, 0, 1):                                              # R, G, B — чуть разная «сила» линзы = радужная кайма
            a = strength + k * disp
            f = 1 - a * np.clip(r, 0, 1) ** 3.2                            # центр почти без искажений, край тянет к центру
            sx = np.clip(cx + dx * f, 0, W - 1).astype(np.int32); sy = np.clip(cy + dy * f, 0, H - 1).astype(np.int32)
            self.maps.append((sy[self.mask], sx[self.mask]))
        # блики: тонкая яркая кромка (сильнее со стороны света и напротив), мягкий полумесяц, лёгкий «иней»
        th = np.arctan2(dy, dx); edge = R - rho
        lit = 0.25 + 0.75 * np.maximum(np.cos(th - light), 0) ** 2 + 0.55 * np.maximum(np.cos(th - light - math.pi), 0) ** 3
        rim = np.exp(-((edge - 3.0) ** 2) / 5.0) * lit * 215
        rim2 = np.exp(-((edge - 13.0) ** 2) / 40.0) * lit * 32
        cres = np.exp(-((edge - 34.0) ** 2) / 260.0) * np.maximum(np.cos(th - light), 0) ** 6 * 75
        frost = np.where(self.mask, 5 + 12 * np.clip(r, 0, 1) ** 8, 0)
        a = np.where(rho < R + 2, rim + rim2 + cres + frost, 0)
        sh = np.zeros((H, W, 4), np.uint8); sub = sh[y0:y1, x0:x1]
        sub[..., 0] = 255; sub[..., 1] = 252; sub[..., 2] = 248; sub[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
        self.shine = Image.fromarray(sh, "RGBA")

    def refract(self, im):
        """Преломление того, что уже нарисовано (фон) внутри круга. im — RGBA, меняется на месте."""
        x0, y0, x1, y1 = self.box
        src = np.asarray(im); out = src[y0:y1, x0:x1].copy()
        for ch, (sy, sx) in enumerate(self.maps):
            v = out[..., ch]; v[self.mask] = src[sy, sx, ch]
        im.paste(Image.fromarray(out, "RGBA"), (x0, y0))
