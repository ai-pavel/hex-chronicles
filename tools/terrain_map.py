#!/usr/bin/env python3
"""Terrain-only maps for the coming-soon scenarios: a .Civ5Map with no players and the preview PNG the site shows on the
scenario's page, from Natural Earth (land, lakes, rivers), NOAA ETOPO 2022 relief and Koppen-Geiger climate.

A scenario's gen_*.py calls build() with its lon/lat box; everything else is derived: the Albers projection from the box, the
grid as wide as the game allows (at most 160 x 110 hexes and 16,000 in all; larger maps crashed or hung in testing), the
ETOPO export (fetched into data/ on first use, as tools/fetch_data.py does), terrain from climate, hills and mountains from
relief, rivers, and passes into walled valleys. Hand tuning (marshes, forests, the roads of the period) comes later with the
scenario's sides and cities, as in the released generators.
"""
import heapq, json, math, os, sys, urllib.parse
from collections import deque
import numpy as np

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from hexgrid import HexPreview, rnd  # noqa: E402
from civ5map import read_map, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, trace_rivers, river_test, plot_records, draw_rivers,  # noqa: E402
                          NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN,
                          ICE, JUNGLE, MARSH, OASIS, FLOOD, FOREST)
import fetch_data  # noqa: E402

DATA = fetch_data.DATA
CACHE = os.environ.get('HEX_CACHE', os.path.join(DATA, 'cache'))
MAX_W, MAX_H, MAX_HEXES = 160, 110, 16000
# The export is locked to the ETOPO 2022 15 arc-second surface raster of the DEM_all mosaic: left to itself, the mosaic puts
# the local coastal and tsunami DEMs of the United States on top, and over the US the export came back with zeros on the
# Rockies, ocean depths by Denver and no-data blocks (raster ids from the service's query endpoint)
ETOPO_ONLY = '&mosaicRule=' + urllib.parse.quote('{"mosaicMethod":"esriMosaicLockRaster","lockRasterIds":[2527]}')


class WrapAlbers(AlbersMap):
    """An Albers map whose box runs east across the antimeridian (its east edge past 180, as Chukotka to Cape Dezhnev): a
    polygon wholly west of 180 is drawn east of it, at lon + 360. The data stay in -180..180; the samplers read either side."""

    def rings_of(self, f):
        g = f['geometry']
        if g is None: return
        LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = self.box; mlon, mlat = self.margin
        for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            lons = [p[0] for p in poly[0]]; lats = [p[1] for p in poly[0]]
            if max(lons) - min(lons) > 300: continue
            if max(lons) <= 0:
                poly = [[(lo + 360, la) for lo, la in ring] for ring in poly]; lons = [lo + 360 for lo in lons]
                if min(lons) > LON_MAX: continue                     # America past the box: the corner of the cone reaches it
            if max(lons) < LON_MIN - mlon or min(lons) > LON_MAX + mlon or max(lats) < LAT_MIN - mlat or min(lats) > LAT_MAX + mlat: continue
            yield poly


def albers(box, width):
    """The Albers map of the box: centred on it, standard parallels a sixth of the way in from its edges (moved north when the
    box straddles the equator so evenly that the cone degenerates). A box whose east edge is past 180 crosses the antimeridian."""
    lo0, lo1, la0, la1 = box
    s = (la1 - la0) / 6; lats = [la0 + s, la1 - s]
    while abs(math.sin(math.radians(lats[0])) + math.sin(math.radians(lats[1]))) < 0.1: lats[1] += 2
    return (WrapAlbers if lo1 > 180 else AlbersMap)(lon0=(lo0 + lo1) / 2, lats=tuple(lats), lat_origin=(la0 + la1) / 2, box=box, width=width)


def grid_for(box):
    """The widest grid of the box within the game's limits."""
    geo = albers(box, MAX_W)
    k = min(1.0, MAX_H / geo.H, math.sqrt(MAX_HEXES / (geo.W * geo.H)))
    if k < 1.0:
        width = int(MAX_W * k)
        while True:
            geo = albers(box, width)
            if geo.H <= MAX_H and geo.W * geo.H <= MAX_HEXES: break
            width -= 1
    return geo


