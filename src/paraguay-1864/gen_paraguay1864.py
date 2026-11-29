#!/usr/bin/env python3
"""Paraguay 1864: Civilization V scenario map of the War of the Triple Alliance, 13 December 1864.

Region: from Corumba and the south of Mato Grosso to Buenos Aires and Montevideo, and from the edge of Santa Fe and the Chaco to the
Atlantic coast of Rio Grande do Sul, 64 hexes wide (about 20 km per hex). The Parana and the Paraguay up to Corumba, the upper Parana up
to Encarnacion and the Uruguay up to Sao Borja are burnt into the map as one-hex-wide water channels joined to the Rio de la Plata, so
that steamers and ironclads can go up to Humaita, Asuncion and Corumba; the Lagoa dos Patos is joined to the sea at Rio Grande and to
Porto Alegre.
Data: Natural Earth 10m (land, lakes, rivers, first-level regions), NOAA ETOPO 2022 relief, Koppen-Geiger climate.
Factions (13 December 1864): Paraguay (Japan donor), the Empire of Brazil (England), Argentina (Morocco), the Uruguayan Colorados
(Mongolia), the Uruguayan Blancos (Ethiopia); the peoples of the Chaco as barbarians. No city-states. One turn = two weeks; Quick
speed; domination only, no timed victories.
"""
import heapq, json, os, re, shutil, sys
from collections import Counter, deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, hexdist, rnd  # noqa: E402
from civ5map import relbits, team_records, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, trace_rivers, river_test, own_coastal_water, civ_pop,  # noqa: E402
                          Railways, draw_roads, unit_records, city_records, contact_pairs, player_records, plot_records, rules_xml, leader_art, modinfo_files, thin_cities,
                          draw_rivers, draw_units, draw_cities, NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, RID,
                          GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN, JUNGLE, MARSH, FLOOD, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
MOD_NAME = 'Paraguay 1864'
OUT_DIR = os.path.join(HERE, 'mod', 'Paraguay 1864 (v 4)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'Paraguay1864.Civ5Map')
OUT_PNG = os.path.join(HERE, 'Paraguay1864_preview.png')

# ============================================================== projection / grid (Albers equal-area conic, southern hemisphere)
geo = AlbersMap(lon0=-56.0, lats=(-21.0, -32.0), lat_origin=-26.5, box=(-62.0, -49.8, -36.0, -18.3), width=64)
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
W, H, HW = geo.W, geo.H, geo.HW
proj, hex_ll, lonlat, find_tile = geo.proj, geo.hex_ll, geo.lonlat, geo.find_tile
center, neighbors = geo.grid.center, geo.grid.neighbors

# ============================================================== factions and regions
# Major players (map slot order). Donor civs are chosen for their traits; names and leaders are replaced by the text file.
PLAYERS = [
    dict(key='PAR', civ='CIVILIZATION_JAPAN', leader='Francisco Solano Lopez', name='Paraguay', color='PLAYERCOLOR_PAR1864_PAR', gold=1500),
    dict(key='BRA', civ='CIVILIZATION_ENGLAND', leader='Pedro II', name='Empire of Brazil', color='PLAYERCOLOR_PAR1864_BRA', gold=2000),
    dict(key='ARG', civ='CIVILIZATION_MOROCCO', leader='Bartolome Mitre', name='Argentina', color='PLAYERCOLOR_PAR1864_ARG', gold=1200),
    dict(key='COL', civ='CIVILIZATION_MONGOL', leader='Venancio Flores', name='Colorados', color='PLAYERCOLOR_PAR1864_COL', gold=400),
    dict(key='BLA', civ='CIVILIZATION_ETHIOPIA', leader='Atanasio Aguirre', name='Blancos', color='PLAYERCOLOR_PAR1864_BLA', gold=600),
]
PIDX = {p['key']: i for i, p in enumerate(PLAYERS)}
PAR, BRA, ARG, COL, BLA = range(5)
NP = len(PLAYERS)
BARB = 96
CITY_STATES = []   # none: Bolivia is left out, the Chaco belongs to its own peoples (barbarians)
NCS = 0
# Natural Earth first-level regions -> side holding them on 13 December 1864 (None: nobody's).
REGIONS = {
    'Paraguay': {n: 'PAR' for n in ['Alto Paraguay', 'Alto Paraná', 'Amambay', 'Asunción', 'Caaguazú', 'Caazapá', 'Canindeyú', 'Central', 'Concepción', 'Cordillera',
                                    'Guairá', 'Itapúa', 'Misiones', 'Paraguarí', 'Presidente Hayes', 'San Pedro', 'Ñeembucú']},
    'Brazil': {n: 'BRA' for n in ['Rio Grande do Sul', 'Santa Catarina', 'Paraná', 'São Paulo', 'Mato Grosso do Sul', 'Mato Grosso', 'Goiás', 'Minas Gerais']},
    'Argentina': {n: 'ARG' for n in ['Buenos Aires', 'Santa Fe', 'Entre Ríos', 'Corrientes', 'Córdoba', 'Santiago del Estero']},
    # Flores held the north and centre of the Banda Oriental, the Blanco government Montevideo, the south and the Uruguay river towns
    'Uruguay': dict({n: 'COL' for n in ['Artigas', 'Salto', 'Rivera', 'Tacuarembó', 'Cerro Largo', 'Treinta y Tres', 'Durazno', 'Florida']},
                    **{n: 'BLA' for n in ['Paysandú', 'Río Negro', 'Soriano', 'Colonia', 'San José', 'Flores', 'Canelones', 'Montevideo', 'Lavalleja', 'Maldonado', 'Rocha']}),
}
# Paraguay's Chaco interior (Boqueron), the Argentine Chaco and Formosa, Misiones and Bolivia belong to nobody
def faction_code(f):
    p = f['properties']; adm = p.get('admin'); nm = p.get('name_en') or p.get('name')
    k = REGIONS.get(adm, {}).get(nm)
    return 1 + PIDX[k] if k else None
def code(k): return 1 + PIDX[k]
# (polygon lon/lat, new holder, only over these holders or None)
OVERRIDES = [
    # the Trinchera de San Jose (Posadas), Paraguay's bridgehead on the left bank of the Parana since the 1830s
    ([(-56.25, -27.20), (-55.55, -27.20), (-55.55, -27.65), (-56.25, -27.65)], 'PAR', None),
]

# ============================================================== rasters
print('rasterizing land / lakes / regions...')
LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
# lakes: only the Lagoa Mirim (the Lagoa dos Patos is sea in Natural Earth); the other water bodies of the region are 20th-century reservoirs
LAKE_NAMES = {'Lagoa Mirim'}
LAKES = geo.rasterize(json.load(open(f'{DATA}/ne_10m_lakes.geojson'))['features'], lambda f: 255 if f['properties'].get('name') in LAKE_NAMES else None) > 127
admin1 = json.load(open(f'{DATA}/ne_10m_admin_1_states_provinces.geojson'))['features']
FACT = geo.rasterize(admin1, faction_code)
for ll, k, only in OVERRIDES:
    m = geo.poly_mask(ll)
    if only: m &= np.isin(FACT, [code(o) for o in only])
    FACT[m] = code(k)
seen_regions = {(f['properties'].get('admin'), f['properties'].get('name_en') or f['properties'].get('name')) for f in admin1}
missing = [(a, n) for a, d in REGIONS.items() for n in d if (a, n) not in seen_regions]
if missing: print('  !! regions not found in Natural Earth:', missing)

print('loading ETOPO / Koppen...')
etopo_at = etopo_sampler(f'{DATA}/etopo_py.tif', -63.0, -17.0, 0.01, 1400, 1900)   # bbox -63..-49 E, -36..-17 N -> 0.01 deg
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', geo.box)
landfrac, lakefrac, emean, emax, relief, depth, fact, clim = hex_samples(geo, os.path.join(DATA, 'cache', f'paraguay1864_sample_{W}x{H}.pkl'), 'PY_NOCACHE',
                                                                          LAND, FACT, etopo_at, kop_at, LAKES)

# ============================================================== type lists
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)

is_lake = (lakefrac >= 0.5)
is_land = (landfrac >= 0.45) & ~is_lake

# ============================================================== terrain classification
# (lon0, lon1, lat0, lat1, marsh probability): the Pantanal, the Esteros del Ibera, the Neembucu, the Parana delta, the Chaco banks of the
# Paraguay, the Parana floodplain below Corrientes, the Taim between the lagoons
MARSH_BOXES = [(-58.2, -55.6, -21.0, -17.9, 0.45), (-58.1, -56.5, -28.9, -27.6, 0.6), (-58.7, -57.6, -27.35, -26.3, 0.55), (-60.4, -58.4, -34.3, -32.7, 0.5),
               (-59.6, -57.7, -26.6, -23.8, 0.25), (-60.3, -59.1, -31.6, -27.6, 0.25), (-53.0, -52.4, -33.3, -32.5, 0.4)]
# (lon0, lon1, lat0, lat1, jungle probability): the Atlantic forest of the upper Parana (Misiones, Alto Parana, Itapua, Caaguazu, Canindeyu,
# western Parana) and of the Alto Uruguai
JUNGLE_BOXES = [(-56.7, -53.6, -27.9, -23.6, 0.55), (-55.0, -51.8, -26.4, -23.0, 0.35), (-55.0, -51.5, -28.0, -26.9, 0.3)]
# (lon0, lon1, lat0, lat1, extra forest): the dry forest of the Chaco, the araucaria forest of the plateau, the cerrado of Mato Grosso
FOREST_BOXES = [(-62.0, -58.3, -28.5, -19.5, 0.40), (-53.5, -49.8, -28.6, -24.5, 0.25), (-56.5, -52.0, -22.5, -18.0, 0.15)]
def pampa(lo, la):   # the open grasslands: the campanha of Rio Grande do Sul, the Banda Oriental, the pampa of Buenos Aires, Entre Rios and Santa Fe
    return (la < -29.3 and lo > -58.3) or (la < -30.3 and lo <= -58.3)
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if not is_land[y, x]:
            shallow = is_lake[y, x] or depth[y, x] > -150 or any(is_land[b, a] for a, b in neighbors(x, y))
            terrain[y, x] = COAST if shallow else OCEAN
            continue
        rl, mx, mn = relief[y, x], emax[y, x], emean[y, x]
        if rl >= 760: elev[y, x] = 2
        elif rl >= 230 or (mn >= 700 and rl >= 140): elev[y, x] = 1
        comp = clim[y][x]; tot = sum(comp.values()) or 1
        def frac(pred): return sum(v for k, v in comp.items() if pred(k)) / tot
        fCfa = frac(lambda k: k in ('Cfa', 'Csa'))
        fCfb = frac(lambda k: k in ('Cfb', 'Cwb', 'Csb'))
        fTrop = frac(lambda k: k.startswith('A') or k == 'Cwa')
        fBS = frac(lambda k: k.startswith('BS'))
        fBW = frac(lambda k: k.startswith('BW'))
        wts = {GRASS: fCfa * 0.72 + fCfb * 0.70 + fTrop * 0.45, PLAINS: fCfa * 0.28 + fCfb * 0.30 + fTrop * 0.55 + fBS * 0.90, DESERT: fBS * 0.10 + fBW}
        if pampa(lo, la): wts[GRASS] += 0.25
        r = rnd(x, y, 'terr'); sw = sum(wts.values()) or 1; acc = 0; t = GRASS
        for k, v in wts.items():
            acc += v / sw
            if r < acc: t = k; break
        terrain[y, x] = t
        if elev[y, x] == 2: continue
        pf = fCfa * 0.20 + fCfb * 0.35 + fTrop * 0.30 + fBS * 0.25 + (0.10 if elev[y, x] == 1 else 0)
        if pampa(lo, la): pf = 0.04 + (0.06 if elev[y, x] == 1 else 0)
        for lo0, lo1, la0, la1, pfb in FOREST_BOXES:
            if lo0 <= lo <= lo1 and la0 <= la <= la1: pf += pfb
        if t == DESERT: pf = 0
        pj = 0
        for lo0, lo1, la0, la1, pjb in JUNGLE_BOXES:
            if lo0 <= lo <= lo1 and la0 <= la <= la1 and elev[y, x] == 0: pj = max(pj, pjb)
        pm = 0
        for lo0, lo1, la0, la1, pmb in MARSH_BOXES:
            if lo0 <= lo <= lo1 and la0 <= la <= la1 and elev[y, x] == 0 and t != DESERT: pm = max(pm, pmb)
        r2 = rnd(x, y, 'feat')
        if r2 < pm: feature[y, x] = MARSH; terrain[y, x] = GRASS              # marsh and jungle stand on grassland only
        elif r2 < pm + pj: feature[y, x] = JUNGLE; terrain[y, x] = GRASS
        elif r2 < pm + pj + pf: feature[y, x] = FOREST

