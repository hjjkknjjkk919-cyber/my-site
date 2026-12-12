#!/usr/bin/env python3
"""
Конкуренты по нише -> комменты -> данные для психологического портрета аудитории.
  python3 scripts/audience_miner.py "страшилки анимация" ["ещё ниша"] [--videos 8] [--comments 150] [--channels 6]
Выход: research_output/audience_<ниша>.json (каналы, видео, комменты) и audience_<ниша>.md (статистика).
Портрет по этим данным пишет главный агент (Claude).
"""
import argparse, json, re, sys, urllib.parse
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from engagement_finder import YT, CTX, get, post_next, json_after, walk, num, SHORT_VIDEO_FILTER

OUT = Path("research_output"); OUT.mkdir(exist_ok=True)
STOP = set("и в не на что я это как а то с но по у из за так все он она они мы вы же бы ли для от до к о был была было да нет ну вот уже еще ещё только если когда или тоже просто очень там тут его ее её их мне меня тебе это этот эта эти ты тоже чтобы потому будет может можно надо нужно через после перед при без под над про чем кто где почему какой такой свой себя ни ж ее".split())
THEMES = {
    "страх/тревога": r"страшн|жутк|боюсь|мурашк|пугa|пуга|кошмар|не спал|тревож|аж\s",
    "ностальгия": r"детств|ностальг|помню|раньше|в\s+90|в\s+2000|вспомн",
    "юмор/ирония": r"ахах|хаха|ржу|лол|смешн|угар|😂|🤣|ор\b",
    "узнавание «жиза»": r"жиз|как\s+про\s+меня|это\s+я|у\s+меня\s+так|у\s+нас\s+так|точно\s+так",
    "запрос продолжения": r"продолжени|часть\s*\d|дальше|вторую\s+часть|когда\s+(?:следующ|выйдет)|ещё\s+хоч|еще\s+хоч",
    "обсуждение сюжета/теории": r"теори|на\s+самом\s+деле|я\s+думаю|а\s+что\s+если|концовк|намёк|намек|заметил",
    "жалобы на качество": r"озвучк|голос|тихо|громко|скучн|затянут|долго|быстро|не\s+понятн",
    "похвала": r"круто|класс|огонь|топ|красав|мощно|лучш|нравится|шедевр|❤|🔥",
    "соц. принадлежность (школа/дети)": r"школ|класс\b|урок|учител|мама|родител|брат|сестр|друг",
}

def search(q, kind):
    sp = SHORT_VIDEO_FILTER if kind == "video" else "EgIQAg%3D%3D"
    return json_after(get(f"{YT}/results?search_query={urllib.parse.quote(q)}&sp={sp}"), "ytInitialData")

def comments_of(vid, limit):
    s = post_next({"context": CTX, "videoId": vid})
    tok = re.search(r'"continuationCommand":\{"token":"([^"]+)","request":"CONTINUATION_REQUEST_TYPE_WATCH_NEXT"', s)
    out = []
    while tok and len(out) < limit:
        c = post_next({"context": CTX, "continuation": tok.group(1)})
        if not c: break
        for m in re.finditer(r'"commentEntityPayload".{0,1200}?"content":\{"content":"((?:[^"\\]|\\.)*)"', c):
            try: out.append(json.loads(f'"{m.group(1)}"'))
            except Exception: pass
        lk = re.findall(r'"likeCountNotliked":"([^"]*)"', c)
        nxt = re.findall(r'"continuationCommand":\{"token":"([^"]+)","request":"CONTINUATION_REQUEST_TYPE_WATCH_NEXT"', c)
        tok = re.search(r'(.+)', nxt[-1]) if nxt else None
    return out[:limit]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("niches", nargs="+")
    ap.add_argument("--videos", type=int, default=8)
    ap.add_argument("--comments", type=int, default=150)
    ap.add_argument("--min-views", type=int, default=30000)
    a = ap.parse_args()
    for niche in a.niches:
        found = []; walk(search(niche, "video"), found)
        found = [f for f in found if f["views"] >= a.min_views]
        ch = Counter(); [ch.update([f["channel"]]) for f in found]
        picked, per_ch = [], Counter()
        for f in sorted(found, key=lambda x: -x["views"]):
            if per_ch[f["channel"]] < 2 and len(picked) < a.videos:
                per_ch[f["channel"]] += 1; picked.append(f)
        allc, rows = [], []
        for f in picked:
            cm = comments_of(f["id"], a.comments)
            f["comments_got"] = len(cm); f["url"] = f"{YT}/watch?v={f['id']}"
            rows.append({**f, "comments": cm}); allc += cm
            print(f"{f['channel'][:22]:22} {f['views']:>9} | {len(cm):>3} комм | {f['title'][:50]}")
        words = Counter(w for c in allc for w in re.findall(r"[а-яёa-z]{4,}", c.lower()) if w not in STOP)
        themes = {k: sum(bool(re.search(p, c.lower())) for c in allc) for k, p in THEMES.items()}
        q = sum("?" in c for c in allc)
        slug = re.sub(r"\W+", "_", niche)[:40]
        (OUT / f"audience_{slug}.json").write_text(json.dumps({"niche": niche, "videos": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
        md = [f"# Ниша: {niche}", f"Каналов-конкурентов: {len(per_ch)} | видео: {len(picked)} | комментов: {len(allc)}", "",
              "## Конкуренты", *[f"- {c}: {n} вид." for c, n in per_ch.most_common()], "",
              "## Темы в комментах (доля)", *[f"- {k}: {v} ({v*100//max(len(allc),1)}%)" for k, v in sorted(themes.items(), key=lambda x: -x[1])],
              f"- вопросы (?): {q} ({q*100//max(len(allc),1)}%)", "",
              "## Частые слова", ", ".join(f"{w}({n})" for w, n in words.most_common(40))]
        (OUT / f"audience_{slug}.md").write_text("\n".join(md), encoding="utf-8")
        print(f"-> research_output/audience_{slug}.md / .json ({len(allc)} комм.)")

if __name__ == "__main__":
    main()
