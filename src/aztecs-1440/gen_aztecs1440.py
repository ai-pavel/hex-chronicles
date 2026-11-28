#!/usr/bin/env python3
"""Aztecs 1440: Civilization V scenario map of central and southern Mexico when Moctezuma I took the throne of Tenochtitlan.

This first stage builds the terrain only: a .Civ5Map with no players and the preview PNG.
Region: 104-91.5 W, 14.5-22.5 N, from Colima and Lake Chapala to Soconusco and Tabasco and from the Huasteca (the Panuco) to the
Pacific, 148 hexes wide (about 9 km per hex, 114 rows). The lakes of the Valley of Mexico (Zumpango, Xaltocan, Texcoco, Xochimilco
and Chalco), drained since the 17th century, are drawn by hand from their extent of the early 16th century, with Tenochtitlan on its
island; Patzcuaro, Cuitzeo and Catemaco by hand too, Chapala and the Tampico lagoons from Natural Earth, the modern reservoirs left out.
Data: Natural Earth 10m (land, lakes, rivers), NOAA ETOPO 2022 relief, Koppen-Geiger climate.
"""
import heapq, json, os, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, rnd  # noqa: E402
from civ5map import read_map, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, trace_rivers, river_test, plot_records, draw_rivers,  # noqa: E402
                          NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN,
                          JUNGLE, MARSH, FLOOD, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