# ============================================================== navigable rivers: one-hex-wide water channels
# The Parana and the Paraguay (one line in Natural Earth, rank 2) from the Plata to Corumba, the upper Parana (rank 4) from the
# confluence to Encarnacion, the Uruguay to Sao Borja. A channel follows the hexes its river crosses: the cheapest path through them
# between the waypoints (hexes the line touches cost 1, their neighbours 4, any other hex 12, open water 0.3).
print('burning the navigable rivers...')
river_lines = {}
for f in json.load(open(f'{DATA}/ne_10m_rivers_lake_centerlines.geojson'))['features']:
    p = f['properties']; g = f['geometry']
    if g is None: continue
    lines = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
    river_lines.setdefault((p.get('name') or '', int(p.get('scalerank') or 99)), []).extend(lines)
def touched(lines):
    s = set()
    for line in lines:
        P = [proj(lo, la) for lo, la in line]
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            n = max(1, int(np.hypot(x1 - x0, y1 - y0) / (0.1 * HW)))
            for i in range(n + 1):
                h = geo.grid.hex_at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
                if h: s.add(h)
    return s
def channel_path(a, b, touch):
    near = {nb for t in touch for nb in neighbors(*t)}
    def cost(t):
        if not is_land[t[1], t[0]]: return 0.3
        return 1.0 if t in touch else 4.0 if t in near else 12.0
    dist = {a: 0}; prev = {}; pq = [(0, a)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == b: break
        if d > dist[u]: continue
        for v in neighbors(*u):
            nd = d + cost(v)
            if nd < dist.get(v, 1e9): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    path = [b]
    while path[-1] != a: path.append(prev[path[-1]])
    return path[::-1]
def snap(lon, lat, touch, water=False):
    """The waypoint's hex: the nearest open water (water=True), else the nearest hex the river touches."""
    if water: return find_tile(lon, lat, lambda x, y: not is_land[y, x] and terrain[y, x] in (COAST, OCEAN) and not is_lake[y, x], 4)
    return find_tile(lon, lat, lambda x, y: (x, y) in touch, 3) or hex_ll(lon, lat)
channel = set()
def burn(waypoints, lines, label):
    touch = touched(lines); hexes = []
    pts = [snap(lo, la, touch, water) for lo, la, water in waypoints]
    for a, b in zip(pts, pts[1:]): hexes += channel_path(a, b, touch)
    n = 0
    for x, y in hexes:
        if is_land[y, x]:
            is_land[y, x] = False; terrain[y, x] = COAST; elev[y, x] = 0; feature[y, x] = NONE; n += 1
        channel.add((x, y))
    print(f'  {label}: {len(hexes)} hexes, {n} burnt')
# the Parana from the Plata to the confluence, the Paraguay on to Corumba and the edge of the map
burn([(-58.40, -34.35, True), (-59.00, -33.70, False), (-60.65, -32.95, False), (-60.62, -31.70, False), (-59.60, -29.60, False), (-58.85, -27.45, False),
      (-58.55, -27.25, False), (-58.25, -26.85, False), (-57.65, -25.30, False), (-57.45, -23.40, False), (-57.85, -21.00, False), (-57.80, -19.95, False),
      (-57.65, -19.00, False), (-57.65, -18.20, False)], river_lines[('Paraná', 2)], 'Parana and Paraguay')
# the upper Parana from the confluence past Itati and Ituzaingo to Encarnacion
burn([(-58.55, -27.25, False), (-58.25, -27.27, False), (-56.70, -27.55, False), (-55.87, -27.36, False)], river_lines[('Paraná', 4)] + river_lines[('Paraná', 2)], 'upper Parana')
# the Uruguay from the Plata past Fray Bentos, Paysandu, Salto, Uruguaiana and Itaqui to Sao Borja
burn([(-58.35, -34.10, True), (-58.40, -33.30, False), (-58.10, -32.35, False), (-57.98, -31.40, False), (-57.60, -30.25, False), (-57.09, -29.73, False),
      (-56.55, -29.13, False), (-56.02, -28.65, False)], river_lines[('Uruguay', 6)], 'Uruguay')
# the bar of Rio Grande between the Lagoa dos Patos and the sea, and the Guaiba up to Porto Alegre
burn([(-52.00, -32.35, True), (-52.08, -32.05, False), (-51.75, -31.55, True)], [], 'Rio Grande bar')
burn([(-51.20, -30.55, True), (-51.25, -30.25, False), (-51.24, -30.07, False)], [], 'Guaiba')
# a channel hex is coastal water, and the land along it keeps its own features
for t in channel:
    if resource[t[1], t[0]] != NONE: resource[t[1], t[0]] = NONE

# ============================================================== rivers (the stretches that are not channels)
print('tracing rivers...')
river_feats = []
for (nm, rank), lines in sorted(river_lines.items()):
    if rank > 9 or 'Canal' in nm: continue
    for line in lines:
        # cut the stretches that run along a channel: the river is already water there
        part = []
        for lo, la in line:
            h = hex_ll(lo, la)
            wet = h is None or h in channel or any(nb in channel for nb in neighbors(*h))
            if not wet and LON_MIN < lo < LON_MAX and LAT_MIN < la < LAT_MAX: part.append((lo, la)); continue
            if len(part) >= 3: river_feats.append((f'{nm or "r"}{len(river_feats)}', part))
            part = []
        if len(part) >= 3: river_feats.append((f'{nm or "r"}{len(river_feats)}', part))
trace_rivers(geo, river_feats, etopo_at, is_land, river)
has_river = river_test(geo, river)

# ============================================================== resources
def place_res(res, lon, lat, amt=1, water=False):
    def ok(x, y):
        if resource[y, x] != NONE: return False
        if water: return not is_land[y, x] and not is_lake[y, x]
        return is_land[y, x] and elev[y, x] != 2 and feature[y, x] != MARSH
    t = find_tile(lon, lat, ok, 2)
    if t is None: print('  !! no tile for', res, lon, lat); return
    resource[t[1], t[0]] = RID[res]; resamt[t[1], t[0]] = amt
    if res in ('IRON', 'COAL', 'GOLD', 'GEMS', 'COPPER') and elev[t[1], t[0]] == 0 and rnd(*t, 'hill') < 0.6: elev[t[1], t[0]] = 1
    if res in ('WHEAT', 'HORSE', 'COW', 'SHEEP', 'COTTON', 'CITRUS', 'SUGAR') and feature[t[1], t[0]] in (FOREST, MARSH, JUNGLE): feature[t[1], t[0]] = NONE
HAND_RES = [
    # iron: the La Rosada foundry at Ybycui, the iron of Caapucu; the Ipanema works lie beyond the map, so Brazil's iron is the arsenal stock (balanced below)
    ('IRON', -57.04, -26.01, 2), ('IRON', -57.19, -26.24, 2),
    # coal: Arroio dos Ratos and Sao Jeronimo on the Jacui, Candiota near Bage
    ('COAL', -51.60, -30.05, 3), ('COAL', -53.75, -31.50, 2),
    # copper of Camaqua, gold of Cunapiru (Corrales), amethyst of the Alto Uruguai and of Artigas, marble of Minas, granite of Montevideo and of the Cordillera
    ('COPPER', -53.45, -30.90, 1), ('GOLD', -55.45, -31.60, 1), ('GEMS', -53.20, -27.40, 1), ('GEMS', -56.50, -30.55, 1), ('MARBLE', -55.25, -34.35, 1),
    ('STONE', -56.40, -34.60, 1), ('STONE', -57.10, -25.30, 1),
    # horses: the estancias of Corrientes, Entre Rios, the Banda Oriental, the campanha, Buenos Aires and the Paraguayan Misiones
    ('HORSE', -58.10, -29.20, 2), ('HORSE', -59.20, -31.90, 2), ('HORSE', -56.10, -32.80, 2), ('HORSE', -54.90, -30.80, 2), ('HORSE', -59.60, -34.60, 2),
    ('HORSE', -57.10, -26.80, 2), ('HORSE', -53.80, -30.30, 2), ('HORSE', -60.80, -31.30, 1),
    # yerba mate (as spices): Curuguaty, Igatimi, Caaguazu, Concepcion, Guarapuava, Palmas and the Parana plateau
    ('SPICES', -55.70, -24.47, 1), ('SPICES', -55.50, -24.10, 1), ('SPICES', -56.02, -25.47, 1), ('SPICES', -57.00, -23.10, 1), ('SPICES', -51.46, -25.39, 1),
    ('SPICES', -52.00, -26.50, 1), ('SPICES', -50.20, -25.40, 1),
    # cotton of the cotton campaign of 1863-64, the oranges of Paraguay and Corrientes, the cane of the Paraguayan cordillera
    ('COTTON', -57.40, -25.60, 1), ('COTTON', -56.60, -25.90, 1), ('COTTON', -57.30, -24.40, 1), ('CITRUS', -57.15, -25.62, 1), ('CITRUS', -56.45, -25.78, 1),
    ('CITRUS', -58.70, -27.70, 1), ('SUGAR', -57.36, -25.50, 1), ('SUGAR', -56.85, -25.56, 1),
    # wheat of the Swiss and German colonies of Santa Fe and of the Buenos Aires partidos
    ('WHEAT', -60.93, -31.45, 1), ('WHEAT', -60.30, -33.20, 1), ('WHEAT', -59.60, -34.30, 1), ('WHEAT', -51.15, -29.76, 1),
    # sea: the Plata, the Uruguayan and the Rio Grande coast; whales off Maldonado
    ('FISH', -56.60, -35.00, 1), ('FISH', -55.00, -35.05, 1), ('FISH', -53.50, -34.20, 1), ('FISH', -51.80, -31.90, 1), ('FISH', -50.40, -30.60, 1), ('FISH', -57.50, -34.60, 1),
    ('WHALE', -54.30, -35.10, 1),
]
for res, lo, la, amt in HAND_RES: place_res(res, lo, la, amt, water=res in ('FISH', 'WHALE'))
for y in range(H):
    for x in range(W):
        if resource[y, x] != NONE: continue
        r = rnd(x, y, 'scatter'); lo, la = lonlat(x, y)
        if is_land[y, x]:
            if elev[y, x] == 2: continue
            t, f = terrain[y, x], feature[y, x]
            if f in (FOREST, JUNGLE) and r < 0.06: resource[y, x] = RID['DEER']; resamt[y, x] = 1
            elif f == NONE and pampa(lo, la) and r < 0.13: resource[y, x] = RID['COW']; resamt[y, x] = 1                       # the cattle country
            elif f == NONE and pampa(lo, la) and la < -31.5 and 0.13 <= r < 0.18: resource[y, x] = RID['SHEEP']; resamt[y, x] = 1  # the merino boom
            elif f == NONE and t == GRASS and r < 0.06: resource[y, x] = RID['COW']; resamt[y, x] = 1
            elif f == NONE and elev[y, x] == 1 and t != DESERT and r < 0.06: resource[y, x] = RID['SHEEP']; resamt[y, x] = 1
            elif f == MARSH and 0.95 < r < 0.97: resource[y, x] = RID['FUR']; resamt[y, x] = 1                                # carpinchos and nutrias
            elif f in (NONE, FOREST) and 0.97 < r < 0.976: resource[y, x] = RID['STONE']; resamt[y, x] = 1
        elif terrain[y, x] == COAST and (x, y) not in channel and not is_lake[y, x]:
            nl = sum(is_land[b, a] for a, b in neighbors(x, y))
            if (nl > 0 and r < 0.04) or (nl == 0 and r < 0.012): resource[y, x] = RID['FISH']; resamt[y, x] = 1

# ============================================================== players / ownership
owner = np.full((H, W), NONE, np.uint8)
for y in range(H):
    for x in range(W):
        if not is_land[y, x] or fact[y, x] == 0: continue
        owner[y, x] = fact[y, x] - 1

# ============================================================== cities
# (name, lon, lat, owner, population in thousands about 1864, tags: cap base port fort, and E W N S: the bank of a navigable river the town stands on). Period spellings without accents; populations
# are estimates from the 1857 (Paraguay), 1860 (Uruguay), 1869 (Argentina) and 1872 (Brazil) counts, the towns' urban cores only.
CITIES = [
    # --- Paraguay: the republic between the Paraguay and the Parana, Fuerte Olimpo and Villa Occidental on the Chaco bank
    ('Asuncion', -57.63, -25.28, PAR, 25, 'cap base port E'), ('Luque', -57.49, -25.27, PAR, 6, ''), ('Campo Grande', -57.51, -25.34, PAR, 3, ''),
    ('Limpio', -57.47, -25.17, PAR, 3, ''), ('Villeta', -57.56, -25.51, PAR, 3, 'port E'), ('Ita', -57.36, -25.50, PAR, 4, ''), ('Yaguaron', -57.28, -25.56, PAR, 4, ''),
    ('Itaugua', -57.35, -25.39, PAR, 4, ''), ('Aregua', -57.38, -25.31, PAR, 2, ''), ('Ypacarai', -57.29, -25.40, PAR, 1, ''), ('Pirayu', -57.24, -25.48, PAR, 2, ''),
    ('Paraguari', -57.15, -25.62, PAR, 4, 'base'), ('Ybycui', -57.04, -26.01, PAR, 2, ''), ('Carapegua', -57.24, -25.80, PAR, 4, ''), ('Acahay', -57.15, -25.91, PAR, 2, ''),
    ('Quiindy', -57.27, -25.97, PAR, 3, ''), ('Caapucu', -57.19, -26.24, PAR, 2, ''), ('Villa Oliva', -57.88, -26.01, PAR, 1, 'port E'), ('Villa Franca', -57.67, -26.36, PAR, 1, 'port E'),
    ('Villa Florida', -57.12, -26.38, PAR, 1, ''), ('Pilar', -58.30, -26.86, PAR, 4, 'port E'), ('Humaita', -58.51, -27.07, PAR, 3, 'port fort base E'),
    ('San Juan Bautista', -57.15, -26.67, PAR, 3, ''), ('San Ignacio', -57.04, -26.89, PAR, 3, ''), ('Santa Rosa', -56.85, -26.87, PAR, 2, ''), ('Santiago', -56.79, -27.15, PAR, 1, ''),
    ('San Cosme', -56.33, -27.31, PAR, 1, 'port N'), ('Carmen del Parana', -56.16, -27.22, PAR, 1, ''), ('Encarnacion', -55.87, -27.33, PAR, 3, 'port fort N'),
    ('Trinchera de San Jose', -55.90, -27.37, PAR, 1, 'S'), ('Jesus', -55.71, -27.13, PAR, 1, ''), ('Yuty', -56.25, -26.62, PAR, 2, ''), ('Caazapa', -56.37, -26.20, PAR, 3, ''),
    ('Villa Rica', -56.44, -25.78, PAR, 10, ''), ('Itape', -56.63, -25.86, PAR, 1, ''), ('Ybytymi', -56.80, -25.77, PAR, 1, ''), ('Ajos', -56.45, -25.45, PAR, 2, ''),
    ('Caaguazu', -56.02, -25.47, PAR, 1, ''), ('Valenzuela', -56.85, -25.56, PAR, 1, ''), ('Piribebuy', -57.04, -25.47, PAR, 3, ''), ('Barrero Grande', -56.97, -25.38, PAR, 2, ''),
    ('Caacupe', -57.14, -25.39, PAR, 2, ''), ('Tobati', -57.08, -25.26, PAR, 2, ''), ('Atyra', -57.17, -25.27, PAR, 1, ''), ('Altos', -57.25, -25.26, PAR, 2, ''),
    ('Caraguatay', -56.82, -25.24, PAR, 2, ''), ('San Estanislao', -56.44, -24.66, PAR, 2, ''), ('Villa del Rosario', -57.10, -24.42, PAR, 2, 'port E'),
    ('San Pedro', -57.08, -24.10, PAR, 3, 'port E'), ('Curuguaty', -55.70, -24.47, PAR, 2, ''), ('Igatimi', -55.53, -24.08, PAR, 1, ''), ('Concepcion', -57.43, -23.41, PAR, 4, 'port base E'),
    ('Horqueta', -57.06, -23.34, PAR, 1, ''), ('Belen', -57.27, -23.47, PAR, 1, ''), ('Fuerte Bella Vista', -56.52, -22.13, PAR, 0.3, 'fort'),
    # Cerro Cora on the Aquidaban: Lopez's last camp (March 1870); Paraguay's government moves here once Asuncion is lost
    ('Cerro Cora', -55.98, -22.65, PAR, 0.3, 'fort'),
    ('Villa Occidental', -57.53, -25.10, PAR, 0.5, 'port W'), ('Fuerte Olimpo', -57.88, -21.04, PAR, 0.3, 'port fort W'),
    # --- the Empire of Brazil: Mato Grosso, Parana, Santa Catarina
    ('Corumba', -57.65, -19.01, BRA, 1, 'port W'), ('Albuquerque', -57.40, -19.40, BRA, 0.3, 'port E'), ('Forte de Coimbra', -57.79, -19.92, BRA, 0.2, 'port fort W'),
    ('Miranda', -56.38, -20.24, BRA, 1, ''), ('Nioaque', -55.83, -21.14, BRA, 0.5, ''), ('Dourados', -55.95, -22.19, BRA, 0.1, 'fort'), ('Coxim', -54.76, -18.51, BRA, 0.3, ''),
    ('Santana do Paranaiba', -51.19, -19.68, BRA, 1, ''), ('Guarapuava', -51.46, -25.39, BRA, 3, ''), ('Palmas', -51.99, -26.48, BRA, 1, ''), ('Ponta Grossa', -50.16, -25.10, BRA, 3, ''),
    ('Lages', -50.33, -27.82, BRA, 3, ''),
    # --- Rio Grande do Sul
    ('Porto Alegre', -51.23, -30.03, BRA, 30, 'cap base port E'), ('Pelotas', -52.34, -31.77, BRA, 12, 'port W'), ('Rio Grande', -52.10, -32.03, BRA, 12, 'port base W'),
    ('Sao Jose do Norte', -52.04, -32.01, BRA, 2, 'port E'), ('Jaguarao', -53.38, -32.57, BRA, 5, 'port'), ('Arroio Grande', -53.09, -32.24, BRA, 2, ''), ('Herval', -53.40, -32.03, BRA, 1, ''),
    ('Santa Vitoria do Palmar', -53.37, -33.52, BRA, 1, ''), ('Piratini', -53.10, -31.45, BRA, 2, ''), ('Cangucu', -52.68, -31.40, BRA, 2, ''), ('Bage', -54.11, -31.33, BRA, 5, 'base'),
    ('Dom Pedrito', -54.67, -30.98, BRA, 1, ''), ('Santana do Livramento', -55.53, -30.89, BRA, 2, ''), ('Cacapava', -53.49, -30.51, BRA, 3, ''), ('Sao Gabriel', -54.32, -30.34, BRA, 4, ''),
    ('Alegrete', -55.79, -29.78, BRA, 4, 'base'), ('Uruguaiana', -57.09, -29.75, BRA, 3, 'port E'), ('Itaqui', -56.55, -29.13, BRA, 2, 'port E'), ('Sao Borja', -56.00, -28.66, BRA, 3, 'port E'),
    ('Sao Luiz Gonzaga', -54.96, -28.41, BRA, 1, ''), ('Santo Angelo', -54.26, -28.30, BRA, 1, ''), ('Cruz Alta', -53.61, -28.64, BRA, 3, ''), ('Passo Fundo', -52.41, -28.26, BRA, 2, ''),
    ('Vacaria', -50.93, -28.51, BRA, 1, ''), ('Santa Maria', -53.81, -29.69, BRA, 3, ''), ('Cachoeira', -52.89, -30.04, BRA, 4, ''), ('Rio Pardo', -52.38, -29.99, BRA, 4, ''),
    ('Encruzilhada', -52.52, -30.54, BRA, 1, ''), ('Triunfo', -51.72, -29.94, BRA, 2, ''), ('Taquari', -51.86, -29.80, BRA, 1, ''), ('Sao Leopoldo', -51.15, -29.76, BRA, 4, ''),
    ('Santo Antonio da Patrulha', -50.52, -29.82, BRA, 2, ''), ('Conceicao do Arroio', -50.27, -29.89, BRA, 1, ''),
    # --- the Banda Oriental: the Blanco government and Flores's Colorados
    ('Montevideo', -56.19, -34.90, BLA, 50, 'cap base port fort'), ('Villa de la Union', -56.14, -34.87, BLA, 2, ''), ('Canelones', -56.28, -34.52, BLA, 2, ''),
    ('Pando', -55.96, -34.72, BLA, 1, ''), ('San Jose', -56.71, -34.34, BLA, 3, ''), ('Colonia', -57.84, -34.47, BLA, 2, 'port'), ('Rosario Oriental', -57.35, -34.32, BLA, 1, ''),
    ('Carmelo', -58.29, -34.00, BLA, 1, 'port E'), ('Nueva Palmira', -58.41, -33.88, BLA, 1, 'port E'), ('Dolores', -58.22, -33.53, BLA, 1, ''), ('Mercedes', -58.03, -33.25, BLA, 4, 'port E'),
    ('Fray Bentos', -58.31, -33.12, BLA, 1, 'port E'), ('Paysandu', -58.08, -32.32, BLA, 6, 'port fort E'), ('Porongos', -56.90, -33.52, BLA, 1, ''), ('Minas', -55.24, -34.38, BLA, 2, ''),
    ('Maldonado', -54.95, -34.90, BLA, 2, 'port'), ('Rocha', -54.33, -34.48, BLA, 1, ''),
    ('Salto', -57.96, -31.39, COL, 4, 'cap port E'), ('Santa Rosa del Cuareim', -57.60, -30.26, COL, 1, 'port E'), ('San Eugenio del Cuareim', -56.47, -30.40, COL, 1, ''),
    ('Tacuarembo', -55.98, -31.71, COL, 2, ''), ('Villa Ceballos', -55.55, -30.90, COL, 0.5, ''), ('Melo', -54.19, -32.37, COL, 3, ''), ('Treinta y Tres', -54.38, -33.23, COL, 1, ''),
    ('Durazno', -56.52, -33.38, COL, 3, 'base'), ('Florida', -56.21, -34.10, COL, 2, ''),
    # --- Argentina: Buenos Aires, Santa Fe, Entre Rios, Corrientes
    ('Buenos Aires', -58.38, -34.60, ARG, 150, 'cap base port W'), ('Lujan', -59.11, -34.57, ARG, 3, ''), ('Chivilcoy', -60.02, -34.90, ARG, 5, ''), ('San Antonio de Areco', -59.47, -34.25, ARG, 2, ''),
    ('Zarate', -59.03, -34.10, ARG, 2, 'port W'), ('Baradero', -59.50, -33.81, ARG, 2, 'port W'), ('San Pedro de Buenos Aires', -59.67, -33.68, ARG, 3, 'port W'), ('Arrecifes', -60.10, -34.06, ARG, 2, ''),
    ('Pergamino', -60.57, -33.89, ARG, 3, ''), ('San Nicolas', -60.22, -33.33, ARG, 6, 'port W'), ('Rosario', -60.65, -32.95, ARG, 20, 'base port W'), ('San Lorenzo', -60.74, -32.75, ARG, 1, ''),
    ('Coronda', -60.92, -31.97, ARG, 2, ''), ('Santa Fe', -60.70, -31.63, ARG, 10, 'port W'), ('Esperanza', -60.93, -31.45, ARG, 2, ''), ('San Javier', -59.93, -30.58, ARG, 1, ''),
    ('Parana', -60.53, -31.73, ARG, 9, 'port E'), ('Diamante', -60.64, -32.07, ARG, 2, 'port E'), ('Victoria', -60.16, -32.62, ARG, 4, 'port E'), ('Nogoya', -59.80, -32.39, ARG, 3, ''),
    ('Gualeguay', -59.32, -33.14, ARG, 4, 'port'), ('Gualeguaychu', -58.52, -33.01, ARG, 7, 'port W'), ('Concepcion del Uruguay', -58.23, -32.48, ARG, 6, 'port base W'), ('Colon', -58.14, -32.22, ARG, 1, 'port W'),
    ('Villaguay', -59.03, -31.86, ARG, 1, ''), ('Concordia', -58.03, -31.39, ARG, 4, 'port W'), ('Federacion', -57.92, -30.97, ARG, 1, 'port W'), ('La Paz', -59.65, -30.74, ARG, 2, 'port E'),
    ('Esquina', -59.53, -30.01, ARG, 2, 'port E'), ('Goya', -59.27, -29.14, ARG, 4, 'port E'), ('Bella Vista', -59.04, -28.51, ARG, 2, 'port E'), ('San Roque', -58.71, -28.57, ARG, 2, ''),
    ('Saladas', -58.62, -28.25, ARG, 2, ''), ('Mburucuya', -58.23, -28.05, ARG, 1, ''), ('Empedrado', -58.81, -27.95, ARG, 2, 'port E'), ('Corrientes', -58.83, -27.47, ARG, 10, 'port base E'),
    ('Paso de la Patria', -58.57, -27.31, ARG, 0.5, 'port S'), ('Itati', -58.24, -27.27, ARG, 1, 'port S'), ('Ituzaingo', -56.69, -27.59, ARG, 0.5, 'port S'), ('Caa Cati', -57.62, -27.75, ARG, 1, ''),
    ('Paiubre', -58.08, -29.18, ARG, 2, ''), ('Curuzu Cuatia', -58.05, -29.79, ARG, 2, ''), ('Monte Caseros', -57.64, -30.25, ARG, 1, 'port W'), ('Restauracion', -57.09, -29.71, ARG, 1, 'port W'),
    ('Yapeyu', -56.82, -29.47, ARG, 0.5, 'port W'), ('La Cruz', -56.65, -29.17, ARG, 0.5, 'port W'), ('Santo Tome', -56.04, -28.55, ARG, 1, 'port W'),
]
# Thin the city list. The rule of every historical map, with no exceptions: no two cities closer than 4 hexes, whatever their sides.
# Towns are taken in order of importance (capitals, KEEP and event towns (ui/Paraguay1864_Events.lua), IMPORTANT towns, the rest, each
# by population, Humaita and then PRIORITY first within a tier); a town that breaks the rule joins the nearest kept city of its owner
# (population added), or is dropped if none is near; a key town moves instead (tools/scenario_map.thin_cities).
MIN_SPACING = 4          # between cities of the same side
MIN_SPACING_KEY = 4      # between two key towns of the same side
MIN_SPACING_FRONT = 4    # between cities of different sides, and the hard floor for any two cities
_lua = open(os.path.join(HERE, 'ui', 'Paraguay1864_Events.lua'), encoding='utf-8').read()
EVENT_CITIES = set(re.findall(r'"([^"]+)"', ' '.join(re.findall(r'city = (\{[^}]*\}|"[^"]*")', _lua))))
KEEP = {'Cerro Cora', 'Asuncion', 'Porto Alegre', 'Buenos Aires', 'Salto', 'Montevideo', 'Humaita', 'Encarnacion', 'Concepcion', 'Pilar', 'Villa Rica', 'Piribebuy', 'Paraguari',
        'Fuerte Olimpo', 'Fuerte Bella Vista', 'Corumba', 'Forte de Coimbra', 'Miranda', 'Nioaque', 'Coxim', 'Rio Grande', 'Pelotas', 'Jaguarao', 'Bage', 'Alegrete',
        'Uruguaiana', 'Itaqui', 'Sao Borja', 'Paysandu', 'Melo', 'Durazno', 'Florida', 'Mercedes', 'Colonia', 'Rosario', 'Santa Fe', 'Parana', 'Corrientes', 'Goya',
        'Concepcion del Uruguay', 'Gualeguaychu', 'Esquina', 'Tacuarembo', 'Minas', 'Maldonado'}
IMPORTANT = ['Villeta', 'San Pedro', 'Caazapa', 'Curuguaty', 'San Juan Bautista', 'Caacupe', 'Luque', 'Santiago', 'Ybycui', 'Jesus', 'Dourados', 'Guarapuava', 'Lages', 'Ponta Grossa',
             'Santa Maria', 'Cachoeira', 'Rio Pardo', 'Sao Gabriel', 'Cacapava', 'Cruz Alta', 'Passo Fundo', 'Santana do Livramento', 'Sao Leopoldo', 'Piratini',
             'San Jose', 'Canelones', 'Fray Bentos', 'Rocha', 'Treinta y Tres', 'Concordia', 'Victoria', 'Gualeguay', 'Lujan', 'San Nicolas', 'Chivilcoy', 'Saladas',
             'Paiubre', 'Curuzu Cuatia', 'La Paz', 'Monte Caseros', 'Bella Vista', 'Empedrado', 'Itati', 'Ituzaingo', 'Santo Tome', 'Villaguay', 'Nogoya']
IMP_RANK = {n: i for i, n in enumerate(IMPORTANT)}
names = [c[0] for c in CITIES]; assert len(names) == len(set(names)), [n for n in names if names.count(n) > 1]
approx = {c[0]: hex_ll(c[1], c[2]) for c in CITIES}
def tier(c): return 0 if 'cap' in c[5] else 2 if c[0] in KEEP or c[0] in EVENT_CITIES else 3 if c[0] in IMP_RANK else 4   # an event town is never merged away
def is_key(c): return 'cap' in c[5] or c[0] in EVENT_CITIES
def spacing(a, b):
    """Minimum hex distance between two cities (records of CITIES) under the rule."""
    if a[3] != b[3]: return MIN_SPACING_FRONT
    return MIN_SPACING_KEY if is_key(a) and is_key(b) else MIN_SPACING
# within its tier a town of PRIORITY goes first: on a conflict the town that mattered in the war stays (Humaita, not Pilar; Paysandu, not
# Concepcion del Uruguay across the river; Rio Grande, the naval base, not Pelotas)
PRIORITY = {'Humaita', 'Paysandu', 'Rio Grande', 'Corrientes', 'Uruguaiana', 'Encarnacion'}
order = sorted(range(len(CITIES)), key=lambda i: (tier(CITIES[i]), CITIES[i][0] != 'Humaita', CITIES[i][0] not in PRIORITY, IMP_RANK.get(CITIES[i][0], 0), -CITIES[i][4], CITIES[i][0]))
def water_next(x, y): return any(not is_land[b, a] for a, b in neighbors(x, y))
kept = []; dropped = []; ABSORBED = {}
def absorb(i, h, pool):
    """Merge town i into the nearest city of its owner among pool {index: hex} within 6 hexes, or drop it."""
    name, pl = CITIES[i][0], CITIES[i][3]
    same = [j for j in pool if CITIES[j][3] == pl and hexdist(h, pool[j]) <= 6]
    ABSORBED[name] = CITIES[min(same, key=lambda j: (hexdist(h, pool[j]), j))][0] if same else None
for i in order:
    if approx[CITIES[i][0]] is None: print('  !! off the map', CITIES[i][0])
# The channels split the land into masses (the Chaco bank, Paraguay with the Littoral and Brazil, ...): a town stays on its own bank, the
# land mass of its real position or, where that hex is now water, the mass found a quarter of a degree towards its bank tag.
land_id = {}
for y0 in range(H):
    for x0 in range(W):
        if not is_land[y0, x0] or (x0, y0) in land_id: continue
        land_id[(x0, y0)] = (x0, y0); q = deque([(x0, y0)])
        while q:
            for nb in neighbors(*q.popleft()):
                if is_land[nb[1], nb[0]] and nb not in land_id: land_id[nb] = (x0, y0); q.append(nb)
BANK = {'E': (1, 0), 'W': (-1, 0), 'N': (0, 1), 'S': (0, -1)}
def bank_of(name, lo, la, tags):
    for b in tags.split():
        if b in BANK:
            for step in (0.15, 0.25, 0.35, 0.5):
                h = hex_ll(lo + BANK[b][0] * step, la + BANK[b][1] * step)
                if h and is_land[h[1], h[0]]: return land_id[h]
            print('  !! no bank for', name); return None
    h = hex_ll(lo, la)
    return land_id.get(h) if h else None
# A key town (capital, KEEP, event town) too close to a kept city moves up to 2 hexes, to the nearest hex that keeps the rule (land, not
# mountain, its own bank, beside the water for a port, its own side's or nobody's if it can); with none, the non-key towns in its way give way.
HOME = {i: bank_of(*c[:3], c[5]) for i, c in enumerate(CITIES) if tier(c) <= 2}
def fits(i, x, y):
    return is_land[y, x] and elev[y, x] != 2 and ('port' not in CITIES[i][5] or water_next(x, y)) and (HOME[i] is None or land_id.get((x, y)) == HOME[i])
def fits_own(i, x, y): return fits(i, x, y) and owner[y, x] in (NONE, CITIES[i][3])
def key_rank(i): return 2 if is_key(CITIES[i]) else 1 if tier(CITIES[i]) <= 2 else 0   # an event town outranks a KEEP town
pos = {i: approx[c[0]] for i, c in enumerate(CITIES)}
kept, MOVED, GAVE_WAY, LOST = thin_cities(geo, order, pos, lambda i, j: spacing(CITIES[i], CITIES[j]), key_rank, absorb, [fits_own, fits],
                                          movable=lambda j: 'cap' not in CITIES[j][5])
for i in MOVED: approx[CITIES[i][0]] = pos[i]
# Place the kept cities in the same order, each on the nearest fitting land hex to its real position (a port on a hex beside open water or a
# channel); the rule is checked against the cities already placed, so it holds on the final plots. A city that finds no hex merges.
city_tile_of = {}
def friendly(o, pl): return o == NONE or o == pl
for i in kept:
    name, lo, la, pl, popk, tags = CITIES[i]
    home = bank_of(name, lo, la, tags)
    def spaced(x, y, i=i): return all(hexdist((x, y), t) >= spacing(CITIES[i], CITIES[j]) for j, t in city_tile_of.items())
    def ok(x, y): return is_land[y, x] and elev[y, x] != 2 and spaced(x, y) and ('port' not in tags or water_next(x, y)) and (home is None or land_id.get((x, y)) == home)
    t = None
    if i in MOVED:   # a key town moved off its real hex to keep the rule: on that hex, else as near it as 2 hexes from its real one allow
        t = find_tile(*lonlat(*MOVED[i][1]), ok, 0) or find_tile(lo, la, ok, 2)
        lo, la = lonlat(*MOVED[i][1])
        if t is None: print('  !! no hex within 2 of its real one for', name, '(the cities placed before it stand off their own hexes)')
    t = t or find_tile(lo, la, lambda x, y, pl=pl: ok(x, y) and friendly(owner[y, x], pl), 1) or find_tile(lo, la, ok, 2)
    if t is None and 'port' in tags:
        t = find_tile(lo, la, lambda x, y: is_land[y, x] and elev[y, x] != 2 and spaced(x, y) and (home is None or land_id.get((x, y)) == home), 2)
        if t is not None: print('  !! port placed inland:', name)
    if t is None: dropped.append(i); print('  -- no room for', name); continue
    city_tile_of[i] = t
    owner[t[1], t[0]] = pl; feature[t[1], t[0]] = NONE; wonder[t[1], t[0]] = NONE
    if elev[t[1], t[0]] == 2: elev[t[1], t[0]] = 1
    for nb in neighbors(*t):
        if is_land[nb[1], nb[0]] and nb not in city_tile_of.values() and (owner[nb[1], nb[0]] == NONE or 'cap' in tags): owner[nb[1], nb[0]] = pl
for i in dropped: absorb(i, approx[CITIES[i][0]], city_tile_of)
extra = Counter()
for name, tgt in ABSORBED.items():
    if tgt: extra[tgt] += next(c[4] for c in CITIES if c[0] == name)
print('  key towns moved to keep the rule:', ', '.join(f'{CITIES[i][0]} {hex_ll(*CITIES[i][1:3])}->{city_tile_of.get(i)} ({hexdist(hex_ll(*CITIES[i][1:3]), city_tile_of[i]) if i in city_tile_of else "-"} hex)' for i in MOVED) or 'none',
      '; gave way to a key town:', ', '.join(f'{CITIES[i][0]} -> {ABSORBED.get(CITIES[i][0])}' for i in GAVE_WAY) or 'none')
for i, c in LOST: print('  !! key town with no room, merged:', CITIES[i][0], '->', ABSORBED.get(CITIES[i][0]), '; in its way:', ', '.join(CITIES[j][0] for j in c))
idx = sorted(city_tile_of)
city_tiles = [city_tile_of[i] for i in idx]
CITIES = [(c[0], c[1], c[2], c[3], c[4] + extra[c[0]], c[5]) for c in (CITIES[i] for i in idx)]
city_at = {t: k for k, t in enumerate(city_tiles)}
CNAME = {c[0]: i for i, c in enumerate(CITIES)}
lost_events = sorted(n for n in EVENT_CITIES if n in ABSORBED)
assert not lost_events, f'event towns merged away: {[(n, ABSORBED[n]) for n in lost_events]}'
key_merged = sorted(n for n in ABSORBED if n in KEEP)
print(f'  cities: kept {len(CITIES)}, merged {sum(1 for v in ABSORBED.values() if v)}, dropped {sum(1 for v in ABSORBED.values() if not v)};',
      'key towns merged:', ', '.join(f'{n} -> {ABSORBED[n]}' for n in key_merged) or 'none')
print('  merges:', ', '.join(f'{n}->{t}' for n, t in sorted(ABSORBED.items()) if t))
print('  dropped:', ', '.join(n for n, t in sorted(ABSORBED.items()) if not t))
gaps = [(hexdist(city_tiles[a], city_tiles[b]), spacing(CITIES[a], CITIES[b]), CITIES[a][3] == CITIES[b][3], CITIES[a][0], CITIES[b][0])
        for a in range(len(CITIES)) for b in range(a + 1, len(CITIES))]
bad = [g for g in gaps if g[0] < g[1]]
assert not bad, f'cities too close: {bad}'
print(f'  city spacing (at least {MIN_SPACING_FRONT} between any two, {MIN_SPACING} within a side unless both are key towns): min {min(g[0] for g in gaps)} overall,',
      f'{min(g[0] for g in gaps if g[2])} within a side; key pairs at 3 within a side:', [(g[3], g[4]) for g in gaps if g[2] and g[0] == 3])
ports_inland = [c[0] for i, c in enumerate(CITIES) if 'port' in c[5] and not water_next(*city_tiles[i])]
if ports_inland: print('  !! ports without water:', ports_inland)
# land farther than 4 hexes (80 km) from one of its owner's cities is nobody's: the Chaco, the Misiones forests, the Mato Grosso wilds
near = {}
for ci, t in enumerate(city_tiles): near.setdefault(CITIES[ci][3], []).append(t)
for y in range(H):
    for x in range(W):
        o = owner[y, x]
        if o == NONE or (x, y) in city_at: continue
        if min((hexdist((x, y), t) for t in near.get(int(o), [])), default=99) > 4: owner[y, x] = NONE
own_coastal_water(geo, is_land, terrain, owner)

BUILDINGS = ['BUILDING_PALACE', 'BUILDING_MONUMENT', 'BUILDING_GRANARY', 'BUILDING_LIBRARY', 'BUILDING_MARKET', 'BUILDING_BARRACKS', 'BUILDING_WALLS',
             'BUILDING_AQUEDUCT', 'BUILDING_WORKSHOP', 'BUILDING_AMPHITHEATER', 'BUILDING_BANK', 'BUILDING_CONSTABLE', 'BUILDING_ARMORY', 'BUILDING_CASTLE',
             'BUILDING_MILITARY_ACADEMY', 'BUILDING_ARSENAL', 'BUILDING_LIGHTHOUSE', 'BUILDING_HARBOR', 'BUILDING_COURTHOUSE', 'BUILDING_FORGE', 'BUILDING_STABLE',
             'BUILDING_WINDMILL', 'BUILDING_MINT']
BID = {b: i for i, b in enumerate(BUILDINGS)}
def city_buildings(ci):
    """Lean 1864 building set: a market and walls everywhere, the rest only in the larger towns and the bases; forts get a Castle."""
    name, lo, la, pl, popk, tags = CITIES[ci]; pop = civ_pop(popk); t = city_tiles[ci]; tags = tags.split()
    b = ['BUILDING_MARKET', 'BUILDING_WALLS']
    if pop >= 4 or popk >= 8: b += ['BUILDING_MONUMENT', 'BUILDING_GRANARY']
    if pop >= 6: b += ['BUILDING_LIBRARY', 'BUILDING_BARRACKS', 'BUILDING_AQUEDUCT']
    if pop >= 8: b += ['BUILDING_BANK', 'BUILDING_WORKSHOP', 'BUILDING_CONSTABLE', 'BUILDING_AMPHITHEATER', 'BUILDING_FORGE']
    if 'cap' in tags: b += ['BUILDING_PALACE', 'BUILDING_BARRACKS', 'BUILDING_ARMORY', 'BUILDING_ARSENAL', 'BUILDING_MILITARY_ACADEMY']
    if 'base' in tags: b += ['BUILDING_BARRACKS', 'BUILDING_STABLE']
    if 'fort' in tags: b += ['BUILDING_CASTLE', 'BUILDING_BARRACKS']
    if water_next(*t) and (popk >= 8 or 'base' in tags or 'cap' in tags): b += ['BUILDING_HARBOR'] + (['BUILDING_LIGHTHOUSE'] if pop >= 6 else [])
    return sorted(set(b))
UPKEEP = {'MONUMENT': 1, 'GRANARY': 1, 'LIBRARY': 1, 'BARRACKS': 1, 'AQUEDUCT': 1, 'WORKSHOP': 2, 'AMPHITHEATER': 2, 'CONSTABLE': 1, 'ARMORY': 1, 'MILITARY_ACADEMY': 1,
          'LIGHTHOUSE': 1, 'HARBOR': 2, 'FORGE': 1, 'STABLE': 1, 'CASTLE': 0}
upkeep = Counter()
for ci, c in enumerate(CITIES): upkeep[c[3]] += sum(UPKEEP.get(b.split('_', 1)[1], 0) for b in city_buildings(ci))
print('  building upkeep per turn:', {PLAYERS[k]['key']: upkeep[k] for k in range(NP)})

# ============================================================== improvements & railways
IMPROVEMENTS = ['IMPROVEMENT_FARM', 'IMPROVEMENT_MINE', 'IMPROVEMENT_PASTURE', 'IMPROVEMENT_CAMP', 'IMPROVEMENT_PLANTATION', 'IMPROVEMENT_QUARRY',
                'IMPROVEMENT_LUMBERMILL', 'IMPROVEMENT_TRADING_POST', 'IMPROVEMENT_FISHING_BOATS', 'IMPROVEMENT_OFFSHORE_PLATFORM', 'IMPROVEMENT_WELL', 'IMPROVEMENT_FORT']
IID = {b.split('_', 1)[1]: i for i, b in enumerate(IMPROVEMENTS)}
improvement = np.full((H, W), NONE, np.uint8); route = np.full((H, W), NONE, np.uint8)
RES_IMP = {'WHEAT': 'FARM', 'COW': 'PASTURE', 'SHEEP': 'PASTURE', 'HORSE': 'PASTURE', 'DEER': 'CAMP', 'FUR': 'CAMP',
           'IRON': 'MINE', 'COAL': 'MINE', 'GOLD': 'MINE', 'GEMS': 'MINE', 'COPPER': 'MINE', 'STONE': 'QUARRY', 'MARBLE': 'QUARRY',
           'SUGAR': 'PLANTATION', 'COTTON': 'PLANTATION', 'CITRUS': 'PLANTATION', 'SPICES': 'PLANTATION', 'FISH': 'FISHING_BOATS', 'WHALE': 'FISHING_BOATS'}
for ci, (name, lo, la, pl, popk, tags) in enumerate(CITIES):
    cx, cy = city_tiles[ci]; rad = 2
    for y in range(max(0, cy - rad - 1), min(H, cy + rad + 2)):
        for x in range(max(0, cx - rad - 1), min(W, cx + rad + 2)):
            if hexdist((x, y), (cx, cy)) > rad or (x, y) in city_at or improvement[y, x] != NONE: continue
            if owner[y, x] != pl: continue
            res = RESOURCES[resource[y, x]].split('_', 1)[1] if resource[y, x] != NONE else None
            if not is_land[y, x]:
                if res in RES_IMP: improvement[y, x] = IID['FISHING_BOATS']
                continue
            if elev[y, x] == 2: continue
            if res in RES_IMP:
                if feature[y, x] in (FOREST, MARSH, JUNGLE) and RES_IMP[res] in ('FARM', 'PASTURE', 'PLANTATION'): feature[y, x] = NONE
                improvement[y, x] = IID[RES_IMP[res]]; continue
            r = rnd(x, y, 'imp'); dense = 0.7 if civ_pop(popk) >= 8 else 0.45
            if feature[y, x] in (FOREST, JUNGLE):
                if r < 0.15 * dense: improvement[y, x] = IID['LUMBERMILL'] if feature[y, x] == FOREST else IID['TRADING_POST']
            elif feature[y, x] == MARSH: pass
            elif elev[y, x] == 1:
                if r < 0.20 * dense: improvement[y, x] = IID['MINE']
            elif terrain[y, x] in (GRASS, PLAINS) or feature[y, x] == FLOOD:
                if r < dense * (0.8 if has_river(x, y) else 0.6): improvement[y, x] = IID['FARM']
                elif r < dense * 0.75: improvement[y, x] = IID['TRADING_POST']

railways = Railways(geo, is_land, elev, feature, route, city_at)
def rail(a, b): railways.lay(city_tiles[CNAME[a]], city_tiles[CNAME[b]], (a, b))
# The railways of December 1864: the Ferrocarril Central of Paraguay from Asuncion through Luque, Aregua, Ypacarai, Pirayu and Cerro Leon to
# Paraguari (opened 6 October 1864), and the Ferrocarril Oeste of Buenos Aires to Moreno, on its way to Lujan. Nothing yet in Uruguay or
# Rio Grande do Sul. A town merged away hands its line to the city that absorbed it.
RAIL = [('Asuncion', 'Luque'), ('Luque', 'Aregua'), ('Aregua', 'Ypacarai'), ('Ypacarai', 'Pirayu'), ('Pirayu', 'Paraguari'), ('Buenos Aires', 'Lujan')]
rail_pairs = set()
for a, b in RAIL:
    a = ABSORBED.get(a, a); b = ABSORBED.get(b, b)
    if a == b or a is None or b is None: continue
    if a not in CNAME or b not in CNAME: print('  !! rail endpoint missing', a, b); continue
    rail_pairs.add((a, b) if a < b else (b, a))
for a, b in sorted(rail_pairs): rail(a, b)
n_rail = int((route == Railways.RAILROAD).sum())
roads = Railways(geo, is_land, elev, feature, route, city_at, kind=Railways.ROAD)
# The cart roads of the 1860s, town to town (both ends kept cities; a town merged away hands its road to the city that absorbed it). A road
# stops at the bank of a navigable river: the Parana, the Paraguay and the Uruguay are crossed by boat (Paso de la Patria, Itati, Itapua,
# Uruguaiana, Salto, Paysandu), so no pair spans them. No roads in the Chaco or Mato Grosso. The roads are those the maps and travel
# accounts of the 1850s-60s show (the camino real of Paraguay, the postas of Corrientes, Entre Rios, Santa Fe and Buenos Aires, the estradas
# of Rio Grande and the tropeiro roads to Lages, Palmas and Ponta Grossa, the post roads of the Banda Oriental) and the war's marches ran on.
ROAD = [
    # Paraguay: the camino real Asuncion - Paraguari - Villa Rica - Caazapa - Yuty - Itapua (Encarnacion); Paraguari - Caapucu - Villa
    # Florida - San Ignacio to the Misiones; Asuncion - Villeta - Villa Oliva - Villa Franca - Pilar - Humaita along the river; the Cordillera
    # road to Piribebuy and on to San Estanislao and the yerbales of Curuguaty; Asuncion - Emboscada - San Pedro - Horqueta - Concepcion and
    # on to the fort of Bella Vista on the Apa
    ('Asuncion', 'Paraguari'), ('Paraguari', 'Villa Rica'), ('Villa Rica', 'Caazapa'), ('Caazapa', 'Yuty'), ('Yuty', 'Encarnacion'),
    ('Paraguari', 'San Juan Bautista'), ('San Juan Bautista', 'Encarnacion'), ('Asuncion', 'Villa Franca'), ('Villa Franca', 'Pilar'), ('Pilar', 'Humaita'),
    ('Asuncion', 'Piribebuy'), ('Piribebuy', 'San Estanislao'), ('San Estanislao', 'Curuguaty'), ('Asuncion', 'San Pedro'), ('San Pedro', 'Concepcion'),
    ('Concepcion', 'Fuerte Bella Vista'), ('Concepcion', 'Cerro Cora'),   # Lopez's road to the Aquidaban, 1870
    # Corrientes and Entre Rios: Corrientes - San Roque - Goya - Esquina - La Paz - Parana; Corrientes - Itati - Caa Cati - Ituzaingo on the
    # upper Parana; Saladas - Mercedes (Paiubre) - Curuzu Cuatia (Monte Caseros) - Concordia - Concepcion del Uruguay - Gualeguaychu along the
    # Uruguay; Goya - Paiubre; Parana - Nogoya - Gualeguay - Gualeguaychu; Parana - Villaguay - Concepcion del Uruguay
    ('Corrientes', 'Saladas'), ('Saladas', 'Goya'), ('Goya', 'Esquina'), ('Esquina', 'La Paz'), ('La Paz', 'Parana'),
    ('Corrientes', 'Caa Cati'), ('Caa Cati', 'Ituzaingo'), ('Saladas', 'Paiubre'), ('Goya', 'Paiubre'), ('Paiubre', 'Monte Caseros'),
    ('Monte Caseros', 'Concepcion del Uruguay'), ('Parana', 'Nogoya'), ('Nogoya', 'Gualeguay'), ('Gualeguay', 'Gualeguaychu'),
    ('Parana', 'Villaguay'), ('Villaguay', 'Concepcion del Uruguay'),
    # Santa Fe and Buenos Aires: the river posta road Buenos Aires - San Pedro - San Nicolas - Rosario - Santa Fe; the camino real to Cordoba
    # Buenos Aires - Lujan - Areco - Arrecifes (Pergamino); Lujan - Chivilcoy
    ('Buenos Aires', 'San Pedro de Buenos Aires'), ('San Pedro de Buenos Aires', 'Rosario'), ('Rosario', 'Santa Fe'),
    ('Buenos Aires', 'Lujan'), ('Lujan', 'Pergamino'), ('Lujan', 'Chivilcoy'),
    # Rio Grande do Sul: Porto Alegre - Triunfo - Taquari - Rio Pardo - Cachoeira - Cacapava - Sao Gabriel - Alegrete - Uruguaiana - Itaqui -
    # Sao Borja; Rio Pardo - Santa Maria - Cruz Alta - Santo Angelo - Sao Luiz Gonzaga - Sao Borja through the Missoes; the campanha roads
    # Cacapava - Bage - Piratini - Pelotas - Rio Grande, Bage - Dom Pedrito - Sao Gabriel, Alegrete - Livramento; Pelotas - Jaguarao
    ('Porto Alegre', 'Taquari'), ('Taquari', 'Rio Pardo'), ('Rio Pardo', 'Cachoeira'), ('Cachoeira', 'Cacapava'), ('Cacapava', 'Sao Gabriel'),
    ('Sao Gabriel', 'Alegrete'), ('Alegrete', 'Uruguaiana'), ('Uruguaiana', 'Itaqui'), ('Itaqui', 'Sao Borja'),
    ('Rio Pardo', 'Santa Maria'), ('Santa Maria', 'Cruz Alta'), ('Cruz Alta', 'Santo Angelo'), ('Santo Angelo', 'Sao Luiz Gonzaga'), ('Sao Luiz Gonzaga', 'Sao Borja'),
    ('Cacapava', 'Bage'), ('Bage', 'Piratini'), ('Piratini', 'Pelotas'), ('Pelotas', 'Rio Grande'), ('Pelotas', 'Jaguarao'),
    ('Bage', 'Dom Pedrito'), ('Dom Pedrito', 'Sao Gabriel'), ('Alegrete', 'Santana do Livramento'),
    # the tropeiro roads north: Viamao - Santo Antonio da Patrulha - Vacaria - Lages - Ponta Grossa (the Caminho de Viamao to Sorocaba), Cruz
    # Alta - Passo Fundo - Palmas - Guarapuava - Ponta Grossa (the road of the Missoes, opened in the 1840s), Passo Fundo - Vacaria
    ('Porto Alegre', 'Santo Antonio da Patrulha'), ('Santo Antonio da Patrulha', 'Vacaria'), ('Vacaria', 'Lages'), ('Lages', 'Ponta Grossa'),
    ('Cruz Alta', 'Passo Fundo'), ('Passo Fundo', 'Palmas'), ('Palmas', 'Guarapuava'), ('Guarapuava', 'Ponta Grossa'), ('Passo Fundo', 'Vacaria'),
    # the Banda Oriental: Montevideo - Canelones - Florida - Durazno - Paysandu - Salto - Santa Rosa del Cuareim; Durazno - Tacuarembo -
    # Livramento; Montevideo - San Jose - Colonia - Mercedes - Paysandu; Montevideo - Pando - Minas - Treinta y Tres - Melo - Jaguarao and
    # Bage; Montevideo - Maldonado - Rocha - Santa Vitoria do Palmar along the coast
    ('Montevideo', 'Florida'), ('Florida', 'Durazno'), ('Durazno', 'Paysandu'), ('Paysandu', 'Salto'), ('Salto', 'Santa Rosa del Cuareim'),
    ('Durazno', 'Tacuarembo'), ('Tacuarembo', 'Santana do Livramento'), ('Montevideo', 'Colonia'), ('Colonia', 'Mercedes'), ('Mercedes', 'Paysandu'),
    ('Montevideo', 'Minas'), ('Minas', 'Treinta y Tres'), ('Treinta y Tres', 'Melo'), ('Melo', 'Jaguarao'), ('Melo', 'Bage'),
    ('Montevideo', 'Maldonado'), ('Maldonado', 'Rocha'), ('Rocha', 'Santa Vitoria do Palmar'),
]
road_pairs = set()
for a, b in ROAD:
    a = ABSORBED.get(a, a); b = ABSORBED.get(b, b)
    if a == b or a is None or b is None: continue
    if a not in CNAME or b not in CNAME: print('  !! road endpoint missing', a, b); continue
    road_pairs.add((a, b) if a < b else (b, a))
for a, b in sorted(road_pairs):   # a path much longer than the straight line goes round a river or a lagoon: not laid
    ta, tb = city_tiles[CNAME[a]], city_tiles[CNAME[b]]; roads.lay(ta, tb, (a, b), max_len=int(1.5 * hexdist(ta, tb)) + 2)
n_road = int((route == Railways.ROAD).sum())
print(f'  {n_rail} railroad tiles, {n_road} road tiles ({len(road_pairs)} road pairs), {int((improvement != NONE).sum())} improvements')

# ============================================================== units
UNITS = ['UNIT_MUSKETMAN', 'UNIT_RIFLEMAN', 'UNIT_LANCER', 'UNIT_CAVALRY', 'UNIT_CANNON', 'UNIT_FRIGATE', 'UNIT_IRONCLAD', 'UNIT_GREAT_GENERAL', 'UNIT_WORKER', 'UNIT_CARAVAN']
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}
PROMOS = ['PROMOTION_DRILL_1', 'PROMOTION_SHOCK_1', 'PROMOTION_COVER_1', 'PROMOTION_MARCH', 'PROMOTION_MOBILITY', 'PROMOTION_SENTRY', 'PROMOTION_CHARGE']
PRID = {p.split('_', 1)[1]: i for i, p in enumerate(PROMOS)}
AIR = set(); NAVAL = {'FRIGATE', 'IRONCLAD'}; CIVIL = {'GREAT_GENERAL', 'WORKER', 'CARAVAN'}
GARRISON = ['DRILL_1', 'COVER_1']   # fortress garrisons: Humaita, Paysandu, Montevideo, Coimbra (the setup script names them)
VETERAN = ['SHOCK_1']                # the regular battalions of the Paraguayan line and of Brazil's Army of the South
GAUCHO = ['MOBILITY']                # the irregular horse of the Banda Oriental and Rio Grande
DEPLOY = [   # (type, owner, lon, lat, promotions, xp, count)
    # --- Paraguay: the army trained at Cerro Leon since March 1864, Humaita and its batteries, Barrios's river column off Fuerte Olimpo for
    # Coimbra, Resquin's horse at Concepcion for Dourados and Miranda, the fleet of river steamers at Asuncion and Humaita
    ('MUSKETMAN', PAR, -57.63, -25.28, [], 0, 2), ('CANNON', PAR, -57.63, -25.28, [], 0, 1), ('GREAT_GENERAL', PAR, -57.63, -25.28, [], 0, 1), ('FRIGATE', PAR, -57.70, -25.35, [], 0, 2),
    ('MUSKETMAN', PAR, -57.17, -25.45, VETERAN, 0, 5), ('LANCER', PAR, -57.10, -25.50, [], 0, 3), ('CANNON', PAR, -57.17, -25.55, [], 0, 2),
    ('MUSKETMAN', PAR, -58.51, -27.07, GARRISON, 0, 3), ('CANNON', PAR, -58.51, -27.07, [], 0, 3), ('FRIGATE', PAR, -58.55, -27.10, [], 0, 1), ('MUSKETMAN', PAR, -58.55, -27.28, [], 0, 1),
    ('MUSKETMAN', PAR, -55.87, -27.33, [], 0, 3), ('LANCER', PAR, -55.95, -27.25, [], 0, 2),
    ('LANCER', PAR, -57.43, -23.41, [], 0, 2), ('MUSKETMAN', PAR, -57.43, -23.41, [], 0, 1),
    ('MUSKETMAN', PAR, -58.10, -20.30, VETERAN, 0, 3), ('CANNON', PAR, -58.10, -20.40, [], 0, 1), ('FRIGATE', PAR, -57.85, -20.50, [], 0, 3),
    ('MUSKETMAN', PAR, -58.30, -26.86, [], 0, 1), ('MUSKETMAN', PAR, -56.44, -25.78, [], 0, 1), ('MUSKETMAN', PAR, -56.52, -22.13, [], 0, 1),
    ('WORKER', PAR, -57.63, -25.28, [], 0, 2), ('WORKER', PAR, -56.44, -25.78, [], 0, 1),
    # --- Brazil: Mena Barreto's Army of the South marching on Paysandu with Netto's gauchos, the sailors and marines at the siege, Tamandare's
    # squadron on the Uruguay and the Plata, the National Guard of Rio Grande, the weak garrisons of Mato Grosso and their Kadiweu allies
    ('RIFLEMAN', BRA, -57.55, -31.95, VETERAN, 0, 3), ('CAVALRY', BRA, -57.50, -31.90, [], 0, 1), ('LANCER', BRA, -57.45, -31.85, GAUCHO, 0, 1), ('CANNON', BRA, -57.55, -32.00, [], 0, 1),
    ('RIFLEMAN', BRA, -57.95, -32.25, [], 0, 1), ('FRIGATE', BRA, -57.90, -34.62, [], 0, 2), ('FRIGATE', BRA, -57.60, -34.75, [], 0, 2),
    ('RIFLEMAN', BRA, -51.23, -30.03, [], 0, 1), ('RIFLEMAN', BRA, -52.10, -32.03, [], 0, 1), ('FRIGATE', BRA, -52.05, -32.15, [], 0, 1),
    ('LANCER', BRA, -54.11, -31.33, [], 0, 1), ('LANCER', BRA, -55.79, -29.78, [], 0, 1), ('LANCER', BRA, -56.00, -28.66, [], 0, 1), ('LANCER', BRA, -53.38, -32.57, [], 0, 1),
    ('MUSKETMAN', BRA, -57.09, -29.75, [], 0, 1),
    ('MUSKETMAN', BRA, -57.79, -19.92, GARRISON, 0, 1), ('MUSKETMAN', BRA, -57.65, -19.01, [], 0, 1), ('MUSKETMAN', BRA, -56.38, -20.24, [], 0, 1), ('LANCER', BRA, -56.20, -20.40, [], 0, 1),
    ('FRIGATE', BRA, -57.70, -19.10, [], 0, 1),
    ('WORKER', BRA, -51.23, -30.03, [], 0, 2), ('WORKER', BRA, -52.34, -31.77, [], 0, 1),
    # --- Argentina: neutral, its line army on the Indian frontier; the Buenos Aires garrison, the Corrientes and Santa Fe militia, Urquiza's
    # Entre Rios horse at Concepcion del Uruguay, two small steamers
    ('RIFLEMAN', ARG, -58.38, -34.60, [], 0, 2), ('CANNON', ARG, -58.38, -34.60, [], 0, 1), ('GREAT_GENERAL', ARG, -58.38, -34.60, [], 0, 1), ('FRIGATE', ARG, -58.30, -34.50, [], 0, 1),
    ('RIFLEMAN', ARG, -60.65, -32.95, [], 0, 1), ('MUSKETMAN', ARG, -58.83, -27.47, [], 0, 1), ('LANCER', ARG, -58.75, -27.60, [], 0, 1), ('FRIGATE', ARG, -58.90, -27.40, [], 0, 1),
    ('LANCER', ARG, -58.23, -32.48, [], 0, 2), ('LANCER', ARG, -60.53, -31.73, [], 0, 1), ('LANCER', ARG, -60.70, -31.63, [], 0, 1),
    ('WORKER', ARG, -58.38, -34.60, [], 0, 2), ('WORKER', ARG, -60.65, -32.95, [], 0, 1),
    # --- the Colorados: Flores's army at the siege of Paysandu, the garrisons of Salto and Melo
    ('LANCER', COL, -57.90, -32.20, GAUCHO, 0, 2), ('MUSKETMAN', COL, -57.95, -32.15, [], 0, 1), ('CANNON', COL, -57.95, -32.25, [], 0, 1), ('GREAT_GENERAL', COL, -57.90, -32.20, [], 0, 1),
    ('LANCER', COL, -57.96, -31.39, [], 0, 1), ('LANCER', COL, -54.19, -32.37, GAUCHO, 0, 1), ('MUSKETMAN', COL, -56.52, -33.38, [], 0, 1), ('WORKER', COL, -57.96, -31.39, [], 0, 1),
    # --- the Blancos: Montevideo and its forty guns, Leandro Gomez's garrison of Paysandu, Juan Saa's column north of the Rio Negro, Munoz's vanguard in the east
    ('MUSKETMAN', BLA, -56.19, -34.90, GARRISON, 0, 3), ('CANNON', BLA, -56.19, -34.90, [], 0, 2), ('MUSKETMAN', BLA, -58.08, -32.32, GARRISON, 0, 2), ('CANNON', BLA, -58.08, -32.32, [], 0, 1),
    ('LANCER', BLA, -57.30, -32.90, GAUCHO, 0, 2), ('LANCER', BLA, -54.70, -33.90, GAUCHO, 0, 1), ('MUSKETMAN', BLA, -58.03, -33.25, [], 0, 1), ('WORKER', BLA, -56.19, -34.90, [], 0, 1),
    # --- barbarians: the horsemen of the Chaco (Qom, Mocovi, Pilaga, Abipon) and of the Santa Fe frontier
    ('LANCER', BARB, -60.50, -25.00, [], 0, 1), ('LANCER', BARB, -61.20, -23.50, [], 0, 1), ('LANCER', BARB, -59.80, -26.80, [], 0, 1), ('LANCER', BARB, -60.60, -28.80, [], 0, 1),
    ('LANCER', BARB, -59.40, -22.30, [], 0, 1), ('LANCER', BARB, -61.30, -27.00, [], 0, 1),
]
units = []
land_occ = set(); naval_occ = set(); civ_occ = set()
# a side's units may stand on its own and its allies' land, and on the land of a side it is at war with (the besiegers of Paysandu,
# Barrios's column on the Mato Grosso border)
ALLIES = {BRA: {BRA, COL, PAR, BLA}, COL: {COL, BRA, BLA}, PAR: {PAR, BRA}, BLA: {BLA, BRA, COL}}
def place_unit(tp, pl, lo, la, promos, xp):
    allies = ALLIES.get(pl, {pl})
    def ok(x, y):
        o = owner[y, x]
        if pl == BARB: return is_land[y, x] and elev[y, x] != 2 and (x, y) not in city_at and (x, y) not in land_occ and o == NONE
        if tp in NAVAL: return (not is_land[y, x]) and not is_lake[y, x] and (x, y) not in naval_occ and (o == NONE or o in allies)
        if not is_land[y, x] or elev[y, x] == 2: return False
        if o != NONE and o not in allies: return False
        if (x, y) in city_at and CITIES[city_at[(x, y)]][3] != pl: return False
        if tp == 'CARAVAN': return (x, y) in city_at and CITIES[city_at[(x, y)]][3] == pl and 'cap' in CITIES[city_at[(x, y)]][5]
        if tp in CIVIL: return (x, y) not in civ_occ
        return (x, y) not in land_occ
    t = find_tile(lo, la, ok, 6 if pl == BARB or tp in NAVAL else 4)
    if t is None: print('  !! cannot place', tp, pl, lo, la); return
    if tp in NAVAL: naval_occ.add(t)
    elif tp == 'CARAVAN': pass
    elif tp in CIVIL: civ_occ.add(t)
    else: land_occ.add(t)
    units.append(dict(type=tp, owner=pl, x=t[0], y=t[1], promos=promos, xp=xp))
