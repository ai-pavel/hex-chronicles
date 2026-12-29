"""Bundle the project’s BNW-compatible Smoky Skies base and the island campaign."""

import re
import shutil
import sys
from xml.etree import ElementTree as ET

from dawn import SPEECHES
from campaign import (
    BASE,
    HERE,
    OUT,
    MOD_ID,
    YEAR,
    TURNS,
    MONTHS,
    PLAYERS,
    COLORS,
    FACTIONS,
    MINORS,
    MINOR_COLORS,
    TOWNS,
    SITES,
    OPTIONS,
    LEADERS,
)

sys.path.insert(0, str(HERE.parents[1] / "tools"))
from scenario_map import rules_xml
from civ5map import md5

ARC = HERE.parent / "arcanum-1885"
SOURCE = ARC / "mod" / "Arcanum 1885 (v 2)"
TITLE = "Dishonored 1837"
DB = [
    "ScenarioText.sql",
    "NewCivilizations.xml",
    "NewMajorCivCities.xml",
    "RemoveModernEras.xml",
    "PreTech.xml",
    "TechTreeUpdate.xml",
    "PrePolicy.xml",
    "PolicyUpdate.xml",
    "PostPolicy.sql",
    "Isles.xml",
    "Colonies.sql",
    "IslesText.xml",
]
MESSAGES = {
    "TITLE": (TITLE, TITLE),
    "TREASURE": ("Treasure", "Сокровища"),
    "CARGO_HELP": (
        "Escort this treasure to your capital for 300 gold, or 600 with Mercantilism.",
        "Доставьте сокровища в столицу за 300 золота. С меркантилизмом вы получите 600.",
    ),
    "ARRIVAL": (
        "Your admiral charted East Cape. +{1_Num} points.",
        "Ваш адмирал нанёс на карту Восточный мыс. +{1_Num} очков.",
    ),
    "DELIVERED": ("Treasure delivered. +{1_Num} gold.", "Сокровища доставлены. +{1_Num} золота."),
    "QUARTER": ("Q{3_Num} {4_Num}   |   {1_Num}/200   |   Score {2_Num}", "{3_Num} кв. {4_Num}   |   {1_Num}/200   |   Очки {2_Num}"),
    "LEDGER": (
        "East Cape: {1_Num} points. Gold: {2_Num} points. Both are included in your score.",
        "Восточный мыс — {1_Num} очк. Золото — {2_Num} очк. Оба бонуса включены в общий счёт.",
    ),
    "INTRO": (
        "Lead one of four island powers across the ocean. Settle Pandyssia and ship treasure home. Highest score after 200 turns wins.",
        "Возглавьте одну из четырёх островных держав. Основывайте колонии в Пандуссии и везите сокровища домой. Победит лидер по очкам после 200 ходов.",
    ),
    "BRIEF": (
        "1837–1887. Each turn lasts three months. The highest total score wins. Land is worth 2 points per tile and world wonders 100 each.[NEWLINE][NEWLINE]"
        "Sail east. The first three Great Admirals within three hexes of East Cape on the southeastern coast retire for 400, 200 and 100 points.[NEWLINE][NEWLINE]"
        "Control land beside the Sunken City or Silver Peak to receive treasure. The first capture of each mainland town also yields treasure. Escort it to your capital for 300 gold, doubled by Mercantilism. Earn 1 point per 12 gross gold, including deliveries.[NEWLINE][NEWLINE]"
        "Research Expedition to declare war on another island power.",
        "1837–1887. Ход длится три месяца. Побеждает держава с наибольшим счётом. Клетка территории даёт 2 очка, чудо света — 100.[NEWLINE][NEWLINE]"
        "Идите на восток. Первые три великих адмирала, подошедшие на три гекса к Восточному мысу на юго-востоке, завершают поход и приносят 400, 200 и 100 очков.[NEWLINE][NEWLINE]"
        "Владейте землёй у Затонувшего города или Серебряной вершины, чтобы получать сокровища. Первый захват каждого города на материке тоже даёт сокровища. Доставка в столицу приносит 300 золота, с меркантилизмом — 600. Каждые 12 золота валового дохода с учётом доставок дают очко.[NEWLINE][NEWLINE]"
        "Для объявления войны другой островной державе изучите технологию «Экспедиция».",
    ),
}


