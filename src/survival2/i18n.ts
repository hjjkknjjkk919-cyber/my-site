/** Язык SURVIVAL2: "ru" (рубли) или "en" (доллары). Ставится корнем композиции до рендера сцен
 * (Survival2 / Survival2EN), сцены переводят надписи через tr(). Все надписи — ключи на русском. */
export type Lang = "ru" | "en";
let LANG: Lang = "ru";
export const setLang = (l: Lang) => { LANG = l; };
export const lang = (): Lang => LANG;

const EN: Record<string, string> = {
  "+200 МЛ": "+200 ML", "0 ——— 90 СМ": "0 ——— 90 CM", "1 000 000 ₽": "$1,000,000", "10 МКМ": "10 µM", "3 СМ": "3 CM",
  "36,6° → 35°": "98.6°F → 95°F", "36,6°": "98.6°F", "35°": "95°F", "40 СМ НАД ЗЕМЛЁЙ": "40 CM OFF THE GROUND", "40 СМ": "40 CM",
  "40% БЕЛКА": "40% PROTEIN", "40% БЕЛОК": "40% PROTEIN", "7 ДНЕЙ": "7 DAYS", "70°C": "160°F", "NaCl (СОЛЬ)": "NaCl (SALT)",
  "БОТУЛОТОКСИН": "BOTULINUM TOXIN", "ВОДА": "WATER", "ВОДОРОСЛИ": "SEAWEED", "ГАДЮКА": "VIPER", "ГИПОТЕРМИЯ": "HYPOTHERMIA",
  "ГОВЯДИНА": "BEEF", "ДЕНЬ 4": "DAY 4", "ДЕНЬ 5": "DAY 5", "ДНИ БЕЗ ВОДЫ: 1 → 3": "DAYS WITHOUT WATER: 1 → 3", "ЕДА": "FOOD",
  "ЖАЖДА": "THIRST", "ЖИР · ВОДА": "FAT · WATER", "ЗУБЫ": "FANGS", "КАМЕНЬ-ГРУЗ": "WEIGHT STONE", "КИШЕЧНИК С ГРЯЗЬЮ": "GUT FULL OF FILTH",
  "КЛЕТКА ВЫСОХЛА": "CELL DRIED OUT", "КОНДЕНСАТ": "CONDENSATION", "КОНЦЕНТРАТ": "CONCENTRATE", "КОРА": "BARK", "КУРИЦА": "CHICKEN",
  "ЛИЧИНКА": "GRUB", "ЛИЧИНКИ": "GRUBS", "ЛОДКА · УТРОМ": "BOAT · AT DAWN", "МИЛЛИОН СГОРЕЛ": "MILLION GONE", "МОЧЕВИНА": "UREA",
  "МОЧЕТОЧНИК": "URETER", "МУРАВЬИ": "ANTS", "НЕ НА ЗЕМЛЮ": "NOT ON THE GROUND", "НЕ ТРОГАЙ ГОЛОВУ": "DON'T TOUCH THE HEAD",
  "ОСМОС": "OSMOSIS", "ОТЁК": "SWELLING", "ОТКАЗ ПОЧЕК": "KIDNEY FAILURE", "ОТКАЗ": "FAILURE", "ПАРАЗИТЫ МЕРТВЫ": "PARASITES DEAD",
  "ПЕРЕВАРИТСЯ": "GETS DIGESTED", "ПИЯВКА": "LEECH", "ПЛЁНКА": "PLASTIC", "ПРУТИК ≈ 50 СМ": "STICK ≈ 50 CM", "РОГАТИНА": "FORKED STICK",
  "СКОРПИОН": "SCORPION", "СЛАБОСТЬ": "WEAKNESS", "СМЕРТЕЛЬНО": "DEADLY", "СОЛЬ": "SALT", "СУДОРОГИ": "CRAMPS", "ТРУПНЫЙ ЯД": "CADAVER TOXIN",
  "ЩИКОЛОТКА": "ANKLE", "ЯД В КРОВИ": "TOXIN IN BLOOD", "ЯД ПО ЛИМФЕ": "VENOM IN LYMPH", "ЯДОВИТАЯ ЖЕЛЕЗА": "VENOM GLAND", "ЯЙЦО": "EGG",
  "белок на 100 г": "protein per 100 g", "главное правило": "golden rule", "голова гадюки · где яд": "viper head · where the venom is",
  "готовая лежанка": "finished bed", "древесные": "wood grubs", "за одну ночь": "in one night", "закопай поглубже": "bury it deep",
  "клетка · осмос": "cell · osmosis", "клетка без воды": "cell without water", "ночь 6": "night 6", "отрезанная голова": "severed head",
  "падаль · что внутри": "carrion · what's inside", "падаль": "carrion", "под лупой · паразиты": "under the lens · parasites",
  "полевой справочник · личинка жука": "field guide · beetle grub", "полевой справочник · почка в разрезе": "field guide · kidney cross-section",
  "полевой справочник · солнечный дистиллятор": "field guide · solar still", "потеря воды от массы тела": "water loss, % of body weight",
  "почки не справляются": "kidneys can't cope", "правило": "rule", "рефлекс укуса": "bite reflex", "сколько ждать": "how long to wait",
  "соль снова в крови": "salt back in the blood", "соляная кислота расщепляет яд": "stomach acid breaks down venom",
  "сырая земля · куда уходит тепло": "damp ground · where your heat goes", "тепло → в землю": "heat → into the ground",
  "что почка выводит с мочой": "what kidneys flush out in urine", "шаг 1 · вбей 4 рогатины": "step 1 · drive in 4 forked sticks",
  "шаг 1 · оторви голову": "step 1 · pull off the head", "шаг 2 · жерди поперёк": "step 2 · poles across", "шаг 2 · на прутик": "step 2 · onto a stick",
  "шаг 3 · листья в ладонь": "step 3 · leaves a hand thick", "яд + желудок": "venom + stomach", "яд + кровь": "venom + blood",
  "яд = белок": "venom = protein", "яд — это белок": "venom is a protein", "≈ 10 СМ": "≈ 10 CM", "≈ 12 СМ": "≈ 12 CM",
  "СТОП": "STOP", "20 МИНУТ": "20 MINUTES", "ОСТАЛОСЬ 12 ЧАСОВ": "12 HOURS LEFT", "ДЕНЬ 6 ИЗ 7": "DAY 6 OF 7",
};
const norm = (s: string) => s.replace(/ /g, " ");
/** Перевод надписи на текущий язык (ключ — русский текст). Нет перевода — исходник (числа, SOS, POV). */
export const tr = (s: string): string => (LANG === "en" ? EN[norm(s)] ?? s : s);
/** Сумма в валюте версии: 1 000 000 ₽ / $1,000,000. */
export const fmtMoney = (n: number): string => (LANG === "en" ? `$${n.toLocaleString("en-US")}` : `${n.toLocaleString("ru-RU").replace(/\s/g, " ")} ₽`);