CACHE = os.environ.get('HEX_CACHE', os.path.join(DATA, 'cache'))                    # hex sampling cache
MOD_NAME = 'Aztecs 1440'
OUT_DIR = os.path.join(HERE, 'mod', 'Aztecs 1440 (v 1)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'Aztecs1440.Civ5Map')
OUT_PNG = os.path.join(HERE, 'Aztecs1440_preview.png')
# ETOPO 2022 export of 105.5-90 W, 13.5-23.5 N at 0.01 deg (1550 x 1000), the box with a margin for the hexes on the edges
ETOPO = (f'{DATA}/etopo_mx.tif', -105.5, 23.5, 0.01, 1550, 1000)

# ============================================================== projection / grid (Albers equal-area conic)
geo = AlbersMap(lon0=-97.75, lats=(16.0, 21.0), lat_origin=18.5, box=(-104.0, -91.5, 14.5, 22.5), width=148)
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
W, H, HW = geo.W, geo.H, geo.HW
assert W <= 160 and H <= 114, (W, H)   # the largest maps tested in the game
proj, hex_ll, lonlat, find_tile = geo.proj, geo.hex_ll, geo.lonlat, geo.find_tile
center, neighbors = geo.grid.center, geo.grid.neighbors

# ============================================================== rasters
print('rasterizing land / lakes...')
LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
# natural lakes only: Chapala and the lagoons of the lower Panuco; Infiernillo, Angostura, Malpaso, Temascal (Miguel Aleman), Valsequillo
# and the unnamed dams of the Lerma are 20th-century reservoirs
LAKE_NAMES = {'Lago de Chapala', 'Laguna de Pueblo Viejo', 'Laguna Chil'}
LAKES = geo.rasterize(json.load(open(f'{DATA}/ne_10m_lakes.geojson'))['features'], lambda f: 255 if f['properties'].get('name') in LAKE_NAMES else None) > 127
FACT = np.zeros(LAND.shape, np.uint8)

print('loading ETOPO / Koppen...')
etopo_at = etopo_sampler(*ETOPO)
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', geo.box)
landfrac, lakefrac, emean, emax, relief, depth, fact, clim = hex_samples(geo, os.path.join(CACHE, f'aztecs1440_sample_{W}x{H}.pkl'), 'A1440_NOCACHE',
                                                                          LAND, FACT, etopo_at, kop_at, LAKES)

# ============================================================== the lakes drawn by hand
# The lakes of the Valley of Mexico about 1500 (after the reconstructions of the basin before the Spanish drainage works): Zumpango and
# Xaltocan in the north, Texcoco, the largest, with Tenochtitlan-Tlatelolco on its island off the west shore, Xochimilco and Chalco in
# the south behind the Iztapalapa peninsula. One outline at this scale; the dikes and causeways are left out.
VALLEY_LAKES = [(-99.20, 19.80), (-99.17, 19.84), (-99.10, 19.85), (-99.05, 19.80), (-98.98, 19.76), (-98.96, 19.69), (-98.97, 19.62),
                (-98.93, 19.55), (-98.94, 19.47), (-98.98, 19.40), (-98.97, 19.33), (-98.88, 19.29), (-98.87, 19.23), (-98.95, 19.21),
                (-99.05, 19.24), (-99.13, 19.24), (-99.16, 19.27), (-99.11, 19.31), (-99.07, 19.33), (-99.12, 19.35), (-99.16, 19.38),
                (-99.17, 19.44), (-99.16, 19.51), (-99.10, 19.56), (-99.07, 19.61), (-99.11, 19.68), (-99.14, 19.75)]
HAND_LAKES = {   # name: (outline, a point that must be lake)
    'Valley of Mexico': (VALLEY_LAKES, (-99.03, 19.47)),
    'Cuitzeo': ([(-101.32, 19.95), (-101.20, 20.02), (-101.00, 20.05), (-100.87, 20.00), (-100.92, 19.92), (-101.10, 19.89), (-101.28, 19.89)], (-101.10, 19.96)),
    'Patzcuaro': ([(-101.71, 19.68), (-101.62, 19.71), (-101.55, 19.65), (-101.58, 19.55), (-101.66, 19.54), (-101.73, 19.60)], (-101.64, 19.62)),
    'Catemaco': ([(-95.13, 18.45), (-95.04, 18.46), (-95.00, 18.40), (-95.06, 18.36), (-95.12, 18.39)], (-95.07, 18.41)),
}
ISLANDS = {'Tenochtitlan': (-99.13, 19.43)}   # hexes kept land inside the hand lakes
def poly_frac(ll):
    """The share of each hex's sample points inside the lon/lat outline ll."""
    mask = geo.poly_mask(ll); out = np.zeros((H, W))
    for y in range(H):
        cx = np.array([center(x, y)[0] for x in range(W)]); cy = center(0, y)[1]
        sx = cx[:, None] + geo.SAMP[None, :, 0]; sy = cy + geo.SAMP[None, :, 1]
        pc = np.clip(((sx - geo.XMIN) / HW * geo.PX).astype(int), 0, geo.IW - 1)
        pr = np.clip((geo.IH - (sy - geo.YMIN) / HW * geo.PX).astype(int), 0, geo.IH - 1)
        out[y] = mask[pr, pc].mean(axis=1)
    return out
for nm, (ll, (lo, la)) in HAND_LAKES.items():
    f = poly_frac(ll); lakefrac = np.maximum(lakefrac, np.where(f >= 0.4, 1.0, 0.0))
    x, y = hex_ll(lo, la); lakefrac[y, x] = 1.0
    print(f'  {nm}: {int((f >= 0.4).sum()) or 1} lake hexes')
for nm, (lo, la) in ISLANDS.items():
    x, y = hex_ll(lo, la); lakefrac[y, x] = 0.0; landfrac[y, x] = 1.0

# ============================================================== terrain classification
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
is_lake = (lakefrac >= 0.5)
is_land = (landfrac >= 0.45) & ~is_lake
# metres: relief within a hex (95th - 5th percentile) and its highest point. A hex is mountain on great relief, on a peak of the
# volcanic belt (Popocatepetl, Iztaccihuatl, Orizaba, the Nevado de Toluca, La Malinche, the Cofre de Perote, Colima), or on lesser
# relief high in the sierras; hill on moderate relief: the plateau basins stay flat at any height.
MOUNTAIN_RELIEF, MOUNTAIN_PEAK, HIGH_SIERRA, HIGH_RELIEF, HILL_RELIEF = 850, 3900, 2600, 650, 400
# (lon0, lon1, lat0, lat1, probability): the marshes of the Tabasco lowlands (the Grijalva and Usumacinta deltas), the lower Coatzacoalcos,
# the lower Papaloapan and the Alvarado lagoons, the lower Panuco, the lagoons of the upper Lerma in the Toluca valley
MARSH_BOXES = [(-93.7, -91.5, 17.8, 18.7, 0.35), (-95.0, -94.0, 17.7, 18.2, 0.30), (-96.3, -95.4, 18.1, 18.8, 0.30), (-98.3, -97.7, 21.7, 22.4, 0.25),
               (-99.62, -99.42, 19.10, 19.40, 0.35)]
# farmed and cleared in the 15th century: the Valley of Mexico (chinampas and terraces), Puebla-Tlaxcala, the Toluca valley, Morelos,
# the valleys of Oaxaca, the Patzcuaro basin
CLEARED = [(-99.40, -98.55, 19.10, 20.00, 0.03), (-98.55, -97.60, 18.70, 19.70, 0.05), (-99.95, -99.35, 19.00, 19.80, 0.05),
           (-99.40, -98.70, 18.50, 19.05, 0.08), (-96.95, -96.25, 16.70, 17.35, 0.06), (-101.90, -101.35, 19.40, 19.80, 0.08)]
def boxval(boxes, lo, la, default=None):
    for lo0, lo1, la0, la1, v in boxes:
        if lo0 <= lo <= lo1 and la0 <= la <= la1: return v
    return default
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if not is_land[y, x]:
            shallow = is_lake[y, x] or depth[y, x] > -150 or any(is_land[b, a] for a, b in neighbors(x, y))
            terrain[y, x] = COAST if shallow else OCEAN
            continue
        rl, mn, mx = relief[y, x], emean[y, x], emax[y, x]
        if rl >= MOUNTAIN_RELIEF or mx >= MOUNTAIN_PEAK or (mx >= HIGH_SIERRA and rl >= HIGH_RELIEF): elev[y, x] = 2
        elif rl >= HILL_RELIEF: elev[y, x] = 1
        comp = clim[y][x]; tot = sum(comp.values()) or 1
        def frac(pred): return sum(v for k, v in comp.items() if pred(k)) / tot
        fAf = frac(lambda k: k in ('Af', 'Am')); fAw = frac(lambda k: k in ('Aw', 'As'))
        fC = frac(lambda k: k.startswith('C')); fBS = frac(lambda k: k.startswith('BS')); fBW = frac(lambda k: k.startswith('BW'))
        wts = {GRASS: fAf * 0.85 + fAw * 0.55 + fC * 0.5 + fBS * 0.1, PLAINS: fAf * 0.15 + fAw * 0.45 + fC * 0.5 + fBS * 0.75,
               DESERT: fBW + fBS * 0.15}
        r = rnd(x, y, 'terr'); sw = sum(wts.values()) or 1; acc = 0; t = GRASS
        for k, v in wts.items():
            acc += v / sw
            if r < acc: t = k; break
        terrain[y, x] = t
        if elev[y, x] == 2:
            if mn >= 3600: terrain[y, x] = SNOW if mx >= 4800 else TUNDRA   # the volcanoes above the tree line
            continue
        # the rain forest of the Gulf lowlands and the Chiapas slopes, the dry forest of the Pacific and the Balsas, the pine and oak
        # of the sierras
        hill = elev[y, x] == 1
        pj = fAf * (0.65 if not hill else 0.45) + fAw * (0.12 if not hill else 0.05)
        pf = fAf * 0.15 + fAw * 0.25 + fC * (0.22 if not hill else 0.45) + fBS * 0.06
        cl = boxval(CLEARED, lo, la)
        if cl is not None: pf, pj = cl, 0
        if t == DESERT: pf, pj = 0, 0
        pm = boxval(MARSH_BOXES, lo, la, 0) if not hill and t != DESERT else 0
        r2 = rnd(x, y, 'feat')
        if r2 < pm: feature[y, x] = MARSH; terrain[y, x] = GRASS              # marsh and jungle stand on grassland only
        elif r2 < pm + pj: feature[y, x] = JUNGLE; terrain[y, x] = GRASS
        elif r2 < pm + pj + pf: feature[y, x] = FOREST

# ============================================================== passes
# The Trans-Mexican Volcanic Belt, the Sierra Madre del Sur, the Sierra Madre Oriental and the sierras of Oaxaca and Chiapas are walls of
# mountains at this scale. The roads of the 15th century stay open as hills: out of the Valley of Mexico by the Apan plains to Tlaxcala and
# Cholula, over Las Cruces to Toluca and over the Tres Marias to Cuernavaca; Toluca to Michoacan by Ixtlahuaca and Maravatio; Puebla to the
# Gulf by Orizaba and by Perote and Xalapa; Puebla to Oaxaca by Tehuacan and the Mixteca Alta; Oaxaca to Tehuantepec by Mitla; the Isthmus
# to Chiapa and to Soconusco; Cuernavaca to the Pacific by Taxco, Iguala and Chilpancingo; Patzcuaro down to the Balsas; the Tula valley and
# Meztitlan to the Huasteca; Tulancingo to the Totonac coast; the Mixteca to Tututepec.
PLACES = {
    'Tenochtitlan': (-99.13, 19.43), 'Texcoco': (-98.88, 19.51), 'Calpulalpan': (-98.57, 19.59), 'Tlaxcala': (-98.24, 19.32), 'Cholula': (-98.30, 19.06),
    'Toluca': (-99.66, 19.29), 'Cuernavaca': (-99.23, 18.92), 'Xochimilco': (-99.10, 19.26), 'Tzintzuntzan': (-101.58, 19.63), 'Tepeaca': (-97.90, 18.97),
    'Orizaba': (-97.10, 18.85), 'Cempoala': (-96.41, 19.45), 'Xalapa': (-96.92, 19.53), 'Tehuacan': (-97.39, 18.46), 'Oaxaca': (-96.72, 17.06),
    'Tehuantepec': (-95.24, 16.32), 'Chiapa': (-93.00, 16.71), 'Tapachula': (-92.26, 14.90), 'Acapulco': (-99.89, 16.85), 'Huetamo': (-100.89, 18.63),
    'Tula': (-99.34, 20.06), 'Huejutla': (-98.42, 21.14), 'Tuxpan': (-97.40, 20.95), 'Tututepec': (-97.60, 16.13), 'Coatzacoalcos': (-94.43, 18.10),
    'Colima': (-103.72, 19.24), 'Xicalango': (-91.70, 18.62), 'Tlaxiaco': (-97.68, 17.27), 'Zacatula': (-102.18, 17.98),
}
PASSES = {
    'Apan plains': ['Tenochtitlan', 'Texcoco', 'Calpulalpan', 'Tlaxcala', 'Cholula'],
    'Las Cruces': ['Tenochtitlan', (-99.35, 19.35), 'Toluca'],
    'Tres Marias': ['Xochimilco', (-99.17, 19.08), 'Cuernavaca'],
    'Toluca - Michoacan': ['Toluca', (-99.77, 19.57), (-100.44, 19.89), (-100.83, 19.86), 'Tzintzuntzan'],
    'Orizaba road': ['Cholula', 'Tepeaca', (-97.45, 18.88), 'Orizaba', (-96.93, 18.89), 'Cempoala'],
    'Perote road': ['Tlaxcala', (-97.80, 19.45), (-97.24, 19.56), 'Xalapa', 'Cempoala'],
    'Mixteca Alta': ['Tepeaca', 'Tehuacan', (-97.32, 17.71), (-97.22, 17.46), (-96.80, 17.20), 'Oaxaca'],
    'Mitla road': ['Oaxaca', (-96.36, 16.92), (-95.80, 16.60), 'Tehuantepec'],
    'Isthmus - Chiapa': ['Tehuantepec', (-94.40, 16.55), (-93.72, 16.69), 'Chiapa'],
    'Soconusco road': ['Tehuantepec', (-94.20, 16.30), (-93.75, 16.09), (-93.00, 15.50), 'Tapachula'],
    'Taxco - Acapulco': ['Cuernavaca', (-99.60, 18.55), (-99.54, 18.35), (-99.50, 17.55), 'Acapulco'],
    'Tierra Caliente': [(-101.61, 19.51), (-101.46, 19.23), 'Huetamo'],
    'Meztitlan road': ['Tula', (-99.22, 20.48), (-98.76, 20.60), 'Huejutla'],
    'Totonac road': ['Texcoco', (-98.36, 20.08), (-97.80, 20.30), (-97.32, 20.45), 'Tuxpan'],
    'Mixteca - Tututepec': ['Tlaxiaco', (-97.62, 16.70), 'Tututepec'],
    'Isthmus - Gulf': ['Tehuantepec', (-95.05, 17.10), (-94.80, 17.60), 'Coatzacoalcos'],
}
def ll_of(p): return PLACES[p] if isinstance(p, str) else p
def hex_path(a, b):
    """The straight hex line from a to b."""
    (x0, y0), (x1, y1) = center(*a), center(*b); n = max(1, int(np.hypot(x1 - x0, y1 - y0) / (0.25 * HW))); out = []
    for i in range(n + 1):
        h = geo.grid.hex_at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
        if h and (not out or out[-1] != h): out.append(h)
    return out
PASS_TILES = set()
for nm, pts in PASSES.items():
    hs = [hex_ll(*ll_of(p)) for p in pts]
    for a, b in zip(hs, hs[1:]):
        for x, y in hex_path(a, b):
            PASS_TILES.add((x, y))
            if is_land[y, x] and elev[y, x] == 2:
                elev[y, x] = 1
                if terrain[y, x] in (SNOW, TUNDRA): terrain[y, x] = PLAINS
print(f'  passes: {len(PASSES)} roads kept open, {sum(1 for t in PASS_TILES if is_land[t[1], t[0]])} hexes')

# a pocket of open land walled in by mountains gets a pass: the fewest mountain hexes between it and the main open land become hills
def open_land():
    comp = {}; sizes = []
    for y in range(H):
        for x in range(W):
            if is_land[y, x] and elev[y, x] != 2 and (x, y) not in comp:
                k = len(sizes); comp[(x, y)] = k; q = deque([(x, y)]); n = 0
                while q:
                    u = q.popleft(); n += 1
                    for v in neighbors(*u):
                        if v not in comp and is_land[v[1], v[0]] and elev[v[1], v[0]] != 2: comp[v] = k; q.append(v)
                sizes.append(n)
    return comp, sizes
POCKET = 3   # pockets this size or larger are opened; a lone hex or two among the peaks stays shut
dug = []
while True:
    comp, sizes = open_land(); main = max(range(len(sizes)), key=sizes.__getitem__)
    pockets = [k for k in range(len(sizes)) if k != main and sizes[k] >= POCKET]
    if not pockets: break
    k = max(pockets, key=lambda k: (sizes[k], -k))
    src = [t for t, c in comp.items() if c == k]
    dist = {t: 0 for t in src}; prev = {}; pq = [(0, t) for t in src]; heapq.heapify(pq); end = None
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]: continue
        if comp.get(u) == main: end = u; break
        for v in neighbors(*u):
            if not is_land[v[1], v[0]]: continue
            nd = d + (1 if elev[v[1], v[0]] == 2 else 0)
            if nd < dist.get(v, 1 << 30): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if end is None: sizes[k] = 0; break   # an island
    n = 0
    while end in prev:
        if elev[end[1], end[0]] == 2:
            elev[end[1], end[0]] = 1; n += 1
            if terrain[end[1], end[0]] in (SNOW, TUNDRA): terrain[end[1], end[0]] = PLAINS
        end = prev[end]
    dug.append((sizes[k], n, lonlat(*src[0])))