def save(root, name):
    ET.indent(root)
    ET.ElementTree(root).write(OUT / name, encoding="utf-8", xml_declaration=True)


def rules():
    root = ET.fromstring(rules_xml(TITLE, YEAR, "DIS", COLORS, PLAYERS, MINORS, MINOR_COLORS, []))
    # This scenario keeps the Smoky Skies projects and buildings.
    for table in ("Projects", "Buildings", "GameSpeed_Turns"):
        root.remove(root.find(table))
    speed = ET.SubElement(root, "GameSpeed_Turns")
    ET.SubElement(speed, "Delete", GameSpeedType="GAMESPEED_STANDARD")
    row = ET.SubElement(speed, "Row")
    for field, value in [
        ("GameSpeedType", "GAMESPEED_STANDARD"),
        ("MonthIncrement", MONTHS),
        ("TurnsPerIncrement", TURNS),
    ]:
        ET.SubElement(row, field).text = str(value)
    names = ET.SubElement(root, "Civilization_CityNames")
    for donor, f in FACTIONS.items():
        civ = "CIVILIZATION_" + donor
        root.find(f"./Civilizations/Update/Where[@Type='{civ}']/../Set").set(
            "DawnOfManQuote", f"TXT_KEY_DIS_{donor}_DAWN"
        )
        ET.SubElement(names, "Delete", CivilizationType=civ)
        for i in range(len(f[5].split("|"))):
            ET.SubElement(names, "Row", CivilizationType=civ, CityName=f"TXT_KEY_DIS_{donor}_CITY_{i}")
    save(root, "Isles.xml")

    text = ET.Element("GameData")
    for lang, table in enumerate(("Language_en_US", "Language_RU_RU")):
        rows = ET.SubElement(text, table)

        def put(tag, value):
            ET.SubElement(rows, "Replace", Tag="TXT_KEY_" + tag, Text=value)

        for key, pair in MESSAGES.items():
            put("DIS_" + key, pair[lang])
        for donor, f in FACTIONS.items():
            name = f[2] if lang else f[0].title()
            for suffix in ("DESC", "SHORT_DESC", "ADJECTIVE"):
                put("CIV_" + donor + "_" + suffix, name)
            put("LEADER_" + LEADERS[donor], f[3 + lang])
            put("DIS_" + donor + "_BRIEF", f[7 + lang])
            put(f"DIS_{donor}_DAWN", SPEECHES[f[0]][lang].replace("\n", "[NEWLINE]"))
            for i, city in enumerate(f[5 + lang].split("|")):
                put(f"DIS_{donor}_CITY_{i}", city)
        for key, en, ru, *_ in TOWNS:
            for prefix in ("CITYSTATE_DIS_", "CITY_DIS_"):
                put(prefix + key, (en, ru)[lang])
        for kind, en, ru, *_ in SITES:
            put("FEATURE_" + kind, (en, ru)[lang])
    save(text, "IslesText.xml")


