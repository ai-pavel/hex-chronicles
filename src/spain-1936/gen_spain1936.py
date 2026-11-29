#!/usr/bin/env python3
"""Spain 1936: Civilization V scenario map of the Spanish Civil War, 25 July 1936.

Region: the Iberian Peninsula, the Balearics, Spanish Morocco with Tangier and the coast of French North Africa, from Cape
Finisterre to Menorca and from the Landes to the Rif, 120 hexes wide (about 11 km per hex). The Canary Islands, Nationalist
from the first day and 1,100 km from Cadiz, are left out.
Data: Natural Earth 10m (land, rivers, first-level regions), NOAA ETOPO 2022 relief, Koppen-Geiger climate.
Factions (25 July 1936): the Republic (Russia donor), Franco's Army of Africa and the South (Zulu), Mola's Army of the North
(Germany), the Generalitat of Catalonia (Shoshone), the Basque Country (Ethiopia), the CNT-FAI columns in Aragon (Aztec);
France with French North Africa (France) and Portugal (Portugal) as neutral majors at locked peace with everybody; Gibraltar,
Tangier and Andorra as city-states; fugitives in the sierras as raging barbarians. One turn = one week; Quick speed; the
scenario's Lua declares the winner (every original capital of the six war sides), no timed victories.
"""
import json, os, re, shutil, sys
from collections import Counter, deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, hexdist, rnd  # noqa: E402
from civ5map import relbits, team_records, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, trace_rivers, river_test, own_coastal_water, civ_pop,  # noqa: E402
                          Railways, unit_records, city_records, contact_pairs, player_records, plot_records, rules_xml, leader_art, modinfo_files, mountain_passes, thin_cities,
                          draw_rivers, draw_units, draw_cities, NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, RID,
                          GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN, MARSH, FLOOD, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
MOD_NAME = 'Spain 1936'
OUT_DIR = os.path.join(HERE, 'mod', 'Spain 1936 (v 7)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'Spain1936.Civ5Map')
OUT_PNG = os.path.join(HERE, 'Spain1936_preview.png')

# ============================================================== projection / grid (Albers equal-area conic)
geo = AlbersMap(lon0=-2.6, lats=(36.5, 42.5), lat_origin=39.4, box=(-9.9, 4.6, 34.75, 44.0), width=120)
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
W, H, HW = geo.W, geo.H, geo.HW
proj, hex_ll, lonlat, find_tile = geo.proj, geo.hex_ll, geo.lonlat, geo.find_tile
center, neighbors = geo.grid.center, geo.grid.neighbors

# ============================================================== factions and regions
# Major players (map slot order). Donor civs are chosen for their traits; names and leaders are replaced by the text file.
PLAYERS = [
    dict(key='REP', civ='CIVILIZATION_RUSSIA', leader='Manuel Azana', name='Spanish Republic', color='PLAYERCOLOR_ESP1936_REP', gold=2500),
    dict(key='NAT', civ='CIVILIZATION_ZULU', leader='Francisco Franco', name='Nationalists', color='PLAYERCOLOR_ESP1936_NAT', gold=1200),
    dict(key='NORTH', civ='CIVILIZATION_GERMANY', leader='Emilio Mola', name='Army of the North', color='PLAYERCOLOR_ESP1936_NORTH', gold=1000),
    dict(key='CAT', civ='CIVILIZATION_SHOSHONE', leader='Lluis Companys', name='Catalonia', color='PLAYERCOLOR_ESP1936_CAT', gold=1500),
    dict(key='EUZ', civ='CIVILIZATION_ETHIOPIA', leader='Jose Antonio Aguirre', name='Euzkadi', color='PLAYERCOLOR_ESP1936_EUZ', gold=800),
    dict(key='CNT', civ='CIVILIZATION_AZTEC', leader='Buenaventura Durruti', name='CNT-FAI', color='PLAYERCOLOR_ESP1936_CNT', gold=600),
    # the two neighbours, AI only (the load screen offers the six war sides), at locked peace with everybody
    dict(key='FRA', civ='CIVILIZATION_FRANCE', leader='Leon Blum', name='France', color='PLAYERCOLOR_ESP1936_FRA', gold=1000),
    dict(key='POR', civ='CIVILIZATION_PORTUGAL', leader='Antonio de Oliveira Salazar', name='Portugal', color='PLAYERCOLOR_ESP1936_POR', gold=800),
]
PIDX = {p['key']: i for i, p in enumerate(PLAYERS)}
REP, NAT, NORTH, CAT, EUZ, CNT, FRA, POR = range(8)
NP = len(PLAYERS)
NATS = {NAT, NORTH}; REPS = {REP, CAT, EUZ, CNT}
WAR_SIDES = sorted(NATS | REPS); NEUTRALS = [FRA, POR]
BARB = 96
# City-states: (key, EN name of the capital, type, trait, lon, lat, population in thousands)
CITY_STATES = [
    ('GIBRALTAR', 'Gibraltar', 'MINOR_CIV_ESP1936_GIBRALTAR', 'MINOR_TRAIT_MARITIME', -5.35, 36.14, 17),
    ('TANGIER', 'Tangier', 'MINOR_CIV_ESP1936_TANGIER', 'MINOR_TRAIT_MERCANTILE', -5.81, 35.77, 60),
    ('ANDORRA', 'Andorra la Vella', 'MINOR_CIV_ESP1936_ANDORRA', 'MINOR_TRAIT_CULTURED', 1.52, 42.51, 5),
]
NCS = len(CITY_STATES)
CSIDX = {c[0]: i for i, c in enumerate(CITY_STATES)}
# Natural Earth first-level regions -> faction holding them on 25 July 1936 (the provinces split by the front are drawn below).
R_NORTH = ['A Coruña', 'Lugo', 'Ourense', 'Pontevedra', 'León', 'Zamora', 'Salamanca', 'Valladolid', 'Palencia', 'Burgos', 'Soria', 'Segovia', 'Ávila', 'Cáceres',
           'Navarre', 'Araba / Álava', 'La Rioja', 'Zaragoza', 'Huesca', 'Teruel']
R_NAT = ['Seville', 'Cádiz', 'Córdoba', 'Ceuta', 'Melilla', 'Balearic Islands']
R_REP = ['Community of Madrid', 'Toledo', 'Ciudad Real', 'Cuenca', 'Guadalajara', 'Albacete', 'Valencia', 'Alicante', 'Castellón', 'Murcia', 'Jaén', 'Almería',
         'Málaga', 'Granada', 'Huelva', 'Badajoz', 'Asturias', 'Cantabria']
R_CAT = ['Barcelona', 'Tarragona', 'Lleida', 'Girona']
R_EUZ = ['Biscay', 'Gipuzkoa']
REGION_OF = {}
for lst, key in ((R_NORTH, 'NORTH'), (R_NAT, 'NAT'), (R_REP, 'REP'), (R_CAT, 'CAT'), (R_EUZ, 'EUZ')):
    for n in lst: REGION_OF[n] = key
# the neighbours: Portugal; France with Algeria and French Morocco (the French protectorate; the Spanish zone is drawn below)
ADMIN = {'Portugal': 'POR', 'France': 'FRA', 'Algeria': 'FRA', 'Morocco': 'FRA', 'Gibraltar': 'GIBRALTAR', 'Andorra': 'ANDORRA'}
def code(k): return 1 + PIDX[k] if k in PIDX else 100 + CSIDX[k]
def faction_code(f):
    p = f['properties']; adm = p.get('admin'); nm = p.get('name_en') or p.get('name')
    if adm == 'Spain':
        if nm in REGION_OF: return code(REGION_OF[nm])
        return None   # the Canaries
    if adm in ADMIN: return code(ADMIN[adm])
    return None
# The front of late July 1936 inside the provinces, as (polygon lon/lat, new holder, only over these holders or None).
OVERRIDES = [
    # the Spanish protectorate in Morocco (the rest of Morocco is French) and the international zone of Tangier
    ([(-6.7, 36.3), (-2.30, 36.3), (-2.30, 35.10), (-2.70, 34.95), (-3.30, 34.90), (-3.90, 34.88), (-4.40, 34.83), (-4.90, 34.88), (-5.30, 34.92), (-5.70, 34.96),
      (-6.00, 34.98), (-6.40, 35.00), (-6.7, 35.0)], 'NAT', ['FRA']),
    ([(-6.1, 35.98), (-5.63, 35.98), (-5.63, 35.64), (-5.85, 35.57), (-6.1, 35.62)], 'TANGIER', ['NAT']),
    # Cordoba: the city and the campina south-west of it rose, the Pedroches, the Guadiato and the east stayed Republican
    ([(-5.70, 38.80), (-4.15, 38.80), (-4.15, 37.25), (-4.50, 37.25), (-4.55, 37.80), (-4.72, 37.97), (-5.70, 37.97)], 'REP', ['NAT']),
    # Menorca stayed with the Republic, Mallorca and Ibiza went with the rising
    ([(3.70, 39.70), (4.50, 39.70), (4.50, 40.20), (3.70, 40.20)], 'REP', ['NAT']),
    # Aragon east of the Huesca - Zaragoza - Teruel front: the Catalan and Valencian columns (the Council of Aragon from October)
    ([(-0.38, 42.90), (1.0, 42.90), (1.0, 39.9), (-0.95, 39.9), (-0.85, 40.25), (-0.95, 40.45), (-0.80, 40.62), (-0.70, 40.92), (-0.58, 41.20),
      (-0.48, 41.45), (-0.45, 41.75), (-0.52, 41.95), (-0.32, 42.08), (-0.30, 42.30), (-0.38, 42.55)], 'CNT', ['NORTH']),
    # northern Alava (Llodio, Amurrio, Aramaio) went with Biscay
    ([(-3.25, 43.30), (-2.70, 43.30), (-2.65, 43.00), (-3.25, 43.00)], 'EUZ', ['NORTH']),
    # Somosierra and the Guadarrama passes, taken by Mola's columns in the first days
    ([(-3.80, 41.00), (-3.40, 41.00), (-3.40, 41.25), (-3.80, 41.25)], 'NORTH', ['REP']),
]

# ============================================================== rasters
print('rasterizing land / regions...')
LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
# no lakes: the large water bodies of Natural Earth in Iberia are post-war reservoirs
admin1 = json.load(open(f'{DATA}/ne_10m_admin_1_states_provinces.geojson'))['features']
FACT = geo.rasterize(admin1, faction_code)
for ll, k, only in OVERRIDES:
    m = geo.poly_mask(ll)
    if only: m &= np.isin(FACT, [code(o) for o in only])
    FACT[m] = code(k)
seen_regions = {(f['properties'].get('name_en') or f['properties'].get('name')) for f in admin1 if f['properties'].get('admin') == 'Spain'}
missing = [n for n in REGION_OF if n not in seen_regions]
if missing: print('  !! regions not found in Natural Earth:', missing)

print('loading ETOPO / Koppen...')
etopo_at = etopo_sampler(f'{DATA}/etopo_es.tif', -10.5, 44.5, 0.01, 1550, 1050)   # bbox -10.5..5.0 E, 34.0..44.5 N -> 0.01 deg
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', geo.box)
landfrac, _, emean, emax, relief, depth, fact, clim = hex_samples(geo, os.path.join(DATA, 'cache', f'spain1936_sample_{W}x{H}.pkl'), 'ES_NOCACHE',
                                                                   LAND, FACT, etopo_at, kop_at)

# ============================================================== type lists
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)

is_lake = np.zeros((H, W), bool)
is_land = landfrac >= 0.45

# ============================================================== terrain classification
# (lon0, lon1, lat0, lat1, marsh probability): the Guadalquivir marshes, the Ebro delta, the Albufera, the Landes
MARSH_BOXES = [(-6.55, -5.95, 36.80, 37.20, 0.55), (0.55, 0.95, 40.55, 40.80, 0.6), (-0.42, -0.28, 39.22, 39.40, 0.5), (-1.30, -0.80, 43.70, 44.10, 0.15)]
# (lon0, lon1, lat0, lat1, extra forest): the dehesas of Extremadura and the Sierra Morena, the pinewoods of Soria and Cuenca, the Landes
FOREST_BOXES = [(-7.3, -4.6, 37.8, 39.9, 0.22), (-3.3, -2.2, 41.65, 42.15, 0.35), (-2.3, -1.3, 39.8, 40.6, 0.35), (-1.30, 0.2, 43.70, 44.10, 0.5)]
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if not is_land[y, x]:
            shallow = depth[y, x] > -150 or any(is_land[b, a] for a, b in neighbors(x, y))
            terrain[y, x] = COAST if shallow else OCEAN
            continue
        rl, mx, mn = relief[y, x], emax[y, x], emean[y, x]
        if rl >= 720 or (mx >= 2000 and rl >= 500): elev[y, x] = 2
        elif rl >= 340 or (mn >= 1100 and rl >= 180): elev[y, x] = 1
        comp = clim[y][x]; tot = sum(comp.values()) or 1
        def frac(pred): return sum(v for k, v in comp.items() if pred(k)) / tot
        fCf = frac(lambda k: k.startswith('Cf'))
        fCsb = frac(lambda k: k == 'Csb')
        fCsa = frac(lambda k: k == 'Csa')
        fBS = frac(lambda k: k.startswith('BS'))
        fBW = frac(lambda k: k.startswith('BW'))
        fCold = frac(lambda k: k.startswith('D') or k.startswith('E'))
        if mn >= 2300: t = SNOW
        elif fCold > 0.5 and mn >= 1700: t = TUNDRA
        else:
            wts = {GRASS: fCf * 0.85 + fCsb * 0.45 + fCsa * 0.18 + fCold * 0.5, PLAINS: fCf * 0.15 + fCsb * 0.55 + fCsa * 0.77 + fBS * 0.70 + fCold * 0.3,
                   DESERT: fCsa * 0.05 + fBS * 0.30 + fBW, TUNDRA: fCold * 0.2}
            r = rnd(x, y, 'terr'); sw = sum(wts.values()) or 1; acc = 0; t = PLAINS
            for k, v in wts.items():
                acc += v / sw
                if r < acc: t = k; break
        terrain[y, x] = t
        if elev[y, x] == 2 or t == SNOW: continue
        pf = fCf * 0.38 + fCsb * 0.20 + fCsa * 0.08 + fCold * 0.30 + (0.12 if elev[y, x] == 1 else 0)
        for lo0, lo1, la0, la1, pfb in FOREST_BOXES:
            if lo0 <= lo <= lo1 and la0 <= la <= la1: pf += pfb
        if t == DESERT: pf = 0
        pm = 0
        for lo0, lo1, la0, la1, pmb in MARSH_BOXES:
            if lo0 <= lo <= lo1 and la0 <= la <= la1 and elev[y, x] == 0 and t in (GRASS, PLAINS): pm = pmb
        r2 = rnd(x, y, 'feat')
        if r2 < pm: feature[y, x] = MARSH
        elif r2 < pm + pf: feature[y, x] = FOREST