for pl in range(NP):
    cap = next(c for c in CITIES if c[3] == pl and 'cap' in c[5])
    DEPLOY.append(('CARAVAN', pl, cap[1], cap[2], [], 0, 1))
for tp, pl, lo, la, promos, xp, cnt in DEPLOY:
    for i in range(cnt): place_unit(tp, pl, lo, la, promos, xp)
STR = {'MUSKETMAN': 24, 'RIFLEMAN': 34, 'LANCER': 25, 'CAVALRY': 34, 'CANNON': 20, 'FRIGATE': 28, 'IRONCLAD': 45}
for pl in list(range(NP)) + [BARB]:
    us = [u for u in units if u['owner'] == pl]
    print(f"  {PLAYERS[pl]['key'] if pl != BARB else 'BARB'}: {len(us)} units, strength {sum(STR.get(u['type'], 0) for u in us)}, {dict(Counter(u['type'] for u in us))}")

# ============================================================== strategic resource balance (horses for the cavalry and lancers, iron for the steamers,
# coal for the ironclads that the events bring Brazil)
UNIT_RES = {'CAVALRY': 'HORSE', 'LANCER': 'HORSE', 'FRIGATE': 'IRON', 'IRONCLAD': 'COAL'}
STRATEGIC = ('IRON', 'HORSE', 'COAL')
# reserve for the event units (ui/Paraguay1864_Events.lua): Brazil's ironclads and frigates, the cavalry of every side
EVENT_NEED = {PAR: {'HORSE': 4, 'IRON': 1}, BRA: {'COAL': 8, 'IRON': 3, 'HORSE': 3}, ARG: {'HORSE': 2, 'IRON': 1}, COL: {'HORSE': 3}, BLA: {'HORSE': 2}}
DEPOSITS = {PAR: {'HORSE': [(-57.0, -26.7), (-56.4, -26.3)], 'IRON': [(-57.2, -25.9)]},
            BRA: {'HORSE': [(-55.2, -30.4), (-54.3, -31.0)], 'COAL': [(-51.8, -30.1), (-53.6, -31.4)], 'IRON': [(-53.4, -30.6), (-51.5, -29.8), (-50.4, -25.2)]},
            ARG: {'HORSE': [(-59.5, -33.8), (-58.6, -32.8)], 'IRON': [(-60.6, -33.2)]},
            COL: {'HORSE': [(-56.6, -32.0), (-55.8, -31.0)]}, BLA: {'HORSE': [(-56.9, -34.0), (-55.0, -34.1)]}}
