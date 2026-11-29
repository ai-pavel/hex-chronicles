#!/usr/bin/env python3
"""Greenland 1250: Civilization V (Brave New World) scenario of Greenland when the Thule people, the ancestors of the Inuit, had crossed
Smith Sound from Ellesmere Island and spread along its coasts at the expense of the Late Dorset. A sandbox from 1250 to 1721
(Hans Egede lands); one turn = two years.

Four Thule peoples on donor civilizations, each with a founded capital and Settlers: Avanersuaq (Shoshone), Disko Bay (Polynesia),
the West Coast (Inca), the South-East (Carthage); three city-states: the Late Dorset (Tuniit) of Inglefield Land and of the
north-east, the Inuit of Scoresby Sund. Nobody has met anybody and nothing of the map is revealed. Ancient era, research capped at
its end without Bronze Working; pantheons only; five waves of the Little Ice Age (ui/Greenland1250_Climate.lua, data written here).
Two scenarios in the mod (tools/unbound.py): the historical one and "Greenland 1250: Unbound" with no historical limit and no turn
limit; each has its own map file, the same map with its own header (the historical one on a Small world without religion slots), and
the map carries coal, oil, aluminium and uranium off the inland ice, hidden in the historical scenario.

Region: all of Greenland, from Cape Farewell (59.8 N) to Peary Land (83.6 N) and from Smith Sound to Northeast Greenland (11 W), with the
east shore of Ellesmere Island across Nares Strait. 57 hexes wide (about 27.5 km per hex, 114 rows: the north-south span sets the scale).
The inland ice is a wall of snow mountains; the ice-free strip of the coast and the fjords is tundra and snow; drift ice lies on the
Arctic Ocean, the north of Nares Strait, the middle of Baffin Bay and along the east coast.
Data: Natural Earth 10m (land, lakes), NOAA ETOPO 2022 relief (bedrock under the ice), Koppen-Geiger climate (EF, the ice cap class, marks
the inland ice).
"""
import heapq, json, os, shutil, struct, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, hexdist, rnd  # noqa: E402
from civ5map import bitset, cfix, md5, pow2, read_map, relbits, team_records, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples,  # noqa: E402
                          NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN,
                          ICE, MARSH, RID, mountain_passes, unit_records, leader_art)