# ============================================================== rivers
print('tracing rivers...')
river_feats = []
for fn, maxrank in (('ne_10m_rivers_lake_centerlines', 9), ('ne_10m_rivers_europe', 12)):
    for f in json.load(open(f'{DATA}/{fn}.geojson'))['features']:
        p = f['properties']; nm = p.get('name') or ''
        if 'Canal' in nm or 'canal' in nm: continue   # lake centerlines stay: the reservoirs on the Tagus and the Guadiana came after the war
        if (p.get('scalerank') or 99) > maxrank or f['geometry'] is None: continue
        g = f['geometry']; lines = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
        for line in lines:
            if any(LON_MIN < lo < LON_MAX and LAT_MIN < la < LAT_MAX for lo, la in line): river_feats.append((nm or f'r{len(river_feats)}', line))
trace_rivers(geo, river_feats, etopo_at, is_land, river)
has_river = river_test(geo, river)
for y in range(H):   # flood plains on dry river banks (the lower Ebro, the Segura, the Guadalquivir below Seville)
    for x in range(W):
        if is_land[y, x] and terrain[y, x] == DESERT and elev[y, x] == 0 and has_river(x, y) and rnd(x, y, 'flood') < 0.7: feature[y, x] = FLOOD

# ============================================================== resources
def place_res(res, lon, lat, amt=1, water=False):
    def ok(x, y):
        if resource[y, x] != NONE: return False
        if water: return not is_land[y, x]
        return is_land[y, x] and elev[y, x] != 2 and feature[y, x] != MARSH and terrain[y, x] != SNOW
    t = find_tile(lon, lat, ok, 2)
    if t is None: print('  !! no tile for', res, lon, lat); return
    resource[t[1], t[0]] = RID[res]; resamt[t[1], t[0]] = amt
    if res in ('IRON', 'COAL', 'GOLD', 'SILVER', 'GEMS', 'COPPER') and elev[t[1], t[0]] == 0 and rnd(*t, 'hill') < 0.6: elev[t[1], t[0]] = 1
    if res in ('WHEAT', 'HORSE', 'COW', 'COTTON', 'CITRUS', 'WINE') and feature[t[1], t[0]] in (FOREST, MARSH): feature[t[1], t[0]] = NONE
HAND_RES = [
    # coal: the Asturian basins (Mieres, Langreo), the Bierzo and Laciana, Puertollano, Penarroya-Belmez, the Utrillas and Mequinenza lignites, Berga
    ('COAL', -5.77, 43.25, 6), ('COAL', -5.68, 43.30, 4), ('COAL', -6.55, 42.62, 4), ('COAL', -6.30, 42.94, 2), ('COAL', -4.10, 38.69, 4), ('COAL', -5.27, 38.28, 4),
    ('COAL', -0.85, 40.81, 2), ('COAL', 0.30, 41.37, 2), ('COAL', 1.85, 42.10, 2),
    # iron: Somorrostro in Biscay, Ojos Negros, the Rif mines at Uixan behind Melilla, Alquife, Cartagena
    ('IRON', -3.10, 43.32, 6), ('IRON', -2.95, 43.25, 2), ('IRON', -1.50, 40.73, 4), ('IRON', -3.05, 35.15, 4), ('IRON', -3.12, 37.18, 2), ('IRON', -0.88, 37.62, 2), ('IRON', -6.65, 42.50, 2),
    # horses: Jerez, the Guadalquivir valley, Extremadura, Salamanca, Navarre, the Rif
    ('HORSE', -6.05, 36.72, 4), ('HORSE', -5.70, 37.30, 2), ('HORSE', -4.95, 37.80, 2), ('HORSE', -6.30, 39.30, 2), ('HORSE', -5.90, 40.80, 2), ('HORSE', -1.70, 42.60, 2), ('HORSE', -5.40, 35.20, 2),
    # copper and pyrite (Riotinto, Tharsis), lead and silver (Linares, La Carolina, Cartagena - La Union, Mazarron), mercury at Almaden as silver
    ('COPPER', -6.59, 37.69, 1), ('COPPER', -7.12, 37.60, 1), ('SILVER', -3.64, 38.10, 1), ('SILVER', -3.62, 38.28, 1), ('SILVER', -0.83, 37.60, 1), ('SILVER', -1.31, 37.60, 1), ('SILVER', -4.84, 38.77, 1),
    # salt: Torrevieja, the Cadiz pans, the salt mountain of Cardona, Ibiza; marble from Macael and Estremoz; granite of the Guadarrama
    ('SALT', -0.70, 37.97, 1), ('SALT', -6.19, 36.48, 1), ('SALT', 1.68, 41.91, 1), ('SALT', 1.38, 38.84, 1), ('MARBLE', -2.30, 37.33, 1), ('MARBLE', -7.59, 38.84, 1),
    ('STONE', -3.95, 40.65, 1), ('STONE', -8.20, 42.10, 1), ('STONE', 2.20, 41.90, 1),
    # wine: Rioja, Jerez, Valdepenas, the Penedes, the Priorat, Ribeiro, the Douro, Jumilla, Montilla, Utiel-Requena, Toro, Navarre, Malaga
    ('WINE', -2.70, 42.50, 1), ('WINE', -6.15, 36.75, 1), ('WINE', -3.38, 38.76, 1), ('WINE', 1.70, 41.35, 1), ('WINE', 0.80, 41.18, 1), ('WINE', -8.15, 42.30, 1),
    ('WINE', -7.60, 41.15, 1), ('WINE', -1.33, 38.47, 1), ('WINE', -4.64, 37.59, 1), ('WINE', -1.20, 39.50, 1), ('WINE', -5.40, 41.52, 1), ('WINE', -1.67, 42.30, 1), ('WINE', -4.30, 36.80, 1),
    # oranges of Valencia, Castellon and Murcia; silk of Valencia and Murcia; saffron of La Mancha and the Jiloca; cane and beet sugar of Motril and the Vega
    ('CITRUS', -0.40, 39.40, 1), ('CITRUS', -0.25, 39.95, 1), ('CITRUS', -1.10, 38.00, 1), ('CITRUS', -0.20, 39.00, 1), ('CITRUS', -5.90, 37.40, 1), ('CITRUS', -0.70, 38.25, 1),
    ('SILK', -0.60, 39.25, 1), ('SILK', -1.20, 38.10, 1), ('SPICES', -3.00, 39.40, 1), ('SPICES', -2.60, 39.10, 1), ('SPICES', -1.25, 40.95, 1),
    ('SUGAR', -3.52, 36.75, 1), ('SUGAR', -3.70, 37.15, 1), ('SUGAR', -4.10, 36.75, 1), ('SUGAR', -4.85, 41.65, 1),
    ('TRUFFLES', -2.60, 41.70, 1), ('TRUFFLES', -1.00, 40.30, 1), ('TRUFFLES', 1.40, 41.95, 1), ('DYE', -6.90, 39.30, 1), ('DYE', -6.80, 38.20, 1),   # cork of the dehesas as dye
    # sea: the Galician rias, the Cantabrian coast, the Strait, the Mediterranean, the Balearics
    ('FISH', -8.75, 42.40, 1), ('FISH', -8.95, 42.90, 1), ('FISH', -8.40, 43.45, 1), ('FISH', -6.00, 43.62, 1), ('FISH', -3.50, 43.52, 1), ('FISH', -2.40, 43.45, 1),
    ('FISH', -6.40, 36.50, 1), ('FISH', -7.00, 37.10, 1), ('FISH', -4.50, 36.60, 1), ('FISH', -0.20, 39.40, 1), ('FISH', 2.30, 41.30, 1), ('FISH', 2.60, 39.40, 1),
    ('FISH', -3.90, 35.30, 1), ('FISH', -8.00, 36.95, 1), ('FISH', -9.30, 38.60, 1), ('FISH', -1.65, 43.55, 1), ('FISH', 3.30, 42.30, 1), ('FISH', -1.80, 36.80, 1),
    ('CRAB', -8.85, 42.60, 1), ('CRAB', -8.60, 42.25, 1), ('WHALE', -5.70, 35.98, 1), ('WHALE', -9.40, 43.10, 1),
]
for res, lo, la, amt in HAND_RES: place_res(res, lo, la, amt, water=res in ('FISH', 'CRAB', 'PEARLS', 'WHALE'))
for y in range(H):
    for x in range(W):
        if resource[y, x] != NONE: continue
        r = rnd(x, y, 'scatter'); lo, la = lonlat(x, y)
        if is_land[y, x]:
            if elev[y, x] == 2 or terrain[y, x] == SNOW: continue
            t, f = terrain[y, x], feature[y, x]
            meseta = t in (GRASS, PLAINS) and 38.5 < la < 42.5 and -7.0 < lo < -1.5
            if f == FOREST and r < 0.06: resource[y, x] = RID['DEER']; resamt[y, x] = 1
            elif f == NONE and meseta and elev[y, x] == 0 and r < 0.09: resource[y, x] = RID['WHEAT']; resamt[y, x] = 1
            elif f == NONE and t in (GRASS, PLAINS) and elev[y, x] == 0 and r < 0.045: resource[y, x] = RID['WHEAT']; resamt[y, x] = 1
            elif f == NONE and t == GRASS and r < 0.09: resource[y, x] = RID['COW']; resamt[y, x] = 1
            elif f == NONE and elev[y, x] == 1 and t != DESERT and r < 0.10: resource[y, x] = RID['SHEEP']; resamt[y, x] = 1
            elif f == NONE and t in (DESERT, PLAINS) and 0.90 < r < 0.935: resource[y, x] = RID['SHEEP']; resamt[y, x] = 1
            elif f in (NONE, FOREST) and 0.95 < r < 0.958: resource[y, x] = RID['STONE']; resamt[y, x] = 1
        elif terrain[y, x] == COAST:
            nl = sum(is_land[b, a] for a, b in neighbors(x, y))
            if (nl > 0 and r < 0.05) or (nl == 0 and r < 0.015): resource[y, x] = RID['FISH']; resamt[y, x] = 1

# ============================================================== players / ownership
owner = np.full((H, W), NONE, np.uint8)
for y in range(H):
    for x in range(W):
        if not is_land[y, x] or fact[y, x] == 0: continue
        owner[y, x] = fact[y, x] - 1 if fact[y, x] < 100 else 32 + fact[y, x] - 100