print(f'  {len(dug)} walled pockets opened:', ', '.join(f'{s} hexes at {lo:.2f},{la:.2f} ({n} cut)' for s, n, (lo, la) in dug))

def land_path(a, b):
    """a and b joined over land that is not mountain."""
    seen = {a}; q = deque([a])
    while q:
        u = q.popleft()
        if u == b: return True
        for v in neighbors(*u):
            if v not in seen and is_land[v[1], v[0]] and elev[v[1], v[0]] != 2: seen.add(v); q.append(v)
    return False
for nm, pts in PASSES.items():
    a, b = (find_tile(*ll_of(p), lambda x, y: is_land[y, x] and elev[y, x] != 2, 2) for p in (pts[0], pts[-1]))
    assert land_path(a, b), f'the {nm} is shut'

# ============================================================== rivers
# Every Natural Earth river and lake centreline in the box, the centrelines through the modern reservoirs (the Balsas through
# Infiernillo, the Grijalva through Angostura and Malpaso, the Lerma through Solis) laid as rivers; the edges inside lakes drop out.
# Natural Earth leaves out the shorter rivers of the Gulf and Pacific slopes: drawn here from waypoints, source to mouth
HAND_RIVERS = {
    'Tuxpan': [(-98.20, 20.70), (-97.85, 20.90), (-97.55, 20.95), (-97.35, 20.98)],
    'Tecolutla': [(-97.95, 20.05), (-97.60, 20.25), (-97.30, 20.40), (-97.02, 20.47)],
    'Nautla': [(-97.30, 19.85), (-97.00, 20.05), (-96.80, 20.20)],
    'Jamapa': [(-97.10, 19.05), (-96.60, 19.05), (-96.25, 19.10), (-96.12, 19.10)],
    'Blanco': [(-97.10, 18.83), (-96.60, 18.70), (-96.10, 18.68)],
    'Salado - Santo Domingo': [(-97.40, 18.45), (-97.10, 18.05), (-96.95, 17.80), (-96.60, 17.90), (-96.40, 18.05), (-96.28, 18.20)],
    'Tehuantepec': [(-95.90, 16.55), (-95.55, 16.45), (-95.24, 16.32), (-95.05, 16.18)],
    'Papagayo': [(-99.70, 17.40), (-99.65, 17.10), (-99.60, 16.80), (-99.55, 16.72)],
    'Tepalcatepec': [(-103.00, 19.25), (-102.50, 19.00), (-102.10, 18.75), (-101.90, 18.55)],
}
print('tracing rivers...')
river_feats = list(HAND_RIVERS.items())
for f in json.load(open(f'{DATA}/ne_10m_rivers_lake_centerlines.geojson'))['features']:
    g = f['geometry']
    if g is None: continue
    nm = f['properties'].get('name') or 'r'
    for line in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
        part = []
        for lo, la in line:
            if LON_MIN < lo < LON_MAX and LAT_MIN < la < LAT_MAX: part.append((lo, la)); continue
            if len(part) >= 3: river_feats.append((f'{nm}{len(river_feats)}', part))
            part = []
        if len(part) >= 3: river_feats.append((f'{nm}{len(river_feats)}', part))