def etopo_for(key, box):
    """The ETOPO relief of the box with a degree of margin, at 0.01 degree steps or coarser so that it stays within 3,000 pixels
    across, fetched on first use: a lookup etopo_at(lon, lat). A box past 180 takes two exports, one each side of it."""
    lo0, lo1, la0, la1 = box
    y0, y1 = max(-90.0, la0 - 1), min(90.0, la1 + 1)
    step = max(0.01, math.ceil(max(lo1 - lo0 + 2, y1 - y0) / 3000 * 100) / 100)
    west = etopo_sampler(*etopo_export(f'etopo_{key}.tif', max(-180.0, lo0 - 1), min(180.0, lo1 + 1), y0, y1, step))
    if lo1 <= 180: return west
    east = etopo_sampler(*etopo_export(f'etopo_{key}_east.tif', -180.0, lo1 + 1 - 360, y0, y1, step))
    return lambda lon, lat: np.where(np.asarray(lon) > 180, east(np.asarray(lon) - 360, lat), west(np.minimum(lon, 180), lat))


def etopo_export(name, x0, x1, y0, y1, step):
    """One ETOPO export (fetched on first use, again when its size no longer matches): the etopo_sampler arguments."""
    cols, rows = int(round((x1 - x0) / step)), int(round((y1 - y0) / step))
    path = os.path.join(DATA, name)
    from PIL import Image
    if os.path.exists(path) and Image.open(path).size != (cols, rows):     # the box changed since: fetched again
        os.remove(path)
    fetch_data.fetch(fetch_data.ETOPO_URL.format(x0, y0, x1, y1, cols, rows) + ETOPO_ONLY, path)
    a = np.array(Image.open(path))
    bad = int(((a > 9000) | (a < -11500) | ~np.isfinite(a)).sum())
    assert a.shape == (rows, cols) and a.dtype == np.float32 and not bad, (path, a.shape, a.dtype, f'{bad} pixels out of range')
    return path, x0, y1, step, cols, rows


