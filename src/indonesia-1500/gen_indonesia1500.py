#!/usr/bin/env python3
"""Indonesia 1500: the archipelago and the Malay Peninsula a decade before the first European ships, for Civilization V (Brave New World).

Eight majors with founded cities in the Medieval era: Majapahit (Indonesia), Demak (Arabia), Sunda (Inca), Malacca (Venice), Aceh
(Ottomans), Brunei (Denmark), Luwu (Russia) and Ternate (Polynesia); eighteen city-states.  A sandbox: no events, no Europeans.
Real geography from NOAA ETOPO 2022 (land, relief, bathymetry) on an equirectangular grid of 30 km hexes, climate from Koppen-Geiger,
rivers from Natural Earth, ten natural wonders at their real sites, resources at their historical sources, shallow sills across
the deep eastern straits.  One turn = one year from 1500; development stops at the end of the Medieval era plus Astronomy and Gunpowder.
Two scenarios in the mod (tools/unbound.py): the historical one and "Indonesia 1500: Unbound" with no historical limit; each has its
own map file, the same map with its own header, and the map carries coal, oil, aluminium and uranium, hidden in the historical scenario.
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import hexdist, rnd  # noqa: E402
from civ5map import bitset, cfix, md5, pow2, relbits, team_records, tile_bytes, write_map  # noqa: E402
import unbound  # noqa: E402
from scenario_map import etopo_sampler, koppen_sampler, trace_rivers, river_test, unit_records  # noqa: E402
from island_map import (IslandMap, pick, place_huts, plot_records, copy_files, leader_art, modinfo_files, draw_preview,  # noqa: E402
                        NONE, TERRAINS, FEATURES, WONDERS, GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN, JUNGLE, MARSH, FOREST)
import struct  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
MOD_NAME = 'Indonesia 1500'; MOD_ID = '5b1e7c3a-1500-4d2f-9a86-0c4e2b7f1d53'
OUT_DIR = os.path.join(HERE, 'mod', 'Indonesia 1500 (v 3)'); os.makedirs(OUT_DIR, exist_ok=True)
# the two scenarios: map file, game speed (the mod's own, text/build_text.py), victories, options
OUT_MAP = os.path.join(OUT_DIR, 'Indonesia1500.Civ5Map'); OUT_MAP_UNBOUND = os.path.join(OUT_DIR, 'Indonesia1500_Unbound.Civ5Map'); OUT_PNG = os.path.join(HERE, 'Indonesia1500_preview.png')
PREFIX = 'IDN1500'

# ============================================================== grid: equirectangular, 30 km hexes, 160 x 80
# from the tip of Aceh to the Bird's Head and from Patani to Rote; the equator runs through the middle, where a conic projection degenerates
geo = IslandMap((94.8, 138.0, -11.3, 7.4), lat0=-1.95, ky=110.6, hex_km=float(os.environ.get('ID_HEX_KM', '30.0')))
W, H, HW = geo.W, geo.H, geo.HW
center, neighbors = geo.grid.center, geo.grid.neighbors
lonlat, hex_ll, ring, find_tile = geo.lonlat, geo.hex_ll, geo.ring, geo.find_tile
def ll(x, y): return lonlat(*center(x, y))

# ============================================================== relief (land, elevation and depth from ETOPO 2022), climate
etopo_at = etopo_sampler(f'{DATA}/etopo_id.tif', 94.75, 7.45, 0.02, 2165, 940)   # 0.02 deg (~2 km)
landfrac, emean, emax, emin, depth = geo.sample(etopo_at)
is_land = landfrac >= 0.45
# islands too small for a 30 km hex that carried a city, a wonder or a spice: one land hex each
FORCED = [(127.36, 0.78), (127.48, -0.63), (129.90, -4.52), (128.15, -3.65), (105.42, -6.10), (120.48, -6.10), (122.70, -5.30),
          (125.50, 3.60), (127.38, 0.32)]   # Ternate, Bacan, Banda Neira, Ambon, Krakatau, Selayar, Buton, Sangihe, Makian
for lon, lat in FORCED:
    t = hex_ll(lon, lat); is_land[t[1], t[0]] = True
    if emax[t[1], t[0]] <= 0: emax[t[1], t[0]] = emean[t[1], t[0]] = 300; emin[t[1], t[0]] = 0
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', geo.box)

# ============================================================== islands
ISLANDS = [  # key, name, centre lon/lat: every land mass goes to the nearest of these
    ('SUMATRA', 'Sumatra', (101.5, -0.5)), ('PENINSULA', 'Malay Peninsula', (102.0, 4.5)), ('JAVA', 'Java', (110.0, -7.3)), ('MADURA', 'Madura', (113.4, -7.0)),
    ('BALI', 'Bali', (115.15, -8.4)), ('LOMBOK', 'Lombok', (116.3, -8.6)), ('SUMBAWA', 'Sumbawa', (117.9, -8.65)), ('SUMBA', 'Sumba', (119.9, -9.7)),
    ('FLORES', 'Flores', (121.2, -8.6)), ('TIMOR', 'Timor', (125.0, -9.4)), ('BORNEO', 'Borneo', (114.0, 0.5)), ('SULAWESI', 'Sulawesi', (121.0, -2.0)),
    ('HALMAHERA', 'Halmahera', (128.1, 0.9)), ('TERNATE', 'Ternate', (127.36, 0.78)), ('BACAN', 'Bacan', (127.5, -0.65)), ('SERAM', 'Seram', (129.5, -3.1)),
    ('BURU', 'Buru', (126.6, -3.4)), ('AMBON', 'Ambon', (128.15, -3.65)), ('BANDA', 'Banda', (129.9, -4.52)), ('NEWGUINEA', 'New Guinea', (135.0, -3.5)),
    ('BANGKA', 'Bangka', (106.1, -2.2)), ('BELITUNG', 'Belitung', (107.9, -2.85)), ('RIAU', 'Riau', (104.4, 0.9)), ('NIAS', 'Nias', (97.6, 1.1)),
    ('MENTAWAI', 'Mentawai', (99.2, -1.5)), ('SIMEULUE', 'Simeulue', (96.1, 2.6)), ('SELAYAR', 'Selayar', (120.48, -6.1)), ('BUTON', 'Buton', (122.8, -5.0)),
    ('SULA', 'Sula', (125.5, -1.9)), ('ARU', 'Aru', (134.4, -6.2)), ('KAI', 'Kai', (132.7, -5.6)), ('TANIMBAR', 'Tanimbar', (131.5, -7.6)),
    ('SULU', 'Sulu', (121.0, 6.0)), ('MINDANAO', 'Mindanao', (124.5, 7.0)), ('KRAKATAU', 'Krakatau', (105.42, -6.1)), ('ALOR', 'Alor', (124.6, -8.3)),
    ('WETAR', 'Wetar', (126.3, -7.8)), ('SANGIHE', 'Sangihe', (125.5, 3.6)), ('PALAWAN', 'Palawan', (117.5, 7.2)), ('CHRISTMAS', 'Christmas Island', (105.6, -10.5)),
]
IKEY = {k: i for i, (k, _, _) in enumerate(ISLANDS)}
island, centres = geo.label_islands(is_land, ISLANDS, emax)

# ============================================================== terrain
RESOURCES = ['RESOURCE_IRON', 'RESOURCE_HORSE', 'RESOURCE_COAL', 'RESOURCE_OIL', 'RESOURCE_ALUMINUM', 'RESOURCE_URANIUM',
             'RESOURCE_WHEAT', 'RESOURCE_COW', 'RESOURCE_SHEEP', 'RESOURCE_DEER', 'RESOURCE_FISH', 'RESOURCE_STONE', 'RESOURCE_BANANA',
             'RESOURCE_WHALE', 'RESOURCE_PEARLS', 'RESOURCE_GOLD', 'RESOURCE_GEMS', 'RESOURCE_IVORY', 'RESOURCE_COTTON', 'RESOURCE_SUGAR',
             'RESOURCE_SALT', 'RESOURCE_DYE', 'RESOURCE_SPICES', 'RESOURCE_CITRUS', 'RESOURCE_INCENSE', 'RESOURCE_TRUFFLES', 'RESOURCE_CRAB',
             'RESOURCE_SILK', 'RESOURCE_COPPER']
RID = {r.split('_', 1)[1]: i for i, r in enumerate(RESOURCES)}
WID = {w.split('_', 1)[1]: i for i, w in enumerate(WONDERS)}
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
def inbox(lon, lat, box): return box[0] <= lon <= box[1] and box[2] <= lat <= box[3]
JAVA_RICE = (105.0, 114.6, -8.9, -5.8)   # Java, open rice country in 1500: little jungle left in the lowlands
BALI_RICE = (114.4, 116.8, -9.0, -8.0)
# peat swamps and swamp forest: east Sumatra, south and west Borneo, the south coast of New Guinea, the Mamberamo
MARSH_BOXES = [(101.0, 106.3, -4.2, 2.2, 0.35), (109.0, 115.2, -3.8, 0.5, 0.30), (136.0, 138.0, -5.5, -3.5, 0.40), (136.8, 138.0, -3.2, -1.4, 0.30)]
for y in range(H):
    for x in range(W):
        if not is_land[y, x]:
            near = any(is_land[b, a] for a, b in neighbors(x, y)) or any(is_land[b2, a2] for a, b in neighbors(x, y) for a2, b2 in neighbors(a, b))
            terrain[y, x] = COAST if (near or depth[y, x] > -120) else OCEAN; continue
        lon, lat = ll(x, y); me, mx, rl = emean[y, x], emax[y, x], emax[y, x] - emin[y, x]
        # relief at 30 km: the volcano cones and the Barisan, Maoke and central Sulawesi ranges are mountains, the uplands hills
        if me >= 1200 or (mx >= 2000 and rl >= 1600): elev[y, x] = 2           # about 6% of the land
        elif me >= 600 or rl >= 1100 or (rl >= 700 and rnd(x, y, 'hill') < 0.3): elev[y, x] = 1   # about a quarter
        k = kop_at(lon, lat)
        if me >= 3800: t = SNOW; pf = pj = 0.0                                  # the glaciers of Puncak Jaya
        elif me >= 3000: t = TUNDRA; pf = pj = 0.0
        elif me >= 1300: t = pick(x, y, 'terr', {GRASS: 0.55, PLAINS: 0.45}); pf, pj = 0.65, 0.0       # montane forest
        elif inbox(lon, lat, JAVA_RICE) or inbox(lon, lat, BALI_RICE):
            t = pick(x, y, 'terr', {GRASS: 0.75, PLAINS: 0.25}); pf, pj = (0.30, 0.05) if elev[y, x] else (0.10, 0.08)   # teak hills, sawah lowlands
        elif k.startswith('Aw') or k.startswith('BS'):                          # the savanna of Nusa Tenggara and south New Guinea
            t = pick(x, y, 'terr', {PLAINS: 0.6, GRASS: 0.3, DESERT: 0.1 if k.startswith('BS') else 0.0}); pf, pj = 0.15, 0.05
        elif k.startswith('Am'):
            t = pick(x, y, 'terr', {GRASS: 0.6, PLAINS: 0.4}); pf, pj = (0.35, 0.15) if elev[y, x] else (0.10, 0.40)
        else:                                                                    # Af: the rainforest of Sumatra, Borneo, the Peninsula, Sulawesi, Maluku, New Guinea
            t = pick(x, y, 'terr', {GRASS: 0.65, PLAINS: 0.35}); pf, pj = (0.45, 0.30) if elev[y, x] else (0.10, 0.75)
        terrain[y, x] = t
        if elev[y, x] == 2: continue
        pm = 0.0
        for lo0, lo1, la0, la1, p in MARSH_BOXES:
            if lo0 <= lon <= lo1 and la0 <= lat <= la1 and elev[y, x] == 0 and me < 40: pm = p
        r = rnd(x, y, 'feat')
        if r < pm: feature[y, x] = MARSH
        elif t in (GRASS, PLAINS) and r < pm + pj: feature[y, x] = JUNGLE
        elif t not in (DESERT, SNOW) and r < pm + pj + pf: feature[y, x] = FOREST

# ============================================================== rivers (Natural Earth): the Musi, Batang Hari, Kampar, Kapuas, Barito, Mahakam, Brantas, Solo
print('tracing rivers...')
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
river_feats = []
for f in json.load(open(f'{DATA}/ne_10m_rivers_lake_centerlines.geojson'))['features']:
    p = f['properties']; nm = p.get('name') or ''
    if 'Canal' in nm or 'canal' in nm or p.get('featurecla') == 'Lake Centerline': continue
    if (p.get('scalerank') or 99) > 9 or f['geometry'] is None: continue
    g = f['geometry']; lines = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    for line in lines:
        if any(LON_MIN < lo < LON_MAX and LAT_MIN < la < LAT_MAX for lo, la in line): river_feats.append((nm or f'r{len(river_feats)}', line))
trace_rivers(geo, river_feats, etopo_at, is_land, river)
has_river = river_test(geo, river)

# shallow sills across the deep straits east of the Wallace line, so that embarked units can cross after Optics (the Sunda Shelf is coast anyway)
CROSSINGS = [('BORNEO', 'SULAWESI'), ('SULAWESI', 'SELAYAR'), ('SELAYAR', 'FLORES'), ('SULAWESI', 'BUTON'), ('SULAWESI', 'SANGIHE'), ('SANGIHE', 'HALMAHERA'),
             ('SULAWESI', 'SULA'), ('SULA', 'BACAN'), ('BACAN', 'HALMAHERA'), ('SULA', 'BURU'), ('BURU', 'SERAM'), ('SERAM', 'AMBON'), ('SERAM', 'BANDA'),
             ('BANDA', 'KAI'), ('KAI', 'ARU'), ('KAI', 'TANIMBAR'), ('HALMAHERA', 'NEWGUINEA'), ('SERAM', 'NEWGUINEA'), ('TIMOR', 'WETAR'), ('FLORES', 'ALOR'),
             ('SUMATRA', 'NIAS'), ('SUMATRA', 'SIMEULUE'), ('SUMATRA', 'MENTAWAI'), ('BORNEO', 'SULU'), ('SULU', 'MINDANAO'), ('SUMBA', 'FLORES')]
CROSSINGS = [c for c in CROSSINGS if (island == IKEY[c[0]]).any() and (island == IKEY[c[1]]).any()]
geo.cut_sills(island, IKEY, CROSSINGS, is_land, terrain)

# ============================================================== natural wonders at their real sites
NATURAL_WONDERS = [  # island, English name, donor wonder, site, needs coast
    ('KRAKATAU', 'Krakatau', 'VOLCANO', (105.42, -6.10), False),
    ('JAVA', 'Bromo', 'CRATER', (112.95, -7.94), False),
    ('JAVA', 'Dieng', 'GEYSER', (109.92, -7.20), False),
    ('SUMATRA', 'Lake Toba', 'LAKE_VICTORIA', (98.85, 2.60), False),
    ('FLORES', 'Kelimutu', 'FOUNTAIN_YOUTH', (121.82, -8.77), False),
    ('NEWGUINEA', 'Puncak Jaya', 'KILIMANJARO', (137.16, -4.08), False),
    ('BALI', 'Gunung Agung', 'MT_KAILASH', (115.51, -8.34), False),
    ('LOMBOK', 'Rinjani', 'SRI_PADA', (116.46, -8.41), False),
    ('PENINSULA', 'Gunung Ledang', 'SOLOMONS_MINES', (102.60, 2.37), False),
    ('BORNEO', 'Kinabalu', 'FUJI', (116.56, 6.08), False),
]
# small islands merge into their neighbours on 30 km hexes (Bali and Lombok with Java, Krakatau with Sumatra), so a wonder goes to the land mass at its site
SITE_ISLAND = {name: int(island[t[1], t[0]]) for _, name, _, (lon, lat), _ in NATURAL_WONDERS for t in [find_tile(lon, lat, lambda x, y: is_land[y, x], 2)]}
NATURAL_WONDERS = [(name, name, w, site, coast) for _, name, w, site, coast in NATURAL_WONDERS]
wonder_tiles = geo.place_wonders(NATURAL_WONDERS, island, SITE_ISLAND, is_land, wonder, feature, elev, terrain,
                                 ((DESERT, SNOW, TUNDRA), ('CRATER', 'GEYSER', 'LAKE_VICTORIA', 'FOUNTAIN_YOUTH', 'SOLOMONS_MINES')))

# ============================================================== players, cities, city-states
PLAYERS = [  # slot order; cities: (name, lon, lat, population); the first is the capital
    dict(key='MAJAPAHIT', civ='CIVILIZATION_INDONESIA', leader='Ranawijaya', name='Majapahit', cities=[('Daha', 112.01, -7.82, 6), ('Tuban', 112.05, -6.90, 3)]),
    dict(key='DEMAK', civ='CIVILIZATION_ARABIA', leader='Raden Patah', name='Demak', cities=[('Demak', 110.64, -6.89, 5), ('Cirebon', 108.55, -6.71, 3)]),
    dict(key='SUNDA', civ='CIVILIZATION_INCA', leader='Sri Baduga Maharaja', name='Sunda', cities=[('Pakuan', 106.81, -6.62, 5), ('Banten', 106.15, -6.04, 3)]),
    dict(key='MALACCA', civ='CIVILIZATION_VENICE', leader='Mahmud Shah', name='Malacca', cities=[('Malacca', 102.25, 2.19, 8)]),
    dict(key='ACEH', civ='CIVILIZATION_OTTOMAN', leader='Ali Mughayat Syah', name='Aceh', cities=[('Banda Aceh', 95.32, 5.55, 3)]),
    dict(key='BRUNEI', civ='CIVILIZATION_DENMARK', leader='Bolkiah', name='Brunei', cities=[('Brunei', 114.97, 4.88, 5)]),
    dict(key='LUWU', civ='CIVILIZATION_RUSSIA', leader='Dewaraja', name='Luwu', cities=[('Malangke', 120.33, -2.90, 4)]),
    dict(key='TERNATE', civ='CIVILIZATION_POLYNESIA', leader='Bayan Sirrullah', name='Ternate', cities=[('Ternate', 127.36, 0.78, 3)]),
]
DONOR_LEADER = {'MAJAPAHIT': 'LEADER_GAJAH_MADA', 'DEMAK': 'LEADER_HARUN_AL_RASHID', 'SUNDA': 'LEADER_PACHACUTI', 'MALACCA': 'LEADER_ENRICO_DANDOLO',
                'ACEH': 'LEADER_SULEIMAN', 'BRUNEI': 'LEADER_HARALD', 'LUWU': 'LEADER_CATHERINE', 'TERNATE': 'LEADER_KAMEHAMEHA'}
CITY_STATES = [  # key, minor civ type, trait, (EN city, lon, lat)
    ('PASAI', 'MINOR_TRAIT_MERCANTILE', ('Pasai', 97.23, 5.13)), ('KEDAH', 'MINOR_TRAIT_MARITIME', ('Kota Kedah', 100.37, 6.12)),
    ('PATANI', 'MINOR_TRAIT_MERCANTILE', ('Patani', 101.25, 6.87)), ('PAHANG', 'MINOR_TRAIT_MERCANTILE', ('Pekan', 103.38, 3.49)),
    ('MINANGKABAU', 'MINOR_TRAIT_CULTURED', ('Pagaruyung', 100.62, -0.47)), ('JAMBI', 'MINOR_TRAIT_MARITIME', ('Jambi', 103.61, -1.59)),
    ('PALEMBANG', 'MINOR_TRAIT_MARITIME', ('Palembang', 104.76, -2.99)), ('BANJAR', 'MINOR_TRAIT_MARITIME', ('Negara Daha', 115.08, -2.69)),
    ('KUTAI', 'MINOR_TRAIT_CULTURED', ('Kutai Lama', 117.25, -0.58)), ('SULU', 'MINOR_TRAIT_MARITIME', ('Jolo', 121.00, 6.05)),
    ('GOWA', 'MINOR_TRAIT_MILITARISTIC', ('Somba Opu', 119.43, -5.19)), ('BONE', 'MINOR_TRAIT_MILITARISTIC', ('Watampone', 120.33, -4.54)),
    ('BLAMBANGAN', 'MINOR_TRAIT_MILITARISTIC', ('Blambangan', 114.35, -8.20)), ('GELGEL', 'MINOR_TRAIT_RELIGIOUS', ('Gelgel', 115.41, -8.56)),
    ('BIMA', 'MINOR_TRAIT_MILITARISTIC', ('Bima', 118.72, -8.46)), ('WEHALI', 'MINOR_TRAIT_MERCANTILE', ('Laran', 124.90, -9.50)),
    ('BACAN', 'MINOR_TRAIT_MARITIME', ('Bacan', 127.48, -0.63)), ('BANDA', 'MINOR_TRAIT_MERCANTILE', ('Banda Neira', 129.90, -4.52)),
]
CITY_STATES = [(k, f'MINOR_CIV_{PREFIX}_{k}', trait, site) for k, trait, site in CITY_STATES]
NP = len(PLAYERS); NCS = len(CITY_STATES)
# every city on the nearest fitting land tile to its real site, coastal if one is near, at least 3 hexes from every other city
cities = []   # (name, owner, (x, y), population, is_capital)
def place_city(name, lon, lat):
    taken = [c[2] for c in cities]
    def ok(x, y, coast):
        if not is_land[y, x] or elev[y, x] == 2 or wonder[y, x] != NONE or any(hexdist((x, y), t) < 3 for t in taken): return False
        return not coast or any(not is_land[b, a] for a, b in neighbors(x, y))
    for coast, radius in ((True, 1), (False, 1), (True, 2), (False, 3)):
        t = find_tile(lon, lat, lambda x, y: ok(x, y, coast), radius)
        if t: return t
    raise SystemExit('no tile for ' + name)
for i, p in enumerate(PLAYERS):
    for j, (name, lon, lat, pop) in enumerate(p['cities']): cities.append((name, i, place_city(name, lon, lat), pop, j == 0))
for i, (key, mtype, trait, (name, lon, lat)) in enumerate(CITY_STATES): cities.append((name, 32 + i, place_city(name, lon, lat), 3, True))
city_at = {c[2]: k for k, c in enumerate(cities)}
owner = np.full((H, W), NONE, np.uint8)
for name, pl, t, pop, cap in cities:
    feature[t[1], t[0]] = NONE
    if terrain[t[1], t[0]] in (DESERT, TUNDRA, SNOW): terrain[t[1], t[0]] = PLAINS
for r in (1, 2):   # the ring next to each city first, so that a neighbour does not take it
    for name, pl, t, pop, cap in cities:
        for xx, yy in ring(t, r if pl < 32 or r == 1 else 1 + (pop >= 3)):
            if owner[yy, xx] == NONE and (is_land[yy, xx] or any(is_land[b, a] for a, b in neighbors(xx, yy))): owner[yy, xx] = pl
capitals = [c[2] for c in cities if c[1] < 32 and c[4]]
cs_tiles = [c[2] for c in cities if c[1] >= 32]
print('  capitals:', {p['key']: t for p, t in zip(PLAYERS, capitals)})

# ============================================================== resources at their historical sources
def put(res, lon, lat, amt=1, radius=2, water=False, on_city=False):
    def ok(x, y):
        if resource[y, x] != NONE or wonder[y, x] != NONE or ((x, y) in city_at and not on_city): return False
        if water: return not is_land[y, x]
        return is_land[y, x] and elev[y, x] < 2 and terrain[y, x] != SNOW
    t = find_tile(lon, lat, ok, radius)
    if t is None: print('  !! no tile for', res, lon, lat); return
    resource[t[1], t[0]] = RID[res]; resamt[t[1], t[0]] = amt
    if res in ('WHEAT', 'COW', 'HORSE', 'COTTON', 'SUGAR') and feature[t[1], t[0]] in (JUNGLE, FOREST, MARSH): feature[t[1], t[0]] = NONE
HAND = [
    # iron: the nickel iron of Lake Matano and the Luwu hills, central Sulawesi, south-east Borneo, the Minangkabau and Java's few sources
    ('IRON', 121.35, -2.48, 6), ('IRON', 120.9, -2.6, 4), ('IRON', 121.0, -1.6, 2), ('IRON', 115.9, -3.2, 2), ('IRON', 100.8, -0.8, 2), ('IRON', 111.2, -7.6, 2),
    ('IRON', 107.0, -7.0, 2), ('IRON', 103.0, 4.2, 2), ('IRON', 96.0, 4.8, 2), ('IRON', 116.0, 5.3, 2), ('IRON', 127.8, 1.3, 2),
    # horses: Bima and Sumbawa, Sumba, Java, south Sulawesi, Timor, Aceh
    ('HORSE', 118.6, -8.6, 4), ('HORSE', 117.6, -8.7, 2), ('HORSE', 119.9, -9.6, 4), ('HORSE', 112.6, -7.9, 2), ('HORSE', 110.2, -7.2, 2), ('HORSE', 106.9, -6.9, 2),
    ('HORSE', 119.8, -4.4, 2), ('HORSE', 124.6, -9.7, 2), ('HORSE', 95.6, 5.3, 2), ('HORSE', 101.0, 5.6, 2),
    # pepper (spices): Pasai and Pedir, the west coast of Sumatra, Jambi, Lampung, Banten, Banjar; cloves and nutmeg of Maluku as spices and citrus
    ('SPICES', 96.5, 5.2), ('SPICES', 97.8, 4.9), ('SPICES', 100.3, -1.2), ('SPICES', 103.2, -1.9), ('SPICES', 105.2, -5.0), ('SPICES', 106.0, -6.4),
    ('SPICES', 114.8, -3.0), ('SPICES', 129.9, -4.55), ('SPICES', 128.2, -3.6), ('CITRUS', 127.35, 0.8), ('CITRUS', 127.4, 0.35), ('CITRUS', 127.5, -0.6),
    # gold of the Minangkabau, Pahang, west Borneo, Banjar and Gorontalo; diamonds of Landak and Martapura
    ('GOLD', 100.7, -0.6), ('GOLD', 101.0, -0.2), ('GOLD', 102.5, 3.8), ('GOLD', 109.5, 0.9), ('GOLD', 115.2, -3.4), ('GOLD', 122.9, 0.6),
    ('GEMS', 109.8, 0.4), ('GEMS', 114.85, -3.42),
    # elephants (ivory), camphor (truffles), sandalwood (incense), sappanwood (dye), cotton, sugar, salt, silk, tin-copper of the Peninsula
    ('IVORY', 101.5, 0.6), ('IVORY', 104.2, -3.6), ('IVORY', 102.8, 4.6), ('IVORY', 117.8, 5.2),
    ('TRUFFLES', 98.4, 2.0), ('TRUFFLES', 113.5, 1.0), ('TRUFFLES', 116.8, 5.6),
    ('INCENSE', 124.5, -9.6), ('INCENSE', 123.9, -10.1), ('INCENSE', 120.0, -9.8),
    ('DYE', 118.9, -8.6), ('DYE', 117.4, -8.8),
    ('COTTON', 112.9, -7.7), ('COTTON', 115.2, -8.4), ('COTTON', 118.4, -8.5), ('COTTON', 120.5, -6.2),
    ('SUGAR', 110.0, -7.0), ('SUGAR', 111.6, -7.6), ('SALT', 113.5, -7.1), ('SALT', 111.4, -6.75), ('SILK', 97.3, 5.0), ('COPPER', 101.0, 4.6), ('COPPER', 100.6, 5.6),
    # rice (wheat) and Bali cattle (cows) of Java, Bali, Lombok, south Sulawesi, the Minangkabau and Kedah
    ('WHEAT', 111.6, -7.5), ('WHEAT', 112.3, -7.6), ('WHEAT', 110.6, -7.4), ('WHEAT', 109.0, -7.0), ('WHEAT', 107.6, -6.9), ('WHEAT', 115.2, -8.55),
    ('WHEAT', 116.3, -8.7), ('WHEAT', 119.7, -4.7), ('WHEAT', 100.5, -0.4), ('WHEAT', 100.4, 5.9), ('WHEAT', 113.0, -7.2),
    ('COW', 115.0, -8.4), ('COW', 113.3, -7.05), ('COW', 110.3, -7.7), ('COW', 112.6, -7.6), ('COW', 119.9, -5.0),
]
for res_, lon, lat, *amt in HAND: put(res_, lon, lat, amt[0] if amt else 1, on_city=(lon, lat) == (129.9, -4.55))   # Banda's one hex is its city
for res_, lon, lat in [('PEARLS', 134.5, -6.0), ('PEARLS', 120.9, 5.85), ('PEARLS', 123.3, -1.6), ('PEARLS', 118.2, -8.2),
                       ('WHALE', 123.6, -8.55), ('WHALE', 127.0, -8.6), ('CRAB', 104.0, 1.2), ('CRAB', 117.6, -0.2), ('CRAB', 131.0, -1.2)]:
    put(res_, lon, lat, 1, 2, water=True)
# scattered bonus resources: sago and fruit (bananas) in the jungle, deer in the forest, stone in the hills, fish on the coast
for y in range(H):
    for x in range(W):
        if resource[y, x] != NONE or wonder[y, x] != NONE or (x, y) in city_at: continue
        r = rnd(x, y, 'scatter')
        if is_land[y, x]:
            if elev[y, x] == 2 or terrain[y, x] in (SNOW, TUNDRA): continue
            if feature[y, x] == JUNGLE and r < 0.07: resource[y, x] = RID['BANANA']; resamt[y, x] = 1
            elif feature[y, x] == FOREST and r < 0.06: resource[y, x] = RID['DEER']; resamt[y, x] = 1
            elif elev[y, x] == 1 and feature[y, x] == NONE and r < 0.05: resource[y, x] = RID['STONE']; resamt[y, x] = 1
            elif feature[y, x] == NONE and terrain[y, x] in (GRASS, PLAINS) and 0.93 < r < 0.96: resource[y, x] = RID['WHEAT']; resamt[y, x] = 1
        elif terrain[y, x] == COAST and any(is_land[b, a] for a, b in neighbors(x, y)) and r < 0.06: resource[y, x] = RID['FISH']; resamt[y, x] = 1
print('  resources:', {r.split('_', 1)[1]: int((resource == i).sum()) for i, r in enumerate(RESOURCES) if (resource == i).any()})

# ============================================================== units and scenario data
UNITS = ['UNIT_SETTLER', 'UNIT_WORKER', 'UNIT_SPEARMAN', 'UNIT_COMPOSITE_BOWMAN', 'UNIT_TRIREME']
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}
PROMOS = ['PROMOTION_DRILL_1']; CIVIL = {'SETTLER', 'WORKER'}
units = []
def add(tp, pl, t): units.append(dict(type=tp, owner=pl, x=t[0], y=t[1], promos=[]))
def sea_next(t):
    for nb in neighbors(*t):
        if not is_land[nb[1], nb[0]]: return nb
# at most one military and one civilian unit per tile (the engine crashes on a stack): the spearman garrisons the capital with the settler,
# the bowman and the worker stand on a free land tile next to it
def land_next(t):
    for nb in sorted(neighbors(*t), key=lambda n: (elev[n[1], n[0]] == 2, n)):
        if is_land[nb[1], nb[0]] and elev[nb[1], nb[0]] != 2 and wonder[nb[1], nb[0]] == NONE and nb not in city_at and \
           all((u['x'], u['y']) != nb for u in units): return nb
for i, p in enumerate(PLAYERS):
    cap = capitals[i]; side = land_next(cap)
    add('SPEARMAN', i, cap)
    if p['key'] != 'MALACCA': add('SETTLER', i, cap)   # Venice cannot found cities
    if side: add('COMPOSITE_BOWMAN', i, side); add('WORKER', i, side)
    s = sea_next(cap)
    if s: add('TRIREME', i, s)
for c in cities:
    if c[1] < 32 and not c[4]: add('SPEARMAN', c[1], c[2])
for i, t in enumerate(cs_tiles): add('SPEARMAN', 32 + i, t); add('WORKER', 32 + i, t)
from collections import Counter  # noqa: E402
stack = Counter(((u['x'], u['y']), u['type'] in CIVIL) for u in units)
assert all(n == 1 for n in stack.values()), [k for k, n in stack.items() if n > 1]   # one military and one civilian unit per tile at most
TECHS = sorted(t for t, e in json.load(open(f'{XMLDIR}/TECH_ERAS.json')).items() if e in ('ERA_ANCIENT', 'ERA_CLASSICAL'))   # the Medieval start knows them
BUILDINGS = ['BUILDING_PALACE', 'BUILDING_MONUMENT', 'BUILDING_WALLS', 'BUILDING_GRANARY', 'BUILDING_SHRINE', 'BUILDING_LIGHTHOUSE']
BID = {b: i for i, b in enumerate(BUILDINGS)}
POLICIES = ['POLICY_TRADITION']
IMPROVEMENTS = ['IMPROVEMENT_FARM', 'IMPROVEMENT_GOODY_HUT']
# historical: domination only, no time victory (the game does not end at the turn limit); Unbound: every victory, the World Congress on
HEADERS = [(OUT_MAP, 'GAMESPEED_IDN1500_HISTORICAL', ['VICTORY_DOMINATION'], ['GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_NO_LEAGUES'],
            'one turn = one year, development capped at the end of the Medieval era plus Astronomy and Gunpowder. Domination victory only.'),
           (OUT_MAP_UNBOUND, 'GAMESPEED_IDN1500_UNBOUND', [v for v in unbound.ALL_VICTORIES if v != 'VICTORY_TIME'], ['GAMEOPTION_NO_TUTORIAL'],
            'Unbound: from 1500 to 2050 and on, every era, coal, oil, aluminium and uranium, every victory but time, no turn limit.')]
P = NP; CS = NCS; T = P + CS
unit_data, tile_units = unit_records(units, UID, PROMOS, CIVIL, set(), city_at)
ccap = pow2(len(cities) + 1); crec = bytearray()
for i in range(ccap):
    if i < len(cities):
        name, pl, t, pop, cap = cities[i]; coastal = any(not is_land[b, a] for a, b in neighbors(*t))
        b = ['BUILDING_MONUMENT'] + (['BUILDING_PALACE', 'BUILDING_GRANARY', 'BUILDING_SHRINE'] if cap and pl < 32 else []) + (['BUILDING_WALLS'] if cap else []) + \
            (['BUILDING_LIGHTHOUSE'] if coastal and pop >= 5 else [])
        crec += cfix(name, 64) + struct.pack('<BBHI', pl, 0, pop, 100000) + bitset(b, BID, 64)
    else: crec += bytes(136)
city_data = struct.pack('<I', len(cities)) + bytes(crec)
rel = relbits([], T) * 5           # nobody has met anybody: the archipelago is explored, as on the other island maps
influence = bytes(P * 64 * 4)
visibility = bytes((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = b''
for i, p in enumerate(PLAYERS):
    player_data += bitset([], {n: k for k, n in enumerate(POLICIES)}, 32)
    player_data += cfix(p['leader'], 64) + cfix(p['name'], 64) + cfix(p['civ'], 64) + cfix(f"PLAYERCOLOR_{PREFIX}_{p['key']}", 64) + cfix('ERA_MEDIEVAL', 64) + cfix('HANDICAP_PRINCE', 64)
    player_data += struct.pack('<IIIIBB2s', 0, 100, capitals[i][0], capitals[i][1], i, 1, b'\0\0')
for i, (key, mtype, trait, site) in enumerate(CITY_STATES):
    player_data += bytes(32) + cfix('', 64) + cfix('', 64) + cfix(mtype, 64) + cfix('PLAYERCOLOR_MINOR_WHITE', 64) + cfix('ERA_MEDIEVAL', 64) + cfix('HANDICAP_CHIEFTAIN', 64)
    player_data += struct.pack('<IIIIBB2s', 0, 0, cs_tiles[i][0], cs_tiles[i][1], P + i, 0, b'\0\0')
improvement = place_huts(geo, is_land, elev, wonder, resource, owner, [c[2] for c in cities], IMPROVEMENTS)
plot_data = plot_records(geo, city_at, tile_units, owner, improvement)
# the late strategic resources over the whole archipelago, after the ruins so that nothing placed before moves: coal on grass and plains
# hills, oil in the swamps, the jungle flats and offshore, aluminium on plains hills, uranium anywhere; never within a hex of a city
LATE = {0: dict(COAL=(14, 5), OIL=(10, 5), OIL_SEA=(8, 5), ALUMINUM=(10, 5), URANIUM=(6, 3))}
late, _ = unbound.late_strategics(W, H, neighbors, is_land, terrain, elev, feature, wonder, resource, resamt, improvement, RID, [c[2] for c in cities], LATE,
                                  salt='late', clear=1, mind=5)
print('  late strategic resources (hidden in the historical scenario):', late)
for path, speed, victories, options, rules in HEADERS:
    write_map(path, width=W, height=H, players=P, city_states=CS, name=MOD_NAME, world_size='WORLDSIZE_LARGE', speed=speed, year=1500,
              description=('The archipelago in 1500, a decade before the first European ships: Majapahit, Demak, Sunda, Malacca, Aceh, Brunei, Luwu and Ternate with eighteen '
                           'city-states, from Aceh to the Bird\'s Head at 30 km per hex from NOAA ETOPO 2022 relief. Medieval start with founded cities, ten natural wonders, ' + rules),
              terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
              tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
              improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=PROMOS,
              unit_data=unit_data, city_data=city_data, victories=victories, options=options,
              scenario=rel + influence + visibility + team_data + player_data + plot_data)
land_n = int(is_land.sum())
print(f'wrote {OUT_MAP} {os.path.getsize(OUT_MAP)} bytes; land {land_n} ({land_n/(W*H):.1%}) mountains {int((elev==2).sum())} hills {int((elev==1).sum())} '
      f'jungle {int((feature==JUNGLE).sum())} forest {int((feature==FOREST).sum())} marsh {int((feature==MARSH).sum())} river tiles {int((river & 7 > 0).sum())} coast {int((terrain==COAST).sum())}')
json.dump(dict(W=W, H=H, cities={c[0]: dict(x=c[2][0], y=c[2][1], owner=int(c[1])) for c in cities}, wonders={k: list(v) for k, v in wonder_tiles.items()}),
          open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=1)
draw_preview(OUT_PNG, geo, terrain, feature, elev, wonder, resource, PLAYERS, capitals, wonder_tiles, CITY_STATES, cs_tiles)

# ============================================================== mod wrapper
UI_FILES = ['Indonesia1500LoadScreen.lua', 'Indonesia1500LoadScreen.xml', 'Indonesia1500UnboundLoadScreen.lua', 'Indonesia1500UnboundLoadScreen.xml',
            'Indonesia1500_Scenario.lua', 'Indonesia1500_Scenario.xml', 'Indonesia1500_Rules.xml', 'Indonesia1500_Uniques.sql', 'Indonesia1500_Text.xml']
missing = [fn for fn in UI_FILES if not os.path.exists(os.path.join(HERE, 'ui', fn))]
if missing: print('  !! ui files missing, mod wrapper skipped:', missing); sys.exit(0)
art_files = copy_files(HERE, OUT_DIR, UI_FILES, [])
ENTRY_IMAGES = unbound.entry_images(os.path.join(HERE, 'publish', 'cover.jpg'), OUT_DIR, 'IDN1500', keep=60)   # the pictures of the two entries in Mods > Scenarios
scene_files = leader_art(HERE, OUT_DIR, PREFIX, MOD_NAME, 'Indonesia1500_Leaders.xml', PLAYERS, DONOR_LEADER, art_files)
files_xml, leaders_db = modinfo_files(OUT_DIR, 'Indonesia1500', UI_FILES, [], art_files, scene_files)
files_xml += ''.join(f'\n    <File md5="{md5(os.path.join(OUT_DIR, fn))}" import="1">{fn}</File>' for fn in [os.path.basename(OUT_MAP_UNBOUND)] + ENTRY_IMAGES)
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="{MOD_ID}" version="3">
  <Properties>
    <Name>Indonesia 1500</Name>
    <Teaser>The archipelago in 1500, before the first European ships: eight kingdoms and sultanates, eighteen city-states, the spice trade. Two scenarios: historical and Unbound.</Teaser>
    <Description>The archipelago and the Malay Peninsula in 1500, on a {W}x{H} hex map (30 km per hex) built from NOAA ETOPO 2022 relief: Majapahit, Demak and Sunda on Java, Malacca, Aceh, Brunei, Luwu and Ternate, with eighteen city-states from Pasai to Banda. Medieval start with founded cities, ten natural wonders at their real sites (Krakatau, Bromo, Lake Toba, Puncak Jaya and more), pepper, gold, iron and horses where history had them. Two scenarios: Indonesia 1500, with stock rules, one turn = one year, development capped at the end of the Medieval era plus Astronomy and Gunpowder and domination victory only; and Indonesia 1500: Unbound, the same archipelago with no historical limit: every era to the end of the tech tree, coal, oil, aluminium and uranium on the map, the World Congress and every victory, from 1500 to 2050. Start them from Mods, Single Player, Scenarios.</Description>
    <Authors>cryptoboy2283</Authors>
    <SpecialThanks>NOAA ETOPO 2022, Natural Earth, Koppen-Geiger, Civ5MapImage, Black Forest Labs FLUX (leader art)</SpecialThanks>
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
    <Custom_Background_TXT_KEY_IDN1500_TITLE>{ENTRY_IMAGES[0]}</Custom_Background_TXT_KEY_IDN1500_TITLE>
    <Custom_Background_TXT_KEY_IDN1500_UNBOUND_TITLE>{ENTRY_IMAGES[1]}</Custom_Background_TXT_KEY_IDN1500_UNBOUND_TITLE>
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
      <UpdateDatabase>Indonesia1500_Rules.xml</UpdateDatabase>
      <UpdateDatabase>Indonesia1500_Uniques.sql</UpdateDatabase>
{leaders_db}      <UpdateDatabase>Indonesia1500_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="Indonesia1500LoadScreen.xml">
      <Name>TXT_KEY_IDN1500_TITLE</Name>
      <Description>TXT_KEY_IDN1500_DESC</Description>
    </EntryPoint>
    <EntryPoint type="Custom" file="Indonesia1500UnboundLoadScreen.xml">
      <Name>TXT_KEY_IDN1500_UNBOUND_TITLE</Name>
      <Description>TXT_KEY_IDN1500_UNBOUND_DESC</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Indonesia1500_Scenario.xml">
      <Name>Indonesia 1500 rules</Name>
      <Description>The limits of the historical scenario: the tech cap.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'Indonesia1500.modinfo'), 'w').write(MODINFO)
print('wrote modinfo')
