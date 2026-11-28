#!/usr/bin/env python3
"""South Africa 1899: Civilization V scenario map of the Second Boer War from 11 October 1899. One turn = one week.

This first stage builds the terrain only: a .Civ5Map with no players and the preview PNG.
Region: 16.4-33.2 E, 34.9-22.1 S, from the Orange mouth and the Cape Peninsula to Delagoa Bay and from Cape Agulhas to the Limpopo:
the Cape Colony, Natal, the Orange Free State, the South African Republic (Transvaal), Basutoland and Swaziland, with the south of
Bechuanaland (Mafeking well inside), Lourenco Marques and a fringe of German South West Africa and Rhodesia. 118 hexes wide (about 14.7
km per hex, 114 rows: the latitude span sets the scale). The 20th-century reservoirs Natural Earth draws (Gariep, Vanderkloof, Vaal Dam,
Bloemhof, Pongolapoort) are left out; Lake St Lucia is drawn by hand.
Data: Natural Earth 10m (land, rivers), NOAA ETOPO 2022 relief, Koppen-Geiger climate.
"""
import heapq, json, os, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, rnd  # noqa: E402
from civ5map import read_map, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, trace_rivers, river_test, plot_records, draw_rivers,  # noqa: E402
                          NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN,
                          MARSH, FLOOD, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
