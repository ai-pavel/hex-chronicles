"""Hawaii 1778: the Hawaiian Islands on the eve of contact, for Civilization V (Brave New World).

Eight islands, five chiefdoms and three lesser-chief islands as city-states, each major starting from a Settler and a Warrior in
the Ancient era at its historical seat.  Real geography from
NOAA ETOPO 2022 at 15 arc-seconds, trade-wind climate (jungle to windward, dry leeward coasts, snow on Mauna Kea and Mauna Loa),
one natural wonder per island at its real site, no iron and no horses, stock rules, normal barbarians, one turn = one year from
1778, development capped at the Classical era. Two scenarios in the mod (tools/unbound.py): the historical one and "Hawaii 1778:
Unbound" with no historical limit; each has its own map file, the same map with its own header, and the map carries the late
strategic resources (coal, oil, aluminium, uranium), hidden in the historical scenario.

Factions (donor civ in brackets): Kona / Kamehameha (Polynesia), Hilo / Keoua (Japan), Maui / Kahekili (Zulu), Oahu / Kahahana (Carthage),
Kauai / Kamakahelei (Ethiopia).  City-states: Molokai (religious), Lanai and Niihau (maritime).
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import hexdist, rnd  # noqa: E402
from civ5map import md5, relbits, team_records, tile_bytes, write_map  # noqa: E402
import unbound  # noqa: E402
from scenario_map import etopo_sampler  # noqa: E402
from island_map import (IslandMap, Resources, pick, place_huts, unit_records, city_records, player_records, plot_records, copy_files,  # noqa: E402
                        leader_art, modinfo_files, draw_preview, NONE, TERRAINS, FEATURES, WONDERS, GRASS, PLAINS, DESERT, TUNDRA, SNOW,
                        COAST, OCEAN, JUNGLE, OASIS, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
MOD_NAME = 'Hawaii 1778'; MOD_ID = 'e7b3d1a5-1778-4c2e-9f40-8a6b2c5d7e91'
OUT_DIR = os.path.join(HERE, 'mod', 'Hawaii 1778 (v 2)'); os.makedirs(OUT_DIR, exist_ok=True)
# the two scenarios: map file, game speed (the mod's own, text/build_text.py), victories, options
OUT_MAP = os.path.join(OUT_DIR, 'Hawaii1778.Civ5Map'); OUT_MAP_UNBOUND = os.path.join(OUT_DIR, 'Hawaii1778_Unbound.Civ5Map'); OUT_PNG = os.path.join(HERE, 'Hawaii1778_preview.png')

# ============================================================== grid: equirectangular, ~3 km hexes
# 160 hexes wide: a 196x101 version of this map (2.5 km hexes, 19,796 plots) crashed the game engine at game start; 160x83 runs.
geo = IslandMap((-160.40, -154.70, 18.80, 22.35), lat0=20.6, ky=110.7, hex_km=float(os.environ.get('HI_HEX_KM', '4.0')))   # 4 km -> ~148 hexes wide (maps wider than 160 crash the engine)
W, H, HW = geo.W, geo.H, geo.HW
center, neighbors = geo.grid.center, geo.grid.neighbors
lonlat, hex_ll, ring, find_tile = geo.lonlat, geo.hex_ll, geo.ring, geo.find_tile

# ============================================================== relief raster (land, elevation, depth all from ETOPO 2022)
etopo_at = etopo_sampler(f'{DATA}/etopo_hi.tif', -160.45, 22.40, 0.005, 1160, 730)   # 0.005 deg (~0.5 km)
landfrac, emean, emax, emin, depth = geo.sample(etopo_at)
is_land = landfrac >= 0.5
# keep Kahoolawe and Niihau whole even where a hex is mostly water
for lon, lat in ((-156.6, 20.55), (-160.15, 21.9)):
    t = hex_ll(lon, lat)
    if landfrac[t[1], t[0]] >= 0.2: is_land[t[1], t[0]] = True

# ============================================================== islands
ISLANDS = [  # key, name, centre lon/lat
    ('HAWAII', 'Hawaii', (-155.45, 19.6)), ('MAUI', 'Maui', (-156.33, 20.8)), ('OAHU', 'Oahu', (-157.97, 21.48)), ('KAUAI', 'Kauai', (-159.53, 22.05)),
    ('MOLOKAI', 'Molokai', (-157.0, 21.13)), ('LANAI', 'Lanai', (-156.93, 20.83)), ('NIIHAU', 'Niihau', (-160.15, 21.9)), ('KAHOOLAWE', 'Kahoolawe', (-156.6, 20.55)),
]
IKEY = {k: i for i, (k, _, _) in enumerate(ISLANDS)}
island, isl_c = geo.label_islands(is_land, ISLANDS, emax)

# ============================================================== terrain
RESOURCES = ['RESOURCE_IRON', 'RESOURCE_HORSE', 'RESOURCE_COAL', 'RESOURCE_OIL', 'RESOURCE_ALUMINUM', 'RESOURCE_URANIUM',
             'RESOURCE_WHEAT', 'RESOURCE_COW', 'RESOURCE_SHEEP', 'RESOURCE_DEER', 'RESOURCE_FISH', 'RESOURCE_STONE', 'RESOURCE_BANANA',
             'RESOURCE_WHALE', 'RESOURCE_PEARLS', 'RESOURCE_DYE', 'RESOURCE_SALT', 'RESOURCE_WINE', 'RESOURCE_SPICES', 'RESOURCE_INCENSE', 'RESOURCE_MARBLE', 'RESOURCE_CRAB', 'RESOURCE_COPPER', 'RESOURCE_SUGAR']
RID = {r.split('_', 1)[1]: i for i, r in enumerate(RESOURCES)}
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if not is_land[y, x]:
            near = any(is_land[b, a] for a, b in neighbors(x, y)) or any(is_land[b2, a2] for a, b in neighbors(x, y) for a2, b2 in neighbors(a, b))
            terrain[y, x] = COAST if (near or depth[y, x] > -120) else OCEAN; continue
        key = ISLANDS[island[y, x]][0]; mn, mx, me = emin[y, x], emax[y, x], emean[y, x]; rl = mx - mn
        cx, cy = center(x, y); icx, icy = isl_c[island[y, x]]
        windward = (cx - icx) * 0.707 + (cy - icy) * 0.707 > -0.15 * HW * 3   # the north-east trade winds: wet windward, dry leeward
        # relief: shield volcanoes are gentle, the old islands are cut by deep valleys and pali cliffs
        if me >= 3400 or (rl >= 900 and me >= 600): elev[y, x] = 2
        elif rl >= 350 or me >= 1500 or (rl >= 200 and rnd(x, y, 'hill') < 0.5): elev[y, x] = 1
        elif rnd(x, y, 'hill') < 0.08: elev[y, x] = 1
        lava = key == 'HAWAII' and (lonlat(cx, cy)[1] < 19.45 or (lonlat(cx, cy)[0] > -155.4 and lonlat(cx, cy)[1] < 19.6))   # Kau and Puna lava fields
        if me >= 3800: wts = {SNOW: 0.8, TUNDRA: 0.2}; pf = 0.0; pj = 0.0
        elif me >= 2600: wts = {TUNDRA: 0.65, DESERT: 0.35}; pf = 0.0; pj = 0.0
        elif me >= 1500: wts = {PLAINS: 0.6, TUNDRA: 0.25, GRASS: 0.15}; pf = 0.45; pj = 0.0        # koa and ohia forest, the upland pastures
        elif key in ('NIIHAU', 'KAHOOLAWE'): wts = {DESERT: 0.5, PLAINS: 0.5}; pf = 0.0; pj = 0.0
        elif windward:
            if me >= 500: wts = {GRASS: 0.6, PLAINS: 0.4}; pf = 0.55; pj = 0.25
            else: wts = {GRASS: 0.7, PLAINS: 0.3}; pf = 0.1; pj = 0.55                                 # windward lowlands: rainforest and taro valleys
        else:
            if lava: wts = {DESERT: 0.7, PLAINS: 0.3}; pf = 0.0; pj = 0.0
            elif me >= 600: wts = {PLAINS: 0.55, GRASS: 0.35, DESERT: 0.1}; pf = 0.35; pj = 0.05
            else: wts = {PLAINS: 0.5, DESERT: 0.3, GRASS: 0.2}; pf = 0.05; pj = 0.05                    # leeward coasts: Kona, Kihei, Ewa, Waianae
        t = pick(x, y, 'terr', wts); terrain[y, x] = t
        if elev[y, x] == 2: continue
        r2 = rnd(x, y, 'feat')
        if t in (GRASS, PLAINS) and r2 < pj: feature[y, x] = JUNGLE
        elif t not in (DESERT, SNOW) and r2 < pj + pf: feature[y, x] = FOREST
        elif t == DESERT and elev[y, x] == 0 and not lava and rnd(x, y, 'oasis') < 0.03: feature[y, x] = OASIS

# shallow sills between neighbouring islands: coast tiles along the shortest crossing, so that embarked units and canoes can cross after Optics
# (the deep channels, above all the Kauai channel, would otherwise need Astronomy, which is disabled)
CROSSINGS = [('NIIHAU', 'KAUAI'), ('KAUAI', 'OAHU'), ('OAHU', 'MOLOKAI'), ('MOLOKAI', 'LANAI'), ('MOLOKAI', 'MAUI'), ('LANAI', 'MAUI'), ('MAUI', 'KAHOOLAWE'), ('MAUI', 'HAWAII')]
geo.cut_sills(island, IKEY, CROSSINGS, is_land, terrain)

# ============================================================== natural wonders, one per island
NATURAL_WONDERS = [  # island, English name, donor wonder, real site, needs coast
    ('HAWAII', 'Mauna Kea', 'KILIMANJARO', (-155.468, 19.821), False),
    ('HAWAII', 'Kilauea', 'VOLCANO', (-155.287, 19.41), False),
    ('MAUI', 'Haleakala', 'CRATER', (-156.17, 20.71), False),
    ('OAHU', 'Leahi', 'GIBRALTAR', (-157.805, 21.26), True),
    ('KAUAI', 'Waimea Canyon', 'MESA', (-159.66, 22.08), False),
    ('MOLOKAI', 'Kalaupapa', 'MT_KAILASH', (-156.97, 21.17), True),
    ('LANAI', 'Keahiakawelo', 'ULURU', (-156.98, 20.87), False),
]
wonder_tiles = geo.place_wonders(NATURAL_WONDERS, island, IKEY, is_land, wonder, feature, elev, terrain,
                                 ((DESERT, SNOW, TUNDRA), ('MESA', 'CRATER', 'ULURU', 'MT_KAILASH', 'GIBRALTAR')))

# ============================================================== players and starts
PLAYERS = [  # slot order; 'island' is the island of the start, 'side' splits the Big Island between Kona and Hilo
    dict(key='KONA', island='HAWAII', civ='CIVILIZATION_POLYNESIA', leader='Kamehameha', name='Kona', start=(-155.83, 19.95)),          # Kawaihae, Kohala
    dict(key='HILO', island='HAWAII', civ='CIVILIZATION_JAPAN', leader='Keoua', name='Hilo', start=(-155.08, 19.72)),                   # Hilo bay
    dict(key='MAUI', island='MAUI', civ='CIVILIZATION_ZULU', leader='Kahekili', name='Maui', start=(-156.5, 20.89)),                    # Wailuku
    dict(key='OAHU', island='OAHU', civ='CIVILIZATION_CARTHAGE', leader='Kahahana', name='Oahu', start=(-157.84, 21.28)),              # Waikiki
    dict(key='KAUAI', island='KAUAI', civ='CIVILIZATION_ETHIOPIA', leader='Kamakahelei', name='Kauai', start=(-159.36, 22.05)),        # Wailua
]
CITY_STATES = [  # key, minor civ type, trait, site
    ('MOLOKAI', 'MINOR_CIV_HI_MOLOKAI', 'MINOR_TRAIT_RELIGIOUS', (-157.02, 21.09)),   # Kaunakakai
    ('LANAI', 'MINOR_CIV_HI_LANAI', 'MINOR_TRAIT_MARITIME', (-156.97, 20.74)),         # Kaunolu
    ('NIIHAU', 'MINOR_CIV_HI_NIIHAU', 'MINOR_TRAIT_MARITIME', (-160.15, 21.9)),        # Puuwai
]
NP = len(PLAYERS)
starts = []
for p in PLAYERS:
    def ok(x, y, p=p):
        if not is_land[y, x] or island[y, x] != IKEY[p['island']] or elev[y, x] == 2 or wonder[y, x] != NONE: return False
        if any(hexdist((x, y), t) <= 2 for t in wonder_tiles.values()): return False
        return any(not is_land[b, a] for a, b in neighbors(x, y))   # coastal capital
    t = find_tile(*p['start'], ok, 5)
    if t is None: raise SystemExit('cannot place start ' + p['key'])
    starts.append(t); feature[t[1], t[0]] = NONE
    if terrain[t[1], t[0]] == DESERT: terrain[t[1], t[0]] = PLAINS
print('  starts:', {p['key']: s for p, s in zip(PLAYERS, starts)})
# city-states: one city each with a little territory, as in Arcanum
owner = np.full((H, W), NONE, np.uint8); city_at = {}; city_tiles = []
for i, (key, mtype, trait, (lon, lat)) in enumerate(CITY_STATES):
    def ok(x, y, key=key):
        return is_land[y, x] and island[y, x] == IKEY[key] and elev[y, x] != 2 and wonder[y, x] == NONE and not any(hexdist((x, y), t) <= 1 for t in wonder_tiles.values()) \
               and any(not is_land[b, a] for a, b in neighbors(x, y))
    t = find_tile(lon, lat, ok, 5)
    if t is None: raise SystemExit('cannot place city-state ' + key)
    city_at[t] = i; city_tiles.append(t); feature[t[1], t[0]] = NONE
    if terrain[t[1], t[0]] in (DESERT, TUNDRA): terrain[t[1], t[0]] = PLAINS
    for xx, yy in ring(t, 2):
        if is_land[yy, xx] or any(is_land[b, a] for a, b in neighbors(xx, yy)): owner[yy, xx] = 32 + i
print('  city-states:', {k[0]: t for k, t in zip(CITY_STATES, city_tiles)})

# ============================================================== resources: balanced per island
res = Resources(geo, RID, island, is_land, terrain, wonder, resource, resamt, starts + city_tiles); spread = res.spread
flat = lambda x, y: elev[y, x] == 0 and feature[y, x] == NONE
hill = lambda x, y: elev[y, x] == 1 and feature[y, x] == NONE
jungle = lambda x, y: feature[y, x] == JUNGLE and elev[y, x] < 2
forest = lambda x, y: feature[y, x] == FOREST and elev[y, x] < 2
nomtn = lambda x, y: elev[y, x] < 2 and feature[y, x] != OASIS and terrain[y, x] not in (SNOW, TUNDRA)
# no iron and no horses: the islands had no metal and no large animals; Hawaiian food is taro, sweet potato, breadfruit, pigs and the sea
for i, (key, name, _) in enumerate(ISLANDS):
    n = int((island == i).sum()); big = n >= 300; mid = n >= 90; small = n < 40
    q = (lambda a, b, c: a if big else b if mid else c)
    spread(i, 'BANANA', q(6, 3, 1), lambda x, y: jungle(x, y) or (flat(x, y) and terrain[y, x] == GRASS), mind=3)   # taro and breadfruit
    spread(i, 'WHEAT', q(4, 2, 1), lambda x, y: flat(x, y) and terrain[y, x] in (GRASS, PLAINS), mind=4)              # sweet potato fields
    spread(i, 'DEER', q(3, 2, 0), forest, mind=4)                                                                      # pigs and fowl of the forest
    spread(i, 'STONE', q(4, 2, 1), lambda x, y: nomtn(x, y) and feature[y, x] == NONE, mind=5)
    lux = {'HAWAII': ['INCENSE', 'SALT', 'DYE', 'SUGAR', 'INCENSE'], 'MAUI': ['SUGAR', 'INCENSE', 'DYE'], 'OAHU': ['SALT', 'SUGAR', 'DYE'], 'KAUAI': ['INCENSE', 'SUGAR', 'SALT'],
           'MOLOKAI': ['SALT', 'DYE'], 'LANAI': ['DYE'], 'NIIHAU': ['SALT'], 'KAHOOLAWE': []}[key]   # sandalwood (incense), salt pans, olena dye, sugarcane
    for k, r in enumerate(lux):
        spread(i, r, 1, lambda x, y, r=r: nomtn(x, y) and (feature[y, x] == NONE or r in ('DYE', 'SUGAR', 'INCENSE')) and (terrain[y, x] != DESERT or r == 'SALT'), mind=4, salt=str(k))
    res.sea(i, {'FISH': q(8, 4, 2), 'WHALE': q(2, 1, 0), 'CRAB': q(2, 1, 0), 'PEARLS': q(2, 1, 1)})
print('  resources:', {r.split('_', 1)[1]: int((resource == i).sum()) for i, r in enumerate(RESOURCES) if (resource == i).any()})

# ============================================================== units and scenario data
# the escort is the chiefdom's own warrior where the Warrior class is replaced
START_WARRIOR = {'KONA': 'POLYNESIAN_MAORI_WARRIOR'}
UNITS = ['UNIT_SETTLER', 'UNIT_WARRIOR', 'UNIT_WORKER'] + ['UNIT_' + u for u in START_WARRIOR.values()]
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}
PROMOS = ['PROMOTION_DRILL_1']
units = []
for i, s in enumerate(starts):
    units.append(dict(type='SETTLER', owner=i, x=s[0], y=s[1])); units.append(dict(type=START_WARRIOR.get(PLAYERS[i]['key'], 'WARRIOR'), owner=i, x=s[0], y=s[1]))
for i, t in enumerate(city_tiles):
    units.append(dict(type='WARRIOR', owner=32 + i, x=t[0], y=t[1])); units.append(dict(type='WORKER', owner=32 + i, x=t[0], y=t[1]))
TECHS = ['TECH_AGRICULTURE']    # everyone's free tech anyway; the list must not be empty
BUILDINGS = ['BUILDING_PALACE', 'BUILDING_MONUMENT', 'BUILDING_WALLS']
POLICIES = ['POLICY_TRADITION']
IMPROVEMENTS = ['IMPROVEMENT_FARM', 'IMPROVEMENT_GOODY_HUT']
# historical: no science (tech stops after the Classical era), no diplomacy (no World Congress without Printing Press), no culture (no
# tourism to speak of before the Renaissance); VICTORY_TIME is not listed either, so the game does not end at the turn limit.
# Unbound: every victory, the World Congress on.
HEADERS = [(OUT_MAP, 'GAMESPEED_HI1778_HISTORICAL', ['VICTORY_DOMINATION'], ['GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_NO_LEAGUES'],
            'one turn = one year, development capped at the Classical era. Domination victory only.'),
           (OUT_MAP_UNBOUND, 'GAMESPEED_HI1778_UNBOUND', [v for v in unbound.ALL_VICTORIES if v != 'VICTORY_TIME'], ['GAMEOPTION_NO_TUTORIAL'],
            'Unbound: from 1778 to 2050 and on, every era, iron and horses, coal, oil, aluminium and uranium, every victory but time, no turn limit.')]
P = NP; CS = len(CITY_STATES); T = P + CS
unit_data, tile_units = unit_records(units, UID, city_at)
city_data = city_records(CITY_STATES, BUILDINGS)
rel = relbits([], T) * 5           # nobody has met anybody
influence = bytes(P * 64 * 4)
visibility = bytes((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = player_records(PLAYERS, 'HI1778', starts, POLICIES, CITY_STATES, city_tiles)
improvement = place_huts(geo, is_land, elev, wonder, resource, owner, starts + city_tiles, IMPROVEMENTS)
plot_data = plot_records(geo, city_at, tile_units, owner, improvement)
# the late strategic resources, balanced per chiefdom like the early ones (the Big Island halved between Kona and Hilo), after the ruins
# so that nothing placed before moves: coal on grass and plains hills, oil on the lava flats and offshore, aluminium on plains and desert
# hills, uranium anywhere; a little on the islands of the city-states
region = island.copy(); BIG = IKEY['HAWAII']; HILO_REGION = len(ISLANDS)
for y in range(H):
    for x in range(W):
        if island[y, x] == BIG and hexdist((x, y), starts[1]) < hexdist((x, y), starts[0]): region[y, x] = HILO_REGION
MAJOR_Q = dict(COAL=(2, 4), OIL=(1, 4), OIL_SEA=(1, 4), ALUMINUM=(2, 4), URANIUM=(1, 2))
MID_Q = dict(COAL=(1, 4), OIL=(1, 3), OIL_SEA=(1, 4), ALUMINUM=(1, 4), URANIUM=(1, 2))
LATE = {BIG: MAJOR_Q, HILO_REGION: MAJOR_Q, IKEY['MAUI']: MID_Q, IKEY['OAHU']: MID_Q, IKEY['KAUAI']: MID_Q,
        IKEY['MOLOKAI']: dict(COAL=(1, 3), OIL_SEA=(1, 3)), IKEY['LANAI']: dict(ALUMINUM=(1, 3)), IKEY['NIIHAU']: dict(OIL_SEA=(1, 3)), IKEY['KAHOOLAWE']: dict(URANIUM=(1, 2))}
late, late_by = unbound.late_strategics(W, H, neighbors, is_land, terrain, elev, feature, wonder, resource, resamt, improvement, RID, starts + city_tiles, LATE, region=region, salt='late', clear=1)
print('  late strategic resources (hidden in the historical scenario):', late, {('HILO' if r == HILO_REGION else ISLANDS[r][0]): v for r, v in late_by.items()})
# the Unbound map only: iron and horses, which the islands never had (the historical map keeps none), placed like the late resources
# on copies of the resource arrays: iron on flats and hills, horses on open grass and plains; mounted units still need Astronomy
res_unbound, amt_unbound = resource.copy(), resamt.copy()
IH_MAJOR = dict(IRON=(2, 4), HORSE=(2, 2)); IH_MID = dict(IRON=(1, 4), HORSE=(1, 2))
IH = {BIG: IH_MAJOR, HILO_REGION: IH_MAJOR, IKEY['MAUI']: IH_MID, IKEY['OAHU']: IH_MID, IKEY['KAUAI']: IH_MID, IKEY['MOLOKAI']: dict(HORSE=(1, 2)), IKEY['LANAI']: dict(IRON=(1, 2))}
ih, ih_by = unbound.late_strategics(W, H, neighbors, is_land, terrain, elev, feature, wonder, res_unbound, amt_unbound, improvement, RID, starts + city_tiles, IH, region=region, salt='ironhorse', clear=1)
print('  iron and horses (the Unbound map only):', ih, {('HILO' if r == HILO_REGION else ISLANDS[r][0]): v for r, v in ih_by.items()})
assert not any(r in (RID['IRON'], RID['HORSE']) for r in resource.flat)   # the historical map has none
# no randomisation flags: resources and ruins are placed above
for path, speed, victories, options, rules in HEADERS:
    res_map, amt_map = (res_unbound, amt_unbound) if path == OUT_MAP_UNBOUND else (resource, resamt)
    write_map(path, width=W, height=H, players=P, city_states=CS, name=MOD_NAME, world_size='WORLDSIZE_STANDARD', speed=speed, year=1778,
              description=('The Hawaiian Islands in 1778, on the eve of contact: Hawaii, Maui, Oahu, Kauai, Molokai, Lanai, Niihau and Kahoolawe at 4 km per hex from NOAA ETOPO 2022 relief. '
                           'Five chiefdoms start from a Settler in the Ancient era, three lesser islands are city-states, one natural wonder per island, ' +
                           ('no iron and no horses, ' if path == OUT_MAP else '') + 'normal barbarians, ' + rules),
              terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
              tiles=tile_bytes(W, H, terrain, res_map, feature, river, elev, is_land, wonder, amt_map),
              improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=PROMOS,
              unit_data=unit_data, city_data=city_data, victories=victories, options=options,
              scenario=rel + influence + visibility + team_data + player_data + plot_data)
land_n = int(is_land.sum())
print(f'wrote {OUT_MAP} {os.path.getsize(OUT_MAP)} bytes; land {land_n} ({land_n/(W*H):.1%}) mountains {int((elev==2).sum())} hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} coast {int((terrain==COAST).sum())}')
json.dump(dict(starts=starts, city_tiles=city_tiles, wonders={k: list(v) for k, v in wonder_tiles.items()}, W=W, H=H), open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=1)

# ============================================================== preview
draw_preview(OUT_PNG, geo, terrain, feature, elev, wonder, resource, PLAYERS, starts, wonder_tiles, CITY_STATES, city_tiles)

# ============================================================== mod wrapper
UI_FILES = ['Hawaii1778LoadScreen.lua', 'Hawaii1778LoadScreen.xml', 'Hawaii1778UnboundLoadScreen.lua', 'Hawaii1778UnboundLoadScreen.xml',
            'Hawaii1778_Scenario.lua', 'Hawaii1778_Scenario.xml', 'Hawaii1778_Rules.xml', 'Hawaii1778_Uniques.sql', 'Hawaii1778_Policies.sql', 'Hawaii1778_Text.xml']
VFS_FILES = ['SocialPolicyPopup.lua', 'SocialPolicyPopup.xml']   # the policy screen with both branch sets (imported into the game's VFS)
art_files = copy_files(HERE, OUT_DIR, UI_FILES, VFS_FILES)
ENTRY_IMAGES = unbound.entry_images(os.path.join(HERE, 'publish', 'cover.jpg'), OUT_DIR, 'HI1778', keep=81)   # the pictures of the two entries in Mods > Scenarios
DONOR_LEADER = {'KONA': 'LEADER_KAMEHAMEHA', 'HILO': 'LEADER_ODA_NOBUNAGA', 'MAUI': 'LEADER_SHAKA', 'OAHU': 'LEADER_DIDO', 'KAUAI': 'LEADER_SELASSIE'}
scene_files = leader_art(HERE, OUT_DIR, 'HI1778', 'Hawaii 1778', 'Hawaii1778_Leaders.xml', PLAYERS, DONOR_LEADER, art_files)
files_xml, leaders_db = modinfo_files(OUT_DIR, 'Hawaii1778', UI_FILES, VFS_FILES, art_files, scene_files)
files_xml += ''.join(f'\n    <File md5="{md5(os.path.join(OUT_DIR, fn))}" import="1">{fn}</File>' for fn in [os.path.basename(OUT_MAP_UNBOUND)] + ENTRY_IMAGES)
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="{MOD_ID}" version="2">
  <Properties>
    <Name>Hawaii 1778</Name>
    <Teaser>The Hawaiian Islands on the eve of contact: five chiefdoms, three lesser islands, one natural wonder per island. Two scenarios: historical and Unbound.</Teaser>
    <Description>The Hawaiian Islands in 1778, on a {W}x{H} hex map (4 km per hex) built from NOAA ETOPO 2022 relief: trade-wind rainforest to windward, dry coasts to leeward, snow on Mauna Kea. Kamehameha's Kona and Keoua's Hilo share the Big Island; Kahekili's Maui, Kahahana's Oahu and Kamakahelei's Kauai each start from a Settler and a Warrior in the Ancient era; Molokai, Lanai and Niihau are city-states. One natural wonder per island (Mauna Kea, Kilauea, Haleakala, Leahi, Waimea Canyon, Kalaupapa, Keahiakawelo), no iron and no horses, normal barbarians. Two scenarios: Hawaii 1778, with stock rules, one turn = one year, development capped at the Classical era, the Paradise Found policies and domination victory only; and Hawaii 1778: Unbound, the same islands with no historical limit: every era to the end of the tech tree, coal, oil, aluminium and uranium on the map, the stock policies and ideologies, religions, the World Congress and every victory, from 1778 to 2050. Start them from Mods, Single Player, Scenarios.</Description>
    <Authors>cryptoboy2283</Authors>
    <SpecialThanks>NOAA ETOPO 2022, Civ5MapImage, Black Forest Labs FLUX (leader art)</SpecialThanks>
    <AffectsSavedGames>1</AffectsSavedGames>
    <MinCompatibleSaveVersion>0</MinCompatibleSaveVersion>
    <SupportsSinglePlayer>1</SupportsSinglePlayer>
    <SupportsMultiplayer>0</SupportsMultiplayer>
    <SupportsHotSeat>0</SupportsHotSeat>
    <SupportsMac>1</SupportsMac>
    <ReloadAudioSystem>0</ReloadAudioSystem>
    <ReloadLandmarkSystem>0</ReloadLandmarkSystem>
    <ReloadLeaderSystem>{1 if art_files else 0}</ReloadLeaderSystem>
    <ReloadStrategicViewSystem>0</ReloadStrategicViewSystem>
    <ReloadUnitSystem>0</ReloadUnitSystem>
    <Custom_Background_TXT_KEY_HI1778_TITLE>{ENTRY_IMAGES[0]}</Custom_Background_TXT_KEY_HI1778_TITLE>
    <Custom_Background_TXT_KEY_HI1778_UNBOUND_TITLE>{ENTRY_IMAGES[1]}</Custom_Background_TXT_KEY_HI1778_UNBOUND_TITLE>
  </Properties>
  <Dependencies>
    <Dlc id="0E3751A1-F840-4e1b-9706-519BF484E59D" minversion="0" maxversion="999" />
    <Dlc id="6DA07636-4123-4018-B643-6575B4EC336B" minversion="0" maxversion="999" />
  </Dependencies>
  <References />
  <Blocks />
  <Files>
{files_xml}
  </Files>
  <Actions>
    <OnModActivated>
      <UpdateDatabase>Hawaii1778_Rules.xml</UpdateDatabase>
      <UpdateDatabase>Hawaii1778_Uniques.sql</UpdateDatabase>
      <UpdateDatabase>Hawaii1778_Policies.sql</UpdateDatabase>
{leaders_db}      <UpdateDatabase>Hawaii1778_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="Hawaii1778LoadScreen.xml">
      <Name>TXT_KEY_HI1778_TITLE</Name>
      <Description>TXT_KEY_HI1778_DESC</Description>
    </EntryPoint>
    <EntryPoint type="Custom" file="Hawaii1778UnboundLoadScreen.xml">
      <Name>TXT_KEY_HI1778_UNBOUND_TITLE</Name>
      <Description>TXT_KEY_HI1778_UNBOUND_DESC</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Hawaii1778_Scenario.xml">
      <Name>Hawaii 1778 rules</Name>
      <Description>The limits of the historical scenario: the tech cap and the policy set.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'Hawaii1778.modinfo'), 'w').write(MODINFO)
print('wrote modinfo')