AMOUNT = {'COAL': 4, 'HORSE': 3, 'IRON': 3}
def res_name(x, y): return RESOURCES[resource[y, x]].split('_', 1)[1] if resource[y, x] != NONE else None
def improve_strategic(x, y):
    r = res_name(x, y)
    if (x, y) in city_at or r not in STRATEGIC or not is_land[y, x] or elev[y, x] == 2: return
    improvement[y, x] = IID['PASTURE'] if r == 'HORSE' else IID['MINE']
    if feature[y, x] in (FOREST, MARSH, JUNGLE): feature[y, x] = NONE
need = {pl: Counter(EVENT_NEED.get(pl, {})) for pl in range(NP)}
for u in units:
    if u['type'] in UNIT_RES and u['owner'] < NP: need[u['owner']][UNIT_RES[u['type']]] += 1
def supply_of(pl):
    sup = Counter()
    for y in range(H):
        for x in range(W):
            r = res_name(x, y)
            if r in STRATEGIC and owner[y, x] == pl and is_land[y, x] and elev[y, x] != 2: sup[r] += int(resamt[y, x])
    return sup
for pl in range(NP):
    sup = supply_of(pl)
    for r in STRATEGIC:
        cands = list(DEPOSITS.get(pl, {}).get(r, []))
        while sup[r] < need[pl][r] + 2 and need[pl][r] > 0:
            t = None
            while cands and t is None:
                lo, la = cands.pop(0)
                t = find_tile(lo, la, lambda x, y, pl=pl: is_land[y, x] and owner[y, x] == pl and resource[y, x] == NONE and elev[y, x] != 2 and (x, y) not in city_at, 3)
            if t is None:
                for k in range(20000):
                    x = int(rnd(pl, k, 'fbx') * W); y = int(rnd(pl, k, 'fby') * H)
                    if is_land[y, x] and owner[y, x] == pl and resource[y, x] == NONE and elev[y, x] != 2 and (x, y) not in city_at and feature[y, x] != MARSH: t = (x, y); break
            if t is None: print('  !! cannot add', r, 'for', PLAYERS[pl]['key']); break
            resource[t[1], t[0]] = RID[r]; resamt[t[1], t[0]] = AMOUNT[r]
            if r in ('COAL', 'IRON') and elev[t[1], t[0]] == 0: elev[t[1], t[0]] = 1
            if feature[t[1], t[0]] in (FOREST, MARSH, JUNGLE): feature[t[1], t[0]] = NONE
            sup[r] += AMOUNT[r]