from island_map import place_huts, plot_records  # noqa: E402
import unbound  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
CACHE = os.environ.get('HEX_CACHE', os.path.join(DATA, 'cache'))                    # hex sampling cache
MOD_NAME = 'Greenland 1250'
OUT_DIR = os.path.join(HERE, 'mod', 'Greenland 1250 (v 2)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'Greenland1250.Civ5Map'); OUT_MAP_UNBOUND = os.path.join(OUT_DIR, 'Greenland1250_Unbound.Civ5Map')
OUT_PNG = os.path.join(HERE, 'Greenland1250_preview.png')
# ETOPO 2022 export of 95 W-10 E, 58.4-84.5 N at 0.03 deg (3500 x 870): the fan of meridians over the map's corners reaches 91 W
# (Ellesmere) and 4 E (the Greenland Sea) in the far north
ETOPO = (f'{DATA}/etopo_gl.tif', -95.0, 84.5, 0.03, 3500, 870)

# ============================================================== projection / grid (Albers equal-area conic, polar setting)
# Standard parallels 64 and 80 N: at these latitudes the cone is nearly flat (n = 0.95), so the projection is all but azimuthal about the
# pole and keeps Greenland's shape: the scale is within 1% from 60 to 81 N and 3.6% too large at 83.7 N. The central meridian 40 W runs
# down the island's long axis. The box is not a lon/lat window of the map but sets its frame: the grid covers the projected rectangle
# around the box, and with the meridians fanning out from the pole that rectangle reaches from Cape Farewell (its south edge is 59.5 N on
# 40 W) to 83.7 N and from Smith Sound and the Ellesmere shore (78 W at 78.7 N, 91 W in the north-west corner) to the open sea off
# Scoresby Sund and Northeast Greenland (19 W at 70 N, 2 E in the north-east corner).
geo = AlbersMap(lon0=-40.0, lats=(64.0, 80.0), lat_origin=72.0, box=(-54.0, -26.2, 59.5, 83.7), width=57, margin=(45, 6))
W, H, HW = geo.W, geo.H, geo.HW
assert W <= 160 and H <= 114, (W, H)   # the largest maps tested in the game
proj, hex_ll, lonlat, find_tile = geo.proj, geo.hex_ll, geo.lonlat, geo.find_tile
center, neighbors = geo.grid.center, geo.grid.neighbors

# ============================================================== rasters
print('rasterizing land / lakes...')
LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
LAKES = geo.rasterize(json.load(open(f'{DATA}/ne_10m_lakes.geojson'))['features'], lambda f: 255) > 127
FACT = np.zeros(LAND.shape, np.uint8)

print('loading ETOPO / Koppen...')
etopo_at = etopo_sampler(*ETOPO)
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', (-95.0, 10.0, 58.4, 84.5), (1, 1))
landfrac, lakefrac, emean, emax, relief, depth, fact, clim = hex_samples(geo, os.path.join(CACHE, f'greenland1250_sample_{W}x{H}.pkl'), 'G1250_NOCACHE',
                                                                          LAND, FACT, etopo_at, kop_at, LAKES)
fEF = np.array([[clim[y][x].get('EF', 0) / (sum(clim[y][x].values()) or 1) for x in range(W)] for y in range(H)])

# ============================================================== land and water
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
is_lake = lakefrac >= 0.5
is_land = (landfrac >= 0.45) & ~is_lake

# Iceland's north-west peninsula reaches into the south-east corner of the frame: it is left out (sea).
ICELAND = (-25.5, -12.0, 63.0, 67.0)
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if ICELAND[0] <= lo <= ICELAND[1] and ICELAND[2] <= la <= ICELAND[3]: is_land[y, x] = False
# Fjords and sounds narrower than a hex, opened by hand where they shape the coast: the Ilulissat icefjord off Disko Bay (water choked
# with icebergs), the Vaigat strait between Disko Island and the Nuussuaq peninsula and the inner basin of Scoresby Sund (Hall Bredning).
# Each is a line through the water, all of whose hexes become sea.
OPEN_WATER = {'Ilulissat icefjord': [(-50.4, 69.15)], 'Vaigat': [(-54.9, 70.45), (-54.0, 70.38), (-53.0, 70.25), (-52.3, 70.08), (-51.9, 69.95)],
              'Scoresby Sund': [(-24.2, 70.45), (-25.8, 70.75), (-27.0, 71.0)]}
def hex_path(a, b):
    """The straight hex line from hex a to hex b."""
    (x0, y0), (x1, y1) = center(*a), center(*b); n = max(1, int(np.hypot(x1 - x0, y1 - y0) / (0.25 * HW))); out = []
    for i in range(n + 1):
        h = geo.grid.hex_at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
        if h and (not out or out[-1] != h): out.append(h)
    return out
ICEFJORD = set()
for nm, pts in OPEN_WATER.items():
    hs = [hex_ll(lo, la) for lo, la in pts]
    for a, b in zip(hs, hs[1:] or hs):
        for x, y in hex_path(a, b):
            is_land[y, x] = False
            if nm == 'Ilulissat icefjord': ICEFJORD.add((x, y))

def ring_dist(src):
    """Hex distance of every tile to the nearest tile of the boolean array src."""
    dist = np.full((H, W), 99, int); q = deque()
    for y in range(H):
        for x in range(W):
            if src[y, x]: dist[y, x] = 0; q.append((x, y))
    while q:
        u = q.popleft()
        for a, b in neighbors(*u):
            if dist[b, a] > dist[u[1], u[0]] + 1: dist[b, a] = dist[u[1], u[0]] + 1; q.append((a, b))
    return dist
shore_dist = ring_dist(is_land)
sea_dist = ring_dist(~is_land)   # 1 on the coast

# ============================================================== terrain classification
# The inland ice: the hexes Koppen-Geiger classes as ice cap (EF) on the larger part, away from the sea. It is a wall of snow mountains:
# impassable, as the ice sheet was to the hunters of 1250. A coastal hex never belongs to it: where the ice reaches the sea (Melville Bay,
# the glacier fronts of the south-east) the shore stays passable, mostly snow, as the sledge route along the ice foot was. The ice caps of
# Ellesmere Island are inland ice too.
# The half-degree climate grid is too coarse for the narrow lands of the far north: north of 81.9 N (Peary Land, Johannes V. Jensen
# Land and the peninsulas of Wulff, Warming and Nyeboe Land between the northern fjords) the land is ice-free polar desert but for the
# Hans Tausen ice cap in the middle of Peary Land.
ICE_SHEET = 0.5
NORTH_FREE = (-62.0, -15.0, 81.9)
HANS_TAUSEN = (-37.0, -29.5, 82.45, 83.0)
is_sheet = is_land & (fEF >= ICE_SHEET) & (sea_dist >= 2)
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if NORTH_FREE[0] <= lo <= NORTH_FREE[1] and la >= NORTH_FREE[2]:
            is_sheet[y, x] = is_land[y, x] and HANS_TAUSEN[0] <= lo <= HANS_TAUSEN[1] and HANS_TAUSEN[2] <= la <= HANS_TAUSEN[3] and sea_dist[y, x] >= 2
# ice-free land: tundra, snow where the ice cap class still holds a part of the hex and on the polar desert of the far north; hills on
# relief of the bedrock, mountains on the high ranges (the Watkins and Stauning Alps, the Schweizerland peaks) off the shore
MOUNTAIN_RELIEF, HILL_RELIEF = 1400, 750
SCORESBY = (-30.0, -22.0, 69.9, 72.0)   # Scoresby Sund: shallow-water (coast) basin, open in the summer
# the inner fjords of the far south-west (Tunulliarfik, Igaliku, Qorlortoq): sheltered, grassy at the fjord heads, with fen
SOUTHWEST = (-48.5, -44.5, 60.4, 61.6)
for y in range(H):
    for x in range(W):
        lo, la = lonlat(x, y)
        if not is_land[y, x]:
            in_sound = SCORESBY[0] <= lo <= SCORESBY[1] and SCORESBY[2] <= la <= SCORESBY[3]
            shallow = is_lake[y, x] or shore_dist[y, x] <= 1 or ((depth[y, x] > -200 or in_sound) and shore_dist[y, x] <= 2)
            terrain[y, x] = COAST if shallow else OCEAN
            continue
        if is_sheet[y, x]: terrain[y, x] = SNOW; elev[y, x] = 2; continue
        rl = relief[y, x]
        if rl >= MOUNTAIN_RELIEF and sea_dist[y, x] >= 2: elev[y, x] = 2
        elif rl >= HILL_RELIEF: elev[y, x] = 1
        psnow = (0.05 if la < 66 else 0.12) + 0.6 * fEF[y, x]
        if la >= 80.5: psnow += 0.25
        if NORTH_FREE[0] <= lo <= NORTH_FREE[1] and la >= NORTH_FREE[2]: psnow = 0.4
        terrain[y, x] = SNOW if rnd(x, y, 'snow') < psnow else TUNDRA
        if SOUTHWEST[0] <= lo <= SOUTHWEST[1] and SOUTHWEST[2] <= la <= SOUTHWEST[3] and elev[y, x] == 0 and fEF[y, x] < 0.2:
            r = rnd(x, y, 'sw')
            if r < 0.25: terrain[y, x] = GRASS; feature[y, x] = MARSH   # marsh stands on grassland only
            elif r < 0.45: terrain[y, x] = GRASS
            else: terrain[y, x] = TUNDRA

# ============================================================== the coast stays one country
# Every pocket of open (not mountain) land on a landmass is joined to the largest open land of that landmass along the cheapest way
# through the mountains of the ice-free ranges (they become hills); the inland ice is not cut. A pocket that can only be reached across the
# inland ice (a nunatak) becomes inland ice.
def open_land():
    comp = {}; sizes = []
    for y0 in range(H):
        for x0 in range(W):
            if is_land[y0, x0] and elev[y0, x0] != 2 and (x0, y0) not in comp:
                k = len(sizes); comp[(x0, y0)] = k; q = deque([(x0, y0)]); n = 0
                while q:
                    u = q.popleft(); n += 1
                    for v in neighbors(*u):
                        if v not in comp and is_land[v[1], v[0]] and elev[v[1], v[0]] != 2: comp[v] = k; q.append(v)
                sizes.append(n)
    return comp, sizes
def landmass_of(t):
    seen = {t}; q = deque([t])
    while q:
        for v in neighbors(*q.popleft()):
            if v not in seen and is_land[v[1], v[0]]: seen.add(v); q.append(v)
    return seen
passes = nunataks = 0
while True:
    comp, sizes = open_land(); done = set(); job = None
    for t in sorted(comp, key=lambda t: (sizes[comp[t]], t)):
        if t in done: continue
        mass = landmass_of(t); done |= mass
        ks = {comp[u] for u in mass if u in comp}
        if len(ks) > 1:
            biggest = max(ks, key=lambda k: (sizes[k], -k))
            job = (sorted(u for u in mass if u in comp and comp[u] != biggest)[0], biggest); break
    if job is None: break
    start, biggest = job
    src = [u for u in comp if comp[u] == comp[start]]
    dist = {u: 0 for u in src}; prev = {}; pq = [(0, u) for u in src]; heapq.heapify(pq); end = None
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]: continue
        if comp.get(u) == biggest: end = u; break
        for v in neighbors(*u):
            if not is_land[v[1], v[0]] or is_sheet[v[1], v[0]]: continue
            nd = d + (1 if elev[v[1], v[0]] == 2 else 0)
            if nd < dist.get(v, 1 << 30): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    if end is None:
        for x, y in src: is_sheet[y, x] = True; elev[y, x] = 2; terrain[y, x] = SNOW; feature[y, x] = NONE
        nunataks += len(src); continue
    while end in prev:
        if elev[end[1], end[0]] == 2: elev[end[1], end[0]] = 1; passes += 1
        end = prev[end]
