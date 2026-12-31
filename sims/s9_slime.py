"""s2d09 «Слизь и дороги США»: слизевик из Нью-Йорка ищет еду в 50 городах и сам прокладывает между ними линии; в конце поверх ложатся настоящие шоссе для сравнения (в 12 точках от слизи 62 % их длины, у случайной точки суши 45 %, поэтому «совпало» на экране не пишем). Опыт настоящий (Адамацки, 2010: слизевик повторил шоссе США; Теро, 2010: железные дороги Токио), здесь модель Джонса (2010): тысячи частиц идут на запах следа.
Карта: us-atlas (бюро переписи США, общественное достояние), города по широте и долготе.   python3 s9_slime.py sim [зерно] | sheet | render"""
import math
import cv2
import numpy as np
from numba import njit
from s7_jam import albers
from s9_kit import *            # noqa: F401,F403
from s9_kit import FPS, H, HERE, W, MX, WHITE, RED, YELLOW, Fast, Rec, Log, main, segs, poly, io, dot, rings, splat, shine, say

SPEC = dict(tag="s9_slime", idea="слизевик строит сеть дорог между городами; слова пользователя «линии», зрители из США")
Z = 2; X0, Y0, NX, NY = 772, 118, 560, 366; GROW, ROAD, END = 12.8, 13.4, 18.4; MAXN = 15000; YEL = (255, 219, 71)
CITY = dict(NYC=(-74.0, 40.7), Boston=(-71.1, 42.4), DC=(-77.0, 38.9), Pittsburgh=(-80.0, 40.4), Buffalo=(-78.9, 42.9), Cleveland=(-81.7, 41.5), Detroit=(-83.1, 42.3), Cincinnati=(-84.5, 39.1), Indianapolis=(-86.2, 39.8), Chicago=(-87.6, 41.9), Minneapolis=(-93.3, 45.0), DesMoines=(-93.6, 41.6), StLouis=(-90.2, 38.6), KansasCity=(-94.6, 39.1), Omaha=(-95.9, 41.3), Nashville=(-86.8, 36.2), Memphis=(-90.1, 35.1), Atlanta=(-84.4, 33.7), Charlotte=(-80.8, 35.2), Raleigh=(-78.6, 35.8), Savannah=(-81.1, 32.1), Jacksonville=(-81.7, 30.3), Miami=(-80.3, 25.9), Tampa=(-82.4, 28.0), NewOrleans=(-90.1, 30.0), Birmingham=(-86.8, 33.5), Houston=(-95.4, 29.8), Dallas=(-96.8, 32.8), SanAntonio=(-98.5, 29.4), OklahomaCity=(-97.5, 35.5), LittleRock=(-92.3, 34.7), Denver=(-105.0, 39.7), Albuquerque=(-106.7, 35.1), ElPaso=(-106.4, 31.8), Amarillo=(-101.8, 35.2), Phoenix=(-112.1, 33.4), Flagstaff=(-111.6, 35.2), LasVegas=(-115.1, 36.2), SaltLake=(-111.9, 40.8), LosAngeles=(-118.2, 34.1), SanFrancisco=(-122.3, 37.8), Reno=(-119.8, 39.5), Portland=(-122.7, 45.5), Seattle=(-122.3, 47.6), Spokane=(-117.4, 47.7), Boise=(-116.2, 43.6), Billings=(-108.5, 45.8), Fargo=(-96.8, 46.9), SiouxFalls=(-96.7, 43.5), RapidCity=(-103.2, 44.1), Cheyenne=(-104.8, 41.1))
P_ = dict(CITY, Sacramento=(-121.5, 38.6), Medford=(-122.9, 42.3), SanDiego=(-117.1, 32.7), Tucson=(-111.0, 32.2), Mobile=(-88.0, 30.7), Tallahassee=(-84.3, 30.4), Barstow=(-117.0, 34.9), Butte=(-112.5, 46.0), IdahoFalls=(-112.0, 43.5), Pecos=(-103.5, 31.4), Shreveport=(-93.8, 32.5), Jackson=(-90.2, 32.3), Columbia=(-81.0, 34.0), Casper=(-106.3, 42.9), Wichita=(-97.3, 37.7), Duluth=(-92.1, 46.8), Knoxville=(-83.9, 36.0), Greensboro=(-79.8, 36.1), Montgomery=(-86.3, 32.4), Louisville=(-85.8, 38.3), CoveFort=(-112.6, 38.6), GrandJct=(-108.6, 39.1), Columbus=(-83.0, 40.0), Baltimore=(-76.6, 39.3), Toledo=(-83.5, 41.7), Elko=(-115.8, 40.8), Missoula=(-114.0, 46.9), LaCrosse=(-91.2, 43.8), Madison=(-89.4, 43.1), Albany=(-73.8, 42.7), Bismarck=(-100.8, 46.8), Milwaukee=(-87.9, 43.0), Fayetteville=(-78.9, 35.1), Richmond=(-77.4, 37.5), Philadelphia=(-75.2, 40.0), PortlandME=(-70.3, 43.7), Bangor=(-68.8, 44.8))
ROADS = ["Seattle Portland Medford Sacramento LosAngeles SanDiego", "LosAngeles Phoenix Tucson ElPaso SanAntonio Houston NewOrleans Mobile Tallahassee Jacksonville", "SanDiego Barstow LasVegas SaltLake IdahoFalls Butte", "Pecos Dallas Shreveport Jackson Birmingham Atlanta Columbia Fayetteville", "ElPaso Albuquerque Denver Cheyenne Casper Billings", "SanAntonio Dallas OklahomaCity Wichita KansasCity DesMoines Minneapolis Duluth", "Barstow Flagstaff Albuquerque Amarillo OklahomaCity LittleRock Memphis Nashville Knoxville Greensboro Raleigh", "NewOrleans Jackson Memphis StLouis Chicago", "Mobile Montgomery Birmingham Nashville Louisville Indianapolis Chicago", "CoveFort GrandJct Denver KansasCity StLouis Indianapolis Columbus Pittsburgh Baltimore", "Miami Tampa Atlanta Knoxville Cincinnati Toledo Detroit", "SanFrancisco Sacramento Reno Elko SaltLake Cheyenne Omaha DesMoines Chicago Toledo Cleveland NYC", "Portland Boise SaltLake", "Seattle Spokane Missoula Butte Billings RapidCity SiouxFalls LaCrosse Madison Chicago Toledo Cleveland Buffalo Albany Boston", "Billings Bismarck Fargo Minneapolis Madison Milwaukee Chicago Detroit", "Miami Jacksonville Savannah Fayetteville Richmond DC Baltimore Philadelphia NYC Boston PortlandME Bangor"]