trace_rivers(geo, river_feats, etopo_at, is_land, river)
has_river = river_test(geo, river)
for y in range(H):
    for x in range(W):
        if is_land[y, x] and terrain[y, x] == DESERT and elev[y, x] == 0 and feature[y, x] == NONE and has_river(x, y): feature[y, x] = FLOOD

# ============================================================== write map
# Terrain only: no players, units or cities (the form of the stock maps without scenario data, Earth_Duel.Civ5Map: empty unit and city
# tables, one empty plot record per tile).
empty = np.full((H, W), NONE, np.uint8)
write_map(OUT_MAP, width=W, height=H, players=0, city_states=0, name=MOD_NAME, world_size='WORLDSIZE_HUGE', speed='GAMESPEED_QUICK', year=1440,
          description=('1440: central and southern Mexico at ~%d km per hex, from Colima and Lake Chapala to Soconusco and from the Huasteca to '
                       'the Pacific, with the lakes of the Valley of Mexico and Tenochtitlan on its island.' % int(round(HW))),
          terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
          tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
          improvements=[], units=[], techs=[], policies=[], buildings=[], promotions=[], unit_data=b'', city_data=b'',
          victories=['VICTORY_DOMINATION'], options=[], scenario=plot_records(W, H, {}, {}, empty, empty, empty))