print(f'  {passes} mountain hexes of the ice-free ranges made hills to join the coast; {nunataks} hexes of nunataks made inland ice')

# ============================================================== trails over the inland ice
# Three narrow trails cross the inland ice as flat snow, one hex wide, with no roads: a long, slow way to fall on a neighbour from
# behind. The south one follows Nansen's crossing of 1888 (the east coast near Ammassalik to the Nuuk fjord), the only crossing on
# record; the centre one joins Disko Bay to Scoresby Sund, the north one Avanersuaq to the north-east. The trail hexes stay inland ice
# for everything else (no city, resource, ruin or climate change on them).
TRAILS = {
    'south (Nansen)': [(-38.5, 65.4), (-44.0, 64.8), (-48.5, 64.4), (-50.5, 64.2)],
    'centre': [(-49.8, 69.4), (-42.0, 70.6), (-34.0, 71.0), (-28.0, 71.2)],
    'north': [(-66.0, 77.3), (-55.0, 79.0), (-40.0, 80.3), (-27.0, 80.5), (-22.0, 79.5)],
}
TRAIL = set()
for nm, pts in TRAILS.items():
    hs = [hex_ll(lo, la) for lo, la in pts]; n = 0
    for a, b in zip(hs, hs[1:]):
        for x, y in hex_path(a, b):
            if is_land[y, x] and is_sheet[y, x] and (x, y) not in TRAIL:
                TRAIL.add((x, y)); elev[y, x] = 0; terrain[y, x] = SNOW; feature[y, x] = NONE; n += 1
    print(f'  trail over the inland ice, {nm}: {n} hexes')

# ============================================================== sea ice
# FEATURE_ICE is impassable. The perennial pack of the Arctic Ocean and the Lincoln Sea north of 81.5 N, the ice of Kane Basin and the
# channels north of it (the North Water polynya below 78.6 N stays open: the crossing of Smith Sound), the middle pack of Baffin Bay
# (offshore, 72-76 N) and the drift ice of the East Greenland Current from the Arctic Ocean round Cape Farewell, a belt out from the east
# coast. The water next to the shore stays open everywhere for boats and the umiak routes; the west coast south of Disko Bay is open sea.
def sea_ice(x, y):
    lo, la = lonlat(x, y); d = shore_dist[y, x]
    if d <= 1: return False
    if la >= 81.5: return True
    if la >= 78.6 and lo < -55: return True                                  # Kane Basin, Kennedy and Robeson channels
    if 72.0 + rnd(x, y, 'pack-s') <= la <= 75.0 + rnd(x, y, 'pack-n') and lo < -56: return d >= 4 or (d == 3 and rnd(x, y, 'baffin') < 0.5)
    if SCORESBY[0] <= lo <= SCORESBY[1] and SCORESBY[2] <= la <= SCORESBY[3]: return False
    if lo > -44 and la >= 60.5 or (la < 60.5 and lo > -43.5):                  # east of the ice divide: the East Greenland Current
        width = 6 if la >= 70 else 4 if la >= 65 else 3
        return d <= width or (d == width + 1 and rnd(x, y, 'drift') < 0.5)
    return False
for y in range(H):
    for x in range(W):
        if not is_land[y, x] and not is_lake[y, x] and sea_ice(x, y): feature[y, x] = ICE
for x, y in ICEFJORD: feature[y, x] = ICE; terrain[y, x] = COAST

# ============================================================== checks
# the landmarks must be where they are: land on Disko Island, Cape York, Inglefield Land, Peary Land, the Ellesmere shore at Cape Sabine;
# water in Disko Bay, Scoresby Sund and Smith Sound, which no ice closes
LANDMARKS = {'Disko Island': ((-53.5, 69.8), True), 'Cape York': ((-66.5, 76.1), True), 'Inglefield Land': ((-68.0, 78.6), True),
             'Peary Land': ((-25.0, 82.9), True), 'Cape Sabine (Ellesmere)': ((-74.8, 78.7), True), 'Ammassalik': ((-37.6, 65.65), True),
             'Bronlund Fjord (Peary Land)': ((-30.5, 82.25), True), 'Disko Bay': ((-52.0, 69.0), False),
             'Scoresby Sund': ((-23.5, 70.3), False), 'Smith Sound': ((-73.3, 78.25), False)}
for nm, ((lo, la), land) in LANDMARKS.items():
    t = find_tile(lo, la, lambda x, y: is_land[y, x] == land and (not land or elev[y, x] != 2) and (land or feature[y, x] != ICE), 1)
    assert t is not None, nm
print('  landmarks in place:', ', '.join(LANDMARKS))
assert hex_ll(-53.5, 69.8) not in landmass_of(hex_ll(-46.0, 70.0)), 'Disko Island is joined to the mainland'
coast_land = is_land & (sea_dist == 1)
assert not (coast_land & (elev == 2)).any()

# ============================================================== scenario: four Thule sides, three city-states
# Slot order = the load screen's order. Each side starts with a founded capital (population 2, Palace), a Warrior in it with a
# Settler, a scout (Avanersuaq: its dog sledge) and a Worker on a land hex next to it, and Avanersuaq and the South-East, the two
# harsh coasts, a second Settler on another hex. The capitals stand at the historical centres of the Thule groups.
PREFIX = 'GL1250'; MOD_ID = '3f8a2d61-1250-4e7b-b5c9-6d0e1a4c9f27'
PLAYERS = [
    dict(key='AVANERSUAQ', civ='CIVILIZATION_SHOSHONE', leader='Aqqaluk', name='Avanersuaq', capital=('Uummannaq', -68.80, 76.55), settlers=2, scout='GL1250_QIMUSSEQ'),
    dict(key='DISKO', civ='CIVILIZATION_POLYNESIA', leader='Malik', name='Disko Bay', capital=('Sermermiut', -51.10, 69.20), settlers=1, scout='SCOUT'),
    dict(key='WEST', civ='CIVILIZATION_INCA', leader='Nukappiaq', name='The West Coast', capital=('Nuuk', -51.72, 64.18), settlers=1, scout='SCOUT'),
    dict(key='SOUTHEAST', civ='CIVILIZATION_CARTHAGE', leader='Kunuk', name='The South-East', capital=('Ammassalik', -37.60, 65.62), settlers=2, scout='SCOUT'),
]
DONOR_LEADER = {'AVANERSUAQ': 'LEADER_POCATELLO', 'DISKO': 'LEADER_KAMEHAMEHA', 'WEST': 'LEADER_PACHACUTI', 'SOUTHEAST': 'LEADER_DIDO'}
# the Late Dorset (Tuniit in Inuit tradition) of Inglefield Land, on the Thule route from Ellesmere, and of the north-east coast;
# the Inuit of Scoresby Sund
CITY_STATES = [('INGLEFIELD', 'MINOR_TRAIT_CULTURED', ('Inuarfissuaq', -70.5, 78.7)), ('NORTHEAST', 'MINOR_TRAIT_MILITARISTIC', ('Tuniit', -19.5, 76.8)),
               ('SCORESBY', 'MINOR_TRAIT_MARITIME', ('Ittoqqortoormiit', -21.97, 70.48))]
