#!/usr/bin/env python3
"""Canarias 1400: the Canary Islands before the Castilian conquest, for Civilization V (Brave New World).

Seven islands, seven native peoples, each starting from a Settler and a Warrior in the Ancient era at its historical
seat of power.  Real geography from NOAA ETOPO 2022 at 15 arc-seconds (land, relief and bathymetry come from the one
raster), one natural wonder per island at its real site, hand-balanced strategic resources per island, stock rules,
normal barbarians, one turn = one year from 1400. Two scenarios in the mod (tools/unbound.py): the historical one, capped at the Classical
era, and "Canarias 1400: Unbound" with no historical limit; each has its own map file, the same map with its own header, and the map
carries the late strategic resources (coal, oil, aluminium, uranium), hidden in the historical scenario.

Factions (donor civ in brackets): Tenerife / Guanches (Shoshone), Gran Canaria / Canarii (Egypt), La Palma / Benahoaritas (Ethiopia),
La Gomera / Gomeros (Inca), El Hierro / Bimbaches (Celts), Fuerteventura / Majos of Erbania (Morocco), Lanzarote / Majos of Titerogaka (Carthage).
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import hexdist, rnd  # noqa: E402
from civ5map import md5, relbits, team_records, tile_bytes, write_map  # noqa: E402
from scenario_map import etopo_sampler  # noqa: E402
import unbound  # noqa: E402
from island_map import (IslandMap, Resources, pick, place_huts, unit_records, city_records, player_records, plot_records, copy_files,  # noqa: E402
                        leader_art, modinfo_files, draw_preview, NONE, TERRAINS, FEATURES, WONDERS, GRASS, PLAINS, DESERT, COAST, OCEAN,
                        OASIS, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
MOD_NAME = 'Canarias 1400'; MOD_ID = 'c4a2e9d1-1400-4b7f-8e63-5d1a9f0c2b77'
OUT_DIR = os.path.join(HERE, 'mod', 'Canarias 1400 (v 2)'); os.makedirs(OUT_DIR, exist_ok=True)
# the two scenarios: map file, game speed (the mod's own, text/build_text.py), victories, options
OUT_MAP = os.path.join(OUT_DIR, 'Canarias1400.Civ5Map'); OUT_MAP_UNBOUND = os.path.join(OUT_DIR, 'Canarias1400_Unbound.Civ5Map'); OUT_PNG = os.path.join(HERE, 'Canarias1400_preview.png')

# ============================================================== grid: equirectangular, ~3 km hexes
# 160 hexes wide: a 196x101 version of this map (2.5 km hexes, 19,796 plots) crashed the game engine at game start; 160x83 runs.
geo = IslandMap((-18.30, -13.30, 27.55, 29.52), lat0=28.5, ky=110.9, hex_km=float(os.environ.get('CA_HEX_KM', '3.06')))   # 3.06 km -> 160 hexes wide
W, H, HW = geo.W, geo.H, geo.HW
center, neighbors = geo.grid.center, geo.grid.neighbors
hex_ll, find_tile = geo.hex_ll, geo.find_tile

# ============================================================== relief raster (land, elevation, depth all from ETOPO 2022)
etopo_at = etopo_sampler(f'{DATA}/etopo_ca.tif', -18.45, 29.50, 0.005, 1040, 390)   # 0.005 deg (~0.5 km)
landfrac, emean, emax, emin, depth = geo.sample(etopo_at)
is_land = landfrac >= 0.5
# keep the two inhabited islets (La Graciosa, Lobos) even where the hex is mostly water
for lon, lat in ((-13.51, 29.25), (-13.41, 28.75)):
    t = hex_ll(lon, lat)
    if landfrac[t[1], t[0]] >= 0.2: is_land[t[1], t[0]] = True

# ============================================================== islands
ISLANDS = [  # key, name, centre lon/lat, climate class: 'arid' (eastern), 'dry' (Gran Canaria, Tenerife south) or 'green' (western)
    ('TENERIFE', 'Tenerife', (-16.55, 28.30)), ('GRANCANARIA', 'Gran Canaria', (-15.60, 27.95)), ('LAPALMA', 'La Palma', (-17.86, 28.66)),
    ('LAGOMERA', 'La Gomera', (-17.22, 28.12)), ('ELHIERRO', 'El Hierro', (-18.02, 27.75)), ('FUERTEVENTURA', 'Fuerteventura', (-14.15, 28.40)),
    ('LANZAROTE', 'Lanzarote', (-13.65, 29.03)),
]
IKEY = {k: i for i, (k, _, _) in enumerate(ISLANDS)}
ARID = {'FUERTEVENTURA', 'LANZAROTE'}
island, centres = geo.label_islands(is_land, ISLANDS, emax)
isl_lat = {i: c[1] for i, c in centres.items()}

# ============================================================== terrain
RESOURCES = ['RESOURCE_IRON', 'RESOURCE_HORSE', 'RESOURCE_COAL', 'RESOURCE_OIL', 'RESOURCE_ALUMINUM', 'RESOURCE_URANIUM',
             'RESOURCE_WHEAT', 'RESOURCE_COW', 'RESOURCE_SHEEP', 'RESOURCE_DEER', 'RESOURCE_FISH', 'RESOURCE_STONE', 'RESOURCE_BANANA',
             'RESOURCE_WHALE', 'RESOURCE_PEARLS', 'RESOURCE_DYE', 'RESOURCE_SALT', 'RESOURCE_WINE', 'RESOURCE_SPICES', 'RESOURCE_INCENSE', 'RESOURCE_MARBLE', 'RESOURCE_CRAB', 'RESOURCE_COPPER']
RID = {r.split('_', 1)[1]: i for i, r in enumerate(RESOURCES)}
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
for y in range(H):
    for x in range(W):
        if not is_land[y, x]:
            near = any(is_land[b, a] for a, b in neighbors(x, y)) or any(is_land[b2, a2] for a, b in neighbors(x, y) for a2, b2 in neighbors(a, b))
            terrain[y, x] = COAST if (near or depth[y, x] > -120) else OCEAN; continue
        key = ISLANDS[island[y, x]][0]; mn, mx, me = emin[y, x], emax[y, x], emean[y, x]; rl = mx - mn
        windward = center(x, y)[1] > isl_lat[island[y, x]]        # the trade winds water the northern slopes
        # relief: the volcanic islands are steep; peaks and the deep ravines are mountains, most of the rest is hills
        if me >= 2200 or (rl >= 800 and me >= 700): elev[y, x] = 2
        elif rl >= 330 or me >= 1000 or (rl >= 200 and rnd(x, y, 'hill') < 0.5): elev[y, x] = 1
        elif rnd(x, y, 'hill') < 0.10: elev[y, x] = 1
        if key in ARID:
            wts = {DESERT: 0.68, PLAINS: 0.30, GRASS: 0.02}
            if elev[y, x] == 1: wts = {DESERT: 0.55, PLAINS: 0.45}
            pf = 0.0
        elif key == 'GRANCANARIA' or (key == 'TENERIFE' and not windward):
            if me >= 2000: wts = {DESERT: 0.8, PLAINS: 0.2}; pf = 0.0            # Las Canadas lava fields
            elif me >= 900: wts = {PLAINS: 0.6, GRASS: 0.3, DESERT: 0.1}; pf = 0.55   # the pine belt
            elif windward: wts = {GRASS: 0.45, PLAINS: 0.5, DESERT: 0.05}; pf = 0.25 if me >= 400 else 0.08
            else: wts = {PLAINS: 0.55, DESERT: 0.35, GRASS: 0.10}; pf = 0.12 if me >= 500 else 0.02
        else:   # the green western islands and the north of Tenerife
            if me >= 2000: wts = {DESERT: 0.7, PLAINS: 0.3}; pf = 0.0
            elif me >= 900: wts = {PLAINS: 0.55, GRASS: 0.45}; pf = 0.6
            elif windward: wts = {GRASS: 0.65, PLAINS: 0.35}; pf = 0.6 if me >= 300 else 0.3    # laurel forest on the trade-wind slopes
            else: wts = {GRASS: 0.4, PLAINS: 0.52, DESERT: 0.08}; pf = 0.35 if me >= 500 else 0.08
        t = pick(x, y, 'terr', wts); terrain[y, x] = t
        if elev[y, x] == 2: continue
        if t != DESERT and rnd(x, y, 'feat') < pf: feature[y, x] = FOREST
        elif t == DESERT and elev[y, x] == 0 and me < 400 and rnd(x, y, 'oasis') < 0.04: feature[y, x] = OASIS

# shallow sills between neighbouring islands: coast tiles along the shortest crossing, so that embarked units can cross after Optics
# (the real channels are deep ocean, which would delay all contact until Astronomy)
CROSSINGS = [('ELHIERRO', 'LAGOMERA'), ('LAPALMA', 'LAGOMERA'), ('LAGOMERA', 'TENERIFE'), ('TENERIFE', 'GRANCANARIA'), ('GRANCANARIA', 'FUERTEVENTURA'), ('FUERTEVENTURA', 'LANZAROTE')]
geo.cut_sills(island, IKEY, CROSSINGS, is_land, terrain)

# ============================================================== natural wonders, one per island
NATURAL_WONDERS = [  # island, English name, donor wonder, real site, needs coast
    ('TENERIFE', 'Teide', 'FUJI', (-16.642, 28.272), False),
    ('GRANCANARIA', 'Roque Nublo', 'MT_KAILASH', (-15.613, 27.970), False),
    ('LAPALMA', 'Caldera de Taburiente', 'MESA', (-17.865, 28.722), False),
    ('LAGOMERA', 'Garajonay', 'SRI_PADA', (-17.238, 28.126), False),
    ('ELHIERRO', 'Garoe', 'FOUNTAIN_YOUTH', (-17.975, 27.795), False),
    ('FUERTEVENTURA', 'Tindaya', 'ULURU', (-14.058, 28.593), False),
    ('LANZAROTE', 'La Corona', 'VOLCANO', (-13.470, 29.167), True),
]
wonder_tiles = geo.place_wonders(NATURAL_WONDERS, island, IKEY, is_land, wonder, feature, elev, terrain, ((DESERT,), ('MESA', 'FOUNTAIN_YOUTH', 'SRI_PADA')))

# ============================================================== players and starts
PLAYERS = [  # slot order = ISLANDS order
    dict(key='TENERIFE', civ='CIVILIZATION_SHOSHONE', leader='Bencomo', name='Guanches', start=(-16.52, 28.39)),              # Taoro, the Orotava valley
    dict(key='GRANCANARIA', civ='CIVILIZATION_EGYPT', leader='Tenesor Semidan', name='Canarii', start=(-15.65, 28.14)),      # Agaldar
    dict(key='LAPALMA', civ='CIVILIZATION_ETHIOPIA', leader='Tanausu', name='Benahoaritas', start=(-17.91, 28.65)),     # Aridane
    dict(key='LAGOMERA', civ='CIVILIZATION_INCA', leader='Hautacuperche', name='Gomeros', start=(-17.11, 28.09)),            # Ipalan
    dict(key='ELHIERRO', civ='CIVILIZATION_CELTS', leader='Armiche', name='Bimbaches', start=(-17.92, 27.81)),               # Tigulahe
    dict(key='FUERTEVENTURA', civ='CIVILIZATION_MOROCCO', leader='Guize', name='Majos of Erbania', start=(-14.05, 28.44)),   # Tefia
    dict(key='LANZAROTE', civ='CIVILIZATION_CARTHAGE', leader='Guadarfia', name='Majos of Titerogaka', start=(-13.58, 28.98)),  # Zonzamas
]
NP = len(PLAYERS)
starts = []
for p in PLAYERS:
    def ok(x, y, p=p):
        if not is_land[y, x] or island[y, x] != IKEY[p['key']] or elev[y, x] == 2 or wonder[y, x] != NONE: return False
        if any(hexdist((x, y), t) <= 2 for t in wonder_tiles.values()): return False
        return any(not is_land[b, a] for a, b in neighbors(x, y))   # coastal capital
    t = find_tile(*p['start'], ok, 5)
    if t is None: raise SystemExit('cannot place start ' + p['key'])
    starts.append(t); feature[t[1], t[0]] = NONE
    if terrain[t[1], t[0]] == DESERT: terrain[t[1], t[0]] = PLAINS
print('  starts:', {p['key']: s for p, s in zip(PLAYERS, starts)})

# ============================================================== resources: balanced per island
res = Resources(geo, RID, island, is_land, terrain, wonder, resource, resamt, starts); spread = res.spread
flat = lambda x, y: elev[y, x] == 0 and feature[y, x] == NONE
hill = lambda x, y: elev[y, x] == 1 and feature[y, x] == NONE
forest = lambda x, y: feature[y, x] == FOREST and elev[y, x] < 2
nomtn = lambda x, y: elev[y, x] < 2 and feature[y, x] != OASIS
for i, (key, name, _) in enumerate(ISLANDS):
    n = int((island == i).sum()); big = n >= 150; mid = n >= 90
    # strategics: iron for swords and pikes; every island gets some
    spread(i, 'IRON', 2 if big else 1, lambda x, y: hill(x, y) or flat(x, y), amt=4 if big else 2, mind=5)
    # no horses: the islands had none, and the rules file keeps every mounted unit out of reach
    # coal, oil, aluminium and uranium come after the ruins (below): hidden in the historical scenario, which never reaches their techs
    # food: goats (sheep) on the hills, barley (wheat) on the flats, fish everywhere
    spread(i, 'SHEEP', 3 if big else 2 if mid else 1, hill, mind=3)
    spread(i, 'WHEAT', 3 if big else 2 if mid else 1, lambda x, y: flat(x, y) and terrain[y, x] in (GRASS, PLAINS, DESERT), mind=3)
    spread(i, 'COW', 2 if big else 1, lambda x, y: flat(x, y) and terrain[y, x] == GRASS, mind=4)
    spread(i, 'DEER', 2 if big else 1, forest, mind=4)
    spread(i, 'STONE', 2 if big else 1, lambda x, y: nomtn(x, y) and feature[y, x] == NONE, mind=5)
    # luxuries: orchil lichen (dyes) and salt on the arid east, wine and spices on the green west, marble and incense in the middle
    lux = {'FUERTEVENTURA': ['DYE', 'SALT'], 'LANZAROTE': ['SALT', 'DYE'], 'GRANCANARIA': ['MARBLE', 'INCENSE', 'DYE'], 'TENERIFE': ['WINE', 'MARBLE', 'INCENSE'],
           'LAPALMA': ['WINE', 'SPICES'], 'LAGOMERA': ['SPICES', 'DYE'], 'ELHIERRO': ['WINE', 'INCENSE']}[key]
    for k, r in enumerate(lux):
        spread(i, r, 2 if (big and k == 0) else 1, lambda x, y, r=r: nomtn(x, y) and (feature[y, x] == NONE or r in ('DYE', 'SPICES')) and terrain[y, x] != (GRASS if r == 'INCENSE' else 99), mind=4, salt=str(k))
    # the sea: fish, whales, pearls, crabs
    res.sea(i, {'FISH': 4 if big else 3 if mid else 2, 'WHALE': 1 if mid else 0, 'CRAB': 1 if big else 0, 'PEARLS': 1 if key in ('LANZAROTE', 'LAGOMERA', 'ELHIERRO') else 0})
print('  resources:', {r.split('_', 1)[1]: int((resource == i).sum()) for i, r in enumerate(RESOURCES) if (resource == i).any()})

# ============================================================== units and scenario data
# the escort is the people's own warrior where the Warrior class is replaced (the SQL creates those units before the map loads)
START_WARRIOR = {'LAPALMA': 'CAN1400_MAGADO', 'LANZAROTE': 'CAN1400_GUARDIA'}
UNITS = ['UNIT_SETTLER', 'UNIT_WARRIOR'] + ['UNIT_' + u for u in START_WARRIOR.values()]
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}
PROMOS = ['PROMOTION_DRILL_1']
units = []
for i, s in enumerate(starts):
    units.append(dict(type='SETTLER', owner=i, x=s[0], y=s[1])); units.append(dict(type=START_WARRIOR.get(PLAYERS[i]['key'], 'WARRIOR'), owner=i, x=s[0], y=s[1]))
TECHS = ['TECH_AGRICULTURE']    # everyone's free tech anyway; the list must not be empty
BUILDINGS = ['BUILDING_PALACE']
POLICIES = ['POLICY_TRADITION']
IMPROVEMENTS = ['IMPROVEMENT_FARM', 'IMPROVEMENT_GOODY_HUT']
# historical: no science (tech stops after the Classical era), no diplomacy (no World Congress without Printing Press), no culture (no
# tourism to speak of before the Renaissance); VICTORY_TIME is not listed either, so the game does not end at the turn limit.
# Unbound: every victory, the World Congress on.
HEADERS = [(OUT_MAP, 'GAMESPEED_CAN1400_HISTORICAL', ['VICTORY_DOMINATION'], ['GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_NO_LEAGUES'],
            'one turn = one year, development capped at the Classical era, no mounted units. Domination victory only.'),
           (OUT_MAP_UNBOUND, 'GAMESPEED_CAN1400_UNBOUND', [v for v in unbound.ALL_VICTORIES if v != 'VICTORY_TIME'], ['GAMEOPTION_NO_TUTORIAL'],
            'Unbound: from 1400 to 2050 and on, every era, coal, oil, aluminium and uranium, every victory but time, no turn limit.')]
CITY_STATES = []; city_tiles = []; city_at = {}; owner = np.full((H, W), NONE, np.uint8)   # no city-states
P = NP; CS = 0; T = P
unit_data, tile_units = unit_records(units, UID, city_at)
city_data = city_records(CITY_STATES, BUILDINGS)
rel = relbits([], T) * 5           # nobody has met anybody
influence = bytes(P * 64 * 4)
visibility = bytes((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = player_records(PLAYERS, 'CAN1400', starts, POLICIES, CITY_STATES, city_tiles)
improvement = place_huts(geo, is_land, elev, wonder, resource, owner, starts, IMPROVEMENTS)
plot_data = plot_records(geo, city_at, tile_units, owner, improvement)
# the late strategic resources, balanced per island like the early ones, after the ruins so that nothing placed before moves:
# coal on grass and plains hills, oil on the desert flats and offshore, aluminium on plains and desert hills, uranium anywhere
LATE = {}
for i, (key, name, _) in enumerate(ISLANDS):
    n = int((island == i).sum()); big = n >= 150; mid = n >= 90
    LATE[i] = dict(COAL=(2 if big else 1, 4 if mid else 3), OIL=(1 if mid else 0, 4), OIL_SEA=(1, 4 if mid else 3), ALUMINUM=(2 if big else 1, 4 if mid else 3), URANIUM=(1, 2))
late, late_by = unbound.late_strategics(W, H, neighbors, is_land, terrain, elev, feature, wonder, resource, resamt, improvement, RID, starts, LATE, region=island, salt='late', clear=1)
print('  late strategic resources (hidden in the historical scenario):', late, {ISLANDS[i][0]: v for i, v in late_by.items()})
# no randomisation flags: resources and ruins are placed above
for path, speed, victories, options, rules in HEADERS:
    write_map(path, width=W, height=H, players=P, city_states=CS, name=MOD_NAME, world_size='WORLDSIZE_STANDARD', speed=speed, year=1400,
              description=('The Canary Islands in the year 1400, before the Castilian conquest: Tenerife, Gran Canaria, La Palma, La Gomera, El Hierro, Fuerteventura and Lanzarote '
                           'at 3 km per hex from NOAA ETOPO 2022 relief. Seven native peoples start from a Settler in the Ancient era, one natural wonder per island, '
                           'iron but no horses, normal barbarians, ' + rules),
              terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
              tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
              improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=PROMOS,
              unit_data=unit_data, city_data=city_data, victories=victories, options=options,
              scenario=rel + influence + visibility + team_data + player_data + plot_data)
land_n = int(is_land.sum())
print(f'wrote {OUT_MAP} {os.path.getsize(OUT_MAP)} bytes; land {land_n} ({land_n/(W*H):.1%}) mountains {int((elev==2).sum())} hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} coast {int((terrain==COAST).sum())}')
json.dump(dict(starts=starts, wonders={k: list(v) for k, v in wonder_tiles.items()}, W=W, H=H), open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=1)

# ============================================================== preview
draw_preview(OUT_PNG, geo, terrain, feature, elev, wonder, resource, PLAYERS, starts, wonder_tiles, CITY_STATES, city_tiles)

# ============================================================== mod wrapper
UI_FILES = ['Canarias1400LoadScreen.lua', 'Canarias1400LoadScreen.xml', 'Canarias1400UnboundLoadScreen.lua', 'Canarias1400UnboundLoadScreen.xml',
            'Canarias1400_Scenario.lua', 'Canarias1400_Scenario.xml', 'Canarias1400_Rules.xml', 'Canarias1400_Uniques.sql', 'Canarias1400_Policies.sql', 'Canarias1400_Text.xml']
VFS_FILES = ['SocialPolicyPopup.lua', 'SocialPolicyPopup.xml']   # the policy screen with both branch sets (imported into the game's VFS)
art_files = copy_files(HERE, OUT_DIR, UI_FILES, VFS_FILES)
ENTRY_IMAGES = unbound.entry_images(os.path.join(HERE, 'publish', 'cover.jpg'), OUT_DIR, 'CAN1400')   # the pictures of the two entries in Mods > Scenarios
DONOR_LEADER = {'TENERIFE': 'LEADER_POCATELLO', 'GRANCANARIA': 'LEADER_RAMESSES', 'LAPALMA': 'LEADER_SELASSIE', 'LAGOMERA': 'LEADER_PACHACUTI',
                       'ELHIERRO': 'LEADER_BOUDICCA', 'FUERTEVENTURA': 'LEADER_AHMAD_ALMANSUR', 'LANZAROTE': 'LEADER_DIDO'}
scene_files = leader_art(HERE, OUT_DIR, 'CAN1400', 'Canarias 1400', 'Canarias1400_Leaders.xml', PLAYERS, DONOR_LEADER, art_files)
files_xml, leaders_db = modinfo_files(OUT_DIR, 'Canarias1400', UI_FILES, VFS_FILES, art_files, scene_files)
files_xml += ''.join(f'\n    <File md5="{md5(os.path.join(OUT_DIR, fn))}" import="1">{fn}</File>' for fn in [os.path.basename(OUT_MAP_UNBOUND)] + ENTRY_IMAGES)
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="{MOD_ID}" version="2">
  <Properties>
    <Name>Canarias 1400</Name>
    <Teaser>The Canary Islands before the conquest: seven islands, seven native peoples, settler starts, one natural wonder per island. Two scenarios: historical and Unbound.</Teaser>
    <Description>The Canary Islands in 1400, on a {W}x{H} hex map (3 km per hex) built from NOAA ETOPO 2022 relief. Guanches, Canarii, Benahoaritas, Gomeros, Bimbaches and the two Majo kingdoms each start from a Settler and a Warrior in the Ancient era at their historical seat; every island has one natural wonder (Teide, Roque Nublo, Caldera de Taburiente, Garajonay, Garoe, Tindaya, La Corona) and a balanced set of strategic resources. Two scenarios: Canarias 1400, with stock rules, normal barbarians, one turn = one year, development capped at the Classical era, the Paradise Found policies and domination victory only; and Canarias 1400: Unbound, the same islands with no historical limit: every era to the end of the tech tree, coal, oil, aluminium and uranium on the map, the stock policies and ideologies, religions, the World Congress and every victory, from 1400 to 2050. Shallow sills link neighbouring islands so that contact starts with Optics. Start them from Mods, Single Player, Scenarios.</Description>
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
    <Custom_Background_TXT_KEY_CAN1400_TITLE>{ENTRY_IMAGES[0]}</Custom_Background_TXT_KEY_CAN1400_TITLE>
    <Custom_Background_TXT_KEY_CAN1400_UNBOUND_TITLE>{ENTRY_IMAGES[1]}</Custom_Background_TXT_KEY_CAN1400_UNBOUND_TITLE>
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
      <UpdateDatabase>Canarias1400_Rules.xml</UpdateDatabase>
      <UpdateDatabase>Canarias1400_Uniques.sql</UpdateDatabase>
      <UpdateDatabase>Canarias1400_Policies.sql</UpdateDatabase>
{leaders_db}      <UpdateDatabase>Canarias1400_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="Canarias1400LoadScreen.xml">
      <Name>TXT_KEY_CAN1400_TITLE</Name>
      <Description>TXT_KEY_CAN1400_DESC</Description>
    </EntryPoint>
    <EntryPoint type="Custom" file="Canarias1400UnboundLoadScreen.xml">
      <Name>TXT_KEY_CAN1400_UNBOUND_TITLE</Name>
      <Description>TXT_KEY_CAN1400_UNBOUND_DESC</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Canarias1400_Scenario.xml">
      <Name>Canarias 1400 rules</Name>
      <Description>The limits of the historical scenario: the tech cap and the policy set.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'Canarias1400.modinfo'), 'w').write(MODINFO)
print('wrote modinfo')