# ============================================================== cities
# (name, lon, lat, owner, population in thousands at the 1930 census, rounded; tags: cap base port)
CITIES = [
    # --- the Republic: Madrid, New Castile, the Levante, eastern Andalusia, Extremadura's south, Asturias, Santander, Menorca
    ('Madrid', -3.70, 40.42, REP, 953, 'cap base'), ('Alcala de Henares', -3.36, 40.48, REP, 12, ''), ('Aranjuez', -3.60, 40.03, REP, 15, ''), ('Talavera', -4.83, 39.96, REP, 16, ''),
    ('Guadalajara', -3.17, 40.63, REP, 15, ''), ('Siguenza', -2.64, 41.07, REP, 5, ''), ('Cuenca', -2.13, 40.07, REP, 17, ''), ('Tarancon', -3.01, 40.01, REP, 7, ''),
    ('Ciudad Real', -3.93, 38.99, REP, 22, ''), ('Puertollano', -4.11, 38.69, REP, 22, ''), ('Almaden', -4.84, 38.77, REP, 9, ''), ('Valdepenas', -3.38, 38.76, REP, 27, ''),
    ('Alcazar de San Juan', -3.21, 39.39, REP, 18, ''), ('Albacete', -1.86, 38.99, REP, 42, 'base'), ('Hellin', -1.70, 38.51, REP, 16, ''), ('Almansa', -1.10, 38.87, REP, 13, ''),
    ('Valencia', -0.38, 39.47, REP, 320, 'base port'), ('Sagunto', -0.27, 39.68, REP, 14, 'port'), ('Requena', -1.10, 39.49, REP, 15, ''), ('Jativa', -0.52, 38.99, REP, 15, ''),
    ('Gandia', -0.18, 38.97, REP, 15, 'port'), ('Alcoy', -0.47, 38.70, REP, 38, ''), ('Alicante', -0.48, 38.35, REP, 73, 'port'), ('Elche', -0.70, 38.27, REP, 37, ''),
    ('Orihuela', -0.94, 38.08, REP, 32, ''), ('Villena', -0.86, 38.63, REP, 14, ''), ('Castellon', -0.04, 39.99, REP, 40, 'port'), ('Vinaroz', 0.47, 40.47, REP, 9, 'port'),
    ('Segorbe', -0.49, 39.85, REP, 7, ''), ('Murcia', -1.13, 37.99, REP, 159, ''), ('Cartagena', -0.98, 37.60, REP, 102, 'base port'), ('Lorca', -1.70, 37.68, REP, 66, ''),
    ('Caravaca', -1.86, 38.10, REP, 22, ''), ('Almeria', -2.46, 36.84, REP, 54, 'port'), ('Baza', -2.77, 37.49, REP, 18, ''), ('Guadix', -3.14, 37.30, REP, 18, ''),
    ('Motril', -3.52, 36.75, REP, 20, 'port'), ('Jaen', -3.79, 37.78, REP, 40, ''), ('Linares', -3.64, 38.10, REP, 42, ''), ('Ubeda', -3.37, 38.01, REP, 25, ''),
    ('Andujar', -4.05, 38.04, REP, 22, ''), ('Malaga', -4.42, 36.72, REP, 188, 'port'), ('Antequera', -4.56, 37.02, REP, 32, ''), ('Ronda', -5.17, 36.74, REP, 30, ''),
    ('Velez-Malaga', -4.10, 36.78, REP, 25, ''), ('Marbella', -4.88, 36.51, REP, 9, 'port'), ('Huelva', -6.95, 37.26, REP, 45, 'port'), ('Riotinto', -6.59, 37.69, REP, 10, ''),
    ('Ayamonte', -7.40, 37.21, REP, 10, 'port'), ('Badajoz', -6.97, 38.88, REP, 44, ''), ('Merida', -6.34, 38.92, REP, 19, ''), ('Don Benito', -5.86, 38.96, REP, 20, ''),
    ('Zafra', -6.42, 38.42, REP, 10, ''), ('Llerena', -6.02, 38.24, REP, 8, ''), ('Jerez de los Caballeros', -6.77, 38.32, REP, 13, ''), ('Almendralejo', -6.41, 38.68, REP, 18, ''),
    ('Castuera', -5.54, 38.72, REP, 10, ''), ('Pozoblanco', -4.85, 38.38, REP, 17, ''), ('Penarroya', -5.27, 38.30, REP, 25, ''), ('Montoro', -4.38, 38.02, REP, 16, ''),
    ('Baena', -4.32, 37.62, REP, 22, ''), ('Gijon', -5.66, 43.54, REP, 78, 'base port'), ('Aviles', -5.92, 43.56, REP, 20, 'port'), ('Mieres', -5.77, 43.25, REP, 40, ''),
    ('Sama de Langreo', -5.68, 43.30, REP, 41, ''), ('Luarca', -6.54, 43.54, REP, 18, 'port'), ('Llanes', -4.75, 43.42, REP, 10, 'port'), ('Cangas de Onis', -5.13, 43.35, REP, 9, ''),
    ('Santander', -3.80, 43.46, REP, 85, 'base port'), ('Torrelavega', -4.05, 43.35, REP, 20, ''), ('Reinosa', -4.14, 43.00, REP, 8, ''), ('Laredo', -3.42, 43.41, REP, 5, 'port'),
    ('Castro Urdiales', -3.22, 43.38, REP, 13, 'port'), ('Mahon', 4.27, 39.89, REP, 18, 'base port'), ('Ciudadela', 3.84, 40.00, REP, 10, 'port'), ('Ocana', -3.50, 39.96, REP, 7, ''),
    ('Villarrobledo', -2.60, 39.27, REP, 15, ''), ('Cieza', -1.42, 38.24, REP, 15, ''), ('Denia', 0.11, 38.84, REP, 12, 'port'), ('Utiel', -1.20, 39.57, REP, 10, ''),
    # --- the Nationalists of the South: Seville, Cadiz, Cordoba, the Granada pocket, the Alcazar of Toledo, Morocco, Mallorca and Ibiza
    ('Seville', -5.98, 37.39, NAT, 229, 'cap base'), ('Cadiz', -6.29, 36.53, NAT, 76, 'base port'), ('Jerez', -6.14, 36.69, NAT, 72, ''), ('San Fernando', -6.20, 36.46, NAT, 30, 'port'),
    ('Algeciras', -5.45, 36.13, NAT, 21, 'base port'), ('Sanlucar', -6.35, 36.78, NAT, 28, 'port'), ('Ecija', -5.08, 37.54, NAT, 34, ''), ('Carmona', -5.64, 37.47, NAT, 23, ''),
    ('Osuna', -5.10, 37.24, NAT, 18, ''), ('Utrera', -5.78, 37.18, NAT, 26, ''), ('Moron', -5.45, 37.12, NAT, 18, ''), ('Cordoba', -4.78, 37.88, NAT, 103, 'base'),
    ('Lucena', -4.49, 37.41, NAT, 29, ''), ('Cabra', -4.44, 37.47, NAT, 18, ''), ('Puente Genil', -4.77, 37.39, NAT, 25, ''), ('Granada', -3.60, 37.18, NAT, 118, 'base'),
    ('Toledo', -4.02, 39.86, NAT, 27, ''), ('Palma', 2.65, 39.57, NAT, 88, 'base port'), ('Manacor', 3.21, 39.57, NAT, 20, ''), ('Inca', 2.91, 39.72, NAT, 12, ''),
    ('Ibiza', 1.43, 38.91, NAT, 9, 'port'), ('Ceuta', -5.32, 35.89, NAT, 49, 'base port'), ('Tetuan', -5.37, 35.57, NAT, 49, 'base'), ('Melilla', -2.94, 35.29, NAT, 63, 'base port'),
    ('Larache', -6.16, 35.19, NAT, 30, 'port'), ('Alcazarquivir', -5.90, 35.00, NAT, 30, ''), ('Xauen', -5.27, 35.17, NAT, 9, ''), ('Villa Sanjurjo', -3.93, 35.25, NAT, 8, 'port'),
    ('Nador', -2.93, 35.17, NAT, 6, ''), ('Arcila', -6.03, 35.46, NAT, 6, 'port'), ('Medina-Sidonia', -5.93, 36.46, NAT, 12, ''), ('Arcos', -5.81, 36.75, NAT, 14, ''),
    # --- the Army of the North: Old Castile and Leon, Galicia, Navarre, Alava, the Rioja, Caceres, western Aragon, the Oviedo pocket
    ('Burgos', -3.70, 42.34, NORTH, 40, 'cap base'), ('Valladolid', -4.72, 41.65, NORTH, 91, 'base'), ('Pamplona', -1.64, 42.81, NORTH, 42, 'base'), ('Vitoria', -2.67, 42.85, NORTH, 41, 'base'),
    ('Logrono', -2.45, 42.47, NORTH, 37, ''), ('Zaragoza', -0.88, 41.65, NORTH, 174, 'base'), ('Huesca', -0.41, 42.14, NORTH, 15, ''), ('Jaca', -0.55, 42.57, NORTH, 7, ''),
    ('Teruel', -1.11, 40.34, NORTH, 13, ''), ('Calatayud', -1.64, 41.35, NORTH, 14, ''), ('Tarazona', -1.73, 41.90, NORTH, 9, ''), ('Tudela', -1.61, 42.06, NORTH, 11, ''),
    ('Estella', -2.03, 42.67, NORTH, 6, ''), ('Miranda de Ebro', -2.95, 42.69, NORTH, 9, ''), ('Aranda de Duero', -3.69, 41.67, NORTH, 8, ''), ('Soria', -2.47, 41.76, NORTH, 10, ''),
    ('Segovia', -4.12, 40.95, NORTH, 17, ''), ('Avila', -4.70, 40.66, NORTH, 15, ''), ('Salamanca', -5.66, 40.97, NORTH, 47, ''), ('Bejar', -5.76, 40.39, NORTH, 14, ''),
    ('Ciudad Rodrigo', -6.53, 40.60, NORTH, 10, ''), ('Zamora', -5.75, 41.50, NORTH, 22, ''), ('Benavente', -5.68, 42.00, NORTH, 6, ''), ('Leon', -5.57, 42.60, NORTH, 29, ''),
    ('Astorga', -6.06, 42.46, NORTH, 7, ''), ('Ponferrada', -6.60, 42.55, NORTH, 7, ''), ('Palencia', -4.53, 42.01, NORTH, 27, ''), ('Medina del Campo', -4.91, 41.31, NORTH, 13, ''),
    ('Caceres', -6.37, 39.48, NORTH, 26, ''), ('Plasencia', -6.09, 40.03, NORTH, 13, ''), ('Trujillo', -5.88, 39.46, NORTH, 13, ''), ('Navalmoral', -5.54, 39.89, NORTH, 7, ''),
    ('Coria', -6.54, 39.99, NORTH, 6, ''), ('La Coruna', -8.41, 43.36, NORTH, 74, 'base port'), ('El Ferrol', -8.23, 43.48, NORTH, 34, 'base port'), ('Santiago', -8.54, 42.88, NORTH, 41, ''),
    ('Lugo', -7.56, 43.01, NORTH, 30, ''), ('Monforte', -7.51, 42.52, NORTH, 11, ''), ('Orense', -7.86, 42.34, NORTH, 22, ''), ('Pontevedra', -8.64, 42.43, NORTH, 30, 'port'),
    ('Vigo', -8.72, 42.24, NORTH, 65, 'port'), ('Villagarcia', -8.77, 42.60, NORTH, 10, 'port'), ('Ribadeo', -7.04, 43.54, NORTH, 8, 'port'), ('Oviedo', -5.85, 43.36, NORTH, 75, 'base'),
    ('Calamocha', -1.30, 40.92, NORTH, 4, ''), ('Daroca', -1.42, 41.11, NORTH, 4, ''), ('Ejea', -1.14, 42.13, NORTH, 9, ''), ('Belchite', -0.75, 41.31, NORTH, 4, ''),
    ('Briviesca', -3.32, 42.55, NORTH, 4, ''), ('Sepulveda', -3.75, 41.30, NORTH, 3, ''), ('Almazan', -2.53, 41.49, NORTH, 4, ''), ('Montalban', -0.80, 40.83, NORTH, 3, ''),
    # --- the Generalitat of Catalonia
    ('Barcelona', 2.17, 41.39, CAT, 1006, 'cap base port'), ('Sabadell', 2.11, 41.55, CAT, 48, ''), ('Terrassa', 2.01, 41.56, CAT, 41, ''), ('Badalona', 2.25, 41.45, CAT, 44, 'port'),
    ('Mataro', 2.44, 41.54, CAT, 27, 'port'), ('Manresa', 1.83, 41.73, CAT, 32, ''), ('Vic', 2.25, 41.93, CAT, 13, ''), ('Igualada', 1.62, 41.58, CAT, 16, ''),
    ('Vilanova', 1.73, 41.22, CAT, 18, 'port'), ('Tarragona', 1.25, 41.12, CAT, 32, 'port'), ('Reus', 1.11, 41.16, CAT, 34, ''), ('Tortosa', 0.52, 40.81, CAT, 36, ''),
    ('Lerida', 0.62, 41.62, CAT, 39, 'base'), ('Cervera', 1.27, 41.67, CAT, 5, ''), ('Balaguer', 0.81, 41.79, CAT, 6, ''), ('Seo de Urgel', 1.46, 42.36, CAT, 4, ''),
    ('Gerona', 2.82, 41.98, CAT, 22, ''), ('Figueras', 2.96, 42.27, CAT, 15, ''), ('Olot', 2.49, 42.18, CAT, 13, ''),
    ('Palamos', 3.13, 41.85, CAT, 5, 'port'), ('Tremp', 0.90, 42.17, CAT, 5, ''), ('Gandesa', 0.44, 41.05, CAT, 3, ''), ('Mora de Ebro', 0.64, 41.09, CAT, 3, ''), ('Falset', 0.82, 41.15, CAT, 3, ''),
    # --- the Basque Country (Biscay, Gipuzkoa)
    ('Bilbao', -2.93, 43.26, EUZ, 162, 'cap base port'), ('Guernica', -2.68, 43.32, EUZ, 5, ''), ('Durango', -2.63, 43.17, EUZ, 10, ''), ('Bermeo', -2.72, 43.42, EUZ, 10, 'port'),
    ('Eibar', -2.47, 43.18, EUZ, 12, ''), ('San Sebastian', -1.98, 43.32, EUZ, 78, 'base port'), ('Irun', -1.79, 43.34, EUZ, 15, ''), ('Tolosa', -2.08, 43.14, EUZ, 12, ''),
    ('Mondragon', -2.49, 43.06, EUZ, 9, ''), ('Barakaldo', -2.99, 43.30, EUZ, 31, ''), ('Amurrio', -3.00, 43.05, EUZ, 4, ''),
    # --- the CNT-FAI columns and the Council of Aragon
    ('Caspe', -0.04, 41.23, CNT, 9, 'cap'), ('Alcaniz', -0.13, 41.05, CNT, 9, ''), ('Fraga', 0.35, 41.52, CNT, 7, ''), ('Barbastro', 0.13, 42.04, CNT, 8, ''),
    ('Monzon', 0.19, 41.91, CNT, 7, ''), ('Bujaraloz', -0.15, 41.50, CNT, 2, ''), ('Sarinena', -0.16, 41.79, CNT, 4, ''), ('Ainsa', 0.14, 42.42, CNT, 1, ''),
    ('Mora de Rubielos', -0.75, 40.25, CNT, 3, ''), ('Alcorisa', -0.38, 40.89, CNT, 4, ''), ('Valderrobres', 0.16, 40.88, CNT, 2, ''), ('Graus', 0.34, 42.19, CNT, 3, ''),
    # --- France: the Pyrenean departments with Toulouse, the largest French city on the map, as capital; Algeria and the northern edge of French Morocco
    ('Toulouse', 1.44, 43.60, FRA, 195, 'cap'), ('Perpignan', 2.90, 42.70, FRA, 73, ''), ('Bayonne', -1.47, 43.49, FRA, 30, 'port'), ('Pau', -0.37, 43.30, FRA, 38, ''),
    ('Tarbes', 0.08, 43.23, FRA, 30, ''), ('Carcassonne', 2.35, 43.21, FRA, 32, ''), ('Narbonne', 3.00, 43.18, FRA, 30, ''), ('Foix', 1.61, 42.97, FRA, 7, ''),
    ('Mont-de-Marsan', -0.50, 43.89, FRA, 14, ''), ('Oran', -0.64, 35.70, FRA, 160, 'port'), ('Algiers', 3.06, 36.75, FRA, 257, 'port'), ('Tlemcen', -1.32, 34.88, FRA, 40, ''),
    ('Sidi Bel Abbes', -0.63, 35.19, FRA, 45, ''), ('Mostaganem', 0.09, 35.93, FRA, 35, 'port'), ('Orleansville', 1.33, 36.16, FRA, 12, ''), ('Blida', 2.83, 36.47, FRA, 30, ''),
    ('Ouezzane', -5.58, 34.80, FRA, 15, ''), ('Nemours', -1.86, 35.10, FRA, 8, 'port'),
    # --- Portugal
    ('Lisbon', -9.14, 38.72, POR, 594, 'cap port'), ('Oporto', -8.61, 41.15, POR, 232, 'port'), ('Coimbra', -8.43, 40.21, POR, 27, ''), ('Evora', -7.91, 38.57, POR, 22, ''),
    ('Faro', -7.93, 37.02, POR, 13, 'port'), ('Braga', -8.42, 41.55, POR, 25, ''), ('Guarda', -7.27, 40.54, POR, 10, ''), ('Elvas', -7.16, 38.88, POR, 12, ''),
    ('Santarem', -8.69, 39.24, POR, 12, ''), ('Viseu', -7.91, 40.66, POR, 10, ''), ('Braganca', -6.76, 41.81, POR, 6, ''), ('Beja', -7.86, 38.02, POR, 12, ''),
    ('Castelo Branco', -7.49, 39.82, POR, 12, ''),
]
for i, (key, name, mtype, trait, lo, la, popk) in enumerate(CITY_STATES): CITIES.append((name, lo, la, 32 + i, popk, 'cap'))
# Thin the city list: at ~11 km per hex the towns of the Meseta stand two or three hexes apart. The rule, with no exceptions:
# no two cities closer than 4 hexes, whatever their sides (three free hexes between any two).
# Towns are taken in order of importance (side capitals, city-state capitals, KEEP towns, IMPORTANT towns, the rest, each by
# population, PRIORITY first within a tier); a town that breaks the rule joins the nearest kept city of its owner (population added), or is dropped if none is near;
# a key town moves instead (tools/scenario_map.thin_cities).
MIN_SPACING = 4          # between cities of the same side
MIN_SPACING_KEY = 4      # between two key towns (capitals, KEEP) of the same side
MIN_SPACING_FRONT = 4    # between cities of different sides, and the hard floor for any two cities
# every city the events name, plus the towns the history turns on
KEEP = {'Madrid', 'Seville', 'Burgos', 'Barcelona', 'Bilbao', 'Caspe', 'Toledo', 'Oviedo', 'Granada', 'Cordoba', 'Cadiz', 'Algeciras', 'Ceuta', 'Tetuan', 'Melilla', 'Palma',
        'Valencia', 'Cartagena', 'Albacete', 'Guadalajara', 'Siguenza', 'Teruel', 'Zaragoza', 'Huesca', 'Pamplona', 'Vitoria', 'Valladolid', 'Salamanca', 'Caceres', 'Badajoz',
        'Malaga', 'Gijon', 'Santander', 'Leon', 'Guernica', 'San Sebastian', 'Irun', 'Lerida', 'Tortosa', 'Gerona', 'Alcaniz', 'Fraga', 'Barbastro', 'Mahon', 'Alicante',
        'El Ferrol', 'La Coruna', 'Gandesa', 'Belchite', 'Almeria', 'Jaen', 'Huelva', 'Merida', 'Talavera', 'Calamocha', 'Ciudad Real', 'Cuenca', 'Murcia', 'Tarragona', 'Castellon',
        'Logrono', 'Soria', 'Segovia', 'Avila', 'Zamora', 'Palencia', 'Lugo', 'Orense', 'Vigo', 'Santiago', 'Pontevedra', 'Ibiza', 'Larache',
        'Perpignan', 'Oran'}   # the border crossing of the arms, the volunteers and La Retirada; the port of Oran