CITY_STATES = [(k, f'MINOR_CIV_{PREFIX}_{k}', trait, site) for k, trait, site in CITY_STATES]
NP, NCS = len(PLAYERS), len(CITY_STATES)
MIN_CITY_DIST = 4   # tools/city_spacing.py: at least 4 hexes between any two cities

def open_water(x, y): return not is_land[y, x] and feature[y, x] != ICE and wonder[y, x] == NONE
def coastal(x, y): return any(open_water(a, b) for a, b in neighbors(x, y))

# ---- natural wonders: the Ilulissat icefjord (the Great Barrier Reef, the one water wonder) on the icefjord hex, the hot springs
# of Uunartoq island (Old Faithful) on the nearest open land
WID = {w.split('_', 1)[1]: i for i, w in enumerate(WONDERS)}
wonder_tiles = {}
(ix, iy), = ICEFJORD
wonder[iy, ix] = WID['REEF']; feature[iy, ix] = NONE; terrain[iy, ix] = COAST; wonder_tiles['Ilulissat Icefjord'] = (ix, iy)
t = find_tile(-45.33, 60.52, lambda x, y: is_land[y, x] and not is_sheet[y, x] and elev[y, x] < 2, 3)
wonder[t[1], t[0]] = WID['GEYSER']; feature[t[1], t[0]] = NONE; terrain[t[1], t[0]] = TUNDRA; elev[t[1], t[0]] = 0; wonder_tiles['Uunartoq'] = t

# ---- cities: the nearest open, coastal land hex to the real site, at least MIN_CITY_DIST hexes from every other city
cities = []   # (name, owner, (x, y), population)
def place_city(name, lon, lat):
    taken = [c[2] for c in cities]
    def ok(x, y, need_coast):
        if not is_land[y, x] or is_sheet[y, x] or elev[y, x] == 2 or wonder[y, x] != NONE: return False
        if any(hexdist((x, y), u) < MIN_CITY_DIST for u in taken): return False
        return coastal(x, y) or not need_coast
    for need_coast, radius in ((True, 2), (True, 4), (False, 4)):
        t = find_tile(lon, lat, lambda x, y: ok(x, y, need_coast), radius)
        if t: return t
    raise SystemExit('no tile for ' + name)
for i, p in enumerate(PLAYERS):
    name, lo, la = p['capital']; cities.append((name, i, place_city(name, lo, la), 2))
for i, (key, mtype, trait, (name, lo, la)) in enumerate(CITY_STATES): cities.append((name, 32 + i, place_city(name, lo, la), 2))
city_at = {c[2]: k for k, c in enumerate(cities)}
capitals = [c[2] for c in cities if c[1] < 32]; cs_tiles = [c[2] for c in cities if c[1] >= 32]
for name, pl, (x, y), pop in cities:
    feature[y, x] = NONE
    if terrain[y, x] == SNOW: terrain[y, x] = TUNDRA
assert all(coastal(*t) for t in capitals), 'a capital without open sea next to it'
# every city reaches the open land of its landmass without crossing mountains; a pass would have to cut the inland ice, which must
# stay closed, so none may be dug
passes = mountain_passes(geo, is_land, elev, [(c[0], c[2]) for c in cities])
assert not passes, f'mountain passes needed: {passes}'
owner = np.full((H, W), NONE, np.uint8)
def ring(t, r): return [(x, y) for y in range(max(0, t[1] - r - 1), min(H, t[1] + r + 2)) for x in range(max(0, t[0] - r - 1), min(W, t[0] + r + 2)) if hexdist(t, (x, y)) == r]
for r in (0, 1, 2):   # the ring next to each city first; Avanersuaq (the Great Expanse of its donor) also holds the second ring
    for name, pl, t, pop in cities:
        if r == 2 and pl != 0: continue
        for x, y in ring(t, r):
            if owner[y, x] == NONE and not is_sheet[y, x]: owner[y, x] = pl
print('  capitals:', {p['key']: t for p, t in zip(PLAYERS, capitals)}, 'city-states:', {c[0]: c[2] for c in cities if c[1] >= 32})

# ============================================================== resources
# Renamed stock resources (text/build_text.py): Crab = seals, Pearls = narwhal, Ivory = walrus ivory, Marble = soapstone, Deer =
# caribou, Sheep = musk oxen. Whales and fish stay. Iron only as the meteorite iron of Cape York.
def put(res, lon, lat, amt=1, radius=3, water=False):
    def ok(x, y):
        if resource[y, x] != NONE or wonder[y, x] != NONE or (x, y) in city_at: return False
        if water: return open_water(x, y) and terrain[y, x] == COAST
        return is_land[y, x] and not is_sheet[y, x] and elev[y, x] < 2 and terrain[y, x] == TUNDRA
    t = find_tile(lon, lat, ok, radius)
    if t is None: raise SystemExit(f'no tile for {res} at {lon}, {lat}')
    resource[t[1], t[0]] = RID[res]; resamt[t[1], t[0]] = amt; return t
# the Cape York meteorites (Ahnighito, the Woman, the Dog, Agpalilik) at Savissivik and Meteorite Island: the iron of the Inuit
iron_tiles = [put('IRON', lo, la, 2, 3) for lo, la in [(-64.95, 76.13), (-65.9, 76.02), (-66.9, 76.15)]]
assert len(set(iron_tiles)) == 3 and all(owner[y, x] in (0, NONE) for x, y in iron_tiles)
HAND = [  # (resource, lon, lat, water)
    # narwhal: Inglefield Bredning, Smith Sound, Melville Bay, the Uummannaq fjord, Scoresby Sund
    ('PEARLS', -67.5, 77.4, True), ('PEARLS', -72.5, 77.9, True), ('PEARLS', -62.0, 75.6, True), ('PEARLS', -52.8, 70.8, True), ('PEARLS', -24.5, 70.6, True),
    # whales: the bowheads of Disko Bay and the North Water, humpbacks and minkes off the west coast, Ammassalik and Scoresby Sund
    ('WHALE', -52.6, 68.9, True), ('WHALE', -53.8, 68.5, True), ('WHALE', -71.0, 77.0, True), ('WHALE', -54.2, 66.9, True), ('WHALE', -52.6, 64.0, True),
    ('WHALE', -49.9, 62.0, True), ('WHALE', -37.0, 65.3, True), ('WHALE', -21.6, 70.2, True), ('WHALE', -57.0, 72.8, True),
    # walrus haul-outs: Smith Sound, Cape York, Disko Island, the north-east coast, north of Scoresby Sund
    ('IVORY', -70.5, 77.6, False), ('IVORY', -67.6, 76.3, False), ('IVORY', -53.6, 69.5, False), ('IVORY', -19.5, 77.4, False), ('IVORY', -22.4, 72.4, False),
    ('IVORY', -55.8, 72.6, False),
    # soapstone: the Nuuk fjords (Ameralik), Maniitsoq, the Uummannaq fjord, Ammassalik
    ('MARBLE', -50.9, 64.3, False), ('MARBLE', -52.6, 65.4, False), ('MARBLE', -52.0, 70.6, False), ('MARBLE', -37.0, 65.9, False),
    # caribou herds: Kangerlussuaq, the Nuuk fjords, Paamiut, the Sisimiut uplands
    ('DEER', -50.6, 67.0, False), ('DEER', -51.2, 66.6, False), ('DEER', -50.3, 64.6, False), ('DEER', -48.8, 62.2, False), ('DEER', -52.8, 66.9, False),
    # musk oxen: Peary Land, the north-east coast, Inglefield Land
    ('SHEEP', -30.0, 82.6, False), ('SHEEP', -24.0, 81.8, False), ('SHEEP', -21.0, 74.6, False), ('SHEEP', -23.0, 72.9, False), ('SHEEP', -66.0, 78.9, False),
]
for res, lo, la, water in HAND: put(res, lo, la, 1, 3, water)
# scattered: seals (more to the north) and fish (cod and capelin, most in the south-west) on the coast, caribou on the western
# tundra, musk oxen in the north and north-east
for y in range(H):
    for x in range(W):
        if resource[y, x] != NONE or wonder[y, x] != NONE or (x, y) in city_at: continue
        lo, la = lonlat(x, y); r = rnd(x, y, 'scatter')
        if not is_land[y, x]:
            if terrain[y, x] != COAST or feature[y, x] == ICE or not any(is_land[b, a] for a, b in neighbors(x, y)): continue
            pseal = 0.06 + 0.09 * min(1.0, max(0.0, (la - 66) / 10)); pfish = 0.08 if (la < 67 and lo < -44) else 0.03
            if r < pseal: resource[y, x] = RID['CRAB']; resamt[y, x] = 1
            elif r < pseal + pfish: resource[y, x] = RID['FISH']; resamt[y, x] = 1
        elif not is_sheet[y, x] and elev[y, x] < 2 and terrain[y, x] == TUNDRA:
            if lo < -45 and 61 < la < 71 and r < 0.035: resource[y, x] = RID['DEER']; resamt[y, x] = 1
            elif ((la >= 74 and lo > -45) or la >= 80.5) and r < 0.05: resource[y, x] = RID['SHEEP']; resamt[y, x] = 1