m = read_map(OUT_MAP); assert (m['width'], m['height'], m['players']) == (W, H, 0) and len(m['scenario']) == W * H * 8
print('wrote', OUT_MAP, os.path.getsize(OUT_MAP), 'bytes')
land_n = int(is_land.sum())
print(f'land {land_n} ({land_n/(W*H):.1%}) lake {int(is_lake.sum())} mountains {int((elev==2).sum())} hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} '
      f'jungle {int((feature==JUNGLE).sum())} marsh {int((feature==MARSH).sum())} desert {int((terrain==DESERT).sum())} grass {int(((terrain==GRASS)&is_land).sum())} '
      f'plains {int(((terrain==PLAINS)&is_land).sum())} river edges {int(sum(bin(int(v) & 7).count("1") for v in river.flat))}')

# ============================================================== preview
S = 9
preview = HexPreview(W, H, S, (10, 30, 70)); img, d = preview.img, preview.draw
TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (170, 170, 150), SNOW: (240, 240, 240), COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
pcenter, pcorners = preview.pcenter, preview.pcorners
for y in range(H):
    for x in range(W):
        col = TCOL[terrain[y, x]]
        if feature[y, x] == FOREST: col = tuple(int(c * 0.6) for c in col)
        if feature[y, x] == JUNGLE: col = (30, 110, 50)
        if feature[y, x] == MARSH: col = (80, 150, 130)
        d.polygon(pcorners(x, y), fill=col)
        cx, cy = pcenter(x, y)
        if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
        elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(100, 70, 40))
draw_rivers(preview, river)
img.save(OUT_PNG); print('wrote', OUT_PNG, img.size)