for y in range(H):
    for x in range(W):
        if owner[y, x] != NONE and owner[y, x] < NP: improve_strategic(x, y)
for pl in range(NP):
    sup = supply_of(pl)
    print(f"  {PLAYERS[pl]['key']} strategic: " + ', '.join(f"{r} {sup[r]}/{need[pl][r]}" for r in STRATEGIC))

# ============================================================== scenario data
# The techs of 1864: the Renaissance and early Industrial eras with Rifling, Military Science, Steam Power and Railroad; no Dynamite (modern
# artillery), Industrialization (Gatling guns, factories), Electricity, Biology, Fertilizer or Archaeology. Research is off.
TECH_OUT = {'TECH_DYNAMITE', 'TECH_INDUSTRIALIZATION', 'TECH_ELECTRICITY', 'TECH_BIOLOGY', 'TECH_FERTILIZER', 'TECH_ARCHAEOLOGY'}
TECHS = sorted([l.strip() for l in open(f'{XMLDIR}/TECHS_THROUGH_INDUSTRIAL.txt') if l.strip() and l.strip() not in TECH_OUT] + ['TECH_RAILROAD'])
TRAD = ['POLICY_TRADITION', 'POLICY_ARISTOCRACY', 'POLICY_OLIGARCHY', 'POLICY_LEGALISM', 'POLICY_LANDED_ELITE', 'POLICY_MONARCHY', 'POLICY_TRADITION_FINISHER']
HONOR = ['POLICY_HONOR', 'POLICY_WARRIOR_CODE', 'POLICY_DISCIPLINE', 'POLICY_MILITARY_TRADITION', 'POLICY_MILITARY_CASTE', 'POLICY_PROFESSIONAL_ARMY', 'POLICY_HONOR_FINISHER']
LIBERTY = ['POLICY_LIBERTY', 'POLICY_COLLECTIVE_RULE', 'POLICY_CITIZENSHIP', 'POLICY_REPUBLIC', 'POLICY_REPRESENTATION', 'POLICY_MERITOCRACY', 'POLICY_LIBERTY_FINISHER']
PLAYER_POLICIES = {
    PAR: TRAD[:4] + HONOR[:5],      # the state of the Lopez family: centralised, and drilled for war since 1864
    BRA: TRAD[:4] + HONOR[:2],      # the constitutional empire
    ARG: LIBERTY[:4] + HONOR[:2],   # Mitre's liberal republic
    COL: HONOR[:4],
    BLA: LIBERTY[:2] + HONOR[:3],
}
POLICIES = sorted({p for v in PLAYER_POLICIES.values() for p in v})
VICTORIES = []   # the victory is checked in Lua: Asuncion, Montevideo and Buenos Aires in one team's hands
GAMEOPTIONS = ['GAMEOPTION_NO_GOODY_HUTS', 'GAMEOPTION_NO_LEAGUES', 'GAMEOPTION_NO_RELIGION', 'GAMEOPTION_NO_HAPPINESS',
               'GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_DISABLE_START_BIAS', 'GAMEOPTION_NO_SCIENCE', 'GAMEOPTION_POLICY_SAVING']