RES_COUNT = {r.split('_', 1)[1]: int((resource == i).sum()) for i, r in enumerate(RESOURCES) if (resource == i).any()}
print('  resources:', RES_COUNT)
for p, cap in zip(PLAYERS, capitals):   # every side has a luxury within reach of its capital
    lux = {RESOURCES[resource[y, x]] for y in range(H) for x in range(W) if resource[y, x] in (RID['CRAB'], RID['WHALE'], RID['PEARLS'], RID['IVORY'], RID['MARBLE']) and hexdist(cap, (x, y)) <= 5}
    assert lux, p['key']

# ============================================================== the Little Ice Age: five waves (ui/Greenland1250_Climate.lua)
# Computed here, applied by the Lua at the start of the wave's turn: 1300, 1350, 1450, 1550, 1650 (one turn = two years from 1250).
#   snow: a share of the open tundra of the north (from 72 N) and of the east coast turns to snow, the northernmost first;
#   sea ice: the pack of Baffin Bay moves half a degree south each wave (not into the North Water, not next to the shore), and the
#            drift ice of the East Greenland Current grows one band of hexes out from the east coast (from wave 3 also round Cape
#            Farewell into the far south-west);
#   game: a share of the seals, walrus and whales north of 72 N (73 N on the west coast) disappears.
# Never: ice on a hex next to land (so every coastal city keeps the water along its shore), on Scoresby Sund, on a resource or a
# wonder; snow on a city, a resource or a wonder. The Lua also skips a hex that holds a unit, a city or an improvement at the time.
WAVES = [1300, 1350, 1450, 1550, 1650]
SNOW_SHARE = [0.07, 0.07, 0.09, 0.09, 0.08]      # of the candidate tundra; 40% by 1650 (the medium setting)
LOSS_CUM = [0.12, 0.24, 0.38, 0.50, 0.60]        # of the northern seals, walrus and whales; 60% by 1650
def east_side(lo, la): return (lo > -44 and la >= 60.5) or (la < 60.5 and lo > -43.5)
def in_scoresby(lo, la): return SCORESBY[0] <= lo <= SCORESBY[1] and SCORESBY[2] <= la <= SCORESBY[3]
cands = []
for y in range(H):
    for x in range(W):
        if not is_land[y, x] or is_sheet[y, x] or terrain[y, x] != TUNDRA or resource[y, x] != NONE or wonder[y, x] != NONE or (x, y) in city_at: continue
        lo, la = lonlat(x, y)
        if sea_dist[y, x] <= 3 and (la >= 72 or east_side(lo, la)):
            cands.append(((la - 60) / 25 + 0.35 * rnd(x, y, 'lia-snow'), (x, y)))
cands = [t for _, t in sorted(cands, reverse=True)]
snow_waves = []; k0 = 0
for share in SNOW_SHARE:
    k1 = k0 + round(share * len(cands)); snow_waves.append(cands[k0:k1]); k0 = k1
iced = feature == ICE
def width(x, y, la): return 6 if la >= 70 else 4 if la >= 65 else 3
ice_waves = []
for k in range(1, 6):
    band = []
    for y in range(H):
        for x in range(W):
            if is_land[y, x] or iced[y, x] or wonder[y, x] != NONE or resource[y, x] != NONE: continue
            d = shore_dist[y, x]; lo, la = lonlat(x, y)
            if d <= 1 or in_scoresby(lo, la): continue
            if lo < -56 and la < 75.5 and la >= 72.0 - 0.5 * k + 0.3 * rnd(x, y, 'lia-pack') and d >= (4 if k <= 2 else 3): band.append((x, y))
            elif east_side(lo, la) and d <= width(x, y, la) + k: band.append((x, y))
            elif k >= 3 and la < 61.2 and -44 - 0.8 * (k - 2) <= lo <= -43.5 and d >= 3: band.append((x, y))
    for x, y in band: iced[y, x] = True
    ice_waves.append(band)
north_game = []
for y in range(H):
    for x in range(W):
        if resource[y, x] in (RID['CRAB'], RID['IVORY'], RID['WHALE']):
            lo, la = lonlat(x, y)
            if la >= (72 if east_side(lo, la) else 73): north_game.append(((la - 72) / 12 + 0.5 * rnd(x, y, 'lia-game'), (x, y)))
north_game = [t for _, t in sorted(north_game, reverse=True)]
loss_waves = []; k0 = 0
for cum in LOSS_CUM:
    k1 = round(cum * len(north_game)); loss_waves.append(north_game[k0:k1]); k0 = k1
for k, yr in enumerate(WAVES):
    print(f'  Little Ice Age {yr}: snow {len(snow_waves[k])}, sea ice {len(ice_waves[k])}, game lost {len(loss_waves[k])}')
CLIMATE = dict(snow=[len(w) for w in snow_waves], ice=[len(w) for w in ice_waves], loss=[len(w) for w in loss_waves], tundra=len(cands), game=len(north_game))
# the data block of the Lua
def flat(ts): return ', '.join(f'{x},{y}' for x, y in ts)
lua_block = ['-- @@DATA BEGIN (written by gen_greenland1250.py; do not edit by hand)', 'local kWaves = {']
for k, yr in enumerate(WAVES):
    lua_block += [f'\t{{ year = {yr},', f'\t\tsnow = {{ {flat(snow_waves[k])} }},', f'\t\tice = {{ {flat(ice_waves[k])} }},', f'\t\tloss = {{ {flat(loss_waves[k])} }} }},']
