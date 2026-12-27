"""Тексты сборника s2d08: время берётся из той же таблицы, что и ролик (s8_mix.plan). В описании — 10 частей, а не 60 меток: каждая начинается с яркой сцены и названа по ней.
  python3 s8_text.py md   → раздел для PUBLISH.md
  python3 s8_text.py   → out/s2d08/s2d08_opisanie_v2.txt; проверка: первая метка 0:00, части по порядку и не короче минуты, длина до 5 000 знаков"""
import math, sys
import s8_mix as X

NAME = dict(
    m01="Every Bite Doubles Them", m02="It Eats Only Smaller Numbers", m03="Crush One, Get Two", m04="Every Crush Makes 3", m05="The Gear Grows Until It Fits", m06="The Snake Fills the Circle", m07="One Ball Pops the Snake", m08="Every Hit Shrinks the Ring",
    m09="One Touch Wakes Them Up", m10="Every Round It Gets Faster", m11="4,096 Balls Meet at One Point", m12="The Mower Grows With Every Bag", m13="Will the Tank Burst?", m14="Growing Balls Lock Into a Core", m15="The Wall Eats the Ball", m16="One Ball vs 5,000 Stars",
    m17="One Ball, 16 Mirrors", m18="One Spark, 700 Balls", m19="1,000 Dominoes, Each One Bigger", m20="Cut in Half 12 Times", m21="25 Broken Tiles = a New Ball", m22="Squash One Ball, Get Four", m23="One Gap in Every Ring", m24="The Cannon That Never Stops",
    k01="Shark Jaws: Every Bite Doubles", k02="Every Hit Adds a Ring", k03="Lightsabers Cut Every Ball", k04="A Full Square Splits Into 4", k05="Will They Line Up Again?", k06="Every Cell Divides", k07="Red Eats Green, Who Wins?", k08="1,024 Balls Become One", k09="Where Will 1,650 Balls Land?",
    k10="One Escapes, Three Come Back", k11="Every Ball Grows Until It Touches", k12="Will the Tape Close?", k13="Brass Triangle Becomes a Wheel", k14="Drops vs Soap", k15="Every Key Steals a Corner", k16="Fluffy Ball vs Tiny Holes", k17="1,500° Ball vs 6 Layers",
    star="The Star Splits Every Ball", sponge="Every Drop Makes It Bigger", gates="Every Gate Multiplies Them", strings="10 Strings, One Bouncing Ball", pebble="Can Pebbles Close the Circle?", train="The Train Turns 1 Ball Into 3", organ="How Many Can It Juggle?", funnel="Every Bounce Cuts a Corner",
    sort="360 Colors Out of Order", maze="Water Finds a Way", domino="700 Dominoes, 1 Tiny Push", jaws="Squeeze 1 Ball, Get 3", paint="3 Wet Balls, No Brush", merge="Same Numbers Melt Together", popcorn="200 Kernels, 1 Hot Pot", balloons="They Grow Until They Pop", blackhole="3,000 Stars, 1 Black Hole",
    panes="Will Any Glass Tile Survive?", rocket="300 Fuel Balls, 1 Rocket")

# части ролика: номер первой сцены и имя. Метка стоит на той секунде, где эта сцена уже на экране (после перехода)
PARTS = ((1, "Wet Paint 🎨"), (7, "Triangle Becomes a Wheel 📐"), (13, "Shark Jaws 🦈"), (19, "Lightsabers ⚔️"), (25, "Hungry Monster 👾"), (32, "Black Hole 🌌"), (37, "1,650 Falling Balls 🌧️"), (44, "1,024 Balls Become One 🔵"), (48, "Rocket Launch 🚀"), (54, "Water Maze 💧"))
TITLES = ("60 Satisfying simulations will PUT YOU TO SLEEP (20 minutes)", "60 Satisfying Simulations to Fall Asleep To (20 Minutes)", "20 Minutes of Satisfying Simulations: Can You Stay Awake?")      # первое — по формуле «Монстра» и «Акулы»
TAGS = "satisfying simulation, satisfying simulations, satisfying video, simulations to fall asleep to, relaxing simulations, bouncing balls, bouncing ball simulation, satisfying balls, physics simulation, marble simulation, oddly satisfying, sleep video, relaxing video, asmr simulation, 2d simulation, satisfying compilation"
PIN = "Which number did you fall asleep at? 😴\nAnd which one was the best? Write the number 👇"


def clock(sec): return f"{sec // 60}:{sec % 60:02d}"


def chapters():
    """Десять частей: время, имя, номера сцен внутри."""
    Q = X.plan(); F = [n for n, _ in PARTS]; T = [0 if n == 1 else math.ceil((Q[n - 1]["at"] + X.N) / X.FPS) for n in F]; E = [n - 1 for n in F[1:]] + [len(Q)]
    assert T[0] == 0 and min(b - a for a, b in zip(T, T[1:] + [X.TOTAL // X.FPS])) >= 60 and all(b >= a for a, b in zip(F, E)); return [f"{clock(t)} Level {k + 1}: {name} ({n}–{e})" for k, (t, (n, name), e) in enumerate(zip(T, PARTS, E))]


def names():
    """Все 60 сцен по номерам — для ответов в комментариях, в описание не идёт."""
    Q = X.plan(); assert len(Q) == 60 == len(set(NAME)) and set(NAME) == set(X.ORDER); return [f"{q['no']}. {NAME[q['key']]} ({clock(math.ceil((q['at'] + X.N) / X.FPS) if i else 3)})" for i, q in enumerate(Q)]


def body():
    return """60 satisfying simulations in exactly 20 minutes. One rule on the screen, one ending every 20 seconds. Can you stay awake until number 60?

The sound is quiet, it stays at the same level in all 60 scenes and gets a little softer towards the end. No music, no talking, only the sounds of the balls. Put it on, lie down and count.

10 levels. How far can you get? (in brackets: the numbers on the screen)

""" + "\n".join(chapters()) + """

Which number did you fall asleep at? Write it in the comments 😴

Every scene is our own physics simulation, coded from scratch. This is a collection of the best scenes from our channel.

⚠️ Bright moving patterns and a few quick flashes. Viewer discretion is advised if you are sensitive to them.

#satisfying #simulation #sleep"""


def section():
    """Описание и список сцен для раздела «Лонг s2d08» в PUBLISH.md (остальной раздел правится там руками)."""
    return f"""**Описание** (10 частей вместо 60 меток, просьба 27.12: «тайм коды раздели не по каждой симуляции а стоит подумать»; каждая часть начинается с яркой сцены и названа по ней):
```
{body()}
```
**Все 60 сцен по номерам** (для ответов в комментариях, в описание не идёт): {" · ".join(names())}"""


if __name__ == "__main__":
    if sys.argv[1:2] == ["md"]: print(section()); sys.exit()
    b = body(); assert len(b) < 5000, len(b); assert all(len(t) <= 100 for t in TITLES) and len(TAGS) <= 500; o = X.D8 / "s2d08_opisanie_v2.txt"
    o.write_text("НАЗВАНИЕ (первое — главное, остальные запасные):\n" + "\n".join(TITLES) + "\n\nОПИСАНИЕ:\n" + b + "\n\nТЕГИ:\n" + TAGS + "\n\nЗАКРЕПЛЁННЫЙ КОММЕНТАРИЙ:\n" + PIN + "\n"); print(len(b), "знаков;", b.count("\n") + 1, "строк"); print("\n".join(chapters()))