IMPORTANT = ['Jerez', 'Lorca', 'Alcoy', 'Elche', 'Linares', 'Ubeda', 'Antequera', 'Ronda', 'Puertollano', 'Valdepenas', 'Sagunto', 'Requena', 'Hellin', 'Aranjuez', 'Alcala de Henares',
             'Mieres', 'Aviles', 'Torrelavega', 'Reinosa', 'Eibar', 'Durango', 'Tolosa', 'Manresa', 'Reus', 'Figueras', 'Vic', 'Monzon', 'Plasencia', 'Trujillo', 'Calatayud',
             'Tudela', 'Jaca', 'Miranda de Ebro', 'Aranda de Duero', 'Medina del Campo', 'Astorga', 'Ponferrada', 'Ecija', 'Lucena', 'Pozoblanco', 'Penarroya', 'Don Benito', 'Zafra',
             'Baza', 'Guadix', 'Motril', 'Vinaroz', 'Alcazarquivir', 'Xauen', 'Villa Sanjurjo', 'Seo de Urgel', 'Sarinena', 'Mora de Rubielos', 'Daroca', 'Ejea', 'Montalban']
IMP_RANK = {n: i for i, n in enumerate(IMPORTANT)}
approx = {c[0]: hex_ll(c[1], c[2]) for c in CITIES}
_lua = open(os.path.join(HERE, 'ui', 'Spain1936_Events.lua'), encoding='utf-8').read()
EVENT_CITIES = set(re.findall(r'"([^"]+)"', ' '.join(re.findall(r'city = (\{[^}]*\}|"[^"]*")', _lua))))
assert not EVENT_CITIES - set(approx), f'event towns missing from the city list: {sorted(EVENT_CITIES - set(approx))}'
def tier(c): return (0 if c[3] < 32 else 1) if 'cap' in c[5] else 2 if c[0] in KEEP else 3 if c[0] in IMP_RANK else 4
def is_key(c): return tier(c) <= 2 or c[0] in EVENT_CITIES
def spacing(a, b):
    """Minimum hex distance between two cities (records of CITIES) under the rule."""
    if a[3] != b[3]: return MIN_SPACING_FRONT
    return MIN_SPACING_KEY if is_key(a) and is_key(b) else MIN_SPACING
def spacing_thin(a, b): return spacing(a, b) + (1 if a[3] == b[3] and tier(a) == 4 else 0)   # minor towns keep an extra hex of air
# within its tier a town of PRIORITY goes before the bigger ones: on a conflict the town that mattered in 1936-39 stays, not today's
PRIORITY = {'El Ferrol', 'Guernica'}   # the navy's base of the north, its mutiny of July 1936, the yard that completed the Canarias and Baleares;
# Guernica, the oak of the Basque oath and the town of the bombing, before San Sebastian (Irun, with no room left between San Sebastian
# and the French border, joins San Sebastian)
order = sorted(range(len(CITIES)), key=lambda i: (tier(CITIES[i]), CITIES[i][0] not in PRIORITY, -CITIES[i][4], CITIES[i][0]))
kept = []; dropped = []; ABSORBED = {}
land_id = {}   # connected land masses: a town merges into a city on its own shore if there is one (Algeciras not into Ceuta)
for y0 in range(H):
    for x0 in range(W):
        if not is_land[y0, x0] or (x0, y0) in land_id: continue
        land_id[(x0, y0)] = (x0, y0); q = deque([(x0, y0)])
        while q:
            for nb in neighbors(*q.popleft()):
                if is_land[nb[1], nb[0]] and nb not in land_id: land_id[nb] = (x0, y0); q.append(nb)
def land_of(i):
    t = find_tile(CITIES[i][1], CITIES[i][2], lambda x, y: is_land[y, x], 2); return land_id.get(t)
def absorb(i, h, pool, final=False):
    """Merge town i into the nearest city of its owner among pool {index: hex} within 8 hexes, on its own land mass if one is there.
    While thinning, a town with no such city on its shore waits for the final plots (Algeciras then joins a town of the Campo, not Ceuta)."""
    name, pl = CITIES[i][0], CITIES[i][3]
    same = [j for j in pool if CITIES[j][3] == pl and hexdist(h, pool[j]) <= 8]
    shore = [j for j in same if land_of(j) == land_of(i)]
    if not shore and not final: dropped.append(i); return
    same = shore or same
    if not same: ABSORBED[name] = None; return   # dropped: no city of its side nearby
    ABSORBED[name] = CITIES[min(same, key=lambda j: (hexdist(h, pool[j]), j))][0]
# a key town (capital, KEEP, event town) too close to a kept city moves up to 2 hexes, to the nearest hex that keeps the rule (land, not
# mountain or snow, its own land mass, beside the water for a port, its own side's or nobody's if it can, never France, Portugal or a
# city-state); with none, the non-key towns in its way give way
def water_next(x, y): return any(not is_land[b, a] for a, b in neighbors(x, y))
def fits(i, x, y):
    return (is_land[y, x] and elev[y, x] != 2 and terrain[y, x] != SNOW and land_id.get((x, y)) == land_of(i)
            and (owner[y, x] in (NONE, CITIES[i][3]) or (owner[y, x] < 32 and owner[y, x] not in NEUTRALS) or CITIES[i][3] >= 32)
            and ('port' not in CITIES[i][5] or water_next(x, y)))
def fits_own(i, x, y): return fits(i, x, y) and owner[y, x] in (NONE, CITIES[i][3])
pos = {i: approx[c[0]] for i, c in enumerate(CITIES)}
kept, MOVED, GAVE_WAY, LOST = thin_cities(geo, order, pos, lambda i, j: spacing_thin(CITIES[i], CITIES[j]), lambda i: is_key(CITIES[i]), absorb, [fits_own, fits],
                                          movable=lambda j: 'cap' not in CITIES[j][5])
for i in MOVED: approx[CITIES[i][0]] = pos[i]
# Place the kept cities in the same order, each on the nearest fitting hex to its real position (radius 1, then 2, then 3 with any
# terrain); the rule is checked against the cities already placed, so it holds on the final plots. A city that finds no hex merges;
# such towns join the nearest placed city of their owner.
city_tile_of = {}
def friendly(o, pl): return o == NONE or o == pl
for i in kept:
    name, lo, la, pl, popk, tags = CITIES[i]
    if i in MOVED: lo, la = lonlat(*MOVED[i][1])   # a key town moved off its real hex to keep the rule
    def spaced(x, y, i=i): return all(hexdist((x, y), t) >= spacing(CITIES[i], CITIES[j]) for j, t in city_tile_of.items())
    def ok(x, y): return is_land[y, x] and elev[y, x] != 2 and terrain[y, x] != SNOW and spaced(x, y)
    t = find_tile(lo, la, lambda x, y, pl=pl: ok(x, y) and friendly(owner[y, x], pl), 1)
    if t is None: t = find_tile(lo, la, ok, 2)
    if t is None:
        t = find_tile(lo, la, lambda x, y: is_land[y, x] and spaced(x, y), 3)
        if t is not None: elev[t[1], t[0]] = min(int(elev[t[1], t[0]]), 1); terrain[t[1], t[0]] = PLAINS if terrain[t[1], t[0]] == SNOW else terrain[t[1], t[0]]
        print('  !! relaxed placement for', name, t)
    if t is None: dropped.append(i); print('  !! no room for', name); continue
    city_tile_of[i] = t
    owner[t[1], t[0]] = pl; feature[t[1], t[0]] = NONE; wonder[t[1], t[0]] = NONE
    if resource[t[1], t[0]] != NONE and RESOURCES[resource[t[1], t[0]]].split('_', 1)[1] in ('FISH', 'WHALE', 'CRAB'): resource[t[1], t[0]] = NONE
    for nb in neighbors(*t):
        if is_land[nb[1], nb[0]] and nb not in city_tile_of.values() and (owner[nb[1], nb[0]] == NONE or 'cap' in tags or name in ('Toledo', 'Oviedo', 'Granada')): owner[nb[1], nb[0]] = pl
for i in dropped: absorb(i, approx[CITIES[i][0]], city_tile_of, final=True)
extra = Counter()
for name, tgt in ABSORBED.items():
    if tgt: extra[tgt] += next(c[4] for c in CITIES if c[0] == name)
dropped_key = sorted(n for n in ABSORBED if is_key(next(c for c in CITIES if c[0] == n)))
print('  key towns moved to keep the rule:', ', '.join(f'{CITIES[i][0]} {MOVED[i][0]}->{city_tile_of.get(i)} ({hexdist(MOVED[i][0], city_tile_of[i]) if i in city_tile_of else "-"} hex)' for i in MOVED) or 'none',
      '; gave way to a key town:', ', '.join(f'{CITIES[i][0]} -> {ABSORBED.get(CITIES[i][0])}' for i in GAVE_WAY) or 'none')
for i, c in LOST: print('  !! key town with no room, merged:', CITIES[i][0], '->', ABSORBED.get(CITIES[i][0]), '; in its way:', ', '.join(CITIES[j][0] for j in c))
lost_events = sorted(n for n in EVENT_CITIES if n in ABSORBED)
assert not lost_events, f'event towns merged away: {[(n, ABSORBED[n]) for n in lost_events]}'
idx = sorted(city_tile_of)
city_tiles = [city_tile_of[i] for i in idx]
CITIES = [(c[0], c[1], c[2], c[3], c[4] + (extra[c[0]] if c[3] < 32 else 0), c[5]) for c in (CITIES[i] for i in idx)]
city_at = {t: k for k, t in enumerate(city_tiles)}
print(f'  cities: kept {len(CITIES)}, merged {sum(1 for v in ABSORBED.values() if v)}, dropped {sum(1 for v in ABSORBED.values() if not v)}; key towns merged:',
      ', '.join(f'{n} -> {ABSORBED[n]}' for n in dropped_key), '; biggest merges:', ', '.join(f'{k} +{v}k' for k, v in extra.most_common(6)))
# the spacing rule on the final plots, no exceptions
gaps = [(hexdist(city_tiles[a], city_tiles[b]), spacing(CITIES[a], CITIES[b]), CITIES[a][3] == CITIES[b][3], CITIES[a][0], CITIES[b][0])
        for a in range(len(CITIES)) for b in range(a + 1, len(CITIES))]
bad = [g for g in gaps if g[0] < g[1]]
assert not bad, f'cities too close: {bad}'
print(f'  city spacing (at least {MIN_SPACING_FRONT} between any two, {MIN_SPACING} within a side unless both are key towns): min {min(g[0] for g in gaps)} hexes overall,',
      f'{min(g[0] for g in gaps if g[2])} within a side, {min(g[0] for g in gaps if g[1] == MIN_SPACING)} between towns of a side that are not both key')
# land farther than 5 hexes from one of its owner's cities (6 for a city-state or a neutral neighbour) is nobody's: the sierras between the towns breed fugitives
near = {}
for ci, t in enumerate(city_tiles): near.setdefault(CITIES[ci][3], []).append(t)
for y in range(H):
    for x in range(W):
        o = owner[y, x]
        if o == NONE or (x, y) in city_at: continue
        lim = 6 if o >= 32 or o in NEUTRALS else 5
        if min((hexdist((x, y), t) for t in near.get(int(o), [])), default=99) > lim: owner[y, x] = NONE
# coastal water: nearest land owner within 2 hexes
own_coastal_water(geo, is_land, terrain, owner)

BUILDINGS = ['BUILDING_PALACE', 'BUILDING_MONUMENT', 'BUILDING_GRANARY', 'BUILDING_LIBRARY', 'BUILDING_MARKET', 'BUILDING_BARRACKS', 'BUILDING_WALLS',
             'BUILDING_AQUEDUCT', 'BUILDING_WORKSHOP', 'BUILDING_AMPHITHEATER', 'BUILDING_UNIVERSITY', 'BUILDING_BANK', 'BUILDING_PUBLIC_SCHOOL',
             'BUILDING_HOSPITAL', 'BUILDING_FACTORY', 'BUILDING_CONSTABLE', 'BUILDING_OPERA_HOUSE', 'BUILDING_MUSEUM', 'BUILDING_STOCK_EXCHANGE',
             'BUILDING_ARMORY', 'BUILDING_CASTLE', 'BUILDING_MILITARY_ACADEMY', 'BUILDING_ARSENAL', 'BUILDING_LIGHTHOUSE', 'BUILDING_HARBOR', 'BUILDING_SEAPORT',
             'BUILDING_COURTHOUSE', 'BUILDING_CARAVANSARY', 'BUILDING_FORGE', 'BUILDING_STABLE', 'BUILDING_WINDMILL', 'BUILDING_GARDEN', 'BUILDING_MINT']
BID = {b: i for i, b in enumerate(BUILDINGS)}
def city_buildings(ci):
    """Lean 1936 building set: gold and defence everywhere, upkeep-heavy buildings only in the big cities."""
    name, lo, la, pl, popk, tags = CITIES[ci]; pop = civ_pop(popk); t = city_tiles[ci]; tags = tags.split()
    b = ['BUILDING_MONUMENT', 'BUILDING_GRANARY', 'BUILDING_MARKET', 'BUILDING_WALLS']
    if pop >= 5: b += ['BUILDING_LIBRARY']
    if pop >= 8: b += ['BUILDING_BANK', 'BUILDING_CASTLE', 'BUILDING_WORKSHOP']
    if pop >= 11: b += ['BUILDING_UNIVERSITY', 'BUILDING_BARRACKS', 'BUILDING_FORGE', 'BUILDING_AQUEDUCT']
    if pop >= 14: b += ['BUILDING_STOCK_EXCHANGE', 'BUILDING_ARMORY', 'BUILDING_ARSENAL', 'BUILDING_AMPHITHEATER', 'BUILDING_WINDMILL']
    if pop >= 17: b += ['BUILDING_FACTORY', 'BUILDING_PUBLIC_SCHOOL', 'BUILDING_HOSPITAL', 'BUILDING_OPERA_HOUSE', 'BUILDING_MUSEUM']
    if 'cap' in tags: b += ['BUILDING_PALACE']
    if 'cap' in tags and pl < 32: b += ['BUILDING_CONSTABLE', 'BUILDING_MILITARY_ACADEMY', 'BUILDING_BARRACKS', 'BUILDING_ARSENAL']
    if 'base' in tags: b += ['BUILDING_BARRACKS', 'BUILDING_ARMORY', 'BUILDING_STABLE']
    if any(not is_land[nb[1], nb[0]] for nb in neighbors(*t)): b += ['BUILDING_HARBOR'] + (['BUILDING_LIGHTHOUSE'] if pop >= 8 else [])
    if pl >= 32: b = ['BUILDING_MONUMENT', 'BUILDING_WALLS', 'BUILDING_GRANARY', 'BUILDING_MARKET'] + (['BUILDING_PALACE'] if 'cap' in tags else []) + (['BUILDING_CASTLE', 'BUILDING_BARRACKS'] if pop >= 10 else [])
    return sorted(set(b))