lua_block += ['}', '-- @@DATA END']
CLIMATE_LUA = os.path.join(HERE, 'ui', 'Greenland1250_Climate.lua')
if os.path.exists(CLIMATE_LUA):
    src_lua = open(CLIMATE_LUA, encoding='utf-8').read()
    a, b = src_lua.index('-- @@DATA BEGIN'), src_lua.index('-- @@DATA END') + len('-- @@DATA END')
    open(CLIMATE_LUA, 'w', encoding='utf-8').write(src_lua[:a] + '\n'.join(lua_block) + src_lua[b:])

# ============================================================== units, ancient ruins
UNITS = ['UNIT_SETTLER', 'UNIT_WORKER', 'UNIT_WARRIOR', 'UNIT_SCOUT', 'UNIT_GL1250_QIMUSSEQ']
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}; CIVIL = {'SETTLER', 'WORKER'}
units = []
def add(tp, pl, t): units.append(dict(type=tp, owner=pl, x=t[0], y=t[1], promos=[]))
def free_land(t):
    """The open land hexes next to t without a city or a unit, nearest the coast first."""
    return [nb for nb in sorted(neighbors(*t), key=lambda n: (sea_dist[n[1], n[0]], n)) if is_land[nb[1], nb[0]] and not is_sheet[nb[1], nb[0]] and elev[nb[1], nb[0]] < 2
            and wonder[nb[1], nb[0]] == NONE and nb not in city_at and all((u['x'], u['y']) != nb for u in units)]
for i, p in enumerate(PLAYERS):
    cap = capitals[i]; add('WARRIOR', i, cap); add('SETTLER', i, cap)
    side = free_land(cap); assert len(side) >= p['settlers'], p['key']
    add(p['scout'], i, side[0]); add('WORKER', i, side[0])
    if p['settlers'] == 2: add('SETTLER', i, side[1])
for i, t in enumerate(cs_tiles): add('WARRIOR', 32 + i, t)
from collections import Counter  # noqa: E402
stack = Counter(((u['x'], u['y']), u['type'] in CIVIL) for u in units)
assert all(n == 1 for n in stack.values()), [k for k, n in stack.items() if n > 1]   # one military and one civilian unit per tile at most
IMPROVEMENTS = ['IMPROVEMENT_GOODY_HUT']
improvement = place_huts(geo, is_land & ~is_sheet, elev, wonder, resource, owner, [c[2] for c in cities], IMPROVEMENTS)

# ============================================================== write map
TECHS = ['TECH_AGRICULTURE']   # everyone's free tech anyway; the list must not be empty
BUILDINGS = ['BUILDING_PALACE']; BID = {b: i for i, b in enumerate(BUILDINGS)}
POLICIES = ['POLICY_TRADITION']
# the two scenarios: map file, world size, game speed (the mod's own, text/build_text.py), victories, options.
# historical: conquest of the three other capitals, or the best score at the turn limit (1722); the Small world without religion slots.
# Unbound: every victory but time (no turn limit), the World Congress on, the stock Small world.
HEADERS = [(OUT_MAP, 'WORLDSIZE_GL1250_HISTORICAL', 'GAMESPEED_GL1250_HISTORICAL', ['VICTORY_DOMINATION', 'VICTORY_TIME'], ['GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_NO_LEAGUES'],
            'Ancient era, research on, pantheons only, five waves of the Little Ice Age. One turn is two years. Domination or the best score in 1722.'),
           (OUT_MAP_UNBOUND, 'WORLDSIZE_SMALL', 'GAMESPEED_GL1250_UNBOUND', [v for v in unbound.ALL_VICTORIES if v != 'VICTORY_TIME'], ['GAMEOPTION_NO_TUTORIAL'],
            'Unbound: every era, religions, coal, oil, aluminium and uranium, five waves of the Little Ice Age, every victory but time, no turn limit.')]
T = NP + NCS
unit_data, tile_units = unit_records(units, UID, [], CIVIL, set(), city_at)
ccap = pow2(len(cities) + 1); crec = bytearray()
for i in range(ccap):
    if i < len(cities):
        name, pl, t, pop = cities[i]
        crec += cfix(name, 64) + struct.pack('<BBHI', pl, 0, pop, 100000) + bitset(['BUILDING_PALACE'] if pl < 32 else [], BID, 64)
    else: crec += bytes(136)
