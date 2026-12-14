# Mochi Sims — паспорт канала

**Название:** Mochi Sims (на YouTube 14.12.2026 каналов с таким названием не найдено)
**Хэндл:** @MochiSims (запасные: @MochiSimulations, @MochiCandySims)
**Слоган:** cozy candy simulations
**Маскот:** Моти — круглый моти-пирожок. Спит, просыпается, удивляется, радуется. Каждый эпизод — его маленькая история.

**Описание канала (EN):**
> Cozy candy simulations, coded from scratch. Every bounce, every candy and every sound is made by hand: original physics, original sound design, no reuploads.
> Mochi can't sleep, so every week he goes on a new candy adventure. Headphones on, relax.
> New episode every week. Tell Mochi what to try next 👇

**Файлы:** `out/sims/branding/avatar.png` (800×800), `banner.png` (2560×1440, текст в безопасной зоне 1546×423), обложки — `out/sims/<эпизод>/thumbnail.jpg`.

## Правила против «однотипного контента»
1. Каждая симуляция записана в `sims/catalog.json`. `python3 sims/catalog.py check epXX` не пускает в сборку повторы: правило дважды в эпизоде, повтор связки «правило + объект + чаша + звук», повтор сида, совпадение с прошлым эпизодом больше 60 %.
2. У каждого эпизода своя тема и сюжет Моти (`sims/episodes/epXX.json`).
3. У каждой главы своя палитра, тональность и звуковой набор (glass / bell / kalimba / marimba / wood / bubble).
4. Звук синтезирован в коде. Мем-звуки из интернета в лонги не берём.
5. Никаких «NO AI»: пишем правду — «coded from scratch».
6. Ритм: 1–2 лонга в неделю. Пачками не выкладываем.

## Обложка (шаблон)
Слева «1 CANDY» и спящий Моти над почти пустой чашей. Справа жёлтая цифра «2,400 CANDIES», полная чаша и Моти в шоке. По центру белая линия.