P = NP; CS = NCS; T = P + CS
unit_data, tile_units = unit_records(units, UID, PROMOS, CIVIL, AIR, city_at)
city_data = city_records(CITIES, city_buildings, BID)
contact = contact_pairs(P, CS)
# war: Paraguay with Brazil (declared 13 December 1864), Brazil and the Colorados with the Blanco government; all locked.
# locked peace: Brazil and Flores (allies since October 1864, open borders); Argentina with every side (neutral until the events of March
# and May 1865), Paraguay with the Colorados (until the Treaty of the Triple Alliance). Open: Paraguay and the Blancos (friends, open borders).
war = [(PAR, BRA), (BRA, BLA), (COL, BLA)]
locked_peace = [(BRA, COL), (PAR, ARG), (ARG, BLA), (ARG, BRA), (ARG, COL), (PAR, COL)]
open_borders = [(BRA, COL), (PAR, BLA)]
rel = relbits(contact, T) + relbits(war, T) + relbits([], T) + relbits(open_borders, T) + relbits([], T)   # nothing locked
influence = bytes(P * 64 * 4)
visibility = b'\xff' * ((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = player_records(PLAYERS, PLAYER_POLICIES, POLICIES, CITIES, city_tiles, CITY_STATES, [])
plot_data = plot_records(W, H, city_at, tile_units, owner, improvement, route)

# ============================================================== write map
write_map(OUT_MAP, width=W, height=H, players=P, city_states=CS, name=MOD_NAME, world_size='WORLDSIZE_LARGE', speed='GAMESPEED_QUICK', year=1864,
          description=('13 December 1864. The War of the Triple Alliance from Corumba to Buenos Aires and from the Chaco to the Atlantic at ~%d km per hex: '
                       'Paraguay against the Empire of Brazil, Argentina and Flores\'s Colorados, with the Blanco government of Montevideo on Paraguay\'s side. '
                       'The Parana, the Paraguay and the Uruguay are navigable. One turn is two weeks. Domination only.' % int(round(HW))),
          terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
          tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
          improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=PROMOS,
          unit_data=unit_data, city_data=city_data, victories=VICTORIES, options=GAMEOPTIONS,
          scenario=rel + influence + visibility + team_data + player_data + plot_data)
print('wrote', OUT_MAP, os.path.getsize(OUT_MAP), 'bytes;', len(CITIES), 'cities,', len(units), 'units')
land_n = int(is_land.sum()); print(f'land {land_n} ({land_n/(W*H):.1%}) channel {len(channel)} lake {int(is_lake.sum())} mountains {int((elev==2).sum())} hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} jungle {int((feature==JUNGLE).sum())} marsh {int((feature==MARSH).sum())} desert {int((terrain==DESERT).sum())} grass {int(((terrain==GRASS)&is_land).sum())} plains {int(((terrain==PLAINS)&is_land).sum())}')
print('  owned tiles:', {PLAYERS[k]['key']: int((owner == k).sum()) for k in range(NP)})
print('  cities per side:', {PLAYERS[k]['key']: sum(1 for c in CITIES if c[3] == k) for k in range(NP)})
json.dump(dict(W=W, H=H, cities={c[0]: dict(x=city_tiles[i][0], y=city_tiles[i][1], owner=int(c[3])) for i, c in enumerate(CITIES)}), open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=0)

# ============================================================== mod wrapper
UI_FILES = ['Paraguay1864LoadScreen.lua', 'Paraguay1864LoadScreen.xml', 'Paraguay1864_Production.lua', 'Paraguay1864_Production.xml', 'Paraguay1864_Events.lua', 'Paraguay1864_Events.xml',
            'Paraguay1864_Uniques.sql', 'Paraguay1864_Text.xml']
for fn in UI_FILES:
    src = os.path.join(HERE, 'ui', fn)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT_DIR, fn))
    else: print('  !! missing ui file', fn)