city_data = struct.pack('<I', len(cities)) + bytes(crec)
# nobody knows anybody: no contact, war, peace or other relation between any two teams (majors and city-states alike), no influence,
# and nothing of the map revealed (the five relation matrices and the visibility block all zero)
rel = relbits([], T) * 5
influence = bytes(NP * 64 * 4)
visibility = bytes((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = b''
for i, p in enumerate(PLAYERS):
    player_data += bitset([], {n: k for k, n in enumerate(POLICIES)}, 32)
    player_data += cfix(p['leader'], 64) + cfix(p['name'], 64) + cfix(p['civ'], 64) + cfix(f"PLAYERCOLOR_{PREFIX}_{p['key']}", 64) + cfix('ERA_ANCIENT', 64) + cfix('HANDICAP_PRINCE', 64)
    player_data += struct.pack('<IIIIBB2s', 0, 0, capitals[i][0], capitals[i][1], i, 1, b'\0\0')
for i, (key, mtype, trait, site) in enumerate(CITY_STATES):
    player_data += bytes(32) + cfix('', 64) + cfix('', 64) + cfix(mtype, 64) + cfix('PLAYERCOLOR_MINOR_WHITE', 64) + cfix('ERA_ANCIENT', 64) + cfix('HANDICAP_CHIEFTAIN', 64)
    player_data += struct.pack('<IIIIBB2s', 0, 0, cs_tiles[i][0], cs_tiles[i][1], NP + i, 0, b'\0\0')
plot_data = plot_records(geo, city_at, tile_units, owner, improvement)
# the late strategic resources, after the ruins and the Little Ice Age so that nothing placed before moves: on the ice-free land and the
# open coast only, never on the inland ice, a trail or a hex of a climate wave; balanced between the four peoples (the land nearest each
# capital). Coal on hills (tundra too: the coal of Disko Island), oil on the tundra and snow flats and offshore, aluminium on hills,
# uranium anywhere.
region = np.full((H, W), -1, int)
for y in range(H):
    for x in range(W):
        if is_land[y, x] and not is_sheet[y, x]: region[y, x] = min(range(NP), key=lambda i: (hexdist((x, y), capitals[i]), i))
WAVE_HEXES = {t for waves in (snow_waves, ice_waves, loss_waves) for w in waves for t in w}
AVOID = WAVE_HEXES | TRAIL | {(x, y) for y in range(H) for x in range(W) if is_sheet[y, x]}
LATE = {i: dict(COAL=(2, 4), OIL=(1, 4), OIL_SEA=(1, 4), ALUMINUM=(1, 4), URANIUM=(1, 2)) for i in range(NP)}
late, late_by = unbound.late_strategics(W, H, neighbors, is_land, terrain, elev, feature, wonder, resource, resamt, improvement, RID, [c[2] for c in cities], LATE,
                                        region=region, avoid=AVOID, salt='late', coal_on_tundra=True, clear=1, mind=4)
print('  late strategic resources (hidden in the historical scenario):', late, {PLAYERS[i]['key']: v for i, v in late_by.items()})
assert not any(resource[y, x] != NONE and resource[y, x] in (RID['COAL'], RID['OIL'], RID['ALUMINUM'], RID['URANIUM']) for x, y in AVOID)
for path, world, speed, victories, options, rules in HEADERS:
    write_map(path, width=W, height=H, players=NP, city_states=NCS, name=MOD_NAME, world_size=world, speed=speed, year=1250,
              description=('Greenland from 1250%s at ~%d km per hex, from Cape Farewell to Peary Land: four Thule peoples (Avanersuaq, Disko Bay, the West Coast, '
                           'the South-East) and three city-states on the ice-free coast; the inland ice is impassable. ' % (' to 1721' if path == OUT_MAP else '', int(round(HW)))) + rules,
              terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
              tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
              improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=[],
              unit_data=unit_data, city_data=city_data, victories=victories, options=options,
              scenario=rel + influence + visibility + team_data + player_data + plot_data)
    m = read_map(path); assert (m['width'], m['height'], m['players'], m['city_count'], m['unit_count']) == (W, H, NP, len(cities), len(units))
    assert m['scenario'][:len(rel) + len(influence) + len(visibility)].count(0) == len(rel) + len(influence) + len(visibility)   # no contact, nothing seen
    print('wrote', path, os.path.getsize(path), 'bytes;', len(cities), 'cities,', len(units), 'units')
land_n = int(is_land.sum()); free = is_land & ~is_sheet; coast_land = is_land & (sea_dist == 1)
print(f'grid {W}x{H}, {HW:.1f} km per hex; land {land_n} ({land_n/(W*H):.1%}): inland ice {int(is_sheet.sum())}, ice-free {int(free.sum())} '
      f'(on the shore {int(coast_land.sum())}); mountains of the ice-free ranges {int((free & (elev==2)).sum())} hills {int((elev==1).sum())} '
      f'tundra {int(((terrain==TUNDRA)&free).sum())} snow {int(((terrain==SNOW)&free).sum())} grass {int(((terrain==GRASS)&is_land).sum())} '
      f'marsh {int((feature==MARSH).sum())}; sea ice {int((feature==ICE).sum())}')
json.dump(dict(W=W, H=H, cities={c[0]: dict(x=c[2][0], y=c[2][1], owner=int(c[1])) for c in cities}, wonders={k: list(v) for k, v in wonder_tiles.items()},
               resources=RES_COUNT, climate=CLIMATE), open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=1)

# ============================================================== previews
S = 12
TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (150, 140, 110), SNOW: (225, 230, 235), COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
SIDE_COL = [(214, 60, 50), (40, 160, 200), (70, 160, 70), (230, 170, 40)]
def base_preview():
    preview = HexPreview(W, H, S, (10, 30, 70)); d = preview.draw
    for y in range(H):
        for x in range(W):
            col = TCOL[terrain[y, x]]
            if is_sheet[y, x]: col = (200, 222, 240) if (x, y) not in TRAIL else (150, 170, 195)   # the trails a shade darker
            if feature[y, x] == ICE: col = (235, 245, 255) if terrain[y, x] == OCEAN else (205, 225, 245)
            if feature[y, x] == MARSH: col = (80, 150, 130)
            o = int(owner[y, x])
            if o < NP and is_land[y, x]: col = tuple(int(c * 0.55 + k * 0.45) for c, k in zip(col, SIDE_COL[o]))
            d.polygon(preview.pcorners(x, y), fill=col)
            cx, cy = preview.pcenter(x, y)
            if is_sheet[y, x]: continue
            if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
            elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(90, 60, 40))
    return preview
def draw_places(preview, label=True):
    d = preview.draw
    for name, t in wonder_tiles.items():
        cx, cy = preview.pcenter(*t); d.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 0, 255), outline=(0, 0, 0))
    for name, pl, t, pop in cities:
        cx, cy = preview.pcenter(*t)
        if pl < 32: d.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 215, 0), outline=(0, 0, 0))
        else: d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(255, 255, 255), outline=(0, 0, 0))
        if label: d.text((cx + 8, cy - 7), name, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
preview = base_preview(); d = preview.draw
for y in range(H):
    for x in range(W):
        if resource[y, x] != NONE:
            cx, cy = preview.pcenter(x, y); col = (120, 70, 40) if resource[y, x] == RID['IRON'] else (255, 255, 255)
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=col)
        elif improvement[y, x] != NONE:
            cx, cy = preview.pcenter(x, y); d.rectangle([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(200, 120, 40))
draw_places(preview)
preview.img.save(OUT_PNG); print('wrote', OUT_PNG, preview.img.size)
# the Little Ice Age: the snow and the sea ice of each wave, darker for the later waves; crosses where game disappears
WAVE_SNOW = [(250, 250, 255), (235, 235, 250), (215, 215, 240), (190, 190, 225), (165, 165, 210)]
WAVE_ICE = [(190, 235, 250), (160, 215, 245), (130, 195, 240), (100, 170, 230), (75, 145, 220)]
preview = base_preview(); d = preview.draw
for k in range(5):
    for x, y in snow_waves[k]: d.polygon(preview.pcorners(x, y), fill=WAVE_SNOW[k], outline=(120, 120, 150))
    for x, y in ice_waves[k]: d.polygon(preview.pcorners(x, y), fill=WAVE_ICE[k], outline=(60, 110, 170))
    for x, y in loss_waves[k]:
        cx, cy = preview.pcenter(x, y); d.line([cx - 4, cy - 4, cx + 4, cy + 4], fill=(200, 30, 30), width=2); d.line([cx - 4, cy + 4, cx + 4, cy - 4], fill=(200, 30, 30), width=2)
draw_places(preview, label=False)
preview.img.save(os.path.join(HERE, 'Greenland1250_climate.png')); print('wrote Greenland1250_climate.png')

# ============================================================== mod wrapper
UI_FILES = ['Greenland1250LoadScreen.lua', 'Greenland1250LoadScreen.xml', 'Greenland1250UnboundLoadScreen.lua', 'Greenland1250UnboundLoadScreen.xml',
            'Greenland1250_Scenario.lua', 'Greenland1250_Scenario.xml', 'Greenland1250_Climate.lua', 'Greenland1250_Climate.xml',
            'Greenland1250_Rules.xml', 'Greenland1250_Uniques.sql', 'Greenland1250_Text.xml']
missing = [fn for fn in UI_FILES if not os.path.exists(os.path.join(HERE, 'ui', fn))]
if missing: print('  !! ui files missing, mod wrapper skipped:', missing); sys.exit(0)
for fn in os.listdir(OUT_DIR):   # start from the map alone: no file of an older build is left behind
    if fn not in (os.path.basename(OUT_MAP), os.path.basename(OUT_MAP_UNBOUND)): os.remove(os.path.join(OUT_DIR, fn))
for fn in UI_FILES: shutil.copy(os.path.join(HERE, 'ui', fn), os.path.join(OUT_DIR, fn))
ENTRY_IMAGES = unbound.entry_images(os.path.join(HERE, 'publish', 'cover.jpg'), OUT_DIR, PREFIX, keep=82)   # the pictures of the two entries in Mods > Scenarios
LEADER_ART = [(DONOR_LEADER[p['key']], p['civ'], p['key']) for p in PLAYERS]
art_files, scene_files = leader_art(HERE, OUT_DIR, PREFIX, MOD_NAME, 'Greenland1250_Leaders.xml', LEADER_ART)
if f'{PREFIX}_Units256.dds' in art_files:
    # the unique unit and building icons (tools/scenario_map.leader_art writes only the leader art; these rows follow China 200)
    sys.path.insert(0, os.path.join(HERE, 'text')); import uniques
    nu, nb = len(uniques.UNITS), len(uniques.BUILDINGS)
    lx = open(os.path.join(OUT_DIR, 'Greenland1250_Leaders.xml')).read().replace('</GameData>\n', '')
    lx += '  <IconTextureAtlases>\n'
    for size in (256, 128, 80, 64, 45, 32): lx += f'    <Row><Atlas>{PREFIX}_UNIT_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{PREFIX}_Units{size}.dds</Filename><IconsPerRow>{nu}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>\n'
    lx += f'    <Row><Atlas>{PREFIX}_UNIT_FLAG_ATLAS</Atlas><IconSize>32</IconSize><Filename>{PREFIX}_UnitFlags32.dds</Filename><IconsPerRow>{nu}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>\n'
    for size in (256, 128, 64, 45): lx += f'    <Row><Atlas>{PREFIX}_BUILDING_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{PREFIX}_Buildings{size}.dds</Filename><IconsPerRow>{nb}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>\n'
    lx += '  </IconTextureAtlases>\n  <Units>\n'
    for i, u in enumerate(uniques.UNITS): lx += f'    <Update><Where Type="UNIT_{PREFIX}_{u["key"]}" /><Set PortraitIndex="{i}" IconAtlas="{PREFIX}_UNIT_ATLAS" UnitFlagAtlas="{PREFIX}_UNIT_FLAG_ATLAS" UnitFlagIconOffset="{i}" /></Update>\n'
    lx += '  </Units>\n  <Buildings>\n'
    for i, b in enumerate(uniques.BUILDINGS): lx += f'    <Update><Where Type="BUILDING_{PREFIX}_{b["key"]}" /><Set PortraitIndex="{i}" IconAtlas="{PREFIX}_BUILDING_ATLAS" /></Update>\n'
    lx += '  </Buildings>\n</GameData>\n'
    open(os.path.join(OUT_DIR, 'Greenland1250_Leaders.xml'), 'w').write(lx)
FILES = [(os.path.basename(OUT_MAP), 1), (os.path.basename(OUT_MAP_UNBOUND), 1)] + [(fn, 0) for fn in UI_FILES] + [(fn, 1) for fn in ENTRY_IMAGES]
if art_files: FILES += [('Greenland1250_Leaders.xml', 0)] + [(f, 1) for f in scene_files] + [(f, 1) for f in art_files]
FILES_XML = '\n'.join(f'    <File md5="{md5(os.path.join(OUT_DIR, fn))}" import="{imp}">{fn}</File>' for fn, imp in FILES)
LEADERS_DB = '      <UpdateDatabase>Greenland1250_Leaders.xml</UpdateDatabase>\n' if art_files else ''
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="{MOD_ID}" version="2">
  <Properties>
    <Name>Greenland 1250</Name>
    <Teaser>Greenland from 1250 to 1721: four Thule peoples on the ice-free coast, pantheons, the Little Ice Age. One turn is two years. Two scenarios: historical and Unbound.</Teaser>
    <Description>Greenland when the Thule people, the ancestors of the Inuit, had crossed Smith Sound and spread along its coasts, on a {W}x{H} hex map (about 27 km per hex) built from NOAA ETOPO 2022 relief and the Koppen-Geiger climate: the inland ice is an impassable wall, life is on the coast and in the fjords. Four Thule peoples start with a camp and Settlers: Avanersuaq in the far north-west with the iron of the Cape York meteorites and its dog sledges, Disko Bay of the whalers and kayaks, the West Coast of the caribou fjords and the qaggiq feast house, and the South-East of Ammassalik with its umiaks. The Late Dorset (the Tuniit of Inuit tradition) of Inglefield Land and of the north-east and the Inuit of Scoresby Sund are city-states. Nobody knows anybody at the start. Ancient era with research, no bronze and no iron working; faith and pantheons but no founded religions; seals, walrus ivory, narwhal, whales, caribou, musk oxen and soapstone; the Ilulissat icefjord and the hot springs of Uunartoq. Five waves of the Little Ice Age (1300 to 1650) bring snow to the northern and eastern tundra, push the sea ice south and drive the game from the north. One turn = two years; domination or the best score in 1722. A second scenario, Greenland 1250: Unbound, plays the same map with no historical limit: every era to the end of the tech tree, founded religions, coal, oil, aluminium and uranium off the inland ice, the World Congress and every victory but time, with no turn limit; the Little Ice Age comes all the same. Start them from Mods, Single Player, Scenarios.</Description>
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
    <Custom_Background_TXT_KEY_GL1250_TITLE>{ENTRY_IMAGES[0]}</Custom_Background_TXT_KEY_GL1250_TITLE>
    <Custom_Background_TXT_KEY_GL1250_UNBOUND_TITLE>{ENTRY_IMAGES[1]}</Custom_Background_TXT_KEY_GL1250_UNBOUND_TITLE>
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
      <UpdateDatabase>Greenland1250_Rules.xml</UpdateDatabase>
      <UpdateDatabase>Greenland1250_Uniques.sql</UpdateDatabase>
{LEADERS_DB}      <UpdateDatabase>Greenland1250_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="Greenland1250LoadScreen.xml">
      <Name>TXT_KEY_GL1250_TITLE</Name>
      <Description>TXT_KEY_GL1250_DESC</Description>
    </EntryPoint>
    <EntryPoint type="Custom" file="Greenland1250UnboundLoadScreen.xml">
      <Name>TXT_KEY_GL1250_UNBOUND_TITLE</Name>
      <Description>TXT_KEY_GL1250_UNBOUND_DESC</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Greenland1250_Scenario.xml">
      <Name>Greenland 1250 rules</Name>
      <Description>The limits of the historical scenario: the tech cap, pantheons only, Piety closed.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="Greenland1250_Climate.xml">
      <Name>Greenland 1250 climate</Name>
      <Description>The five waves of the Little Ice Age, 1300 to 1650, in both scenarios.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'Greenland1250.modinfo'), 'w').write(MODINFO)
print('wrote modinfo,', len(FILES), 'files')