UPKEEP = {'MONUMENT': 1, 'GRANARY': 1, 'LIBRARY': 1, 'BARRACKS': 1, 'AQUEDUCT': 1, 'WORKSHOP': 2, 'AMPHITHEATER': 2, 'UNIVERSITY': 2, 'PUBLIC_SCHOOL': 3, 'HOSPITAL': 2,
          'FACTORY': 3, 'CONSTABLE': 1, 'OPERA_HOUSE': 1, 'MUSEUM': 1, 'ARMORY': 1, 'MILITARY_ACADEMY': 1, 'LIGHTHOUSE': 1, 'HARBOR': 2, 'FORGE': 1, 'STABLE': 1, 'WINDMILL': 2, 'CASTLE': 0}
upkeep = Counter()
for ci, c in enumerate(CITIES): upkeep[c[3]] += sum(UPKEEP.get(b.split('_', 1)[1], 0) for b in city_buildings(ci))
print('  building upkeep per turn:', {PLAYERS[k]['key']: upkeep[k] for k in range(NP)})

# ============================================================== improvements & railways
IMPROVEMENTS = ['IMPROVEMENT_FARM', 'IMPROVEMENT_MINE', 'IMPROVEMENT_PASTURE', 'IMPROVEMENT_CAMP', 'IMPROVEMENT_PLANTATION', 'IMPROVEMENT_QUARRY',
                       'IMPROVEMENT_LUMBERMILL', 'IMPROVEMENT_TRADING_POST', 'IMPROVEMENT_FISHING_BOATS', 'IMPROVEMENT_OFFSHORE_PLATFORM', 'IMPROVEMENT_WELL', 'IMPROVEMENT_FORT']
IID = {b.split('_', 1)[1]: i for i, b in enumerate(IMPROVEMENTS)}
improvement = np.full((H, W), NONE, np.uint8); route = np.full((H, W), NONE, np.uint8)
RES_IMP = {'WHEAT': 'FARM', 'COW': 'PASTURE', 'SHEEP': 'PASTURE', 'HORSE': 'PASTURE', 'DEER': 'CAMP', 'FUR': 'CAMP', 'TRUFFLES': 'CAMP',
           'IRON': 'MINE', 'COAL': 'MINE', 'GOLD': 'MINE', 'SILVER': 'MINE', 'GEMS': 'MINE', 'COPPER': 'MINE', 'SALT': 'MINE',
           'STONE': 'QUARRY', 'MARBLE': 'QUARRY', 'WINE': 'PLANTATION', 'SUGAR': 'PLANTATION', 'COTTON': 'PLANTATION', 'CITRUS': 'PLANTATION', 'DYE': 'PLANTATION',
           'SPICES': 'PLANTATION', 'SILK': 'PLANTATION', 'INCENSE': 'PLANTATION', 'FISH': 'FISHING_BOATS', 'CRAB': 'FISHING_BOATS', 'WHALE': 'FISHING_BOATS'}
for ci, (name, lo, la, pl, popk, tags) in enumerate(CITIES):
    cx, cy = city_tiles[ci]; rad = 3 if civ_pop(popk) >= 12 else 2
    for y in range(max(0, cy - rad - 1), min(H, cy + rad + 2)):
        for x in range(max(0, cx - rad - 1), min(W, cx + rad + 2)):
            if hexdist((x, y), (cx, cy)) > rad or (x, y) in city_at or improvement[y, x] != NONE: continue
            if owner[y, x] != pl: continue
            res = RESOURCES[resource[y, x]].split('_', 1)[1] if resource[y, x] != NONE else None
            if not is_land[y, x]:
                if res in RES_IMP: improvement[y, x] = IID['FISHING_BOATS']
                continue
            if elev[y, x] == 2 or terrain[y, x] == SNOW: continue
            if res == 'OIL': improvement[y, x] = IID['WELL']; continue
            if res in RES_IMP:
                if feature[y, x] in (FOREST, MARSH) and RES_IMP[res] in ('FARM', 'PASTURE', 'PLANTATION'): feature[y, x] = NONE
                improvement[y, x] = IID[RES_IMP[res]]; continue
            r = rnd(x, y, 'imp'); dense = 0.75 if civ_pop(popk) >= 12 else 0.5
            if feature[y, x] == FOREST:
                if r < 0.30 * dense: improvement[y, x] = IID['LUMBERMILL']
            elif feature[y, x] in (MARSH, FLOOD) and feature[y, x] == MARSH: pass
            elif elev[y, x] == 1:
                if r < 0.30 * dense: improvement[y, x] = IID['MINE']
            elif terrain[y, x] in (GRASS, PLAINS) or feature[y, x] == FLOOD:
                if r < dense * (0.9 if has_river(x, y) else 0.7): improvement[y, x] = IID['FARM']
                elif r < dense * 0.8: improvement[y, x] = IID['TRADING_POST']

CNAME = {c[0]: i for i, c in enumerate(CITIES)}
railways = Railways(geo, is_land, elev, feature, route, city_at)
def rail(a, b): railways.lay(city_tiles[CNAME[a]], city_tiles[CNAME[b]], (a, b))
# The railway network of 1936, line by line (both ends must be cities above; a town merged away hands its line to the city that absorbed it).
RAIL = [
    # Norte: Madrid - Avila - Medina - Valladolid - Venta de Banos - Burgos - Miranda - Vitoria - Alsasua - San Sebastian - Irun - Hendaye
    ('Madrid', 'Avila'), ('Avila', 'Medina del Campo'), ('Medina del Campo', 'Valladolid'), ('Valladolid', 'Palencia'), ('Palencia', 'Burgos'), ('Burgos', 'Briviesca'), ('Briviesca', 'Miranda de Ebro'),
    ('Miranda de Ebro', 'Vitoria'), ('Vitoria', 'Mondragon'), ('Mondragon', 'Tolosa'), ('Tolosa', 'San Sebastian'), ('San Sebastian', 'Irun'), ('Irun', 'Bayonne'), ('Madrid', 'Segovia'), ('Segovia', 'Medina del Campo'),
    ('Palencia', 'Leon'), ('Leon', 'Oviedo'), ('Oviedo', 'Gijon'), ('Oviedo', 'Aviles'), ('Oviedo', 'Mieres'), ('Mieres', 'Sama de Langreo'), ('Sama de Langreo', 'Gijon'), ('Palencia', 'Reinosa'), ('Reinosa', 'Torrelavega'), ('Torrelavega', 'Santander'),
    ('Leon', 'Astorga'), ('Astorga', 'Ponferrada'), ('Ponferrada', 'Monforte'), ('Monforte', 'Orense'), ('Orense', 'Vigo'), ('Monforte', 'Lugo'), ('Lugo', 'El Ferrol'),
    ('El Ferrol', 'Santiago'), ('Santiago', 'Villagarcia'), ('Villagarcia', 'Pontevedra'), ('Pontevedra', 'Vigo'), ('Vigo', 'Oporto'), ('Medina del Campo', 'Salamanca'), ('Salamanca', 'Ciudad Rodrigo'), ('Ciudad Rodrigo', 'Guarda'),
    ('Medina del Campo', 'Zamora'), ('Zamora', 'Benavente'), ('Benavente', 'Astorga'), ('Salamanca', 'Bejar'), ('Bejar', 'Plasencia'), ('Plasencia', 'Caceres'), ('Caceres', 'Merida'),
    ('Miranda de Ebro', 'Bilbao'), ('Bilbao', 'Barakaldo'), ('Bilbao', 'Durango'), ('Durango', 'Eibar'), ('Eibar', 'San Sebastian'), ('Bilbao', 'Guernica'), ('Guernica', 'Bermeo'), ('Bilbao', 'Castro Urdiales'), ('Castro Urdiales', 'Laredo'), ('Laredo', 'Santander'),
    ('Miranda de Ebro', 'Logrono'), ('Logrono', 'Tudela'), ('Tudela', 'Zaragoza'), ('Tudela', 'Pamplona'), ('Pamplona', 'Vitoria'), ('Tudela', 'Tarazona'), ('Valladolid', 'Aranda de Duero'),
    ('Burgos', 'Aranda de Duero'), ('Aranda de Duero', 'Almazan'), ('Almazan', 'Soria'), ('Almazan', 'Calatayud'), ('Ejea', 'Zaragoza'), ('Pamplona', 'Estella'),
    # MZA: Madrid - Guadalajara - Siguenza - Calatayud - Zaragoza - Lerida - Barcelona; Zaragoza - Caspe - Reus; the coast line to Valencia; Huesca, Jaca, Canfranc
    ('Madrid', 'Alcala de Henares'), ('Alcala de Henares', 'Guadalajara'), ('Guadalajara', 'Siguenza'), ('Siguenza', 'Calatayud'), ('Calatayud', 'Zaragoza'), ('Zaragoza', 'Sarinena'), ('Sarinena', 'Monzon'),
    ('Monzon', 'Lerida'), ('Monzon', 'Barbastro'), ('Lerida', 'Cervera'), ('Cervera', 'Manresa'), ('Manresa', 'Terrassa'), ('Terrassa', 'Barcelona'), ('Sabadell', 'Barcelona'), ('Lerida', 'Reus'), ('Lerida', 'Balaguer'),
    ('Zaragoza', 'Belchite'), ('Belchite', 'Caspe'), ('Zaragoza', 'Caspe'), ('Caspe', 'Fraga'), ('Caspe', 'Mora de Ebro'), ('Mora de Ebro', 'Reus'), ('Reus', 'Tarragona'), ('Tarragona', 'Vilanova'), ('Vilanova', 'Barcelona'),
    ('Caspe', 'Alcaniz'), ('Alcaniz', 'Alcorisa'), ('Lerida', 'Fraga'), ('Lerida', 'Tremp'), ('Barcelona', 'Badalona'), ('Badalona', 'Mataro'), ('Mataro', 'Gerona'), ('Barcelona', 'Vic'),
    ('Gerona', 'Figueras'), ('Figueras', 'Perpignan'), ('Gerona', 'Olot'), ('Gerona', 'Palamos'), ('Manresa', 'Igualada'), ('Tarragona', 'Tortosa'), ('Tortosa', 'Vinaroz'), ('Vinaroz', 'Castellon'),
    ('Castellon', 'Sagunto'), ('Sagunto', 'Valencia'), ('Zaragoza', 'Huesca'), ('Huesca', 'Jaca'), ('Jaca', 'Pau'),
    ('Calatayud', 'Daroca'), ('Daroca', 'Calamocha'), ('Calamocha', 'Teruel'), ('Teruel', 'Segorbe'), ('Segorbe', 'Sagunto'), ('Teruel', 'Mora de Rubielos'),
    # MZA south: Madrid - Aranjuez - Alcazar - Albacete - Murcia - Cartagena; Alicante; Valencia; Andalusia; Toledo; Cuenca
    ('Madrid', 'Aranjuez'), ('Aranjuez', 'Toledo'), ('Aranjuez', 'Ocana'), ('Ocana', 'Alcazar de San Juan'), ('Alcazar de San Juan', 'Villarrobledo'), ('Villarrobledo', 'Albacete'),
    ('Albacete', 'Hellin'), ('Hellin', 'Cieza'), ('Cieza', 'Murcia'), ('Murcia', 'Cartagena'), ('Albacete', 'Almansa'), ('Almansa', 'Villena'), ('Villena', 'Alicante'), ('Alicante', 'Elche'), ('Elche', 'Orihuela'),
    ('Orihuela', 'Murcia'), ('Almansa', 'Jativa'), ('Jativa', 'Valencia'), ('Jativa', 'Alcoy'), ('Gandia', 'Denia'), ('Gandia', 'Valencia'), ('Valencia', 'Requena'), ('Requena', 'Utiel'),
    ('Aranjuez', 'Tarancon'), ('Tarancon', 'Cuenca'), ('Alcazar de San Juan', 'Valdepenas'), ('Valdepenas', 'Linares'), ('Linares', 'Andujar'), ('Andujar', 'Montoro'), ('Montoro', 'Cordoba'),
    ('Cordoba', 'Seville'), ('Seville', 'Utrera'), ('Utrera', 'Jerez'), ('Jerez', 'Cadiz'), ('Cadiz', 'San Fernando'), ('Jerez', 'Sanlucar'), ('Linares', 'Ubeda'), ('Linares', 'Jaen'),
    ('Cordoba', 'Puente Genil'), ('Puente Genil', 'Antequera'), ('Antequera', 'Malaga'), ('Antequera', 'Granada'), ('Antequera', 'Ronda'), ('Ronda', 'Algeciras'), ('Granada', 'Guadix'),
    ('Linares', 'Guadix'), ('Guadix', 'Almeria'), ('Guadix', 'Baza'), ('Baza', 'Lorca'), ('Lorca', 'Murcia'), ('Seville', 'Huelva'), ('Huelva', 'Riotinto'), ('Huelva', 'Ayamonte'),
    ('Madrid', 'Ciudad Real'), ('Ciudad Real', 'Puertollano'), ('Puertollano', 'Almaden'), ('Almaden', 'Castuera'), ('Castuera', 'Don Benito'), ('Don Benito', 'Merida'), ('Merida', 'Badajoz'), ('Badajoz', 'Elvas'),
    ('Merida', 'Almendralejo'), ('Almendralejo', 'Zafra'), ('Zafra', 'Llerena'), ('Llerena', 'Seville'), ('Zafra', 'Jerez de los Caballeros'), ('Penarroya', 'Cordoba'), ('Penarroya', 'Pozoblanco'), ('Penarroya', 'Castuera'),
    ('Madrid', 'Talavera'), ('Talavera', 'Navalmoral'), ('Navalmoral', 'Caceres'), ('Caceres', 'Castelo Branco'), ('Seville', 'Carmona'), ('Carmona', 'Ecija'), ('Ecija', 'Cordoba'), ('Utrera', 'Moron'), ('Moron', 'Osuna'), ('Osuna', 'Puente Genil'),
    ('Puente Genil', 'Lucena'), ('Lucena', 'Cabra'), ('Malaga', 'Velez-Malaga'),
    # Mallorca, Morocco, Portugal, France, Algeria
    ('Palma', 'Inca'), ('Inca', 'Manacor'), ('Ceuta', 'Tetuan'), ('Tangier', 'Arcila'), ('Arcila', 'Alcazarquivir'), ('Alcazarquivir', 'Larache'), ('Melilla', 'Nador'),
    ('Lisbon', 'Santarem'), ('Santarem', 'Coimbra'), ('Coimbra', 'Oporto'), ('Oporto', 'Braga'), ('Coimbra', 'Viseu'), ('Coimbra', 'Guarda'), ('Santarem', 'Elvas'), ('Lisbon', 'Evora'), ('Evora', 'Elvas'),
    ('Evora', 'Beja'), ('Beja', 'Faro'), ('Santarem', 'Castelo Branco'), ('Bayonne', 'Pau'), ('Pau', 'Tarbes'), ('Tarbes', 'Toulouse'), ('Toulouse', 'Carcassonne'), ('Carcassonne', 'Narbonne'),
    ('Narbonne', 'Perpignan'), ('Bayonne', 'Mont-de-Marsan'), ('Toulouse', 'Foix'), ('Oran', 'Sidi Bel Abbes'), ('Sidi Bel Abbes', 'Tlemcen'), ('Oran', 'Mostaganem'),
    ('Oran', 'Orleansville'), ('Orleansville', 'Blida'), ('Blida', 'Algiers'), ('Tlemcen', 'Nemours'),
]
rail_pairs = set()
for a, b in RAIL:
    a = ABSORBED.get(a, a); b = ABSORBED.get(b, b)
    if a == b or a is None or b is None: continue   # merged into one city, or a town dropped without a city of its own side nearby
    if a not in CNAME or b not in CNAME: print('  !! rail endpoint missing', a, b); continue
    rail_pairs.add((a, b) if a < b else (b, a))