WONDERS_OFF = [l.strip() for l in open(f'{XMLDIR}/WORLD_WONDERS.txt') if l.strip()]
PCOL = {'PAR': ('#D52B1E', '#0038A8'), 'BRA': ('#FEDF00', '#009B3A'), 'ARG': ('#FFFFFF', '#5B9BD5'), 'COL': ('#FFD200', '#B5121B'), 'BLA': ('#2B5797', '#F2F2F2')}
open(os.path.join(OUT_DIR, 'Paraguay1864_Rules.xml'), 'w').write(rules_xml('Paraguay 1864: no world wonders, no Manhattan Project, no Apollo Program; fortnightly calendar parked; no city-states; faction colours; European city and unit art for every side.',
                                                                          1864, 'PAR1864', PCOL, PLAYERS, CITY_STATES, [], WONDERS_OFF, civ_style='EUROPEAN'))
# --- leader art: static diplomacy scenes, portrait atlas, faction emblem atlases, Dawn of Man images (built by art/build_art.py)
LEADER_ART = [('LEADER_ODA_NOBUNAGA', 'CIVILIZATION_JAPAN', 'Lopez'), ('LEADER_ELIZABETH', 'CIVILIZATION_ENGLAND', 'Pedro'), ('LEADER_AHMAD_ALMANSUR', 'CIVILIZATION_MOROCCO', 'Mitre'),
              ('LEADER_GENGHIS_KHAN', 'CIVILIZATION_MONGOL', 'Flores'), ('LEADER_SELASSIE', 'CIVILIZATION_ETHIOPIA', 'Aguirre')]
