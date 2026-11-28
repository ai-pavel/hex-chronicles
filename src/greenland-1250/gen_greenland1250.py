#!/usr/bin/env python3
"""Greenland 1250: Civilization V scenario map of Greenland when the Thule people crossed Smith Sound from Ellesmere Island and spread
along its coasts at the expense of the Late Dorset. The scenario runs to 1721; one turn = two years.

This first stage builds the terrain only: a .Civ5Map with no players and the preview PNG.
Region: all of Greenland, from Cape Farewell (59.8 N) to Peary Land (83.6 N) and from Smith Sound to Northeast Greenland (11 W), with the
east shore of Ellesmere Island across Nares Strait. 57 hexes wide (about 27.5 km per hex, 114 rows: the north-south span sets the scale).
The inland ice is a wall of snow mountains; the ice-free strip of the coast and the fjords is tundra and snow; drift ice lies on the
Arctic Ocean, the north of Nares Strait, the middle of Baffin Bay and along the east coast.
Data: Natural Earth 10m (land, lakes), NOAA ETOPO 2022 relief (bedrock under the ice), Koppen-Geiger climate (EF, the ice cap class, marks
the inland ice).
"""
import heapq, json, os, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, rnd  # noqa: E402
from civ5map import read_map, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, plot_records,  # noqa: E402
                          NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN,
                          ICE, MARSH)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
CACHE = os.environ.get('HEX_CACHE', os.path.join(DATA, 'cache'))                    # hex sampling cache
MOD_NAME = 'Greenland 1250'
OUT_DIR = os.path.join(HERE, 'mod', 'Greenland 1250 (v 1)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'Greenland1250.Civ5Map')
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

# ============================================================== write map
# Terrain only: no players, units or cities (the form of the stock maps without scenario data: empty unit and city tables, one empty plot
# record per tile).
empty = np.full((H, W), NONE, np.uint8)
write_map(OUT_MAP, width=W, height=H, players=0, city_states=0, name=MOD_NAME, world_size='WORLDSIZE_LARGE', speed='GAMESPEED_STANDARD', year=1250,
          description=('1250: Greenland and the Ellesmere shore at ~%d km per hex, from Cape Farewell to Peary Land and from Smith Sound to '
                       'Scoresby Sund. The inland ice is impassable; life is on the coast and in the fjords. One turn is two years.' % int(round(HW))),
          terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
          tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
          improvements=[], units=[], techs=[], policies=[], buildings=[], promotions=[], unit_data=b'', city_data=b'',
          victories=['VICTORY_DOMINATION'], options=[], scenario=plot_records(W, H, {}, {}, empty, empty, empty))
m = read_map(OUT_MAP); assert (m['width'], m['height'], m['players']) == (W, H, 0) and len(m['scenario']) == W * H * 8
print('wrote', OUT_MAP, os.path.getsize(OUT_MAP), 'bytes')
land_n = int(is_land.sum()); free = is_land & ~is_sheet
print(f'grid {W}x{H}, {HW:.1f} km per hex; land {land_n} ({land_n/(W*H):.1%}): inland ice {int(is_sheet.sum())}, ice-free {int(free.sum())} '
      f'(on the shore {int(coast_land.sum())}); mountains of the ice-free ranges {int((free & (elev==2)).sum())} hills {int((elev==1).sum())} '
      f'tundra {int(((terrain==TUNDRA)&free).sum())} snow {int(((terrain==SNOW)&free).sum())} grass {int(((terrain==GRASS)&is_land).sum())} '
      f'marsh {int((feature==MARSH).sum())}; lake {int(is_lake.sum())}; sea ice {int((feature==ICE).sum())}')

# ============================================================== preview
S = 12
preview = HexPreview(W, H, S, (10, 30, 70)); img, d = preview.img, preview.draw
TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (150, 140, 110), SNOW: (225, 230, 235), COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
pcenter, pcorners = preview.pcenter, preview.pcorners
for y in range(H):
    for x in range(W):
        col = TCOL[terrain[y, x]]
        if is_sheet[y, x]: col = (200, 222, 240)
        if feature[y, x] == ICE: col = (235, 245, 255) if terrain[y, x] == OCEAN or (x, y) in ICEFJORD else (205, 225, 245)
        if feature[y, x] == MARSH: col = (80, 150, 130)
        d.polygon(pcorners(x, y), fill=col)
        cx, cy = pcenter(x, y)
        if is_sheet[y, x]: continue
        if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
        elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(90, 60, 40))
img.save(OUT_PNG); print('wrote', OUT_PNG, img.size)
