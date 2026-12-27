"""Тексты сборника s2d08: метка времени и имя у каждой из 60 сцен берутся из той же таблицы, что и ролик (s8_mix.plan).
  python3 s8_text.py md   → раздел для PUBLISH.md
  python3 s8_text.py   → out/s2d08/s2d08_opisanie.txt; проверка: 60 меток, первая 0:00, шаг не меньше 10 с, длина до 5 000 знаков"""
import sys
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

TITLES = ("60 Satisfying simulations will PUT YOU TO SLEEP (20 minutes)", "60 Satisfying Simulations to Fall Asleep To (20 Minutes)", "20 Minutes of Satisfying Simulations: Can You Stay Awake?")      # первое — по формуле «Монстра» и «Акулы»
TAGS = "satisfying simulation, satisfying simulations, satisfying video, simulations to fall asleep to, relaxing simulations, bouncing balls, bouncing ball simulation, satisfying balls, physics simulation, marble simulation, oddly satisfying, sleep video, relaxing video, asmr simulation, 2d simulation, satisfying compilation"
PIN = "Which number did you fall asleep at? 😴\nAnd which one was the best? Write the number 👇"


def clock(f): s = f // X.FPS; return f"{s // 60}:{s % 60:02d}"


def body():
    Q = X.plan(); L = [f"{clock(0 if i == 0 else q['at'])} {q['no']}. {NAME[q['key']]}" for i, q in enumerate(Q)]; T = [0] + [q["at"] // X.FPS for q in Q[1:]]
    assert len(L) == 60 == len(set(NAME)) and set(NAME) == set(X.ORDER) and min(b - a for a, b in zip(T, T[1:] + [X.TOTAL // X.FPS])) >= 10
    return """60 satisfying simulations in exactly 20 minutes. One rule on the screen, one ending every 20 seconds. Can you stay awake until number 60?

The sound is quiet, it stays at the same level in all 60 scenes and gets a little softer towards the end. No music, no talking, only the sounds of the balls. Put it on, lie down and count.

Which number did you fall asleep at? Write it in the comments 😴

""" + "\n".join(L) + """

Everything here is an original physics simulation, coded from scratch. This is a collection of the best scenes from our channel.

⚠️ Bright moving patterns and a few quick flashes. Viewer discretion is advised if you are sensitive to them.

#satisfying #simulation #sleep"""


def section(mb):
    return f"""## Лонг s2d08, сборник — `out/s2d08/s2d08_full_v1.mp4` (ровно 20:00, 60 сцен, {mb} МБ, без музыки, без метаданных)
Собран 27.12.2026 по приказу «хочу какой-то 20 минутный ролик запостить типо 60 симуляций для сна или 20 минут кайфа(просто собрать самые прияьные уже существующие симуляции с хуеком и хорошой обложкой». Это спокойный ролик между двумя «шедевриками», чтобы на канале были не одни круги.
- **Внутри:** 24 сцены «Монстра», 17 сцен «Акулы», 19 старых сцен (s2d01, lz01), перерисованных в нынешнем стиле, с новым тихим звуком. «Дракона» нет: он выходит отдельно. Девять из девятнадцати когда-то сделаны по чужому образцу, у них теперь свои цвета, надписи, счётчик и звук (список — `HUE` в `s8_old.py`).
- **Начало (3,5 с):** все 60 сцен идут разом, в пасти бодрого Монстра счёт добегает до 60, вопрос CAN YOU STAY AWAKE? **Конец (12 с):** стена с номерами, вопрос WHICH ONE WAS THE BEST?, Монстр засыпает в колпаке, как на обложке.
- **Звук:** каждая сцена приведена к одной громкости, от −18 LUFS в начале до −22 в конце; скачок между соседями не больше 2,2; без мелодии.
- **Кнопки SUBSCRIBE и лайк:** в сценах 4, 30 и 56 (начало, середина, конец).
- **Как пересобрать:** `python3 s8_mix.py plan → sound → walls a → walls z → parts → join <имя>.mp4`; тексты с метками времени — `python3 s8_text.py`.

**Название:** `{TITLES[0]}`
Запасные: `{TITLES[1]}` · `{TITLES[2]}`

**Обложка:** `out/s2d08/cover_1.jpg` … `cover_4.jpg`, лист с номерами — `covers.jpg`. **Конечная заставка:** с 19:54 до конца, рамка «Видео» и подписка слева поверх стены, Монстра справа не закрывать.
**Теги:** `{TAGS}`
**Закреплённый комментарий:** `{PIN.replace(chr(10), " ")}`

**Описание:**
```
{body()}
```

"""


if __name__ == "__main__":
    if sys.argv[1:2] == ["md"]: print(section(sys.argv[2]), end=""); sys.exit()
    b = body(); assert len(b) < 5000, len(b); assert all(len(t) <= 100 for t in TITLES) and len(TAGS) <= 500; o = X.D8 / "s2d08_opisanie.txt"
    o.write_text("НАЗВАНИЕ (первое — главное, остальные запасные):\n" + "\n".join(TITLES) + "\n\nОПИСАНИЕ:\n" + b + "\n\nТЕГИ:\n" + TAGS + "\n\nЗАКРЕПЛЁННЫЙ КОММЕНТАРИЙ:\n" + PIN + "\n"); print(len(b), "знаков;", b.count("\n") + 1, "строк"); print("\n".join(b.split("\n")[6:14]))
