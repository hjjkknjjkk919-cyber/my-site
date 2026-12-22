"""s2d02 №10 — Climb the Fallen (закат у моря, девочка с фонариком). Сюжет: РОДИТЕЛИ ПОДСТАВЛЯЮТ СПИНЫ.
Круг из священного каната, наверху — ворота-тории, из них бьёт солнечный луч. Шар падает → засыпает и становится
ступенькой, а из неё выпрыгивают 2 новых. Ступеньки красятся слоями заката (низ — сливовый, верх — золотой).
Пара не засыпает никогда: прыгает по спящим всё выше, пока не выпрыгнет в ворота. Свой счётчик — все шары.
Хук: «башня» (он → ему на голову она → ей на голову малыш, тянутся к лучу) → рассыпались → игра.
Финал: ворота закрылись, пара встала на канат, дети запрыгнули им на головы и достали до колокольчика.
Запуск: python3 s2d02_climb.py render [out.mp4] [fps] [t_from]  |  python3 s2d02_climb.py probe"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
import autocam
import s2d02_base as B
from s2d02_base import BaseSim, sparkle
from mochi_style import W, H, CX, CY, R0, smooth, draw_heart, jelly_mochi, mochi, ring_layer

G = 1000.0
RW = float(R0 - 8)                                          # внутренний радиус стенки
GAPA = 0.36                                                 # ширина ворот наверху, рад
RP = 14.0                                                   # радиус пары в физике (крупнее шаров — стоит НА ступеньках)
TOP_Y = CY - R0 - 9.0                                       # верх каната
STAND = (float(CX), TOP_Y - 15.0)                           # где пара стоит в финале (центр)
STRATA = [(84, 44, 110), (112, 48, 124), (146, 52, 128), (180, 58, 118), (208, 68, 100), (228, 84, 82),
          (240, 106, 68), (247, 130, 60), (251, 154, 58), (254, 178, 66), (255, 200, 84), (255, 220, 112)]
AWAKE = [(70, 214, 214), (92, 170, 255), (150, 232, 150), (190, 160, 255)]      # бодрые — холодные: видно, кто ещё прыгает
SPEC = dict(tag="#10", q=[["Can they"], [("CLIMB OUT?", True)]], rule=[["Every ", ("FALLEN", True), " ball"], ["becomes a step"]],
            k=10, pal="sunset", next_words=["PENDULUM", "CRANE"], next_pal="sunset", kiss=False, wseed=23, snd="kalimba", hook="tower",
            ring="none", meet=STAND, dim_col=(52, 10, 52))
HOOK_C = (960.0, 770.0); HOOK_Z = 1.8                       # начало хука — башня крупно, потом отъезд: «вон ворота»
CAM_BOX = (CX - R0 - 10, CY + 60, CX + R0 + 10, CY + R0 + 14); CAM_Z = 1.3
HZ0, HC0 = autocam.hook_safe(HOOK_Z, HOOK_C)


def hook_cam(hv):
    """1) башня крупно; 2) на 1.2 отъезд — видно луч и ворота; дальше ведёт камера по шарам."""
    k = smooth((hv - 1.18) / 0.34); return HZ0 + (1.0 - HZ0) * k, HC0 * (1 - k) + np.array([CX, CY], float) * k


def glass_edit(glass):
    """Стекло не перечёркивает ворота: в проёме блик и кромка стёрты."""
    a = np.asarray(glass.shine).copy(); yy, xx = np.mgrid[0:H, 0:W]; an = np.abs(np.arctan2(xx - CX, CY - yy)); rr = np.hypot(xx - CX, yy - CY)
    k = np.clip((an - GAPA / 2 + 0.03) / 0.05, 0, 1); a[..., 3] = (a[..., 3] * np.where(rr > R0 - 26, k, 1)).astype(np.uint8); glass.shine = Image.fromarray(a)


TOOL_UNDER = True


class Sim(BaseSim):
    R = 8.0; TARGET = 2000; SCREEN = False; T_FULL_C = 19.0; PULL = 0.0
    PAL = STRATA + AWAKE
    def __init__(self):
        super().__init__(seed=int(__import__("os").environ.get("SEED", 5)))
        w = self.w; k = 2; w.v[:2] = [[-60, -430], [60, -470]]; w.p[:, 1] = CY + RW - RP
        self.hops = np.zeros(k, int); self.tired = np.zeros(k); self.credit = [(CX, CY + RW - self.R)] * 12
        self.out = [None, None]; self.n_done = None; self.tree = None; self.wake = []; self.t_out = None
    @property
    def n(self): return self.n_done if self.n_done is not None else len(self.w.p)
    def n_des(self, t):
        x = t / self.T_FULL_C
        if x > 1: return self.TARGET * (1 + 0.22 * (x - 1) * self.T_FULL_C)
        return 2 * (self.TARGET / 2) ** (max(0.0, x) ** 0.42)                # площадь растёт почти ровно: гора видна с первых секунд
    # --- физика: спящие неподвижны, бодрые прыгают по ним ---
    def _born(self, k):
        rg = self.rng; w = self.w; S = w.p[w.static]
        for _ in range(k):
            x, y = self.credit.pop(int(rg.integers(max(0, len(self.credit) - 60), len(self.credit))))
            xs = CX + rg.uniform(-1, 1, 4) * math.sqrt(max(900.0, RW ** 2 - (y - CY) ** 2)) * 0.94      # летят туда, где ниже
            if len(S): tops = [S[np.abs(S[:, 0] - q) < 14, 1].min(initial=CY + RW) for q in xs]; xt = xs[int(np.argmax(tops))]
            else: xt = xs[0]
            vy = rg.uniform(380, 560); room = y - (CY - RW) - 30; vy = min(vy, math.sqrt(2 * G * max(20.0, room)))
            self._add([[x, y - 2.05 * self.R]], [[(xt - x) / (2 * vy / G), -vy]], int(rg.integers(len(STRATA), len(self.PAL))))
            self.hops = np.r_[self.hops, 1 if len(w.p) > 500 else int(rg.integers(1, 3)) - 1]; self.tired = np.r_[self.tired, 0.0]
            self.cut_t[-1] = self.vt
    def step(self, dt):
        w = self.w; rg = self.rng; A = np.where(~w.static)[0]
        A = A[[not (i < 2 and self.out[i] is not None) for i in A]] if len(A) else A
        if not len(A): return
        rb = np.where(A < 2, RP, self.R); P = w.p[A]; V = w.v[A].copy(); V[:, 1] += G * dt; P = P + V * dt
        up = np.zeros(len(A), bool); sl = up.copy(); sr = up.copy(); touch = up.copy(); S = self.tree.data if self.tree is not None else None
        for _ in range(3):
            if S is not None:
                kk = min(6, len(S)); _, J = self.tree.query(P, k=kk, distance_upper_bound=self.R + RP); J = J.reshape(len(A), kk)
                for c in range(kk):
                    m = J[:, c] < len(S)
                    if not m.any(): break
                    i = np.where(m)[0]; d = P[i] - S[J[i, c]]; ds = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6); lim = self.R + rb[i]
                    q = ds < lim
                    if not q.any(): continue
                    i, nn, ds, lim = i[q], d[q] / ds[q][:, None], ds[q], lim[q]; P[i] += nn * (lim - ds)[:, None]; self._con(i, nn, V, up, sl, sr, touch)
            rel = P - [CX, CY]; ds = np.maximum(np.hypot(rel[:, 0], rel[:, 1]), 1e-6)
            gate = (A < 2) & (np.abs(rel[:, 0]) < RW * GAPA / 2) & (rel[:, 1] < 0)                            # ворота — только для пары
            i = np.where((ds > RW - rb) & ~gate)[0]
            if len(i): nn = -rel[i] / ds[i][:, None]; P[i] = [CX, CY] - nn * (RW - rb[i])[:, None]; self._con(i, nn, V, up, sl, sr, touch)
        pair = A < 2; hp = self.hops[A]
        j = np.where(up & ~pair & (hp > 0))[0]                                  # ещё есть силы: короткий прыжок
        if len(j): V[j] = np.c_[rg.uniform(-150, 150, len(j)), -rg.uniform(260, 400, len(j))]; self.hops[A[j]] -= 1
        for q in np.where(pair & up)[0]: self._pair_jump(q, int(A[q]), P, V)
        tj = ~pair & (hp <= 0) & touch; V[tj] *= max(0.0, 1 - 4 * dt)            # устал: скатывается в ямку и засыпает
        self.tired[A[tj]] += dt; slow = np.hypot(V[:, 0], V[:, 1]) < 30
        fr = tj & ((sl & sr) | (slow & (self.tired[A] > 0.10)) | (self.tired[A] > 1.4)) & (P[:, 1] > CY - RW + 34)
        w.p[A] = P; w.v[A] = V
        for q in (0, 1):
            if self.out[q] is None and w.p[q, 1] < TOP_Y - 14 and w.v[q, 1] >= 0: self._landed(q)
        f = A[fr]
        if len(f):
            w.static[f] = True; w.v[f] = 0; h = (CY + RW - w.p[f, 1]) / (2 * RW)
            w.col[f] = np.clip((h * 13.5 + rg.uniform(-0.45, 0.45, len(f))).astype(int), 0, len(STRATA) - 1)
            self.tree = cKDTree(w.p[w.static]); hm = float(h.mean())
            if self.t_done is None:
                for a in f: self.credit += [(float(w.p[a, 0]), float(w.p[a, 1]))] * 2
                self.wake += [(self.vt, float(w.p[a, 0]), float(w.p[a, 1])) for a in f[:8]]; self.wake = self.wake[-80:]
                self.ev9.append((self.vt, "sleep", float(np.clip((w.p[f, 0].mean() - CX) / RW, -1, 1)), 0.12, hm))
    def _con(self, i, nn, V, up, sl, sr, touch):
        vn = (V[i] * nn).sum(1); g = vn < 0; V[i[g]] -= vn[g][:, None] * nn[g]
        touch[i] = True; s = nn[:, 1] < -0.2; up[i[nn[:, 1] < -0.45]] = True; sl[i[s & (nn[:, 0] > 0)]] = True; sr[i[s & (nn[:, 0] <= 0)]] = True
    def _pair_jump(self, q, i, P, V):
        rg = self.rng; x, y = P[q]; sg = -1 if i == 0 else 1
        if y < CY - RW + 178 and abs(x - CX) < 120:                            # ворота близко — решающий прыжок
            vy = math.sqrt(2 * G * (y - (TOP_Y - 62))); tx = CX + sg * 26; tf = vy / G * 1.0; vx = (tx - x) / tf
        else: vy = rg.uniform(400, 500); tx = CX + sg * rg.uniform(20, 70); vx = np.clip((tx - x) / (2 * vy / G), -230, 230)
        V[q] = [vx, -vy]; self.ev9.append((self.vt, "pairhop", float((x - CX) / RW), 0.1, (CY + RW - y) / (2 * RW)))
    def _landed(self, q):
        self.out[q] = self.vt; self.w.p[q] = [CX + (-26 if q == 0 else 26), STAND[1]]; self.w.v[q] = 0
        self.ev9.append((self.vt, "out", 0.0, 0.1, 1.0))
    def update(self, vt, fps=30):
        self.vt = vt
        if self.t_done is None:
            k = min(len(self.credit), max(0, int(math.ceil(self.n_des(vt) - len(self.w.p)))))
            if k > 0: self._born(k); self.ev9.append((vt, "born", float(self.rng.uniform(-0.5, 0.5)), 0.1, min(1.0, k / 16)))
            if self.out[0] is not None and self.out[1] is not None:
                self.t_done = vt; self.n_done = self.TARGET = len(self.w.p); self.ev9.append((vt, "chime", 0, 0, 0.9))


# ---------------- графика ----------------
@lru_cache(None)
def _sleepy(c, pal):
    """Спящий шар-ступенька: чуть темнее, глазки закрыты."""
    sp = mochi(8, c, pal).copy(); d = ImageDraw.Draw(sp); m = sp.width / 2; e = tuple(int(v * 0.42) for v in pal[c]) + (255,)
    for s in (-1, 1): d.line([(m + s * 3 - 1.6, m), (m + s * 3 + 1.6, m)], fill=e, width=1)
    return sp


def draw_balls(im, sim):
    w = sim.w; p = w.p; pal = tuple(sim.PAL); off = mochi(8, 0, pal).width / 2; st = w.static; d = ImageDraw.Draw(im, "RGBA")
    ok = (p[:, 0] > -20) & (p[:, 0] < W + 20) & (p[:, 1] > -20) & (p[:, 1] < H + 20); ok[:2] = False
    for i in np.where(ok & st)[0]: im.alpha_composite(_sleepy(int(w.col[i]), pal), (int(p[i, 0] - off), int(p[i, 1] - off)))
    for i in np.where(ok & ~st)[0]:
        v = w.v[i]; c = pal[w.col[i]]; age = sim.vt - sim.cut_t[i]
        if age < 0.35: d.line([(p[i, 0] - v[0] * 0.05, p[i, 1] - v[1] * 0.05), tuple(p[i])], fill=c + (int(150 * (1 - age / 0.35)),), width=7)
        im.alpha_composite(mochi(8, int(w.col[i]), pal), (int(p[i, 0] - off), int(p[i, 1] - off)))
    for t0, x, y in sim.wake:                                                 # уснул: мягкая искра — ступенька готова
        a = (sim.vt - t0) / 0.3
        if 0 <= a < 1 and sim.t_done is None: r = 8 + 9 * a; d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 236, 180, int(190 * (1 - a))), width=2)


@lru_cache(None)
def _ring(cut):
    """Канат-симэнава: cut — с воротами наверху; иначе только кусок, который закрывает ворота."""
    im = ring_layer("shimenawa").copy(); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); a = GAPA / 2; L = R0 + 60
    d.polygon([(CX, CY), (CX - L * math.sin(a), CY - L * math.cos(a)), (CX + L * math.sin(a), CY - L * math.cos(a))], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1)); A = np.asarray(im.getchannel("A"), float); M = np.asarray(m, float) / 255
    im.putalpha(Image.fromarray((A * ((1 - M) if cut else M)).astype(np.uint8))); return im


@lru_cache(None)
def _torii():
    K = 2; l = Image.new("RGBA", (W * K, 200 * K), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    def P(*q): return [((CX + x) * K, y * K) for x, y in q]
    R_, D_, L_ = (214, 58, 44, 255), (140, 30, 32, 255), (246, 112, 84, 255)
    for s in (-1, 1):
        d.polygon(P((s * 82, 40), (s * 94, 40), (s * 104, 122), (s * 88, 122)), fill=R_); d.polygon(P((s * 91, 40), (s * 94, 40), (s * 104, 122), (s * 99, 122)), fill=D_)
        d.polygon(P((s * 84, 112), (s * 107, 112), (s * 108, 126), (s * 84, 126)), fill=(44, 30, 44, 255))
    d.polygon(P((-100, 52), (100, 52), (100, 62), (-100, 62)), fill=R_); d.polygon(P((-100, 60), (100, 60), (100, 63), (-100, 63)), fill=D_)
    top = [(x, 24 - 9 * (abs(x) / 128) ** 2.2) for x in np.linspace(-128, 128, 33)]
    d.polygon(P(*top, *[(x * 0.97, y + 15) for x, y in top[::-1]]), fill=R_); d.polygon(P(*[(x, y - 6) for x, y in top], *top[::-1]), fill=(48, 34, 52, 255))
    d.line(P(*[(x, y + 3) for x, y in top]), fill=L_, width=2 * K)
    return l.resize((W, 200), Image.LANCZOS)


@lru_cache(None)
def _beam():
    """Солнечный луч из ворот до дна круга — тёплый, мягкий, обрезан кругом."""
    l = Image.new("L", (W, H), 0); d = ImageDraw.Draw(l); y0, y1 = CY - R0, CY + R0
    for k, a in ((1.0, 70), (0.62, 60), (0.3, 50)):
        t = Image.new("L", (W, H), 0); ImageDraw.Draw(t).polygon([(CX - 74 * k, y0), (CX + 74 * k, y0), (CX + 230 * k, y1), (CX - 230 * k, y1)], fill=a)
        l = Image.fromarray(np.clip(np.asarray(l, int) + np.asarray(t, int), 0, 255).astype(np.uint8))
    fade = np.clip(1.15 - (np.arange(H) - y0) / (y1 - y0), 0.25, 1)[:, None]; yy, xx = np.mgrid[0:H, 0:W]
    A = np.asarray(l.filter(ImageFilter.GaussianBlur(14)), float) * fade * (np.hypot(xx - CX, yy - CY) < RW)
    return Image.merge("RGBA", [Image.new("L", (W, H), v) for v in (255, 222, 140)] + [Image.fromarray(A.astype(np.uint8))])


def _fade(l, a): 
    if a >= 0.999: return l
    l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * a))); return l


def _bell(im, sw, a=1.0):
    d = ImageDraw.Draw(im, "RGBA"); x, y = CX + 6 * math.sin(sw), 63; c = (255, 210, 84, int(255 * a)); o = (150, 96, 30, int(255 * a))
    d.line([(CX, 62), (x, y + 4)], fill=(200, 36, 48, int(255 * a)), width=2); d.ellipse((x - 7, y + 2, x + 7, y + 16), fill=c, outline=o); d.line([(x - 5, y + 11), (x + 5, y + 11)], fill=o, width=1)


def draw_tool(im, sim, alpha, hook_hv):
    if alpha <= 0: return
    vt = B.hv2vt(hook_hv) if hook_hv is not None else sim.vt + B.T0
    k = 0.45 + 0.55 * smooth((hook_hv - 1.25) / 0.3) if hook_hv is not None else 1.0       # луч вспыхивает: «нам туда!»
    top = 0.0 if hook_hv is not None else max(0.0, (CY + RW - sim.w.p[:2, 1].min()) / (2 * RW))
    cl = 0.0 if sim.t_done is None else smooth((sim.vt - sim.t_done) / 0.35) if sim.vt > sim.t_done else 0.0
    if hook_hv is None and sim.t_done is not None: cl = 1.0 if alpha < 1 else max(cl, smooth(getattr(sim, "_cl", 0.0))); sim._cl = min(1.0, getattr(sim, "_cl", 0.0) + 0.1)
    im.alpha_composite(_fade(_beam(), alpha * k * (0.72 + 0.12 * math.sin(vt * 2.2) + 0.16 * top) * (1 - 0.6 * cl)))
    im.alpha_composite(_fade(_ring(True), alpha))
    if cl > 0: im.alpha_composite(_fade(_ring(False), alpha * cl))
    im.alpha_composite(_fade(_torii(), alpha))
    if sim.t_done is None: _bell(im, math.sin(vt * 2.0) * 0.5, alpha)
    if k > 0.9 and alpha >= 1:
        d = ImageDraw.Draw(im, "RGBA")
        for j in range(9):                                                    # пылинки плывут вверх по лучу — к воротам
            q = (vt * 0.16 + j * 0.371) % 1; y = CY + R0 - 2 * R0 * q; x = CX + math.sin(j * 2.4 + vt * 0.7) * (70 + 120 * (1 - q)) * 0.8
            sparkle(d, x, y, 3 + 2 * (j % 3), 190 * math.sin(math.pi * q), (255, 240, 190))


def _kid(im, x, y, r, face="happy", s=0.0, acc=""):
    sp, ax, ay = jelly_mochi(max(7, int(round(r))), s, face, 0, acc, rnd=True); im.alpha_composite(sp, (int(x - ax), int(y - ay)))


def hook_prop(im, hv, poses):
    """Малыш в хуке: вершина башни, потом сидит между родителями и смотрит на луч."""
    import hook_moves as HM
    th = HM.LAST.get("third")
    if th is not None and hv < 1.24: _kid(im, th["x"], th["y"], th["r"], th["face"], th["s"]); return
    a = 1 - smooth((hv - 1.95) / 0.25)
    if a <= 0.15 or len(poses) < 2: return
    _kid(im, (poses[0][0] + poses[1][0]) / 2, max(poses[0][1], poses[1][1]) + 2, poses[0][2] * 0.58 * (0.4 + 0.6 * a), "joy" if hv > 1.62 else "shock" if hv > 1.3 else "happy", 0.16 * math.sin(hv * 14) if hv > 1.62 else 0.0)


def story(im, sim, fin, h):
    """Двое детей выпрыгивают следом, запрыгивают родителям на головы и достают до колокольчика."""
    if getattr(fin, "last", None) is None or fin.meet is None: return
    d = ImageDraw.Draw(im, "RGBA"); rk = 10; drop = 0.5 * 2100 * max(0.0, h - B.HOLD - 0.1) ** 2 if h > B.HOLD else 0.0
    order = sorted(range(2), key=lambda j: fin.last[j][0]); ring = smooth((h - 1.95) / 0.1) * math.exp(-max(0.0, h - 2.0) * 1.2)
    if h <= B.HOLD: _bell(im, math.sin(h * 24) * 1.5 * ring + 0.2 * math.sin(h * 2))
    for j, (t0, acc) in enumerate(((1.35, ""), (1.5, "bow"))):                 # сын и дочка
        q = fin.last[order[j]]; k = min(1.0, max(0.0, (h - t0) / 0.42))
        if h < t0: continue
        hx, hy = q[0], q[1] - fin.r * 0.86; sx = q[0] + (-70 if j == 0 else 70)
        x = sx + (hx - sx) * k; y = (STAND[1] + 14) + (hy - STAND[1] - 14) * k - 46 * 4 * k * (1 - k) * (1 if k < 1 else 0)
        hop = 7 * abs(math.sin((h - 1.92) * 9)) * (1 - smooth((h - 2.3) / 0.3)) if h > 1.92 else 0.0
        _kid(im, x, y - hop if h <= B.HOLD else hy, rk, "joy" if h > 1.9 else "happy", 0.2 * math.exp(-(h - t0 - 0.42) * 6) if k >= 1 else -0.12, acc)
    if 1.95 < h < B.HOLD:
        q = min(1.0, (h - 1.95) / 0.55)
        for m in range(8): a = m * math.pi / 4; rr = 12 + 34 * q; sparkle(d, CX + rr * math.cos(a), 72 + rr * math.sin(a), 5, 220 * (1 - q), (255, 236, 150))


HOOK_EVENTS = [(1.3, "chime", 0, 0.2, 0.8), (1.62, "whoosh", 0, 0.2, 0.6), (2.2, "tynk", 0, 0.2, 2)]


def story_events(th0):
    return [(th0 + 0.05, "chime", 0, 0.2, 1.0), (th0 + 1.35, "whoosh", -0.3, 0.2, 0.4), (th0 + 1.5, "whoosh", 0.3, 0.2, 0.4), (th0 + 1.77, "tynk", -0.1, 0.1, 1),
            (th0 + 1.92, "tynk", 0.1, 0.1, 2), (th0 + 1.97, "chime", 0, 0.1, 1.0), (th0 + 2.3, "tynk", 0, 0.1, 3)]


def sound(kind, t, x, z, p):
    if kind == "sleep": return [(t, "hit", x, z, p)]                          # чем выше ступенька — тем выше нота: мелодия карабкается
    if kind == "born": return [(t, "pop", x, z, 0.3 + 0.5 * p)]
    if kind == "pairhop": return [(t, "tynk", x, z, int(3 * p))]
    if kind == "out": return [(t, "whoosh", x, z, 0.8), (t + 0.05, "chime", x, z, 0.8)]
    return [(t, kind, x, z, p)]


if __name__ == "__main__":
    import sys; B.main(sys.modules[__name__], "out/s2d02/m10_climb.mp4")