for a, b in sorted(rail_pairs): rail(a, b)
print(f'  {int((route != NONE).sum())} railroad tiles, {int((improvement != NONE).sum())} improvements')
# the roads over the Pyrenees through Andorra (Seo de Urgel, Andorra la Vella, the Envalira pass, Ax, Foix) stays open as hills: the
# one way from Catalonia into France away from the coast (Puigcerda, reachable only from the French side, is left out)
def pass_line(points):
    out = []
    for (lo0, la0), (lo1, la1) in zip(points, points[1:]):
        (x0, y0), (x1, y1) = proj(lo0, la0), proj(lo1, la1)
        n = max(1, int(np.hypot(x1 - x0, y1 - y0) / (0.25 * HW)))
        for i in range(n + 1):
            h = geo.grid.hex_at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
            if h and (not out or out[-1] != h): out.append(h)
    return out
# ... and the road down the Segre (Organya, Oliana, Ponts) that ties Seo de Urgel to Lerida on the Spanish side
ANDORRA_ROAD = pass_line([(1.46, 42.36), (1.52, 42.51), (1.73, 42.54), (1.84, 42.72), (1.61, 42.97)]) + \
               pass_line([(1.46, 42.36), (1.33, 42.21), (1.31, 42.07), (1.19, 41.92)])
opened = 0
for x, y in ANDORRA_ROAD:
    if is_land[y, x] and elev[y, x] == 2: elev[y, x] = 1; opened += 1
print(f'  the Andorra road: {len(ANDORRA_ROAD)} hexes, {opened} mountains made hills')
# a city still walled in by mountains after the railways have cut their way (the Pyrenees, the Rif) gets a pass: the fewest mountain
# hexes between it and the main open land of its landmass become hills
PASSES = mountain_passes(geo, is_land, elev, [(c[0], city_tiles[ci]) for ci, c in enumerate(CITIES)])

# ============================================================== units
UNITS = ['UNIT_GREAT_WAR_INFANTRY', 'UNIT_RIFLEMAN', 'UNIT_CAVALRY', 'UNIT_ARTILLERY', 'UNIT_MACHINE_GUN', 'UNIT_TRIPLANE', 'UNIT_WWI_BOMBER', 'UNIT_WWI_TANK',
         'UNIT_IRONCLAD', 'UNIT_DESTROYER', 'UNIT_BATTLESHIP', 'UNIT_SUBMARINE', 'UNIT_GREAT_GENERAL', 'UNIT_WORKER', 'UNIT_CARAVAN', 'UNIT_CARGO_SHIP']
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}
PROMOS = ['PROMOTION_DRILL_1', 'PROMOTION_DRILL_2', 'PROMOTION_SHOCK_1', 'PROMOTION_SHOCK_2', 'PROMOTION_COVER_1', 'PROMOTION_MOBILITY', 'PROMOTION_MARCH',
          'PROMOTION_MEDIC', 'PROMOTION_ACCURACY_1', 'PROMOTION_BARRAGE_1', 'PROMOTION_SENTRY', 'PROMOTION_AMBUSH_1', 'PROMOTION_INTERCEPTION_1', 'PROMOTION_CHARGE', 'PROMOTION_FORMATION_1']
PRID = {p.split('_', 1)[1]: i for i, p in enumerate(PROMOS)}
AIR = {'TRIPLANE', 'WWI_BOMBER'}; NAVAL = {'IRONCLAD', 'DESTROYER', 'BATTLESHIP', 'SUBMARINE', 'CARGO_SHIP'}; CIVIL = {'GREAT_GENERAL', 'WORKER', 'CARAVAN', 'CARGO_SHIP'}
LEGION = ['DRILL_1', 'SHOCK_1']   # the Spanish Legion (named by the setup script from these two promotions)
REGULARES = ['SHOCK_1']           # the Moroccan Regulares
REQUETE = ['SHOCK_1']             # the Carlist requetes of Navarre
GUARD = ['DRILL_1', 'COVER_1']    # the Assault Guards and the loyal Guardia Civil, the defenders of the Alcazar and of Oviedo
COLUMN = ['SHOCK_1', 'MARCH']     # the confederal columns
DEPLOY = [   # (type, owner, lon, lat, promotions, xp, count)
    # --- the Republic: most of the air force and the fleet, the Assault Guards, and militias of every party around Madrid and in the sierras
    ('GREAT_WAR_INFANTRY', REP, -3.70, 40.42, GUARD, 15, 2), ('RIFLEMAN', REP, -3.70, 40.42, [], 5, 3), ('ARTILLERY', REP, -3.70, 40.42, [], 8, 2), ('MACHINE_GUN', REP, -3.70, 40.42, [], 5, 1),
    ('GREAT_GENERAL', REP, -3.70, 40.42, [], 0, 1), ('TRIPLANE', REP, -3.70, 40.42, [], 10, 2), ('WWI_BOMBER', REP, -3.70, 40.42, [], 10, 2), ('WWI_TANK', REP, -3.70, 40.42, [], 5, 1),
    ('RIFLEMAN', REP, -4.05, 40.72, [], 5, 2), ('GREAT_WAR_INFANTRY', REP, -4.00, 40.68, [], 8, 1), ('RIFLEMAN', REP, -3.62, 40.95, [], 5, 2), ('GREAT_WAR_INFANTRY', REP, -3.60, 40.90, [], 8, 1),
    ('RIFLEMAN', REP, -4.00, 39.80, [], 5, 2), ('ARTILLERY', REP, -3.95, 39.82, [], 5, 1), ('RIFLEMAN', REP, -3.17, 40.63, [], 5, 1), ('RIFLEMAN', REP, -2.64, 41.07, [], 5, 1),
    ('GREAT_WAR_INFANTRY', REP, -0.38, 39.47, [], 8, 1), ('RIFLEMAN', REP, -0.38, 39.47, [], 5, 2), ('RIFLEMAN', REP, -1.86, 38.99, [], 5, 1), ('RIFLEMAN', REP, -0.48, 38.35, [], 5, 1),
    ('RIFLEMAN', REP, -1.13, 37.99, [], 5, 1), ('GREAT_WAR_INFANTRY', REP, -0.98, 37.60, [], 8, 1), ('BATTLESHIP', REP, -4.6, 36.55, [], 10, 1), ('DESTROYER', REP, -5.0, 36.30, [], 10, 2),
    ('DESTROYER', REP, -4.3, 36.62, [], 10, 2), ('DESTROYER', REP, -0.95, 37.50, [], 5, 1), ('SUBMARINE', REP, -0.90, 37.45, [], 5, 2), ('RIFLEMAN', REP, -2.46, 36.84, [], 5, 1),
    ('RIFLEMAN', REP, -4.42, 36.72, [], 5, 2), ('RIFLEMAN', REP, -3.79, 37.78, [], 5, 1), ('RIFLEMAN', REP, -3.75, 37.30, [], 5, 2), ('RIFLEMAN', REP, -4.60, 37.98, [], 5, 2),
    ('GREAT_WAR_INFANTRY', REP, -6.97, 38.88, [], 8, 1), ('RIFLEMAN', REP, -6.97, 38.88, [], 5, 1), ('RIFLEMAN', REP, -6.34, 38.92, [], 5, 1), ('RIFLEMAN', REP, -6.95, 37.26, [], 5, 1),
    ('RIFLEMAN', REP, -3.93, 38.99, [], 5, 1), ('RIFLEMAN', REP, -4.83, 39.96, [], 5, 1), ('RIFLEMAN', REP, -5.17, 36.74, [], 5, 1),
    ('GREAT_WAR_INFANTRY', REP, -5.66, 43.54, [], 8, 1), ('RIFLEMAN', REP, -5.66, 43.54, [], 5, 1), ('RIFLEMAN', REP, -5.80, 43.32, ['SHOCK_1'], 10, 3), ('ARTILLERY', REP, -5.75, 43.30, [], 5, 1),
    ('GREAT_WAR_INFANTRY', REP, -3.80, 43.46, [], 8, 1), ('RIFLEMAN', REP, -3.80, 43.46, [], 5, 1), ('RIFLEMAN', REP, -4.14, 43.00, [], 5, 1), ('GREAT_WAR_INFANTRY', REP, 4.27, 39.89, [], 8, 1),
    ('WORKER', REP, -3.70, 40.42, [], 0, 2), ('WORKER', REP, -0.38, 39.47, [], 0, 1), ('WORKER', REP, -5.66, 43.54, [], 0, 1),
    # --- the Nationalists of the South: the Army of Africa, still in Morocco behind the Republican fleet, and the garrisons that held Andalusia
    ('GREAT_WAR_INFANTRY', NAT, -5.32, 35.89, LEGION, 30, 2), ('GREAT_WAR_INFANTRY', NAT, -5.37, 35.57, LEGION, 30, 2), ('RIFLEMAN', NAT, -5.37, 35.57, REGULARES, 20, 2),
    ('CAVALRY', NAT, -5.37, 35.57, REGULARES, 15, 1), ('ARTILLERY', NAT, -5.37, 35.57, [], 10, 1), ('GREAT_GENERAL', NAT, -5.37, 35.57, [], 0, 1), ('TRIPLANE', NAT, -5.37, 35.57, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NAT, -2.94, 35.29, LEGION, 30, 2), ('RIFLEMAN', NAT, -2.94, 35.29, REGULARES, 20, 2), ('RIFLEMAN', NAT, -6.16, 35.19, REGULARES, 15, 1),
    ('IRONCLAD', NAT, -5.30, 35.95, [], 5, 2), ('RIFLEMAN', NAT, -3.93, 35.25, REGULARES, 10, 1),
    ('GREAT_WAR_INFANTRY', NAT, -5.98, 37.39, [], 10, 1), ('RIFLEMAN', NAT, -5.98, 37.39, [], 5, 2), ('ARTILLERY', NAT, -5.98, 37.39, [], 8, 1), ('GREAT_GENERAL', NAT, -5.98, 37.39, [], 0, 1),
    ('GREAT_WAR_INFANTRY', NAT, -6.29, 36.53, REGULARES, 20, 1), ('RIFLEMAN', NAT, -6.14, 36.69, [], 5, 1), ('RIFLEMAN', NAT, -5.45, 36.13, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NAT, -4.78, 37.88, [], 10, 1), ('RIFLEMAN', NAT, -4.78, 37.88, [], 5, 1), ('ARTILLERY', NAT, -4.78, 37.88, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NAT, -3.60, 37.18, [], 10, 1), ('RIFLEMAN', NAT, -3.60, 37.18, [], 5, 1), ('GREAT_WAR_INFANTRY', NAT, -4.02, 39.86, GUARD, 20, 1),
    ('GREAT_WAR_INFANTRY', NAT, 2.65, 39.57, [], 10, 2), ('ARTILLERY', NAT, 2.65, 39.57, [], 5, 1), ('RIFLEMAN', NAT, 1.43, 38.91, [], 5, 1),
    ('WORKER', NAT, -5.98, 37.39, [], 0, 2), ('WORKER', NAT, -5.37, 35.57, [], 0, 1),
    # --- the Army of the North: Mola's columns at the Somosierra and Guadarrama passes, the Navarrese requetes, the garrisons of Old Castile, Galicia, Aragon and Oviedo, the Ferrol squadron
    ('RIFLEMAN', NORTH, -1.64, 42.81, REQUETE, 15, 3), ('GREAT_WAR_INFANTRY', NORTH, -1.64, 42.81, [], 10, 1), ('ARTILLERY', NORTH, -1.64, 42.81, [], 5, 1), ('GREAT_GENERAL', NORTH, -1.64, 42.81, [], 0, 1),
    ('GREAT_WAR_INFANTRY', NORTH, -3.70, 42.34, [], 10, 1), ('CAVALRY', NORTH, -3.70, 42.34, [], 10, 1), ('TRIPLANE', NORTH, -3.70, 42.34, [], 5, 1), ('WWI_BOMBER', NORTH, -5.57, 42.60, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NORTH, -3.62, 41.15, [], 10, 2), ('RIFLEMAN', NORTH, -3.70, 41.20, REQUETE, 10, 1), ('GREAT_WAR_INFANTRY', NORTH, -4.15, 40.78, [], 10, 2), ('RIFLEMAN', NORTH, -4.18, 40.82, [], 5, 1),
    ('ARTILLERY', NORTH, -4.12, 40.85, [], 5, 1), ('GREAT_WAR_INFANTRY', NORTH, -4.72, 41.65, [], 10, 1), ('RIFLEMAN', NORTH, -4.72, 41.65, [], 5, 1), ('CAVALRY', NORTH, -4.72, 41.65, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NORTH, -0.88, 41.65, [], 10, 2), ('ARTILLERY', NORTH, -0.88, 41.65, [], 8, 1), ('RIFLEMAN', NORTH, -0.88, 41.65, [], 5, 1), ('GREAT_GENERAL', NORTH, -0.88, 41.65, [], 0, 1),
    ('GREAT_WAR_INFANTRY', NORTH, -0.41, 42.14, [], 8, 1), ('GREAT_WAR_INFANTRY', NORTH, -1.11, 40.34, [], 8, 1), ('RIFLEMAN', NORTH, -2.67, 42.85, REQUETE, 10, 1), ('RIFLEMAN', NORTH, -2.45, 42.47, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NORTH, -8.41, 43.36, [], 8, 1), ('GREAT_WAR_INFANTRY', NORTH, -8.23, 43.48, [], 8, 1), ('BATTLESHIP', NORTH, -8.30, 43.52, [], 5, 1), ('DESTROYER', NORTH, -8.35, 43.55, [], 5, 1),
    ('RIFLEMAN', NORTH, -8.72, 42.24, [], 5, 1), ('GREAT_WAR_INFANTRY', NORTH, -7.56, 43.01, [], 8, 1), ('GREAT_WAR_INFANTRY', NORTH, -5.85, 43.36, GUARD, 20, 2), ('ARTILLERY', NORTH, -5.85, 43.36, [], 5, 1),
    ('GREAT_WAR_INFANTRY', NORTH, -5.66, 40.97, [], 8, 1), ('GREAT_WAR_INFANTRY', NORTH, -6.37, 39.48, [], 8, 1), ('RIFLEMAN', NORTH, -6.37, 39.48, [], 5, 1), ('GREAT_WAR_INFANTRY', NORTH, -5.57, 42.60, [], 8, 1),
    ('RIFLEMAN', NORTH, -4.70, 40.66, [], 5, 1), ('RIFLEMAN', NORTH, -2.47, 41.76, [], 5, 1), ('WORKER', NORTH, -3.70, 42.34, [], 0, 2), ('WORKER', NORTH, -4.72, 41.65, [], 0, 1),
    # --- the Generalitat: the Assault Guards and the Guardia Civil that crushed the rising on 19-20 July, the first militias, the Aragon front columns of the parties
    ('GREAT_WAR_INFANTRY', CAT, 2.17, 41.39, GUARD, 15, 2), ('RIFLEMAN', CAT, 2.17, 41.39, [], 5, 3), ('ARTILLERY', CAT, 2.17, 41.39, [], 5, 1), ('MACHINE_GUN', CAT, 2.17, 41.39, [], 5, 1),
    ('GREAT_GENERAL', CAT, 2.17, 41.39, [], 0, 1), ('TRIPLANE', CAT, 2.17, 41.39, [], 5, 1), ('RIFLEMAN', CAT, 0.62, 41.62, [], 5, 1), ('RIFLEMAN', CAT, 1.25, 41.12, [], 5, 1),
    ('RIFLEMAN', CAT, 2.82, 41.98, [], 5, 1), ('RIFLEMAN', CAT, 0.52, 40.81, [], 5, 1), ('RIFLEMAN', CAT, -0.30, 42.02, [], 5, 2), ('DESTROYER', CAT, 2.25, 41.30, [], 5, 1),
    ('WORKER', CAT, 2.17, 41.39, [], 0, 2),
    # --- Euzkadi: Biscay and Gipuzkoa, the Basque battalions and the loyal garrison of San Sebastian
    ('GREAT_WAR_INFANTRY', EUZ, -2.93, 43.26, [], 8, 1), ('RIFLEMAN', EUZ, -2.93, 43.26, [], 5, 3), ('ARTILLERY', EUZ, -2.93, 43.26, [], 5, 1), ('GREAT_GENERAL', EUZ, -2.93, 43.26, [], 0, 1),
    ('GREAT_WAR_INFANTRY', EUZ, -1.98, 43.32, [], 8, 1), ('RIFLEMAN', EUZ, -1.98, 43.32, [], 5, 2), ('RIFLEMAN', EUZ, -1.79, 43.34, [], 5, 1), ('RIFLEMAN', EUZ, -2.08, 43.14, [], 5, 1),
    ('IRONCLAD', EUZ, -2.95, 43.40, [], 5, 1), ('WORKER', EUZ, -2.93, 43.26, [], 0, 1),
    # --- the CNT-FAI: the Durruti column on the road to Zaragoza, the Ascaso column before Huesca, the Ortiz column at Caspe, the Iron Column on the Teruel front
    ('RIFLEMAN', CNT, -0.30, 41.50, COLUMN, 15, 3), ('GREAT_GENERAL', CNT, -0.15, 41.50, [], 0, 1), ('MACHINE_GUN', CNT, -0.20, 41.50, [], 5, 1), ('WWI_TANK', CNT, -0.10, 41.45, [], 5, 1),
    ('RIFLEMAN', CNT, -0.20, 42.05, COLUMN, 10, 2), ('RIFLEMAN', CNT, -0.04, 41.23, COLUMN, 10, 2), ('ARTILLERY', CNT, -0.04, 41.23, [], 5, 1), ('RIFLEMAN', CNT, -0.80, 40.20, COLUMN, 10, 2),
    ('RIFLEMAN', CNT, -0.13, 41.05, [], 5, 1), ('WORKER', CNT, -0.04, 41.23, [], 0, 1),
    # --- barbarians: fugitives in the sierras of the Nationalist zone (huidos, fuxidos)
    ('RIFLEMAN', BARB, -7.20, 42.45, [], 5, 2), ('RIFLEMAN', BARB, -6.80, 42.75, [], 5, 1), ('RIFLEMAN', BARB, -6.20, 40.35, [], 5, 2), ('RIFLEMAN', BARB, -5.20, 40.28, [], 5, 1),
    ('RIFLEMAN', BARB, -5.95, 37.92, [], 5, 2), ('RIFLEMAN', BARB, -6.10, 42.25, [], 5, 1),
]
# every city-state keeps a garrison and a worker in its capital, a garrison in its other towns
for i, (key, name, mtype, trait, lo, la, popk) in enumerate(CITY_STATES):
    DEPLOY.append(('GREAT_WAR_INFANTRY', 32 + i, lo, la, ['DRILL_1'], 10, 2 if popk >= 150 else 1)); DEPLOY.append(('WORKER', 32 + i, lo, la, [], 0, 1))