art_files, scene_files = leader_art(HERE, OUT_DIR, 'PAR1864', 'Paraguay 1864', 'Paraguay1864_Leaders.xml', LEADER_ART)
FILES_XML, LEADERS_DB = modinfo_files(OUT_DIR, 'Paraguay1864', UI_FILES, art_files, scene_files)
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="5d2e9b47-1864-4c3a-8f61-7b0a3c9e2d15" version="4">
  <Properties>
    <Name>Paraguay 1864</Name>
    <Teaser>The War of the Triple Alliance from 13 December 1864: Paraguay and the Blancos against the Empire of Brazil, Argentina and Flores's Colorados on a {W}x{H} map from Corumba to Buenos Aires, with navigable rivers.</Teaser>
    <Description>The Rio de la Plata, the Parana, the Paraguay and the Uruguay, Paraguay, the Banda Oriental, Rio Grande do Sul, the south of Mato Grosso and the Argentine Littoral as of 13 December 1864, the day Paraguay declared war on Brazil. Paraguay (Japan donor) is at war with the Empire of Brazil (England), which is at war, with Venancio Flores's Colorados (Mongolia), against the Blanco government of Montevideo (Ethiopia), Paraguay's friend. Argentina (Morocco) is neutral until the events of March and May 1865 bring it into the war and seal the Triple Alliance of Brazil, Argentina and the Colorados. The Parana and the Paraguay up to Corumba and the Uruguay up to Sao Borja are navigable water: steamers and ironclads can reach Humaita and Asuncion. The peoples of the Chaco are barbarians. One turn is two weeks; dated events bring the Mato Grosso campaign, the invasion of Corrientes and Rio Grande do Sul, Riachuelo, Uruguaiana, the ironclads, Tuyuti, Curupayty, Caxias, cholera, the fall of Humaita and the Dezembrada. No peace ends the war. The leaders are historical figures; their dialogue is invented. Domination victory only. Start it from the Mods menu via the scenario button.</Description>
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
      <UpdateDatabase>Paraguay1864_Rules.xml</UpdateDatabase>
      <UpdateDatabase>Paraguay1864_Uniques.sql</UpdateDatabase>
{LEADERS_DB}      <UpdateDatabase>Paraguay1864_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="Paraguay1864LoadScreen.xml">
      <Name>Paraguay 1864</Name>
      <Description>December 1864: Paraguay and the Blancos against Brazil, Argentina and the Colorados. Choose your side and difficulty.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Paraguay1864_Production.xml">
      <Name>Paraguay 1864 setup</Name>
      <Description>Production queues, unit names, friendships, fortnightly calendar.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Paraguay1864_Events.xml">
      <Name>Paraguay 1864 events</Name>
      <Description>Dated events of the War of the Triple Alliance, December 1864 to March 1870.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'Paraguay1864.modinfo'), 'w').write(MODINFO)

# ============================================================== preview
S = 13
preview = HexPreview(W, H, S, (10, 30, 70)); img, d = preview.img, preview.draw
TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (170, 170, 150), SNOW: (240, 240, 240), COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
OCOL = {PAR: (40, 80, 200), BRA: (250, 205, 0), ARG: (120, 185, 240), COL: (200, 30, 40), BLA: (245, 245, 245), BARB: (0, 0, 0)}
pcenter, pcorners = preview.pcenter, preview.pcorners
for y in range(H):
    for x in range(W):
        col = TCOL[terrain[y, x]]
        if (x, y) in channel: col = (60, 120, 230)
        if feature[y, x] == FOREST: col = tuple(int(c * 0.6) for c in col)
        if feature[y, x] == JUNGLE: col = (30, 110, 50)
        if feature[y, x] == MARSH: col = (80, 150, 130)
        o = int(owner[y, x])
        if o != NONE and is_land[y, x]:   # land only: owned coastal water tinted like land blurs the coastline
            oc = OCOL.get(o, (110, 110, 110)); col = tuple(int(c * 0.55 + k * 0.45) for c, k in zip(col, oc))
        d.polygon(pcorners(x, y), fill=col)
        cx, cy = pcenter(x, y)
        if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
        elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(100, 70, 40))
        if route[y, x] == Railways.RAILROAD: d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=(40, 40, 40))
draw_rivers(preview, river)
draw_roads(preview, route, city_at, geo.grid.neighbors)
draw_units(preview, units, OCOL, BARB, NAVAL, CIVIL, AIR, outline=lambda o: (0, 0, 0) if o != BLA else (90, 90, 90))
draw_cities(preview, CITIES, city_tiles, 8)
img.save(OUT_PNG); print('wrote', OUT_PNG, img.size)
