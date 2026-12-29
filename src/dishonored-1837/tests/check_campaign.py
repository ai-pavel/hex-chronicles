"""Run after the build. Verify the packed scenario, the sea routes, and SQL against installed game schemas."""

from pathlib import Path
from collections import deque
from xml.etree import ElementTree as ET
import sys, sqlite3, os, struct, subprocess

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "tools")]
from dawn import SPEECHES
from campaign import OUT, BASE, CAPITALS, TURNS, MONTHS, YEAR, PLAYERS
from civ5map import read_map, md5
from hexgrid import HexGrid, hexdist


def check_map():
    m = read_map(OUT / (BASE + ".Civ5Map"))
    assert m["victories"] == ["VICTORY_TIME"] and m["year"] == 1837 and m["speed"] == "GAMESPEED_STANDARD"
    assert (m["players"], m["city_states"], m["city_count"], m["unit_count"]) == (4, 8, 12, 40)
    w, h = m["width"], m["height"]
    grid = HexGrid(w, h, 1)
    water = set()
    goals = set()
    plots = m["scenario"][-w * h * 8 :]
    city_pos = {}
    for i in range(w * h):
        t = i % w, i // w
        cid, uid, owner = struct.unpack_from("<HHB", plots, 8 * i)
        if cid != 65535:
            city_pos[cid] = t
            row = m["city_data"][4 + cid * 136 :]
            assert row[64] == owner and struct.unpack_from("<H", row, 66)[0] == (10 if cid < 4 else 3)
        if not m["plots"][8 * i + 5]:
            water.add(t)
            if hexdist(t, (139, 23)) <= 3 and owner == 255:
                goals.add(t)
    # Decode the actual map, independently of the generator. No Lua callbacks or moves.
    teams = m["teams"]
    offset = 5 * ((teams * (teams - 1) // 2 + 7) // 8) + 256 * m["players"]
    fog = m["scenario"][offset:offset + w * h * teams // 8]
    islands = {(x, y) for x in range(60) for y in range(h) if (x, y) not in water}
    assert len(islands) == 41
    chart = {(x, y) for x in range(60) for y in range(h)
             if any(hexdist((x, y), t) <= 2 for t in islands)}
    for team in range(teams):
        base = team * w * h
        seen = {(i % w, i // w) for i in range(w * h)
                if fog[(base+i)//8] & (1 << ((base+i)%8))}
        assert seen == (chart if team < 4 else set()), team
    print("Turn zero, all four powers:", len(islands), "land and", len(chart-islands), "coastal tiles. No mainland.")
    for cap in CAPITALS:
        island = {cap}
        frontier = [cap]
        for t in frontier:
            for n in grid.neighbors(*t):
                if n not in water and n not in island:
                    island.add(n)
                    frontier.append(n)
        for t in island:
            if hexdist(cap, t) >= 4 and min(hexdist(t, c) for c in CAPITALS) >= 3:
                k = 8 * (t[1] * w + t[0])
                assert m["plots"][k + 4] == 2 and m["plots"][k + 1] == 255
                assert plots[k+2:k+4] == b"\xff\xff"
    assert goals and city_pos[10] == (139, 23)
    assert [city_pos[i] for i in range(4)] == CAPITALS
    for pos, kind in [((86, 53), "EL_DORADO"), ((104, 28), "POTOSI")]:
        assert m["wonders"][m["plots"][(pos[1] * w + pos[0]) * 8 + 6]] == "FEATURE_" + kind
    queue = deque(goals)
    distance = {t: 0 for t in goals}
    while queue:
        t = queue.popleft()
        for n in grid.neighbors(*t):
            if n in water and n not in distance:
                queue.append(n)
                distance[n] = distance[t] + 1
    for i, cap in enumerate(CAPITALS):
        assert any(n in distance for n in grid.neighbors(*cap))
        fleet = []
        for n in range(m["unit_count"]):
            row = m["unit_data"][4 + 84 * n :]
            if row[16] == i:
                kind = m["units"][struct.unpack_from("<I", row, 12)[0]]
                if kind in ["UNIT_GREAT_ADMIRAL", "UNIT_FRIGATE", "UNIT_CARAVEL"]:
                    offset = next(j for j in range(w * h) if struct.unpack_from("<H", plots, j * 8 + 2)[0] == n)
                    fleet.append(distance[offset % w, offset // w])
        assert len(fleet) == 3
        print(PLAYERS[i]["name"], "sea steps to East Cape:", fleet)


def check_files():
    info = ET.parse(OUT / (BASE + ".modinfo"))
    for node in info.findall("Files/File"):
        f = OUT / node.text
        assert md5(f) == node.get("md5")
        if f.suffix == ".lua":
            subprocess.run(["luac", "-p", str(f)], check=True)
        if f.suffix == ".xml":
            ET.parse(f)
    texts = ET.parse(OUT / "IslesText.xml").getroot()
    assert {v.get("Tag") for v in texts[0]} == {v.get("Tag") for v in texts[1]}
    picker = (OUT / "IslesLoadScreen.lua").read_text()
    rules = ET.parse(OUT / "Isles.xml")
    for player in PLAYERS:
        civ = player["civ"]
        assert "TXT_KEY_DIS_" + civ.removeprefix("CIVILIZATION_") + "_BRIEF" in picker
        tag = rules.find(f"./Civilizations/Update/Where[@Type='{civ}']/../Set").get("DawnOfManQuote")
        for lang, table in enumerate(texts):
            speech = table.find(f"Replace[@Tag='{tag}']").get("Text")
            assert speech.replace("[NEWLINE]", "\n") == SPEECHES[player["key"]][lang]
    speed = ET.parse(OUT / "Isles.xml").find("GameSpeed_Turns/Row")
    assert int(speed.findtext("MonthIncrement")) == MONTHS and int(speed.findtext("TurnsPerIncrement")) == TURNS
    assert YEAR + TURNS * MONTHS / 12 == 1887
    assert f"PreGame.SetMaxTurns({TURNS})" in (OUT / "IslesLoadScreen.lua").read_text()
    print("Manifest, calendar, XML, Lua and language keys OK")


def check_database():
    assets = Path(
        os.environ.get(
            "CIV5_ASSETS",
            Path.home()
            / "Library/Application Support/Steam/steamapps/common/Sid Meier's Civilization V/Civilization V.app/Contents/Assets/Assets",
        )
    )
    xml = assets / "DLC/Expansion2/Gameplay/XML"
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE Defines(Name TEXT PRIMARY KEY, Value INTEGER)")
    schema = (assets / "SQL/Civ5EngineDatabaseSchema.sql").read_text()
    pos = schema.index("CREATE TABLE ArtDefine_StrategicView")
    db.execute(schema[pos : schema.index(";", pos) + 1])
    tables = {
        "Buildings",
        "Units",
        "UnitClasses",
        "UnitGameplay2DScripts",
        "Technology_TradeRouteDomainExtraRange",
        "Building_SeaPlotYieldChanges",
        "IconTextureAtlases",
    }
    for path in [
        xml / "Buildings/CIV5Buildings.xml",
        xml / "Units/CIV5Units.xml",
        xml / "Technologies/CIV5Technologies.xml",
        assets / "Gameplay/XML/Units/CIV5UnitClasses.xml",
        assets / "Gameplay/XML/GameInfo/CIV5IconTextureAtlases.xml",
        assets / "Sounds/XML/UnitGameplay.xml",
    ]:
        for table in ET.parse(path).findall("Table"):
            name = table.get("name")
            if name not in tables:
                continue
            cols = []
            for col in table.findall("Column"):
                c = '"' + col.get("name") + '" ' + col.get("type")
                if col.get("primarykey") == "true":
                    c += " PRIMARY KEY"
                if col.get("notnull") == "true":
                    c += " NOT NULL"
                if "default" in col.attrib:
                    c += " DEFAULT '" + col.get("default").replace("'", "''") + "'"
                cols.append(c)
            db.execute("CREATE TABLE " + name + " (" + ",".join(cols) + ")")
            tables.remove(name)
    assert not tables, tables
    db.executescript((OUT / "Colonies.sql").read_text())
    assert db.execute('SELECT DefaultUnitAI FROM Units WHERE Type="UNIT_TREASURE"').fetchone() == ("UNITAI_TREASURE",)
    print("Colonies.sql passes installed BNW column checks")


if __name__ == "__main__":
    check_map()
    check_files()
    check_database()