def build(gen_file, *, title, base, year, box, description, ice_lat=None, force_land=()):
    """Write mod/<title> (v 1)/<base>.Civ5Map and <base>_preview.png next to gen_file (a scenario's gen_*.py). force_land: (lon,
    lat) points whose hexes are land however little of them is (atolls too small for any hex, as the Maldives)."""
    here = os.path.dirname(os.path.abspath(gen_file))
    key = base.lower()
    out_dir = os.path.join(here, 'mod', f'{title} (v 1)'); os.makedirs(out_dir, exist_ok=True)
    out_map, out_png = os.path.join(out_dir, f'{base}.Civ5Map'), os.path.join(here, f'{base}_preview.png')

    geo = grid_for(box)
    LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
    W, H, HW = geo.W, geo.H, geo.HW
    lonlat, neighbors, center = geo.lonlat, geo.grid.neighbors, geo.grid.center

    print('rasterizing land and lakes...')
    LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
    natural = lambda f: 255 if (f['properties'].get('featurecla') or '') in ('Lake', 'Alkaline Lake') else None   # no reservoirs
    LAKES = geo.rasterize(json.load(open(f'{DATA}/ne_10m_lakes.geojson'))['features'], natural) > 127
    FACT = np.zeros(LAND.shape, np.uint8)
    print('loading ETOPO / Koppen...')
    etopo_at = etopo_for(key, box)
    wrap = LON_MAX > 180
    KOPPEN = f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt'
    kop_at = koppen_sampler(KOPPEN, (LON_MIN, min(LON_MAX, 180), LAT_MIN, LAT_MAX))
    if wrap:
        kop_west, kop_east = kop_at, koppen_sampler(KOPPEN, (-180, LON_MAX - 360, LAT_MIN, LAT_MAX))
        kop_at = lambda lo, la: kop_east(lo - 360, la) if lo > 180 else kop_west(lo, la)
    landfrac, lakefrac, emean, emax, relief, depth, fact, clim = hex_samples(
        geo, os.path.join(CACHE, f'{key}_sample_{W}x{H}_' + '_'.join(f'{v:g}' for v in box) + '.pkl'), 'TERRAIN_NOCACHE', LAND, FACT, etopo_at, kop_at, LAKES)

    # ---------------------------------------------------------------------------------------------- terrain
    terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
    wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8)
    river = np.zeros((H, W), np.uint8)
    is_lake = lakefrac >= 0.5
    is_land = (landfrac >= 0.45) & ~is_lake
    for lo, la in force_land:
        h = geo.hex_ll(lo, la)
        assert h, f'force_land {(lo, la)} is off the map'
        is_land[h[1], h[0]] = True
    shore = np.full((H, W), 99, int); q = deque()
    for y in range(H):
        for x in range(W):
            if is_land[y, x]: shore[y, x] = 0; q.append((x, y))
    while q:
        u = q.popleft()
        for a_, b_ in neighbors(*u):
            if shore[b_, a_] > shore[u[1], u[0]] + 1: shore[b_, a_] = shore[u[1], u[0]] + 1; q.append((a_, b_))
    # metres: mountain on great relief within the hex or on lesser relief at a high crest, hill on moderate relief or on a
    # high plateau with some (the Mexican plateau and the Colorado plateau at 2,000 m stay flat where they are flat); high plains (the Tibetan plateau, the Altiplano) stay flat but turn to tundra and snow
    MOUNTAIN, CREST, CREST_RELIEF, HILL, PLATEAU, PLATEAU_RELIEF = 720, 3000, 450, 280, 2400, 200
    for y in range(H):
        for x in range(W):
            lo, la = lonlat(x, y)
            if not is_land[y, x]:
                shallow = is_lake[y, x] or shore[y, x] <= 1 or (depth[y, x] > -150 and shore[y, x] <= 3)
                terrain[y, x] = COAST if shallow else OCEAN
                if ice_lat is not None and abs(la) >= ice_lat and not is_lake[y, x] and shore[y, x] >= 2: feature[y, x] = ICE   # the coast stays open
                continue
            rl, mn, mx = relief[y, x], emean[y, x], emax[y, x]
            if rl >= MOUNTAIN or (mx >= CREST and rl >= CREST_RELIEF): elev[y, x] = 2
            elif rl >= HILL or (mn >= PLATEAU and rl >= PLATEAU_RELIEF): elev[y, x] = 1
            comp = clim[y][x]; tot = sum(comp.values()) or 1
            def frac(*prefixes): return sum(v for k, v in comp.items() if k.startswith(prefixes)) / tot
            fAf, fAw = frac('Af', 'Am'), frac('Aw', 'As')
            fBW, fBS = frac('BW'), frac('BS')
            fCs, fCw, fCf = frac('Cs'), frac('Cw'), frac('Cf')
            fDc = frac('Dfc', 'Dfd', 'Dwc', 'Dwd', 'Dsc', 'Dsd'); fD = frac('D') - fDc
            fET, fEF = frac('ET'), frac('EF')
            north = abs(la) >= 62
            wts = {GRASS: fAf * 0.7 + fAw * 0.5 + fCf * 0.75 + fCw * 0.7 + fCs * 0.35 + fD * 0.5 + fBS * 0.15,
                   PLAINS: fAf * 0.3 + fAw * 0.5 + fCf * 0.25 + fCw * 0.3 + fCs * 0.65 + fD * 0.5 + fDc * (0.2 if north else 0.5) + fBS * 0.7 + fBW * 0.2,
                   DESERT: fBW * 0.8 + fBS * 0.15,
                   TUNDRA: fDc * (0.8 if north else 0.5) + fET + fEF * 0.3,
                   SNOW: fEF * 0.7}
            r = rnd(x, y, 'terr'); sw = sum(wts.values()) or 1; acc = 0; t = PLAINS
            for k, v in wts.items():
                acc += v / sw
                if r < acc: t = k; break
            if mn >= 5000 or abs(la) >= 74: t = SNOW
            elif mn >= 4000 and t != DESERT: t = TUNDRA
            terrain[y, x] = t
            if elev[y, x] == 2:
                if t == DESERT: terrain[y, x] = PLAINS
                continue
            if t == SNOW: continue
            flat = elev[y, x] == 0
            pj = (fAf * 0.65 + fAw * 0.12) if t in (GRASS, PLAINS) else 0
            pf = fCf * 0.30 + fCw * 0.25 + fCs * 0.12 + fD * 0.35 + fDc * 0.60 + fET * 0.05 + fAw * 0.10 + fBS * 0.03
            if t == DESERT: pf = 0
            pm = 0.0
            if flat and t != DESERT:
                if fDc > 0.5 and mn < 250: pm = 0.10                     # the bogs of the taiga lowlands
                elif fAf > 0.5 and mn < 60: pm = 0.06                    # tropical coastal swamps
            r2 = rnd(x, y, 'feat')
            if r2 < pm: feature[y, x] = MARSH; terrain[y, x] = TUNDRA if t == TUNDRA else GRASS
            elif r2 < pm + pj: feature[y, x] = JUNGLE
            elif r2 < pm + pj + pf: feature[y, x] = FOREST
            elif t == DESERT and flat and r2 > 0.985: feature[y, x] = OASIS

    # ---------------------------------------------------------------------------------------------- rivers
    print('tracing rivers...')
    rank = 6 if HW >= 40 else 8 if HW >= 20 else 10        # fewer, bigger rivers on the coarser grids
    feats = []
    for f in json.load(open(f'{DATA}/ne_10m_rivers_lake_centerlines.geojson'))['features']:
        p, g = f['properties'], f['geometry']
        nm = p.get('name') or ''
        if g is None or 'anal' in nm or p.get('featurecla') == 'Lake Centerline' or (p.get('scalerank') or 99) > rank: continue
        for line in ([g['coordinates']] if g['type'] == 'LineString' else g['coordinates']):
            part = []
            for lo, la in line:
                if wrap and lo < 0: lo += 360
                if LON_MIN < lo < LON_MAX and LAT_MIN < la < LAT_MAX: part.append((lo, la)); continue
                if len(part) >= 3: feats.append((f'{nm}{len(feats)}', part))
                part = []
            if len(part) >= 3: feats.append((f'{nm}{len(feats)}', part))
    trace_rivers(geo, feats, etopo_at, is_land, river)
    has_river = river_test(geo, river)
    opened = 0
    for y in range(H):
        for x in range(W):
            if not is_land[y, x] or not has_river(x, y): continue
            if terrain[y, x] == DESERT and elev[y, x] == 0 and feature[y, x] in (NONE, OASIS): feature[y, x] = FLOOD   # the Nile, the Indus
            if elev[y, x] == 2:                                   # rivers cut the ranges: their banks stay passable
                elev[y, x] = 1; opened += 1
                if terrain[y, x] == SNOW: terrain[y, x] = TUNDRA
    print(f'  {len(feats)} river lines; {opened} mountain hexes on rivers made hills')

    # ---------------------------------------------------------------------------------------------- passes
    # a pocket of open land walled in by mountains gets a pass: the fewest mountain hexes between it and the main open land
    def open_land():
        comp = {}; sizes = []
        for y in range(H):
            for x in range(W):
                if is_land[y, x] and elev[y, x] != 2 and (x, y) not in comp:
                    k = len(sizes); comp[(x, y)] = k; qq = deque([(x, y)]); n = 0
                    while qq:
                        u = qq.popleft(); n += 1
                        for v in neighbors(*u):
                            if v not in comp and is_land[v[1], v[0]] and elev[v[1], v[0]] != 2: comp[v] = k; qq.append(v)
                    sizes.append(n)
        return comp, sizes
    dug = 0; shut = set()
    while True:
        comp, sizes = open_land()
        if not sizes: break
        main = max(range(len(sizes)), key=sizes.__getitem__)
        pockets = [k for k in range(len(sizes)) if k != main and sizes[k] >= 3 and k not in shut]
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
        if end is None: shut.add(k); continue                     # on another island: nothing to open
        while end in prev:
            if elev[end[1], end[0]] == 2:
                elev[end[1], end[0]] = 1
                if terrain[end[1], end[0]] == SNOW: terrain[end[1], end[0]] = TUNDRA
            end = prev[end]
        dug += 1
    print(f'  {dug} walled pockets opened')

    # ---------------------------------------------------------------------------------------------- map
    save_terrain_map(out_map, title, year, description.replace('{km}', str(int(round(HW)))),
                     terrain, feature, elev, river, is_land, resource, wonder, resamt)
    n = int(is_land.sum())
    print(f'wrote {out_map}: {W}x{H}, {HW:.1f} km per hex; land {n} ({n / (W * H):.0%}), lake {int(is_lake.sum())}, '
          f'mountains {int((elev == 2).sum())}, hills {int((elev == 1).sum())}, forest {int((feature == FOREST).sum())}, '
          f'jungle {int((feature == JUNGLE).sum())}, marsh {int((feature == MARSH).sum())}, desert {int((terrain == DESERT).sum())}, '
          f'tundra {int(((terrain == TUNDRA) & is_land).sum())}, snow {int(((terrain == SNOW) & is_land).sum())}')

    save_preview(out_png, terrain, feature, elev, river)