CACHE = os.environ.get('HEX_CACHE', os.path.join(DATA, 'cache'))                    # hex sampling cache
MOD_NAME = 'South Africa 1899'
OUT_DIR = os.path.join(HERE, 'mod', 'South Africa 1899 (v 1)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'SouthAfrica1899.Civ5Map')
OUT_PNG = os.path.join(HERE, 'SouthAfrica1899_preview.png')
# ETOPO 2022 export of 15.5-34 E, 36-21 S at 0.01 deg (1850 x 1500), the box with a margin for the hexes on the edges
ETOPO = (f'{DATA}/etopo_za.tif', 15.5, -21.0, 0.01, 1850, 1500)

# ============================================================== projection / grid (Albers equal-area conic)
geo = AlbersMap(lon0=24.8, lats=(-25.0, -32.0), lat_origin=-28.5, box=(16.4, 33.2, -34.9, -22.1), width=118)
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
W, H, HW = geo.W, geo.H, geo.HW
assert W <= 160 and H <= 114, (W, H)   # the largest maps tested in the game
proj, hex_ll, lonlat, find_tile = geo.proj, geo.hex_ll, geo.lonlat, geo.find_tile
center, neighbors = geo.grid.center, geo.grid.neighbors

# ============================================================== rasters
print('rasterizing land...')
LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
# Natural Earth has no natural lake here, only the dams of the 20th century; none is drawn
LAKES = np.zeros(LAND.shape, bool)
FACT = np.zeros(LAND.shape, np.uint8)

print('loading ETOPO / Koppen...')
etopo_at = etopo_sampler(*ETOPO)
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', geo.box)
landfrac, lakefrac, emean, emax, relief, depth, fact, clim = hex_samples(geo, os.path.join(CACHE, f'southafrica1899_sample_{W}x{H}.pkl'), 'SA1899_NOCACHE',
                                                                          LAND, FACT, etopo_at, kop_at, LAKES)

# ============================================================== Lake St Lucia, drawn by hand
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
HAND_LAKES = {   # name: (outline, a point that must be lake)
    'St Lucia': ([(32.36, -27.88), (32.48, -27.92), (32.56, -28.08), (32.50, -28.30), (32.42, -28.36), (32.38, -28.18)], (32.47, -28.08)),
}
for nm, (ll, (lo, la)) in HAND_LAKES.items():
    f = poly_frac(ll); lakefrac = np.maximum(lakefrac, np.where(f >= 0.6, 1.0, 0.0))
    x, y = hex_ll(lo, la); lakefrac[y, x] = 1.0
    print(f'  {nm}: {int((f >= 0.6).sum()) or 1} lake hexes')

# ============================================================== terrain classification
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
is_lake = (lakefrac >= 0.5)
is_land = (landfrac >= 0.45) & ~is_lake
# open sea: water more than 3 hexes from the shore is ocean whatever its depth (the Agulhas Bank would otherwise be coast far out)
shore_dist = np.full((H, W), 99, int); q = deque()
for y in range(H):
    for x in range(W):
        if is_land[y, x]: shore_dist[y, x] = 0; q.append((x, y))
while q:
    u = q.popleft()
    for a, b in neighbors(*u):
        if shore_dist[b, a] > shore_dist[u[1], u[0]] + 1: shore_dist[b, a] = shore_dist[u[1], u[0]] + 1; q.append((a, b))
# metres: relief within a hex (95th - 5th percentile), its highest point and its mean. Mountain on great relief (the Drakensberg
# scarp, the Maloti, the Cape fold ranges) or on lesser relief high up (the crest of Basutoland); hill on moderate relief (the Great
# Escarpment of the Karoo, the Natal midlands, the Magaliesberg and Waterberg). The highveld and the Karoo plains stay flat at any height.
MOUNTAIN_RELIEF, HIGH_CREST, HIGH_RELIEF, HILL_RELIEF = 700, 2400, 450, 330
# (lon0, lon1, lat0, lat1, probability): the Zululand coastal swamps around St Lucia and Kosi Bay, the lower Incomati and the Maputo
# plain at Delagoa Bay
MARSH_BOXES = [(32.20, 32.95, -28.50, -26.85, 0.20), (32.40, 32.95, -25.70, -25.00, 0.25), (32.40, 32.95, -26.60, -25.95, 0.15)]
# the Knysna and Tsitsikamma forests on the coast of the southern Cape, the coast belt of Natal and Zululand, the Lowveld
FORESTS = [(22.4, 24.3, -34.2, -33.6, 0.55), (29.8, 32.9, -31.3, -26.8, 0.30), (30.6, 32.3, -26.0, -22.1, 0.40)]
def boxval(boxes, lo, la, default=None):
    for lo0, lo1, la0, la1, v in boxes:
        if lo0 <= lo <= lo1 and la0 <= la <= la1: return v
    return default
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if not is_land[y, x]:
            shallow = is_lake[y, x] or shore_dist[y, x] <= 1 or (depth[y, x] > -150 and shore_dist[y, x] <= 3)
            terrain[y, x] = COAST if shallow else OCEAN
            continue
        rl, mn, mx = relief[y, x], emean[y, x], emax[y, x]
        if rl >= MOUNTAIN_RELIEF or (mx >= HIGH_CREST and rl >= HIGH_RELIEF): elev[y, x] = 2
        elif rl >= HILL_RELIEF: elev[y, x] = 1
        comp = clim[y][x]; tot = sum(comp.values()) or 1
        def frac(pred): return sum(v for k, v in comp.items() if pred(k)) / tot
        fA = frac(lambda k: k.startswith('A')); fCw = frac(lambda k: k.startswith('Cw')); fCf = frac(lambda k: k.startswith('Cf'))
        fCs = frac(lambda k: k.startswith('Cs')); fBS = frac(lambda k: k.startswith('BS')); fBW = frac(lambda k: k.startswith('BW'))
        fE = frac(lambda k: k.startswith('E'))
        # the grass of the highveld and Natal, the winter-rain Cape on plains, the Karoo, Namaqualand and the Kalahari desert and plains
        wts = {GRASS: fA * 0.55 + fCw * 0.80 + fCf * 0.75 + fCs * 0.35 + fBS * 0.15, PLAINS: fA * 0.45 + fCw * 0.20 + fCf * 0.25 + fCs * 0.65 + fBS * 0.70 + fBW * 0.35,
               DESERT: fBW * 0.65 + fBS * 0.15, TUNDRA: fE}
        r = rnd(x, y, 'terr'); sw = sum(wts.values()) or 1; acc = 0; t = GRASS
        for k, v in wts.items():
            acc += v / sw
            if r < acc: t = k; break
        if mn >= 2500: t = TUNDRA   # the high Maloti of Basutoland
        terrain[y, x] = t
        if elev[y, x] == 2:
            if t == DESERT: terrain[y, x] = PLAINS
            continue
        # the bushveld of the northern Transvaal and Bechuanaland and the thorn of the eastern Cape valleys; the highveld and the Karoo bare
        hill = elev[y, x] == 1
        pf = fA * 0.35 + fBS * 0.10 + fCw * (0.03 if mn >= 1300 else 0.30) + fCf * 0.12 + fCs * 0.06 + (0.06 if hill and mn < 1300 else 0)
        fb = boxval(FORESTS, lo, la)
        if fb is not None: pf = max(pf, fb)
        if t in (DESERT, TUNDRA): pf = 0
        pm = boxval(MARSH_BOXES, lo, la, 0) if not hill and t != DESERT else 0
        r2 = rnd(x, y, 'feat')
        if r2 < pm: feature[y, x] = MARSH; terrain[y, x] = GRASS              # marsh stands on grassland only
        elif r2 < pm + pf: feature[y, x] = FOREST

# ============================================================== rivers
# Every Natural Earth river in the box (the Orange through the Gariep and Vanderkloof dams, the Vaal through the Vaal Dam and Bloemhof,
# the Limpopo, Caledon, Tugela, Molopo, Marico, Great Kei, Pongola, Maputo and the rest), with the rivers it leaves out drawn here from
# waypoints, source to mouth
HAND_RIVERS = {
    'Modder': [(26.95, -29.35), (26.60, -29.15), (26.20, -29.02), (25.80, -29.00), (25.40, -28.95), (25.10, -29.00), (24.80, -29.03), (24.63, -29.05)],
    'Riet': [(25.95, -29.75), (25.55, -29.60), (25.20, -29.40), (24.90, -29.25), (24.63, -29.05), (24.30, -29.05), (23.95, -29.05), (23.72, -29.08)],
    'Great Fish': [(24.95, -31.45), (25.25, -31.80), (25.62, -32.17), (25.75, -32.50), (25.80, -32.75), (26.05, -33.05), (26.50, -33.20),
                   (26.85, -33.35), (27.13, -33.49)],
    'Komati - Incomati': [(29.95, -26.20), (30.40, -26.05), (30.85, -26.00), (31.20, -25.85), (31.55, -25.55), (31.95, -25.43), (32.30, -25.20),
                          (32.62, -25.05), (32.70, -25.40), (32.80, -25.65), (32.88, -25.78)],
    'Crocodile (Kaap)': [(30.10, -25.40), (30.60, -25.45), (30.97, -25.47), (31.33, -25.53), (31.95, -25.43)],
    'Olifants': [(29.25, -26.00), (29.35, -25.30), (29.45, -24.90), (29.85, -24.40), (30.40, -24.20), (31.00, -24.05), (31.50, -23.95),
                 (32.10, -23.90), (32.55, -24.10)],
    'Crocodile (Limpopo)': [(27.85, -25.95), (27.65, -25.60), (27.30, -25.00), (27.05, -24.55), (26.96, -24.20)],
    'Buffalo': [(29.90, -27.40), (29.95, -27.75), (30.25, -28.00), (30.45, -28.25), (30.53, -28.36), (30.62, -28.62), (30.65, -28.72)],
    'Klip': [(29.55, -28.00), (29.70, -28.35), (29.78, -28.56), (29.85, -28.72)],
    'Sundays': [(24.54, -32.25), (24.80, -32.70), (25.05, -33.10), (25.40, -33.45), (25.72, -33.72)],
    'Breede': [(19.30, -33.30), (19.45, -33.65), (19.88, -33.80), (20.45, -34.03), (20.85, -34.40)],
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
# flood plains on the desert banks of the Orange alone: the Molopo, the Auob and the Karoo rivers are dry beds most of the year
orange = np.zeros((H, W), np.uint8)
trace_rivers(geo, [(nm, line) for nm, line in river_feats if nm.startswith('Orange')], etopo_at, is_land, orange)
on_orange = river_test(geo, orange)
for y in range(H):
    for x in range(W):
        if is_land[y, x] and terrain[y, x] == DESERT and elev[y, x] == 0 and feature[y, x] == NONE and on_orange(x, y): feature[y, x] = FLOOD

# The rivers cut the ranges: a mountain hex on a river is a hill, so the Senqu (Orange) valley through the Maloti of Basutoland, the
# Tugela, the Gamka through the Swartberg, the Olifants and the Crocodile down the Transvaal escarpment stay passable along their banks.
opened = 0
for y in range(H):
    for x in range(W):
        if is_land[y, x] and elev[y, x] == 2 and has_river(x, y):
            elev[y, x] = 1; opened += 1
            if terrain[y, x] == TUNDRA: terrain[y, x] = GRASS
print(f'  valleys: {opened} mountain hexes on rivers made hills')

# ============================================================== passes
# The roads and railways of 1899 cross the Drakensberg, the Great Escarpment and the Cape fold ranges; their mountain hexes are kept as
# hills: the Cape Town line by the Hex River pass to the Karoo, Beaufort West, De Aar, Kimberley and Mafeking; the Midland line from Port
# Elizabeth by Cradock and Naauwpoort to Colesberg, Bloemfontein and the Rand; the East London line by Queenstown and Stormberg to Bethulie; the
# Natal line from Durban by Pietermaritzburg, Colenso and Ladysmith over Laing's Nek to Standerton and Johannesburg; the Free State line
# from Ladysmith over Van Reenen's Pass to Harrismith; the Delagoa Bay line from Pretoria by Machadodorp and Waterval Boven down the Elands
# valley to Komatipoort and Lourenco Marques; Port Elizabeth to Grahamstown; George over the Outeniqua to Oudtshoorn and on through
# Meiringspoort to the Great Karoo.
PLACES = {
    'Cape Town': (18.42, -33.92), 'Worcester': (19.45, -33.65), 'De Doorns': (19.67, -33.48), 'Touws River': (20.03, -33.34),
    'Laingsburg': (20.86, -33.20), 'Beaufort West': (22.58, -32.35), 'Victoria West': (23.12, -31.40), 'De Aar': (24.01, -30.65),
    'Kimberley': (24.77, -28.74), 'Vryburg': (24.73, -26.96), 'Mafeking': (25.60, -25.85), 'Port Elizabeth': (25.60, -33.96),
    'Cradock': (25.62, -32.17), 'Naauwpoort': (24.95, -31.19), 'Colesberg': (25.10, -30.72), 'Bloemfontein': (26.21, -29.12),
    'East London': (27.90, -33.02), 'Queenstown': (26.87, -31.90), 'Stormberg': (26.30, -31.30), 'Bethulie': (25.97, -30.50),
    'Durban': (31.03, -29.86), 'Pietermaritzburg': (30.38, -29.60), 'Estcourt': (29.87, -29.00), 'Colenso': (29.82, -28.74),
    'Ladysmith': (29.78, -28.56), 'Newcastle': (29.93, -27.76), "Laing's Nek": (29.87, -27.45), 'Standerton': (29.24, -26.95),
    'Johannesburg': (28.04, -26.20), 'Pretoria': (28.19, -25.75), "Van Reenen's Pass": (29.38, -28.37), 'Harrismith': (29.13, -28.27),
    'Middelburg': (29.46, -25.77), 'Machadodorp': (30.25, -25.67), 'Waterval Boven': (30.33, -25.65), 'Nelspruit': (30.97, -25.47),
    'Komatipoort': (31.95, -25.43), 'Lourenco Marques': (32.57, -25.97), 'Grahamstown': (26.53, -33.31), 'George': (22.46, -33.96),
    'Oudtshoorn': (22.20, -33.59), 'Kroonstad': (27.23, -27.65),
}
PASSES = {
    'Hex River line': ['Cape Town', (19.00, -33.64), (19.20, -33.41), 'Worcester', 'De Doorns', 'Touws River', 'Laingsburg', 'Beaufort West', 'Victoria West', 'De Aar',
                       'Kimberley', 'Vryburg', 'Mafeking'],
    'Midland line': ['Port Elizabeth', (25.40, -33.40), 'Cradock', 'Naauwpoort', 'Colesberg', 'Bloemfontein', 'Kroonstad', 'Johannesburg', 'Pretoria'],
    'East London line': ['East London', 'Queenstown', 'Stormberg', 'Bethulie', 'Bloemfontein'],
    'Natal line': ['Durban', 'Pietermaritzburg', 'Estcourt', 'Colenso', 'Ladysmith', 'Newcastle', "Laing's Nek", 'Standerton', 'Johannesburg'],
    "Van Reenen's Pass": ['Ladysmith', "Van Reenen's Pass", 'Harrismith'],
    'Delagoa Bay line': ['Pretoria', 'Middelburg', 'Machadodorp', 'Waterval Boven', 'Nelspruit', 'Komatipoort', 'Lourenco Marques'],
    'Grahamstown road': ['Port Elizabeth', 'Grahamstown'],
    'Outeniqua road': ['George', 'Oudtshoorn'],
    'Meiringspoort': ['Oudtshoorn', (22.55, -33.40), (22.53, -33.28)],
}
def ll_of(p): return PLACES[p] if isinstance(p, str) else p
def hex_path(a, b):
    """The straight hex line from a to b."""
    (x0, y0), (x1, y1) = center(*a), center(*b); n = max(1, int(np.hypot(x1 - x0, y1 - y0) / (0.25 * HW))); out = []
    for i in range(n + 1):
        h = geo.grid.hex_at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
        if h and (not out or out[-1] != h): out.append(h)
    return out
PASS_TILES = set(); pass_cut = 0
for nm, pts in PASSES.items():
    hs = [hex_ll(*ll_of(p)) for p in pts]
    for a, b in zip(hs, hs[1:]):
        for x, y in hex_path(a, b):
            PASS_TILES.add((x, y))
            if is_land[y, x] and elev[y, x] == 2:
                elev[y, x] = 1; pass_cut += 1
                if terrain[y, x] == TUNDRA: terrain[y, x] = GRASS
print(f'  passes: {len(PASSES)} roads kept open, {sum(1 for t in PASS_TILES if is_land[t[1], t[0]])} hexes, {pass_cut} mountain hexes made hills')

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
    if end is None: break   # an island
    n = 0
    while end in prev:
        if elev[end[1], end[0]] == 2:
            elev[end[1], end[0]] = 1; n += 1
            if terrain[end[1], end[0]] == TUNDRA: terrain[end[1], end[0]] = GRASS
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

# ============================================================== write map
# Terrain only: no players, units or cities (the form of the stock maps without scenario data, Earth_Duel.Civ5Map: empty unit and city
# tables, one empty plot record per tile).
empty = np.full((H, W), NONE, np.uint8)
write_map(OUT_MAP, width=W, height=H, players=0, city_states=0, name=MOD_NAME, world_size='WORLDSIZE_HUGE', speed='GAMESPEED_STANDARD', year=1899,
          description=('11 October 1899: South Africa at ~%d km per hex, from the Cape to the Limpopo and from the Orange mouth to Delagoa Bay, '
                       'with Basutoland, Swaziland, Mafeking and Lourenco Marques. One turn is one week.' % int(round(HW))),
          terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
          tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
          improvements=[], units=[], techs=[], policies=[], buildings=[], promotions=[], unit_data=b'', city_data=b'',
          victories=['VICTORY_DOMINATION'], options=[], scenario=plot_records(W, H, {}, {}, empty, empty, empty))
m = read_map(OUT_MAP); assert (m['width'], m['height'], m['players']) == (W, H, 0) and len(m['scenario']) == W * H * 8
print('wrote', OUT_MAP, os.path.getsize(OUT_MAP), 'bytes')
land_n = int(is_land.sum())
print(f'grid {W}x{H}, {HW:.1f} km per hex; land {land_n} ({land_n/(W*H):.1%}) lake {int(is_lake.sum())} mountains {int((elev==2).sum())} '
      f'hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} marsh {int((feature==MARSH).sum())} flood {int((feature==FLOOD).sum())} '
      f'desert {int((terrain==DESERT).sum())} tundra {int(((terrain==TUNDRA)&is_land).sum())} grass {int(((terrain==GRASS)&is_land).sum())} '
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
        if feature[y, x] == MARSH: col = (80, 150, 130)
        if feature[y, x] == FLOOD: col = (150, 190, 90)
        d.polygon(pcorners(x, y), fill=col)
        cx, cy = pcenter(x, y)
        if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
        elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(100, 70, 40))
draw_rivers(preview, river)
img.save(OUT_PNG); print('wrote', OUT_PNG, img.size)
