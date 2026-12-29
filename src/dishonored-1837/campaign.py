"""Shared map, diplomacy and localisation data for the four island powers."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "mod" / "Dishonored 1837 (v 2)"
BASE = "Dishonored1837"
MOD_ID = "b70a920d-92d2-4b28-b087-312d3981c2d0"
TURNS = 200
MONTHS = 3
YEAR = 1837

# Donor -> island, port tile, local name, councils, city lists and introductions (EN / RU).
FACTIONS = {
    "ENGLAND": (
        "GRISTOL",
        (22, 88),
        "Гристоль",
        "Imperial Parliament",
        "Имперский парламент",
        "Dunwall|Poolwick|Potterstead|The Flooded District|Coldbridge|Kingsport|New Dunwall|Highwater|Northgate|Hound Bay",
        "Дануолл|Пулвик|Поттерстед|Затопленный квартал|Холодный мост|Кингспорт|Новый Дануолл|Высокая вода|Северные ворота|Гончая бухта",
        "The tide carries empty whalers up the Wrenhaven. Reopen the yards of Dunwall and send the first expedition east.",
        "Прилив несёт по Ренхевену пустые китобойные суда. Откройте верфи Дануолла и отправьте первую экспедицию на восток.",
    ),
    "FRANCE": (
        "SERKONOS",
        (23, 84),
        "Серконос",
        "Ducal Court",
        "Герцогский двор",
        "Karnaca|Cullero|Bastillian|Campo Seta|Silver Quay|Port Mirra|Windward|Alto|Cape Verde|New Karnaca",
        "Карнака|Кульеро|Бастиллиан|Кампо-Сета|Серебряная пристань|Порт-Мирра|Наветренный|Альто|Зелёный мыс|Новая Карнака",
        "Silver pays the crews of Karnaca. Secure the southern passage before the northern fleets arrive.",
        "Серебро оплачивает труд моряков Карнаки. Возьмите под контроль южный проход до прибытия северных флотов.",
    ),
    "RUSSIA": (
        "TYVIA",
        (17, 96),
        "Тивия",
        "Presidium",
        "Президиум",
        "Dabokva|Yaro|Samara|Alexin|Meya|Tamarak|Northwatch|Icehaven|White Shore|Novy Port",
        "Дабоква|Яро|Самара|Алексин|Мея|Тамарак|Северный дозор|Ледяная гавань|Белый берег|Новый порт",
        "The ice has broken at Dabokva. Put northern timber and iron to work while the sea lanes are open.",
        "Лёд у Дабоквы тронулся. Пустите в дело северный лес и железо, пока открыты морские пути.",
    ),
    "GERMANY": (
        "MORLEY",
        (22, 94),
        "Морли",
        "Council of Houses",
        "Совет домов",
        "Wynnedown|Caulkenny|Alba|Arran|Greyhaven|Westmere|Eastwatch|Longford|Saltmarsh|New Morley",
        "Уиндэм|Колкенни|Альба|Арран|Серая гавань|Вестмир|Восточный дозор|Лонгфорд|Солончак|Новый Морли",
        "Every ship sailing east needs a sheltered harbour. Make Wynnedown the last port of call before Pandyssia.",
        "Каждому кораблю на пути к востоку нужна тихая гавань. Пусть Уиндэм станет последним портом перед Пандуссией.",
    ),
}

COLORS = {
    "GRISTOL": ("#F9DC9D", "#82233A"),
    "SERKONOS": ("#302214", "#F4BF47"),
    "TYVIA": ("#E1F2FB", "#305493"),
    "MORLEY": ("#EEE5AB", "#16664A"),
}
LEADERS = dict(ENGLAND="ELIZABETH", FRANCE="NAPOLEON", RUSSIA="CATHERINE", GERMANY="BISMARCK")
PLAYERS = [
    dict(
        key=f[0],
        civ="CIVILIZATION_" + donor,
        name=f[0].title(),
        leader=f[3],
        color="PLAYERCOLOR_DIS_" + f[0],
        gold=500,
    )
    for donor, f in FACTIONS.items()
]
CAPITALS = [f[1] for f in FACTIONS.values()]
# Independent mainland ports and settlements. The coordinates are search centres.
TOWNS = [
    ("TIDE", "Tidewatch", "Дозор прилива", "MARITIME", 84, 63),
    ("IVORY", "Ivory Bay", "Бухта Слоновой Кости", "MERCANTILE", 101, 84),
    ("MESA", "High Mesa", "Плоскогорье", "CULTURED", 99, 57),
    ("REED", "Reedhaven", "Камышовый порт", "MARITIME", 81, 21),
    ("BASALT", "Basalt Gate", "Базальтовые врата", "MILITARISTIC", 119, 39),
    ("AMBER", "Amber Banks", "Янтарные берега", "MERCANTILE", 110, 12),
    ("EAST", "East Cape", "Восточный мыс", "MARITIME", 140, 22),
    ("GROVE", "Stone Grove", "Каменная роща", "CULTURED", 91, 35),
]
MINORS = [(key, en, "MINOR_CIV_DIS_" + key, "MINOR_TRAIT_" + trait, x, y, 20) for key, en, ru, trait, x, y in TOWNS]
MINOR_COLORS = [
    "PLAYERCOLOR_MINOR_" + c
    for c in ("LIGHT_BLUE", "GOLDENROD", "LIGHT_GREEN", "WHITE", "GRAY", "PEACH", "MIDDLE_CYAN", "LIGHT_PURPLE")
]
# Treasure comes from the first two landmarks, as in New World Deluxe.
SITES = [
    ("EL_DORADO", "Sunken City", "Затонувший город", 86, 53),
    ("POTOSI", "Silver Peak", "Серебряная вершина", 104, 28),
    ("GEYSER", "Steam Wells", "Паровые ключи", 98, 72),
    ("VOLCANO", "Ivory Caldera", "Белая кальдера", 107, 79),
    ("CRATER", "Glass Basin", "Стеклянная котловина", 92, 45),
    ("MESA", "Amber Plateau", "Янтарное плато", 109, 45),
    ("FOUNTAIN_YOUTH", "Deep Springs", "Глубокие ключи", 90, 16),
    ("ULURU", "Red Monolith", "Красный монолит", 126, 21),
]
OPTIONS = [
    "GAMEOPTION_" + x for x in ("NO_TUTORIAL", "NO_RELIGION", "NO_LEAGUES", "POLICY_SAVING", "DISABLE_START_BIAS")
]
