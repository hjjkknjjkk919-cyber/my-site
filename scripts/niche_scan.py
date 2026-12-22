#!/usr/bin/env python3
"""
Ищет аномалии: свежие ролики, у которых просмотров в разы больше, чем подписчиков у канала. По ним видно, пускает ли ниша новичков.
  python3 scripts/niche_scan.py "запрос" ["запрос" ...] [--period month|week] [--min-views 20000] [--max-subs 50000] [--name ниша]
Результат: таблица в консоли и research_output/niche_<имя>.json. Работает из облака без входа (страница поиска + youtubei/v1/next).
"""
import argparse, json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent; OUT = ROOT / "research_output"; YT = "https://www.youtube.com"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
CTX = {"client": {"clientName": "WEB", "clientVersion": "2.20251120.01.00", "hl": "en", "gl": "US"}}
SP = {("month", "views"): "CAMSBAgEEAE%3D", ("week", "views"): "CAMSBAgDEAE%3D", ("month", "rel"): "EgQIBBAB", ("week", "rel"): "EgQIAxAB"}       # только видео, за месяц/неделю; по просмотрам / по смыслу


def post(ep, body):
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(f"{YT}/youtubei/v1/{ep}?prettyPrint=false", json.dumps({"context": CTX, **body}).encode(), {"Content-Type": "application/json", **UA}), timeout=20).read())
    except Exception: return {}


def find(o, k):
    if isinstance(o, dict):
        for a, b in o.items():
            if a == k: yield b
            yield from find(b, k)
    elif isinstance(o, list):
        for b in o: yield from find(b, k)


def txt(x): return (x.get("simpleText") or "".join(r.get("text", "") for r in x.get("runs", []))) if isinstance(x, dict) else ""


def num(s):
    m = re.search(r"([\d.,]+)\s*([KMB]?)", s or ""); return int(float(m.group(1).replace(",", "")) * {"K": 1e3, "M": 1e6, "B": 1e9}.get(m.group(2), 1)) if m else 0


def search(q, sp):
    r = []
    for v in find(post("search", {"query": q, "params": urllib.parse.unquote(sp)}), "videoRenderer"):
        L = txt(v.get("lengthText", {})); sec = 0
        for p in L.split(":"): sec = sec * 60 + int(p) if p.isdigit() else sec
        r.append(dict(id=v.get("videoId"), title=txt(v.get("title", {})), views=num(txt(v.get("viewCountText", {})).replace(" views", "")), sec=sec, age=txt(v.get("publishedTimeText", {})), channel=txt(v.get("ownerText", {})), q=q))
    return r


def meta(v):
    d = post("next", {"videoId": v["id"]}); o = next(find(d, "videoOwnerRenderer"), {}); v["subs"] = num(txt(o.get("subscriberCountText", {})))
    m = re.search(r"like this video along with ([\d,]+)", json.dumps(d)); v["likes"] = int(m.group(1).replace(",", "")) if m else 0; v["x"] = round(v["views"] / max(50, v["subs"]), 1); v["like_pct"] = round(100 * v["likes"] / max(1, v["views"]), 2); return v


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("queries", nargs="+"); ap.add_argument("--period", default="month", choices=["month", "week"]); ap.add_argument("--min-views", type=int, default=20000); ap.add_argument("--max-subs", type=int, default=50000)
    ap.add_argument("--min-sec", type=int, default=0); ap.add_argument("--max-sec", type=int, default=10 ** 6); ap.add_argument("--must", default="", help="регулярка: название должно подходить"); ap.add_argument("--name", default="скан"); ap.add_argument("--top", type=int, default=15); a = ap.parse_args(); S = {}
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda z: search(*z), [(q, SP[(a.period, s)]) for q in a.queries for s in ("views", "rel")]):
            for v in r: v["id"] and S.setdefault(v["id"], v)
        A = list(S.values()); C = [v for v in A if v["views"] >= a.min_views and a.min_sec <= v["sec"] <= a.max_sec and (not a.must or re.search(a.must, v["title"], re.I))]; C = list(ex.map(meta, sorted(C, key=lambda v: -v["views"])[:80]))
    small = sorted([v for v in C if 0 < v["subs"] <= a.max_subs and v["x"] >= 5], key=lambda v: -v["x"]); OUT.mkdir(exist_ok=True); (OUT / f"niche_{a.name}.json").write_text(json.dumps(dict(queries=a.queries, period=a.period, seen=len(A), big=len(C), outliers=small, rest=[v for v in C if v not in small]), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[{a.name}] найдено {len(A)}, от {a.min_views:,} просмотров: {len(C)}; АНОМАЛИЙ (канал ≤ {a.max_subs:,}, просмотров ≥ 5× подписчиков): {len(small)} у {len({v['channel'] for v in small})} каналов")
    for v in small[: a.top]: print(f"  ×{v['x']:<7} {v['views']:>9,} просм. | {v['subs']:>6,} подп. | лайки {v['like_pct']}% | {v['sec'] // 60}:{v['sec'] % 60:02d} | {v['age']:<12} | {v['channel'][:22]:<22} | {v['title'][:70]} | {v['id']}")


if __name__ == "__main__": main()