def load_screen():
    # Reuse the project’s tested BNW slot picker, replacing only its campaign settings.
    s = (ARC / "ui/Arcanum1885LoadScreen.lua").read_text()
    roster = []
    for i, donor in enumerate(FACTIONS):
        roster.append(
            f'    [{i}] = {{ Civ="CIVILIZATION_{donor}", Name=Locale.ConvertTextKey("TXT_KEY_CIV_{donor}_SHORT_DESC"), '
            f'Leader=Locale.ConvertTextKey("TXT_KEY_LEADER_{LEADERS[donor]}"), Blurb=Locale.ConvertTextKey("TXT_KEY_DIS_{donor}_BRIEF") }},'
        )
    s = (
        f'-- {TITLE} scenario selection\ninclude("IconSupport")\ninclude("UniqueBonuses")\n'
        f'ksModID = "{MOD_ID}"\nksMapFile = "{BASE}.Civ5Map"\nktScenario = {{\n'
        + "\n".join(roster)
        + "\n}\n\n"
        + s[s.index("g_CurrentPlayerIndex = nil") :]
    )
    settings = [
        "PreGame.SetGameSpeed(GameInfo.GameSpeeds.GAMESPEED_STANDARD.ID)",
        'for victory in GameInfo.Victories() do PreGame.SetVictory(victory.ID, victory.Type=="VICTORY_TIME") end',
        f"PreGame.SetMaxTurns({TURNS})",
    ] + [f'PreGame.SetGameOption("{o}",true)' for o in OPTIONS]
    s = s[: s.index("PreGame.SetGameSpeed")] + "\n\t".join(settings) + "\n\t" + s[s.index("PreGame.SetEra") :]
    s, n = re.subn(
        r'Controls.Quote:SetText\( "Arcanum,.*', 'Controls.Quote:LocalizeAndSetText("TXT_KEY_DIS_INTRO")', s
    )
    assert n == 1 and "Arcanum" not in s
    (OUT / "IslesLoadScreen.lua").write_text(s)
    shutil.copyfile(ARC / "ui/Arcanum1885LoadScreen.xml", OUT / "IslesLoadScreen.xml")


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    base = ET.parse(SOURCE / "Arcanum1885.modinfo").getroot()
    imports = {
        f.text for f in base.findall("Files/File") if f.get("import") == "1" and not f.text.endswith(".Civ5Map")
    }
    for name in DB[:9] + sorted(imports):
        source = "Arcanum1885_" + name if name in ("PreTech.xml", "PrePolicy.xml", "PostPolicy.sql") else name
        shutil.copyfile(SOURCE / source, OUT / name)
    for name in ("Colonies.sql", "Expeditions.lua", "Expeditions.xml"):
        shutil.copyfile(HERE / "ui" / name, OUT / name)
    shutil.copyfile(HERE / "CREDITS.txt", OUT / "CREDITS.txt")
    rules()
    load_screen()

    root = ET.Element("Mod", id=MOD_ID, version="3")
    props = base.find("Properties")
    root.append(props)
    for field, value in dict(
        Name=TITLE,
        Teaser=MESSAGES["INTRO"][0],
        Description="Four island powers race to Pandyssia. Explore, settle and bring treasure home. 200 turns, 1837-1887. Requires Gods and Kings, Brave New World and Conquest of the New World Deluxe.",
        SpecialThanks="Firaxis Games, Arkane Studios and the HEX Chronicles contributors",
        ReloadUnitSystem="1",
        ReloadStrategicViewSystem="1",
    ).items():
        props.find(field).text = value
    deps = base.find("Dependencies")
    ET.SubElement(deps, "Dlc", id="EA67AED5-5859-4875-BF3A-360FE9E55D1B", minversion="0", maxversion="999")
    root.append(deps)
    ET.SubElement(root, "References")
    ET.SubElement(root, "Blocks")
    files = ET.SubElement(root, "Files")
    imports.add(BASE + ".Civ5Map")
    for name in (
        DB
        + sorted(imports)
        + ["IslesLoadScreen.lua", "IslesLoadScreen.xml", "Expeditions.lua", "Expeditions.xml", "CREDITS.txt"]
    ):
        ET.SubElement(files, "File", {"md5": md5(OUT / name), "import": str(int(name in imports))}).text = name
    updates = ET.SubElement(ET.SubElement(root, "Actions"), "OnModActivated")
    for name in DB:
        ET.SubElement(updates, "UpdateDatabase").text = name
    entries = ET.SubElement(root, "EntryPoints")
    for kind, file, name in [
        ("Custom", "IslesLoadScreen.xml", TITLE),
        ("InGameUIAddin", "Expeditions.xml", TITLE + " expeditions"),
    ]:
        entry = ET.SubElement(entries, "EntryPoint", type=kind, file=file)
        ET.SubElement(entry, "Name").text = name
        ET.SubElement(entry, "Description").text = MESSAGES["INTRO"][0]
    save(root, BASE + ".modinfo")


if __name__ == "__main__":
    build()