# France and Portugal, neutral: garrisons on the border and in the ports, the Army of Africa's French counterpart in Oran and Algiers
DEPLOY += [('GREAT_WAR_INFANTRY', FRA, 1.44, 43.60, ['DRILL_1'], 10, 2), ('GREAT_WAR_INFANTRY', FRA, 2.90, 42.70, ['DRILL_1'], 10, 1), ('GREAT_WAR_INFANTRY', FRA, -1.47, 43.49, ['DRILL_1'], 10, 1),
           ('GREAT_WAR_INFANTRY', FRA, -0.64, 35.70, ['DRILL_1'], 10, 1), ('GREAT_WAR_INFANTRY', FRA, 3.06, 36.75, ['DRILL_1'], 10, 1), ('WORKER', FRA, 1.44, 43.60, [], 0, 1), ('WORKER', FRA, -0.64, 35.70, [], 0, 1),
           ('GREAT_WAR_INFANTRY', POR, -9.14, 38.72, ['DRILL_1'], 10, 2), ('GREAT_WAR_INFANTRY', POR, -8.61, 41.15, ['DRILL_1'], 10, 1), ('GREAT_WAR_INFANTRY', POR, -7.16, 38.88, ['DRILL_1'], 10, 1),
           ('WORKER', POR, -9.14, 38.72, [], 0, 1)]
units = []
land_occ = set(); naval_occ = set(); civ_occ = set(); air_count = Counter()
def place_unit(tp, pl, lo, la, promos, xp):
    allies = NATS if pl in NATS else REPS if pl in REPS else {pl}
    def ok(x, y):
        o = owner[y, x]
        if tp in AIR: return (x, y) in city_at and CITIES[city_at[(x, y)]][3] == pl and air_count[(x, y)] < 4
        if pl == BARB: return is_land[y, x] and elev[y, x] != 2 and (x, y) not in city_at and (x, y) not in land_occ and o == NONE
        if tp in NAVAL: return (not is_land[y, x]) and (x, y) not in naval_occ and (o == NONE or o in allies) and terrain[y, x] in (COAST, OCEAN)
        if not is_land[y, x] or elev[y, x] == 2: return False
        if o != NONE and o not in allies: return False
        if (x, y) in city_at and CITIES[city_at[(x, y)]][3] != pl: return False
        if tp == 'CARAVAN': return (x, y) in city_at and CITIES[city_at[(x, y)]][3] == pl and 'cap' in CITIES[city_at[(x, y)]][5]
        if tp in CIVIL: return (x, y) not in civ_occ
        return (x, y) not in land_occ
    t = find_tile(lo, la, ok, 6 if pl == BARB else 4)
    if t is None: print('  !! cannot place', tp, pl, lo, la); return
    if tp in AIR: air_count[t] += 1
    elif tp in NAVAL: naval_occ.add(t)
    elif tp == 'CARAVAN': pass
    elif tp in CIVIL: civ_occ.add(t)
    else: land_occ.add(t)
    units.append(dict(type=tp, owner=pl, x=t[0], y=t[1], promos=promos, xp=xp))
for pl in range(NP):
    cap = next(c for c in CITIES if c[3] == pl and 'cap' in c[5])
    DEPLOY.append(('CARAVAN', pl, cap[1], cap[2], [], 0, 2))
for tp, pl, lo, la, promos, xp, cnt in DEPLOY:
    for i in range(cnt): place_unit(tp, pl, lo, la, promos, xp)
STR = {'GREAT_WAR_INFANTRY': 50, 'RIFLEMAN': 34, 'CAVALRY': 34, 'ARTILLERY': 28, 'MACHINE_GUN': 60, 'TRIPLANE': 35, 'WWI_BOMBER': 50, 'WWI_TANK': 60, 'IRONCLAD': 45, 'DESTROYER': 55, 'BATTLESHIP': 65, 'SUBMARINE': 60}
for pl in list(range(NP)) + [BARB]:
    us = [u for u in units if u['owner'] == pl]
    print(f"  {PLAYERS[pl]['key'] if pl != BARB else 'BARB'}: {len(us)} units, strength {sum(STR.get(u['type'], 0) for u in us)}, {dict(Counter(u['type'] for u in us))}")

# ============================================================== strategic resource balance (horses for the cavalry, coal for the gunboats, oil for the aircraft and the
# tanks that arrive by event: Spain had no oil wells, the deposits stand for the CAMPSA depots and the imported fuel, Texaco's on credit for the Nationalists)
UNIT_RES = {'CAVALRY': 'HORSE', 'IRONCLAD': 'COAL', 'WWI_TANK': 'OIL', 'BATTLESHIP': 'OIL', 'TRIPLANE': 'OIL', 'WWI_BOMBER': 'OIL'}
BLD_RES = {'BUILDING_FACTORY': 'COAL'}
STRATEGIC = ('IRON', 'HORSE', 'COAL', 'OIL')
# reserve for the aircraft, tanks and cruisers the events bring (ui/Spain1936_Events.lua)
EVENT_NEED = {REP: {'OIL': 10, 'HORSE': 1}, NAT: {'OIL': 12, 'HORSE': 2}, NORTH: {'OIL': 6, 'HORSE': 1}, CAT: {'OIL': 2}, EUZ: {'OIL': 1}, CNT: {'OIL': 2}}
DEPOSITS = {REP: {'HORSE': [(-3.0, 39.6), (-6.2, 38.6)], 'COAL': [(-4.1, 38.7)], 'OIL': [(-0.98, 37.62), (-3.6, 40.3), (-0.4, 39.45), (-5.70, 43.52)]},
            NAT: {'HORSE': [(-5.8, 37.0), (-5.6, 35.3)], 'COAL': [(-5.3, 38.0)], 'OIL': [(-6.2, 36.6), (-5.9, 37.3), (-5.40, 35.55), (2.70, 39.62)]},
            NORTH: {'HORSE': [(-4.5, 41.8), (-1.7, 42.5)], 'COAL': [(-6.4, 42.7)], 'OIL': [(-8.25, 43.40), (-4.6, 41.6), (-0.95, 41.7)]},
            CAT: {'HORSE': [(1.0, 41.7)], 'COAL': [(1.85, 42.1)], 'OIL': [(1.95, 41.40), (1.20, 41.15)]},
            EUZ: {'HORSE': [(-2.5, 43.1)], 'COAL': [(-2.6, 43.2)], 'OIL': [(-2.98, 43.30)]},
            CNT: {'HORSE': [(-0.2, 41.7)], 'COAL': [(0.3, 41.37)], 'OIL': [(0.0, 41.3)]}}
AMOUNT = {'OIL': 4, 'COAL': 4, 'HORSE': 3, 'IRON': 4}
def res_name(x, y): return RESOURCES[resource[y, x]].split('_', 1)[1] if resource[y, x] != NONE else None
def improve_strategic(x, y):
    r = res_name(x, y)
    if (x, y) in city_at or r not in STRATEGIC or not is_land[y, x] or elev[y, x] == 2: return
    improvement[y, x] = IID['WELL'] if r == 'OIL' else IID['PASTURE'] if r == 'HORSE' else IID['MINE']
    if feature[y, x] in (FOREST, MARSH): feature[y, x] = NONE
need = {pl: Counter(EVENT_NEED.get(pl, {})) for pl in range(NP)}
for u in units:
    if u['type'] in UNIT_RES and u['owner'] < NP: need[u['owner']][UNIT_RES[u['type']]] += 1
for ci, c in enumerate(CITIES):
    if c[3] < NP:
        for b in city_buildings(ci):
            if b in BLD_RES: need[c[3]][BLD_RES[b]] += 1
def supply_of(pl):
    sup = Counter()
    for y in range(H):
        for x in range(W):
            r = res_name(x, y)
            if r in STRATEGIC and owner[y, x] == pl and is_land[y, x] and elev[y, x] != 2: sup[r] += int(resamt[y, x])
    return sup
for pl in WAR_SIDES:   # the neutrals keep what the map gives them
    sup = supply_of(pl)
    for r in ('HORSE', 'COAL', 'OIL'):
        cands = list(DEPOSITS.get(pl, {}).get(r, []))
        while sup[r] < need[pl][r] + 2:
            t = None
            while cands and t is None:
                lo, la = cands.pop(0)
                t = find_tile(lo, la, lambda x, y, pl=pl: is_land[y, x] and owner[y, x] == pl and resource[y, x] == NONE and elev[y, x] != 2 and (x, y) not in city_at and terrain[y, x] != SNOW, 3)
            if t is None:
                for k in range(20000):
                    x = int(rnd(pl, k, 'fbx') * W); y = int(rnd(pl, k, 'fby') * H)
                    if is_land[y, x] and owner[y, x] == pl and resource[y, x] == NONE and elev[y, x] != 2 and (x, y) not in city_at and feature[y, x] != MARSH and terrain[y, x] != SNOW: t = (x, y); break
            if t is None: print('  !! cannot add', r, 'for', PLAYERS[pl]['key']); break
            resource[t[1], t[0]] = RID[r]; resamt[t[1], t[0]] = AMOUNT[r]
            if r == 'COAL' and elev[t[1], t[0]] == 0: elev[t[1], t[0]] = 1
            if r == 'HORSE' and feature[t[1], t[0]] in (FOREST, MARSH): feature[t[1], t[0]] = NONE
            sup[r] += AMOUNT[r]
