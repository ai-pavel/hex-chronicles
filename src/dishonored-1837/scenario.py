"""Populate the fixed chart and serialize its initial state using the shared Civ V writers."""

import os
from itertools import combinations
from pathlib import Path

import numpy as np

from campaign import BASE, HERE, OUT, YEAR, TURNS, CAPITALS, FACTIONS, PLAYERS, MINORS, SITES, OPTIONS
from civ5map import read_map, relbits, team_records, tile_bytes, write_map
from hexgrid import hexdist
from scenario_map import (
    TERRAINS,
    FEATURES,
    WONDERS,
    RESOURCES,
    RID,
    NONE,
    COAST,
    GRASS,
    PLAINS,
    TUNDRA,
    DESERT,
    FOREST,
    JUNGLE,
    city_records,
    player_records,
    plot_records,
    unit_records,
)


def populate(grid, regions, terrain, feature, elev, river):
    h, w = terrain.shape
    land = regions > 0
    P, M = len(PLAYERS), len(MINORS)
    teams = P + M
    blank = np.full_like(terrain, NONE)
    owners, wonders, resources, improvements = (blank.copy() for _ in range(4))
    amounts = np.zeros_like(terrain)
    cells = [(x, y) for y in range(h) for x in range(w)]
    # BNW allows distance three across a strait, four on the same island.
    home = {regions[y, x]: (x, y) for x, y in CAPITALS}
    for x, y in cells:
        capital = home.get(regions[y, x])
        if capital and hexdist((x, y), capital) >= 4 and all(hexdist((x, y), c) >= 3 for c in CAPITALS):
            elev[y, x], feature[y, x] = 2, NONE
    mainland = [(x, y) for x, y in cells if regions[y, x] == 5 and elev[y, x] < 2]
    coastal = {t for t in cells if land[t[1], t[0]] and any(not land[y, x] for x, y in grid.neighbors(*t))}
    towns = list(CAPITALS)
    assert all(t in coastal for t in towns)
    for key, name, _, trait, x, y, _ in MINORS:
        sites = (
            p
            for p in mainland
            if (not trait.endswith("MARITIME") or p in coastal) and all(hexdist(p, t) >= 9 for t in towns)
        )
        towns.append(min(sites, key=lambda t: hexdist(t, (x, y))))
    city_at = {p: i for i, p in enumerate(towns)}
    assert min(hexdist(a, b) for a, b in combinations(towns, 2)) >= 4
    landmarks = []
    for kind, name, _, x, y in SITES:
        eligible = (p for p in mainland if all(hexdist(p, t) >= 5 for t in towns + landmarks))
        a, b = min(eligible, key=lambda t: hexdist(t, (x, y)))
        landmarks.append((a, b))
        wonders[b, a] = WONDERS.index("FEATURE_" + kind)
        feature[b, a] = NONE
        elev[b, a] = 2 if kind in ("VOLCANO", "POTOSI") else 0
        print(name, a, b)

    # Place ports and give each capital its nearest ring of coastal fisheries.
    cities = []
    for i, (x, y) in enumerate(towns):
        pl = i if i < P else 32 + i - P
        name = list(FACTIONS.values())[i][5].split("|")[0] if i < P else MINORS[i - P][1]
        cities.append((name, x, y, pl, 150 if i < P else 20, "cap"))
        feature[y, x] = NONE
        for a, b in cells:
            if hexdist((x, y), (a, b)) <= 2 and (land[b, a] or terrain[b, a] == COAST):
                if owners[b, a] == NONE or hexdist((x, y), (a, b)) == 1:
                    owners[b, a] = pl
        print(name, x, y)

    def deposit(p, kind, amount=1, improvement=None):
        x, y = p
        assert p not in city_at and resources[y, x] == wonders[y, x] == NONE
        resources[y, x], amounts[y, x] = RID[kind], amount
        if improvement:
            improvements[y, x] = improvement_names.index(improvement)

    improvement_names = ["IMPROVEMENT_MINE", "IMPROVEMENT_FISHING_BOATS"]
    for i, cap in enumerate(CAPITALS):
        owned = sorted(
            ((x, y) for x, y in cells if owners[y, x] == i and (x, y) != cap), key=lambda t: hexdist(t, cap)
        )
        mines = [p for p in owned if land[p[1], p[0]]]
        for p, kind in zip(mines, ("IRON", "COAL"), strict=False):
            feature[p[1], p[0]] = NONE
            deposit(p, kind, 4, improvement_names[0])
        boats = [p for p in owned if not land[p[1], p[0]]]
        assert len(mines) >= 2 and len(boats) >= 4
        for p, kind in zip(boats, [("WHALE", "PEARLS", "CRAB", "WHALE")[i]] + ["FISH"] * 4):
            deposit(p, kind, 1, improvement_names[1])

    rng = np.random.default_rng(YEAR)
    for k in rng.permutation(len(cells)):
        x, y = cells[k]
        if x < 60 or (x, y) in city_at or wonders[y, x] != NONE or elev[y, x] == 2:
            continue
        if terrain[y, x] == COAST:
            pool = ["FISH"] * 6 + ["WHALE", "PEARLS", "CRAB"]
        elif not land[y, x]:
            continue
        elif feature[y, x] == JUNGLE:
            pool = ["BANANA", "SPICES", "DYE", "GEMS", "URANIUM"]
        elif feature[y, x] == FOREST:
            pool = ["DEER", "FUR", "TRUFFLES", "SILK", "COAL", "IRON"]
        elif elev[y, x]:
            pool = ["IRON", "COAL", "ALUMINUM", "GOLD", "SILVER", "SHEEP", "GEMS"]
        elif terrain[y, x] in (GRASS, PLAINS):
            pool = ["COW", "WHEAT", "HORSE", "STONE", "COTTON", "SUGAR", "OIL", "URANIUM"]
        elif terrain[y, x] in (DESERT, TUNDRA):
            pool = ["OIL", "IRON", "SALT", "INCENSE", "ALUMINUM"]
        else:
            continue
        if rng.random() < 0.2:
            kind = str(rng.choice(pool))
            deposit((x, y), kind, int(rng.integers(3, 7)) if RID[kind] < 6 else 1)

    units = []

    def add(kind, pl, pos):
        units.append(dict(type=kind, owner=pl, x=pos[0], y=pos[1], promos=[]))

    occupied = set(towns)
    for i, cap in enumerate(towns):
        pl = cities[i][3]
        add("GREAT_WAR_INFANTRY", pl, cap)
        add("WORKER", pl, cap)
        if i >= P:
            continue
        for kind in ("SETTLER", "CARAVEL", "GREAT_ADMIRAL", "FRIGATE"):
            valid = [
                t
                for t in cells
                if t not in occupied and elev[t[1], t[0]] != 2
                and owners[t[1], t[0]] in (i, NONE)
                and (regions[t[1], t[0]] == regions[cap[1], cap[0]] if kind == "SETTLER" else not land[t[1], t[0]])
            ]
            tile = min(valid, key=lambda t: (hexdist(t, cap), -t[0]))
            assert hexdist(tile, cap) <= 3
            occupied.add(tile)
            add(kind, i, tile)

    uid = {k: i for i, k in enumerate(sorted({u["type"] for u in units}))}
    unit_data, stacks = unit_records(units, uid, [], {"SETTLER", "WORKER", "GREAT_ADMIRAL"}, set(), city_at)
    buildings = [
        "BUILDING_" + b
        for b in (
            "MONUMENT",
            "WALLS",
            "PALACE",
            "GRANARY",
            "LIBRARY",
            "UNIVERSITY",
            "MARKET",
            "BANK",
            "WORKSHOP",
            "LIGHTHOUSE",
            "HARBOR",
            "BARRACKS",
            "FACTORY",
        )
    ]
    city_data = city_records(
        cities, lambda i: buildings if i < P else buildings[:2], {b: i for i, b in enumerate(buildings)}
    )
    players = player_records(PLAYERS, [[] for _ in PLAYERS], [], cities, towns, MINORS, towns[P:])
    xml = Path(os.environ.get("HEX_XML", HERE.parents[1] / "data/xml"))
    techs = [
        t
        for t in (xml / "TECHS_THROUGH_INDUSTRIAL.txt").read_text().splitlines()
        if t
        and t
        not in {
            "TECH_ELECTRICITY",
            "TECH_REPLACEABLE_PARTS",
            "TECH_RAILROAD",
            "TECH_REFRIGERATION",
            "TECH_TELEGRAPH",
            "TECH_RADIO",
            "TECH_FLIGHT",
            "TECH_COMBUSTION",
        }
    ]
    assert "TECH_ASTRONOMY" in techs
    relations = relbits(combinations(range(P), 2), teams) + relbits([], teams) * 4
    # WorldBuilder stores one row-major bit plane per team, least significant bit first.
    # Give all four playable slots the same starting chart before the UI is created.
    archipelago = {(x, y) for x, y in cells if regions[y, x] in home}
    for _ in range(2):
        archipelago |= {n for t in archipelago for n in grid.neighbors(*t)}
    revealed = np.zeros((teams, h, w), dtype=np.uint8)
    for x, y in archipelago:
        revealed[:P, y, x] = 1
    fog = np.packbits(revealed, bitorder="little").tobytes()
    plots = plot_records(w, h, city_at, stacks, owners, improvements, blank)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (BASE + ".Civ5Map")
    write_map(
        path,
        width=w,
        height=h,
        players=P,
        city_states=M,
        name="Dishonored 1837",
        world_size="WORLDSIZE_HUGE",
        speed="GAMESPEED_STANDARD",
        year=YEAR,
        description=f"The Empire of the Isles and Pandyssia. Highest score after {TURNS} quarters wins.",
        terrains=TERRAINS,
        features=FEATURES,
        wonders=WONDERS,
        resources=RESOURCES,
        tiles=tile_bytes(w, h, terrain, resources, feature, river, elev, land, wonders, amounts),
        improvements=improvement_names,
        units=["UNIT_" + k for k in uid],
        techs=techs,
        policies=[],
        buildings=buildings,
        promotions=[],
        unit_data=unit_data,
        city_data=city_data,
        victories=["VICTORY_TIME"],
        options=OPTIONS,
        scenario=relations + bytes(P * 64 * 4) + fog + team_records(teams, techs) + players + plots,
    )
    m = read_map(path)
    assert (m["players"], m["city_count"], m["unit_count"]) == (P, len(cities), len(units))