def usa():
    z = np.load(HERE / "data" / "usa.npz"); M = z["nation"].astype(float); lo, hi = M.min(0), M.max(0); k = 1094 / (hi - lo)[0]; to = lambda p: (np.asarray(p, float) - (lo + hi) / 2) * k + (MX, Y0 + NY); return to, to(M), [to(z[f"s{i:02d}"]) for i in range(49)]


@njit(cache=True)
def grow(F, mask, cx, cy, seed, per=2, food=20.0, sa=.50, ra=.70, sd=11.0, dep=5.0, keep=.86, die=.006, front=420.0):
    np.random.seed(seed); T = np.zeros((NY, NX)); O = np.zeros((F // 2 + 1, NY, NX), np.uint8); x = np.zeros(MAXN); y = np.zeros(MAXN); a = np.zeros(MAXN); n = 0; m = len(cx); seen = np.full(m, -1.0); SA, SD, RA = sa, sd, ra; foo = np.zeros(m); hits = np.zeros(m)
    for f in range(F):
        for _ in range(per):
            rf = 530.0 * min(1.0, f / front); want = min(MAXN, int(300 + (MAXN - 300) * min(1.0, f / front) ** 1.5)); tr = 0
            while n < want and tr < 4000:                                              # слизь растёт на своём переднем крае
                tr += 1; r = max(3.0, rf - 46 * np.random.random()); w = 6.2832 * np.random.random(); u, v = cx[0] + r * math.cos(w), cy[0] + r * math.sin(w)
                if 1 <= u < NX - 1 and 1 <= v < NY - 1 and mask[int(v), int(u)]: x[n] = u; y[n] = v; a[n] = w + 1.2 * (np.random.random() - .5); n += 1
            for c in range(m): u, v = int(cx[c]), int(cy[c]); T[v - 1:v + 2, u - 1:u + 2] = np.maximum(T[v - 1:v + 2, u - 1:u + 2], food)
            for i in range(n):
                if f > front and np.random.random() < die: c = np.random.randint(m); x[i] = cx[c]; y[i] = cy[c]; a[i] = 6.2832 * np.random.random()      # отросток от еды
                s = np.zeros(3)
                for k in range(3):
                    w = a[i] + (k - 1) * SA; u, v = int(x[i] + SD * math.cos(w)), int(y[i] + SD * math.sin(w)); s[k] = T[v, u] if 0 <= u < NX and 0 <= v < NY and mask[v, u] else -5.0
                if s[1] >= s[0] and s[1] >= s[2]: pass
                elif s[1] < s[0] and s[1] < s[2]: a[i] += RA if np.random.random() < .5 else -RA
                elif s[0] > s[2]: a[i] -= RA
                else: a[i] += RA
                a[i] += .10 * (np.random.random() - .5); u1, v1 = x[i] + 1.15 * math.cos(a[i]), y[i] + 1.15 * math.sin(a[i])
                if 1 <= u1 < NX - 1 and 1 <= v1 < NY - 1 and mask[int(v1), int(u1)]: x[i] = u1; y[i] = v1; T[int(v1), int(u1)] += dep
                else: a[i] = 6.2832 * np.random.random()
            Q = T.copy()
            for v in range(1, NY - 1):
                for u in range(1, NX - 1):
                    if mask[v, u]: T[v, u] = keep * (Q[v, u] * .28 + .09 * (Q[v - 1, u - 1] + Q[v - 1, u] + Q[v - 1, u + 1] + Q[v, u - 1] + Q[v, u + 1] + Q[v + 1, u - 1] + Q[v + 1, u] + Q[v + 1, u + 1]))
                    else: T[v, u] = 0.0
        hits[:] = 0
        for i in range(n):
            for c in range(m):
                if abs(x[i] - cx[c]) < 5 and abs(y[i] - cy[c]) < 5: hits[c] += 1
        for c in range(m):
            if seen[c] < 0 and hits[c] >= 14: seen[c] = f / 60
        if f % 2 == 0:
            for v in range(NY):
                for u in range(NX): O[f // 2, v, u] = min(255.0, 34 * math.sqrt(T[v, u]) * 1.0)
    return O[: (F + 1) // 2], seen, T


def sim(seed=5, **kw):
    to, N_, S = usa(); q = lambda ll: (to(albers(*ll)) - (X0, Y0)) / Z; C = np.array([q(v) for v in CITY.values()]); mask = np.zeros((NY, NX), np.uint8); cv2.fillPoly(mask, [np.round((N_ - (X0, Y0)) / Z).astype(np.int32)], 1); mask = mask > 0
    for u, v in C: cv2.circle(mk := mask.astype(np.uint8), (int(u), int(v)), 3, 1, -1); mask = mk > 0
    F = int(END * FPS); O, seen, T = grow(F, mask, C[:, 0], C[:, 1], int(seed), **kw); R_ = [np.array([q(P_[k]) for k in r.split()]) for r in ROADS]; big = cv2.dilate((O[int(ROAD * 30)] > 92).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))); a = b = 0
    for r in R_:
        for p, g in zip(r[:-1], r[1:]): n = max(2, int(np.hypot(*(g - p)))); z = p + (g - p) * np.linspace(0, 1, n)[:, None]; b += n; a += int(big[z[:, 1].astype(int).clip(0, NY - 1), z[:, 0].astype(int).clip(0, NX - 1)].sum())
    seen = np.where(seen < 0, 99.0, seen); lab = cv2.connectedComponents((O[int(ROAD * 30)] > 42).astype(np.uint8))[1]; w = [np.bincount(v[v > 0]).argmax() if (v := lab[int(y) - 5:int(y) + 6, int(x) - 5:int(x) + 6].ravel()).any() else 0 for x, y in C]; assert min(w) > 0 and len(set(w)) == 1, "не все города в одной сети"; print("городов найдено", int((seen < 90).sum()), "из", len(C), "последний", round(float(np.sort(seen[seen < 90])[-1]), 1), "| шоссе рядом со слизью", round(100 * a / b), "% | площадь линий", round(float((O[int(ROAD * 30)] > 92).sum() / mask.sum()), 3)); L = Log(); [L(v, 0, X0 + Z * C[k, 0], 1, k / len(C)) for k, v in enumerate(seen) if v < 90]; L(ROAD, 1, MX); L(ROAD + 2.2, 2, MX)
    rec = Rec(); c = np.searchsorted(np.sort(seen), np.arange(F) / FPS, "right"); [rec.shot(cnt=max(1, v)) for v in c]; rec.save(24, O=O, C=C, seen=seen, match=round(100 * a / b), ev=L.arr())


class Scene(Fast):
    NO = 24; ROWS = [[("SLIME MOLD HAS", YEL)], [("NO BRAIN. CAN IT", WHITE)], [("CONNECT ALL", WHITE)], [("51 US CITIES?", RED)]]; LABEL = "CITIES FOUND"; SIZE = 80; EVERY = 1

    def setup(s):
        to, s.N, s.S = usa(); s.R = [to(np.array([albers(*P_[k]) for k in r.split()])) for r in ROADS]; s.C = s.z["C"] * Z + (X0, Y0); s.last(ROAD - .3, "ALL 51! NO BRAIN!"); b = np.zeros((H, W, 3), np.float32); shape(b, s.N, (44, 74, 66)); [poly(b, q, 1.6, (84, 116, 108), .9, True) for q in s.S]; poly(b, s.N, 3.6, (150, 176, 172), 1.0, True); s.bg = b; u = np.linspace(0, 1, 256)[:, None]; s.pal = (np.where(u < .5, np.array([[20., 60, 14]]) * (u * 2) + (np.array([[150., 176, 20]]) - (20, 60, 14)) * np.clip(u * 2 - .35, 0, 1) / .65, np.array([[150., 176, 20]]) + (np.array([[255., 240, 120]]) - (150, 176, 20)) * (u * 2 - 1))).astype(np.float32)

    def draw(s, f, i, t):
        f += s.bg; a, b = s.z["O"][min(len(s.z["O"]) - 1, i // 2)], s.z["O"][min(len(s.z["O"]) - 1, i // 2 + i % 2)]; m = cv2.resize((a.astype(np.float32) + b) / 2, (NX * Z, NY * Z), interpolation=cv2.INTER_CUBIC).clip(0, 255); c = s.pal[m.astype(np.uint8)]; q = float(io((t - ROAD) / .5)); y1 = min(H, Y0 + NY * Z); R_ = f[Y0:y1, X0:X0 + NX * Z]; k = np.clip(m / 90, 0, 1)[..., None][: y1 - Y0]; R_[:] = R_ * (1 - k) + c[: y1 - Y0] * (1 - .35 * q) * k
        if q > 0:
            g = float(io((t - ROAD) / 2.0))
            for r in s.R: d = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; n = np.linspace(0, d[-1] * g, 40); P = np.stack([np.interp(n, d, r[:, z]) for z in (0, 1)], 1); poly(f, P, 4.6, (255, 74, 66), .95)
        u = t - s.z["seen"]; on = u >= 0; X = s.C; splat(f, X[~on, 0], X[~on, 1], np.full(int((~on).sum()), 7.0), np.full((int((~on).sum()), 3), 170.0)); splat(f, X[on, 0], X[on, 1], 8.0 + 7 * np.exp(-u[on] / .15), np.full((int(on.sum()), 3), 255.0)); [rings(f, *X[j], float(u[j]), 54, YELLOW, .45, 5) for j in np.flatnonzero(on & (u < .45))]
        say(f, "SLIME" if t < ROAD else "SLIME + REAL HIGHWAYS", MX, 62, 58, (226, 230, 90) if t < ROAD else WHITE, min(1.0, t / .2) if t < ROAD else q)


PAIRS = []
if __name__ == "__main__": main(SPEC, sim, Scene, PAIRS, __file__)