def save_terrain_map(out_map, title, year, description, terrain, feature, elev, river, is_land, resource, wonder, resamt):
    """Write and verify a terrain-only scenario with no players, cities or units."""
    H, W = terrain.shape
    empty = np.full((H, W), NONE, np.uint8)
    write_map(out_map, width=W, height=H, players=0, city_states=0, name=title, world_size='WORLDSIZE_HUGE', speed='GAMESPEED_STANDARD',
              year=year, description=description,
              terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
              tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
              improvements=[], units=[], techs=[], policies=[], buildings=[], promotions=[], unit_data=b'', city_data=b'',
              victories=['VICTORY_DOMINATION'], options=[], scenario=plot_records(W, H, {}, {}, empty, empty, empty))
    m = read_map(out_map); assert (m['width'], m['height'], m['players']) == (W, H, 0) and len(m['scenario']) == W * H * 8


def save_preview(out_png, terrain, feature, elev, river):
    """Render terrain arrays in south-to-north row order, including rivers along hex edges."""
    H, W = terrain.shape
    S = max(6, min(14, round(1400 / W)))
    preview = HexPreview(W, H, S, (10, 30, 70)); img, d = preview.img, preview.draw
    TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (170, 170, 150), SNOW: (240, 240, 240),
            COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
    FCOL = {MARSH: (80, 150, 130), FLOOD: (150, 190, 90), JUNGLE: (30, 100, 45), ICE: (225, 235, 245), OASIS: (120, 180, 90)}
    for y in range(H):
        for x in range(W):
            col = TCOL[terrain[y, x]]
            if feature[y, x] == FOREST: col = tuple(int(c * 0.6) for c in col)
            elif feature[y, x] in FCOL: col = FCOL[feature[y, x]]
            d.polygon(preview.pcorners(x, y), fill=col)
            cx, cy = preview.pcenter(x, y); r = S * 0.34
            if elev[y, x] == 2: d.polygon([(cx - r, cy + r * 0.7), (cx, cy - r), (cx + r, cy + r * 0.7)], fill=(70, 60, 60))
            elif elev[y, x] == 1: d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35], outline=(100, 70, 40))
    draw_rivers(preview, river)
    img.save(out_png); print('wrote', out_png, img.size)