for y in range(H):
    for x in range(W):
        if owner[y, x] != NONE and owner[y, x] < 32: improve_strategic(x, y)
for pl in range(NP):
    sup = supply_of(pl)
    print(f"  {PLAYERS[pl]['key']} strategic: " + ', '.join(f"{r} {sup[r]}/{need[pl][r]}" for r in STRATEGIC))

# ============================================================== scenario data
# Brave New World techs through the Industrial era (TECH_ERAS.json also lists base-game techs BNW removed, such as Telegraph)
TECHS = sorted([l.strip() for l in open(f'{XMLDIR}/TECHS_THROUGH_INDUSTRIAL.txt') if l.strip()] + ['TECH_FLIGHT', 'TECH_COMBUSTION', 'TECH_REPLACEABLE_PARTS', 'TECH_RAILROAD', 'TECH_REFRIGERATION', 'TECH_BALLISTICS'])
TRAD = ['POLICY_TRADITION', 'POLICY_ARISTOCRACY', 'POLICY_OLIGARCHY', 'POLICY_LEGALISM', 'POLICY_LANDED_ELITE', 'POLICY_MONARCHY', 'POLICY_TRADITION_FINISHER']
HONOR = ['POLICY_HONOR', 'POLICY_WARRIOR_CODE', 'POLICY_DISCIPLINE', 'POLICY_MILITARY_TRADITION', 'POLICY_MILITARY_CASTE', 'POLICY_PROFESSIONAL_ARMY', 'POLICY_HONOR_FINISHER']
LIBERTY = ['POLICY_LIBERTY', 'POLICY_COLLECTIVE_RULE', 'POLICY_CITIZENSHIP', 'POLICY_REPUBLIC', 'POLICY_REPRESENTATION', 'POLICY_MERITOCRACY', 'POLICY_LIBERTY_FINISHER']
PLAYER_POLICIES = {
    REP: LIBERTY[:5] + HONOR[:3],   # five of the six: a finished Liberty tree grants a free Great Person, offered as a choice on turn 1
    NAT: HONOR + TRAD[:3],
    NORTH: TRAD + HONOR[:4],
    CAT: LIBERTY[:5] + HONOR[:2],
    EUZ: TRAD[:4] + HONOR[:2],
    CNT: LIBERTY[:3] + HONOR[:3],
    FRA: LIBERTY[:3],   # the Third Republic of the Popular Front
    POR: TRAD[:3],      # the Estado Novo
}
POLICIES = sorted({p for v in PLAYER_POLICIES.values() for p in v})
VICTORIES = []   # no stock victory: ui/Spain1936_Events.lua declares the winner (every original capital of the six war sides; France and Portugal do not count)
GAMEOPTIONS = ['GAMEOPTION_RAGING_BARBARIANS', 'GAMEOPTION_NO_GOODY_HUTS', 'GAMEOPTION_NO_LEAGUES', 'GAMEOPTION_NO_RELIGION', 'GAMEOPTION_NO_HAPPINESS',
               'GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_DISABLE_START_BIAS', 'GAMEOPTION_NO_SCIENCE', 'GAMEOPTION_POLICY_SAVING']

P = NP; CS = NCS; T = P + CS
unit_data, tile_units = unit_records(units, UID, PROMOS, CIVIL, AIR, city_at)
city_data = city_records(CITIES, city_buildings, BID)
contact = contact_pairs(P, CS)
war = sorted((a, b) for a in sorted(NATS) for b in sorted(REPS))
nat_peace = [(NAT, NORTH)]
rep_pairs = [(a, b) for a in sorted(REPS) for b in sorted(REPS) if a < b]
# France and Portugal at locked peace with every other major and every city-state: nobody can declare war on them, nor they on anybody;
# trade, open borders and embassies stay open to them (a locked peace blocks only war)
neutral_peace = sorted({(min(a, b), max(a, b)) for a in NEUTRALS for b in range(T) if b != a})
# contact: all; war: every Nationalist against every Republican side, locked; the two Nationalist armies locked at peace with open borders;
# the four Republican sides at peace with open borders but not locked: a May Days of their own stays possible
rel = relbits(contact, T) + relbits(war, T) + relbits(war + nat_peace + neutral_peace, T) + relbits(nat_peace + rep_pairs, T) + relbits([], T)
influence = bytes(P * 64 * 4)
visibility = b'\xff' * ((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = player_records(PLAYERS, PLAYER_POLICIES, POLICIES, CITIES, city_tiles, CITY_STATES, [city_tiles[CNAME[c[1]]] for c in CITY_STATES])
plot_data = plot_records(W, H, city_at, tile_units, owner, improvement, route)

# ============================================================== write map
write_map(OUT_MAP, width=W, height=H, players=P, city_states=CS, name=MOD_NAME, world_size='WORLDSIZE_HUGE', speed='GAMESPEED_QUICK', year=1936,
          description=('25 July 1936. The Spanish Civil War from Galicia to Menorca and from the Pyrenees to the Rif at ~%d km per hex: the Republic, Catalonia, the Basque '
                       'Country and the CNT-FAI against Franco\'s Army of Africa and Mola\'s Army of the North; France and Portugal neutral at locked peace, Gibraltar, Tangier '
                       'and Andorra as city-states. One turn is one week. Whoever holds every original capital of the six war sides wins.' % int(round(HW))),
          terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
          tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
          improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=PROMOS,
          unit_data=unit_data, city_data=city_data, victories=VICTORIES, options=GAMEOPTIONS,
          scenario=rel + influence + visibility + team_data + player_data + plot_data)
print('wrote', OUT_MAP, os.path.getsize(OUT_MAP), 'bytes;', len(CITIES), 'cities,', len(units), 'units')
land_n = int(is_land.sum()); print(f'land {land_n} ({land_n/(W*H):.1%}) mountains {int((elev==2).sum())} hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} marsh {int((feature==MARSH).sum())} tundra {int((terrain==TUNDRA).sum())} snow {int((terrain==SNOW).sum())} desert {int((terrain==DESERT).sum())} grass {int(((terrain==GRASS)&is_land).sum())} plains {int(((terrain==PLAINS)&is_land).sum())}')
print('  owned tiles:', {PLAYERS[k]['key']: int((owner == k).sum()) for k in range(NP)}, 'city-states', int(((owner >= 32) & (owner < 96)).sum()))
print('  cities per side:', {PLAYERS[k]['key']: sum(1 for c in CITIES if c[3] == k) for k in range(NP)}, 'city-states', sum(1 for c in CITIES if c[3] >= 32))
json.dump(dict(W=W, H=H, cities={c[0]: dict(x=city_tiles[i][0], y=city_tiles[i][1], owner=int(c[3])) for i, c in enumerate(CITIES)}), open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=0)

# ============================================================== mod wrapper
UI_FILES = ['Spain1936LoadScreen.lua', 'Spain1936LoadScreen.xml', 'Spain1936_Production.lua', 'Spain1936_Production.xml', 'Spain1936_Events.lua', 'Spain1936_Events.xml', 'Spain1936_Uniques.sql', 'Spain1936_Text.xml']
for fn in UI_FILES:
    src = os.path.join(HERE, 'ui', fn)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT_DIR, fn))
    else: print('  !! missing ui file', fn)
WONDERS_OFF = [l.strip() for l in open(f'{XMLDIR}/WORLD_WONDERS.txt') if l.strip()]
PCOL = {'REP': ('#F1C40F', '#5B2A6E'), 'NAT': ('#F1BF00', '#AA151B'), 'NORTH': ('#C8102E', '#F2F2F2'), 'CAT': ('#DA121A', '#FCDD09'), 'EUZ': ('#FFFFFF', '#00843D'), 'CNT': ('#E30613', '#141414'),
        'FRA': ('#FFFFFF', '#1F4FA8'), 'POR': ('#FF3B30', '#004D2C')}
MCOL = ['PLAYERCOLOR_MINOR_LIGHT_BLUE', 'PLAYERCOLOR_MINOR_GOLDENROD', 'PLAYERCOLOR_MINOR_LIGHT_PURPLE']
open(os.path.join(OUT_DIR, 'Spain1936_Rules.xml'), 'w').write(rules_xml('Spain 1936: no world wonders, no Manhattan Project, no Apollo Program; weekly calendar parked; France and Portugal neutral majors, three city-states; faction colours; European city and unit art for every side.', 1936, 'ESP1936', PCOL, PLAYERS, CITY_STATES, MCOL, WONDERS_OFF, civ_style='EUROPEAN'))
# --- leader art: static diplomacy scenes, portrait atlas, faction emblem atlases, Dawn of Man images (built by art/build_art.py)
LEADER_ART = [('LEADER_CATHERINE', 'CIVILIZATION_RUSSIA', 'Azana'), ('LEADER_SHAKA', 'CIVILIZATION_ZULU', 'Franco'), ('LEADER_BISMARCK', 'CIVILIZATION_GERMANY', 'Mola'),
              ('LEADER_POCATELLO', 'CIVILIZATION_SHOSHONE', 'Companys'), ('LEADER_SELASSIE', 'CIVILIZATION_ETHIOPIA', 'Aguirre'), ('LEADER_MONTEZUMA', 'CIVILIZATION_AZTEC', 'Durruti'),
              ('LEADER_NAPOLEON', 'CIVILIZATION_FRANCE', 'Blum'), ('LEADER_MARIA_I', 'CIVILIZATION_PORTUGAL', 'Salazar')]
art_files, scene_files = leader_art(HERE, OUT_DIR, 'ESP1936', 'Spain 1936', 'Spain1936_Leaders.xml', LEADER_ART)
FILES_XML, LEADERS_DB = modinfo_files(OUT_DIR, 'Spain1936', UI_FILES, art_files, scene_files)
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="8c4f2a61-1936-4e0b-9d57-3a7e1b5c9f24" version="7">
  <Properties>
    <Name>Spain 1936</Name>
    <Teaser>The Spanish Civil War from 25 July 1936: the Republic, Catalonia, the Basques and the CNT-FAI against Franco and Mola on a {W}x{H} map of Iberia, the Balearics and Spanish Morocco.</Teaser>
    <Description>Spain, Portugal, the Balearics, Spanish Morocco and the French border as of 25 July 1936, one week after the rising. The Spanish Republic (Russia donor), the Generalitat of Catalonia (Shoshone), the Basque Country (Ethiopia) and the CNT-FAI columns in Aragon (Aztec) are at permanent war with Franco's Army of Africa and the South (Zulu) and Mola's Army of the North (Germany); the four Republican sides are allies who can still fall out. France with French North Africa (Leon Blum) and Portugal (Salazar) are neutral AI players at locked peace with everybody: nobody can declare war on them, but they trade and sign open borders. Gibraltar, Tangier and Andorra are city-states; fugitives in the sierras are raging barbarians. One turn is one week; dated events bring the airlift, the International Brigades, Soviet aid, the Condor Legion and the Italian CTV, Guadalajara, Teruel, the Ebro and the Casado coup. The leaders are historical figures; their dialogue is invented. Whoever holds every original capital of the six war sides wins. Start it from the Mods menu via the scenario button.</Description>
    <Authors>cryptoboy2283</Authors>
    <SpecialThanks>Natural Earth, NOAA ETOPO 2022, Koppen-Geiger, Civ5MapImage</SpecialThanks>
    <AffectsSavedGames>1</AffectsSavedGames>
    <MinCompatibleSaveVersion>0</MinCompatibleSaveVersion>
    <SupportsSinglePlayer>1</SupportsSinglePlayer>
    <SupportsMultiplayer>1</SupportsMultiplayer>
    <SupportsHotSeat>1</SupportsHotSeat>
    <SupportsMac>1</SupportsMac>
    <ReloadAudioSystem>0</ReloadAudioSystem>
    <ReloadLandmarkSystem>0</ReloadLandmarkSystem>
    <ReloadLeaderSystem>1</ReloadLeaderSystem>
    <ReloadStrategicViewSystem>0</ReloadStrategicViewSystem>
    <ReloadUnitSystem>0</ReloadUnitSystem>
  </Properties>
  <Dependencies>
    <Dlc id="0E3751A1-F840-4e1b-9706-519BF484E59D" minversion="0" maxversion="999" />
    <Dlc id="6DA07636-4123-4018-B643-6575B4EC336B" minversion="0" maxversion="999" />
  </Dependencies>
  <References />
  <Blocks />
  <Files>
{FILES_XML}
  </Files>
  <Actions>
    <OnModActivated>
      <UpdateDatabase>Spain1936_Rules.xml</UpdateDatabase>
      <UpdateDatabase>Spain1936_Uniques.sql</UpdateDatabase>
{LEADERS_DB}      <UpdateDatabase>Spain1936_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="Spain1936LoadScreen.xml">
      <Name>Spain 1936</Name>
      <Description>July 1936: the Republic, Catalonia, the Basques and the anarchists against Franco and Mola. Choose your side and difficulty.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Spain1936_Production.xml">
      <Name>Spain 1936 setup</Name>
      <Description>Production queues, unit names, alliances, weekly calendar.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Spain1936_Events.xml">
      <Name>Spain 1936 events</Name>
      <Description>Dated events of the Civil War, July 1936 to March 1939.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'Spain1936.modinfo'), 'w').write(MODINFO)

# ============================================================== preview
S = 10
preview = HexPreview(W, H, S, (10, 30, 70)); img, d = preview.img, preview.draw
TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (170, 170, 150), SNOW: (240, 240, 240), COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
OCOL = {REP: (150, 60, 170), NAT: (200, 30, 40), NORTH: (235, 235, 235), CAT: (250, 215, 30), EUZ: (20, 150, 70), CNT: (25, 25, 25), FRA: (60, 100, 200), POR: (0, 95, 60), BARB: (0, 0, 0)}
pcenter, pcorners = preview.pcenter, preview.pcorners
for y in range(H):
    for x in range(W):
        col = TCOL[terrain[y, x]]
        if feature[y, x] == FOREST: col = tuple(int(c * 0.6) for c in col)
        if feature[y, x] == MARSH: col = (80, 150, 130)
        o = int(owner[y, x])
        if o != NONE and is_land[y, x]:   # land only: owned coastal water tinted like land blurs the coastline
            oc = OCOL.get(o, (110, 110, 110)); col = tuple(int(c * 0.55 + k * 0.45) for c, k in zip(col, oc))
        d.polygon(pcorners(x, y), fill=col)
        cx, cy = pcenter(x, y)
        if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
        elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(100, 70, 40))
        if route[y, x] != NONE: d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=(40, 40, 40))
draw_rivers(preview, river)
draw_units(preview, units, OCOL, BARB, NAVAL, CIVIL, AIR, outline=lambda o: (0, 0, 0) if o != CNT else (230, 0, 0))
draw_cities(preview, CITIES, city_tiles, 40)
img.save(OUT_PNG); print('wrote', OUT_PNG, img.size)
