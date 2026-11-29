"""The machinery the historical generators (Spain 1936, Russia 1918) share: an Albers projection with its hex grid and
rasters, the ETOPO and Koppen lookups, the per-hex sampling of the inputs, river tracing, tile search, railways, the scenario
records of the .Civ5Map, the rules and leader-art XML of the mod and the parts of the preview every scenario draws alike.

    geo = AlbersMap(lon0, (lat1, lat2), lat_origin, (lon_min, lon_max, lat_min, lat_max), width)
    geo.proj / inv_np / hex_ll / lonlat / find_tile / rasterize / poly_mask, geo.grid, geo.W, geo.H, geo.HW, ...
    etopo = etopo_sampler(path, west, north, step, cols, rows); kop_at = koppen_sampler(path, box, margin)
    landfrac, lakefrac, ... = hex_samples(geo, cache, nocache, LAND, FACT, etopo, kop_at, LAKES)
    trace_rivers(geo, river_feats, etopo, is_land, river); has_river = river_test(geo, river)

What a scenario decides for itself (factions, terrain rules, cities, units, events, colours) stays in its generator; where the
generators differ in a detail that changes the map (tie-breaks, margins), the function takes it as an argument.
"""
import glob, heapq, math, os, pickle, shutil, struct
from collections import Counter, defaultdict, deque
import numpy as np
from PIL import Image, ImageDraw
from hexgrid import HexGrid, across, hexdist
from civ5map import bitset, cfix, md5, pow2

R_EARTH = 6371.0
NONE = 0xFF

# the type lists of every historical map (index = the value written to the tiles)
TERRAINS = ['TERRAIN_GRASS', 'TERRAIN_PLAINS', 'TERRAIN_DESERT', 'TERRAIN_TUNDRA', 'TERRAIN_SNOW', 'TERRAIN_COAST', 'TERRAIN_OCEAN']
GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN = range(7)
FEATURES = ['FEATURE_ICE', 'FEATURE_JUNGLE', 'FEATURE_MARSH', 'FEATURE_OASIS', 'FEATURE_FLOOD_PLAINS', 'FEATURE_FOREST', 'FEATURE_FALLOUT']
ICE, JUNGLE, MARSH, OASIS, FLOOD, FOREST, FALLOUT = range(7)
WONDERS = ['FEATURE_CRATER', 'FEATURE_FUJI', 'FEATURE_MESA', 'FEATURE_REEF', 'FEATURE_VOLCANO', 'FEATURE_GIBRALTAR', 'FEATURE_GEYSER',
           'FEATURE_FOUNTAIN_YOUTH', 'FEATURE_POTOSI', 'FEATURE_EL_DORADO', 'FEATURE_SRI_PADA', 'FEATURE_MT_SINAI', 'FEATURE_MT_KAILASH', 'FEATURE_ULURU']
RESOURCES = ['RESOURCE_IRON', 'RESOURCE_HORSE', 'RESOURCE_COAL', 'RESOURCE_OIL', 'RESOURCE_ALUMINUM', 'RESOURCE_URANIUM', 'RESOURCE_WHEAT',
             'RESOURCE_COW', 'RESOURCE_SHEEP', 'RESOURCE_DEER', 'RESOURCE_BANANA', 'RESOURCE_FISH', 'RESOURCE_STONE', 'RESOURCE_WHALE',
             'RESOURCE_PEARLS', 'RESOURCE_GOLD', 'RESOURCE_SILVER', 'RESOURCE_GEMS', 'RESOURCE_MARBLE', 'RESOURCE_IVORY', 'RESOURCE_FUR',
             'RESOURCE_DYE', 'RESOURCE_SPICES', 'RESOURCE_SILK', 'RESOURCE_SUGAR', 'RESOURCE_COTTON', 'RESOURCE_WINE', 'RESOURCE_INCENSE',
             'RESOURCE_COPPER', 'RESOURCE_SALT', 'RESOURCE_CRAB', 'RESOURCE_TRUFFLES', 'RESOURCE_CITRUS']
RID = {n.split('_', 1)[1]: i for i, n in enumerate(RESOURCES)}


# ============================================================== projection, grid, rasters
class AlbersMap:
    """Albers equal-area conic (standard parallels lats, origin lat_origin on the meridian lon0), the hex grid of `width` columns
    that covers the lon/lat box, and rasters of the map at px pixels per hex width. Polygons whose ring lies more than
    margin = (degrees of longitude, of latitude) outside the box are skipped when rasterizing."""

    def __init__(self, lon0, lats, lat_origin, box, width, px=12, margin=(6, 4)):
        self.LON0 = lon0
        phi1, phi2 = math.radians(lats[0]), math.radians(lats[1])
        self.N = N = (math.sin(phi1) + math.sin(phi2)) / 2.0
        self.C = C = math.cos(phi1) ** 2 + 2 * N * math.sin(phi1)
        self.RHO0 = R_EARTH * math.sqrt(C - 2 * N * math.sin(math.radians(lat_origin))) / N
        self.box = LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = box
        self.margin = margin
        proj = self.proj
        pts = [proj(LON_MIN + (LON_MAX - LON_MIN) * i / 200, la) for i in range(201) for la in (LAT_MIN, LAT_MAX)] + \
              [proj(lo, LAT_MIN + (LAT_MAX - LAT_MIN) * i / 200) for i in range(201) for lo in (LON_MIN, LON_MAX)]
        self.XMIN = XMIN = min(p[0] for p in pts); self.XMAX = XMAX = max(p[0] for p in pts)
        self.YMIN = YMIN = min(p[1] for p in pts); self.YMAX = YMAX = max(p[1] for p in pts)
        self.W = W = width
        self.HW = HW = (XMAX - XMIN) / W; self.HR = HR = HW / math.sqrt(3); self.ROWH = 1.5 * HR
        self.H = int(math.ceil((YMAX - YMIN - 2 * HR) / self.ROWH)) + 1
        print(f'grid {W}x{self.H}, hex {HW:.1f} km, extent {XMAX-XMIN:.0f} x {YMAX-YMIN:.0f} km')
        self.grid = HexGrid(W, self.H, HW, XMIN, YMIN)
        # 9 x 9 sample points inside one hex, relative to its centre
        samp = []
        for i in range(9):
            for j in range(9):
                sx = (i + 0.5) / 9 * HW - HW / 2; sy = (j + 0.5) / 9 * 2 * HR - HR
                if abs(sx) <= HW / 2 and abs(sy) <= HR - abs(sx) / math.sqrt(3) + 1e-9: samp.append((sx, sy))
        self.SAMP = np.array(samp)
        self.PX = px
        self.IW, self.IH = W * px, int(math.ceil((YMAX - YMIN) / HW * px))

    def proj(self, lon, lat):
        N = self.N
        phi = math.radians(lat); lam = math.radians(lon - self.LON0)
        rho = R_EARTH * math.sqrt(self.C - 2 * N * math.sin(phi)) / N; th = N * lam
        return rho * math.sin(th), self.RHO0 - rho * math.cos(th)

    def inv_np(self, x, y):
        N = self.N
        dy = self.RHO0 - y; rho = np.sign(N) * np.sqrt(x * x + dy * dy)
        th = np.arctan2(np.sign(N) * x, np.sign(N) * dy)
        phi = np.arcsin((self.C - (rho * N / R_EARTH) ** 2) / (2 * N))
        return np.degrees(th / N) + self.LON0, np.degrees(phi)

    def hex_ll(self, lon, lat): return self.grid.hex_at(*self.proj(lon, lat))

    def lonlat(self, x, y):
        cx, cy = self.grid.center(x, y); lo, la = self.inv_np(np.array([cx]), np.array([cy])); return float(lo[0]), float(la[0])

    def find_tile(self, lon, lat, pred, radius=2, exact_ties=True):
        """The tile nearest (lon, lat) that satisfies pred(x, y), searched ring by ring up to `radius` hexes from the hex of the
        point; neighbours are tried nearest the point first (on equal distance by coordinates with exact_ties, else in grid order)."""
        center, neighbors = self.grid.center, self.grid.neighbors
        h0 = self.hex_ll(lon, lat)
        if h0 is None: return None
        px, py = self.proj(lon, lat); seen = {h0}; q = deque([(h0, 0)])
        if exact_ties: key = lambda n: ((center(*n)[0] - px) ** 2 + (center(*n)[1] - py) ** 2, n)
        else: key = lambda n: (center(*n)[0] - px) ** 2 + (center(*n)[1] - py) ** 2
        while q:
            t, d = q.popleft()
            if pred(*t): return t
            if d >= radius: continue
            for nb in sorted(neighbors(*t), key=key):
                if nb not in seen: seen.add(nb); q.append((nb, d + 1))
        return None

    def to_px(self, p): return ((p[0] - self.XMIN) / self.HW * self.PX, self.IH - (p[1] - self.YMIN) / self.HW * self.PX)

    def rings_of(self, f):
        g = f['geometry']
        if g is None: return
        LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = self.box; mlon, mlat = self.margin
        geoms = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
        for poly in geoms:
            ring = poly[0]; lons = [p[0] for p in ring]; lats = [p[1] for p in ring]
            if max(lons) < LON_MIN - mlon or min(lons) > LON_MAX + mlon or max(lats) < LAT_MIN - mlat or min(lats) > LAT_MAX + mlat: continue
            if max(lons) - min(lons) > 300: continue   # antimeridian-wrapping polygons (Russia's whole outline in some files)
            yield poly

    def rasterize(self, feats, value_of):
        """An IH x IW uint8 raster of the features: value_of(feature) for its polygons (None skips it), 0 in the holes."""
        proj, to_px = self.proj, self.to_px
        img = Image.new('L', (self.IW, self.IH), 0); d = ImageDraw.Draw(img)
        for f in feats:
            v = value_of(f)
            if v is None: continue
            for poly in self.rings_of(f):
                d.polygon([to_px(proj(lo, la)) for lo, la in poly[0]], fill=v)
                for hole in poly[1:]: d.polygon([to_px(proj(lo, la)) for lo, la in hole], fill=0)
        return np.array(img)

    def poly_mask(self, ll):
        img = Image.new('L', (self.IW, self.IH), 0)
        ImageDraw.Draw(img).polygon([self.to_px(self.proj(lo, la)) for lo, la in ll], fill=255); return np.array(img) > 127


# ============================================================== relief, climate, per-hex samples
def etopo_sampler(path, west, north, step, cols, rows):
    """Lookup of an ETOPO GeoTIFF exported by tools/fetch_data.py: its north-west corner, degrees per pixel and size."""
    etopo = np.array(Image.open(path))
    def etopo_at(lon, lat):
        c = np.clip(((lon - west) / step).astype(int), 0, cols - 1); r = np.clip(((north - lat) / step).astype(int), 0, rows - 1)
        return etopo[r, c]
    return etopo_at


def koppen_sampler(path, box, margin=(2, 2)):
    """Koppen class at (lon, lat) from the 0.5 degree ASCII grid, read over the box widened by margin = (lon, lat) degrees and
    filled from the nearest land cell (the file lists land cells only)."""
    from scipy import ndimage
    LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = box; mlon, mlat = margin
    KLAT0, KLON0 = LAT_MIN - mlat, LON_MIN - mlon
    KN, KM = int((LAT_MAX - LAT_MIN + 2 * mlat) * 2) + 1, int((LON_MAX - LON_MIN + 2 * mlon) * 2) + 1
    kgrid = np.full((KN, KM), -1, int); kclasses = []
    for line in open(path):
        p = line.split()
        if len(p) != 3 or p[0] == 'Lat': continue
        la, lo = float(p[0]), float(p[1])
        if KLAT0 <= la < LAT_MAX + mlat and KLON0 <= lo < LON_MAX + mlon:
            if p[2] not in kclasses: kclasses.append(p[2])
            kgrid[int((la - KLAT0) * 2), int((lo - KLON0) * 2)] = kclasses.index(p[2])
    idx = ndimage.distance_transform_edt(kgrid < 0, return_distances=False, return_indices=True)
    kgrid = kgrid[idx[0], idx[1]]
    def kop_at(lon, lat):
        return kclasses[kgrid[int(np.clip((lat - KLAT0) * 2, 0, KN - 1)), int(np.clip((lon - KLON0) * 2, 0, KM - 1))]]
    return kop_at


def hex_samples(geo, cache, nocache, LAND, FACT, etopo_at, kop_at, LAKES=None):
    """Sample every hex at geo.SAMP: land and lake fractions, mean and max elevation over land, relief (95th - 5th percentile),
    mean sea depth, the most common FACT code on its land, and the Koppen classes (every third sample). Cached in `cache` (a
    pickle) unless the environment variable `nocache` is set. Returns landfrac, lakefrac, emean, emax, relief, depth, fact, clim
    (lakefrac all zero without LAKES)."""
    W, H, HW, XMIN, YMIN, PX, IW, IH, SAMP = geo.W, geo.H, geo.HW, geo.XMIN, geo.YMIN, geo.PX, geo.IW, geo.IH, geo.SAMP
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    landfrac = np.zeros((H, W)); lakefrac = np.zeros((H, W)); emean = np.zeros((H, W)); emax = np.zeros((H, W))
    relief = np.zeros((H, W)); depth = np.zeros((H, W)); fact = np.zeros((H, W), int); clim = [[None] * W for _ in range(H)]
    if os.path.exists(cache) and not os.environ.get(nocache):
        print('loading cached hex samples...')
        if LAKES is None: landfrac, emean, emax, relief, depth, fact, clim = pickle.load(open(cache, 'rb'))
        else: landfrac, lakefrac, emean, emax, relief, depth, fact, clim = pickle.load(open(cache, 'rb'))
        return landfrac, lakefrac, emean, emax, relief, depth, fact, clim
    print('sampling hexes...')
    for y in range(H):
        for x in range(W):
            cx, cy = geo.grid.center(x, y); sx = SAMP[:, 0] + cx; sy = SAMP[:, 1] + cy
            pc = np.clip(((sx - XMIN) / HW * PX).astype(int), 0, IW - 1); pr = np.clip((IH - (sy - YMIN) / HW * PX).astype(int), 0, IH - 1)
            landfrac[y, x] = LAND[pr, pc].mean()
            if LAKES is not None: lakefrac[y, x] = LAKES[pr, pc].mean()
            cc = FACT[pr, pc][LAND[pr, pc]]
            fact[y, x] = Counter(cc.tolist()).most_common(1)[0][0] if len(cc) else 0
            lon, lat = geo.inv_np(sx, sy); e = etopo_at(lon, lat); el = e[e > 0] if (e > 0).any() else e
            emean[y, x] = el.mean(); emax[y, x] = el.max()
            relief[y, x] = np.percentile(el, 95) - np.percentile(el, 5) if len(el) > 3 else 0
            depth[y, x] = e[e <= 0].mean() if (e <= 0).any() else 0
            comp = defaultdict(float)
            for lo, la in zip(lon[::3], lat[::3]): comp[kop_at(lo, la)] += 1
            clim[y][x] = dict(comp)
    if LAKES is None: pickle.dump((landfrac, emean, emax, relief, depth, fact, clim), open(cache, 'wb'))
    else: pickle.dump((landfrac, lakefrac, emean, emax, relief, depth, fact, clim), open(cache, 'wb'))
    return landfrac, lakefrac, emean, emax, relief, depth, fact, clim


# ============================================================== rivers
def trace_rivers(geo, river_feats, etopo_at, is_land, river, sorted_corners=True, sorted_names=True):
    """Lay river_feats [(name, [(lon, lat), ...]), ...] along hex edges into `river` (the E / SE / SW bits and their flow bits of
    the .Civ5Map tiles). A line flows from its higher end; it follows the hex corners nearest its points, bridging gaps by
    breadth-first search over the corner graph (in sorted corner order with sorted_corners), and keeps only edges between two land
    tiles. Rivers are laid in name order with sorted_names, else in order of appearance; a river with fewer than 3 edges is left out."""
    grid, HW = geo.grid, geo.HW
    W, H, corners, ckey, hex_at = geo.W, geo.H, grid.corners, grid.ckey, grid.hex_at
    EDGES = {}; ADJ = defaultdict(set)
    for y in range(H):
        for x in range(W):
            c = [ckey(p) for p in corners(x, y)]
            for a, b, side, ff in ((c[0], c[5], 'E', c[0]), (c[4], c[5], 'SE', c[4]), (c[4], c[3], 'SW', c[4])):
                EDGES[frozenset((a, b))] = (x, y, side, ff); ADJ[a].add(b); ADJ[b].add(a)
    def nearest_corner(px, py):
        hx = hex_at(px, py)
        if hx is None: return None
        return ckey(min(corners(*hx), key=lambda p: (p[0] - px) ** 2 + (p[1] - py) ** 2))
    def bfs(a, b, limit=8):
        if b in ADJ[a]: return [a, b]
        prev = {a: None}; q = deque([(a, 0)])
        while q:
            u, d = q.popleft()
            if d >= limit: continue
            for v in (sorted(ADJ[u]) if sorted_corners else ADJ[u]):
                if v in prev: continue
                prev[v] = u
                if v == b:
                    path = [b]
                    while prev[path[-1]] is not None: path.append(prev[path[-1]])
                    return path[::-1]
                q.append((v, d + 1))
        return None
    river_edges = defaultdict(list)
    for nm, line in river_feats:
        P = [geo.proj(lo, la) for lo, la in line]
        e0 = float(etopo_at(np.array([line[0][0]]), np.array([line[0][1]]))[0]); e1 = float(etopo_at(np.array([line[-1][0]]), np.array([line[-1][1]]))[0])
        if e1 > e0: P = P[::-1]
        dense = []
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            d = math.hypot(x1 - x0, y1 - y0); n = max(1, int(d / (0.1 * HW)))
            for i in range(n): dense.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n))
        dense.append(P[-1]); path = []
        for px, py in dense:
            c = nearest_corner(px, py)
            if c is None or (path and c == path[-1]): continue
            if path and c not in ADJ[path[-1]]:
                seg = bfs(path[-1], c)
                if seg is None: path.append(c); continue
                path.extend(seg[1:])
            else: path.append(c)
        clean = []
        for c in path:
            if len(clean) >= 2 and clean[-2] == c: clean.pop()
            else: clean.append(c)
        river_edges[nm].extend(zip(clean, clean[1:]))
    def land_tile(t): return 0 <= t[0] < W and 0 <= t[1] < H and is_land[t[1], t[0]]
    n_edges = 0
    for nm in (sorted(river_edges) if sorted_names else list(river_edges)):
        edges = river_edges[nm]; good = []
        for a, b in edges:
            e = EDGES.get(frozenset((a, b)))
            if not e: continue
            x, y, side, ff = e
            if land_tile((x, y)) and land_tile(across(x, y, side)): good.append((x, y, side, a == ff))
        if len(good) < 3: continue
        for x, y, side, fwd in good:
            bit, flow = {'E': (1, 8), 'SE': (2, 16), 'SW': (4, 32)}[side]
            if river[y, x] & bit: continue
            river[y, x] |= bit | (flow if fwd else 0); n_edges += 1
    print(f'  {n_edges} river edges from {len(river_edges)} rivers')


def river_test(geo, river):
    """has_river(x, y): a river runs along one of the six edges of the tile."""
    neighbors = geo.grid.neighbors
    def has_river(x, y):
        if river[y, x] & 7: return True
        for a, b in neighbors(x, y):
            for side, bit in (('E', 1), ('SE', 2), ('SW', 4)):
                if across(a, b, side) == (x, y) and river[b, a] & bit: return True
        return False
    return has_river


# ============================================================== ownership, railways
def own_coastal_water(geo, is_land, terrain, owner, exact_ties=True):
    """Coastal water (not open ocean) goes to the land owner nearest it within 2 hexes, weighted 2 for an adjacent tile and 1 for
    the next ring; on equal weight the lower player index with exact_ties, else the owner met first."""
    neighbors = geo.grid.neighbors
    for y in range(geo.H):
        for x in range(geo.W):
            if is_land[y, x] or terrain[y, x] == OCEAN: continue
            cnt = Counter(); seen = {(x, y)}; q = deque([((x, y), 0)])
            while q:
                t, d = q.popleft()
                if d >= 2: continue
                for nb in neighbors(*t):
                    if nb in seen: continue
                    seen.add(nb)
                    if is_land[nb[1], nb[0]] and owner[nb[1], nb[0]] != NONE: cnt[int(owner[nb[1], nb[0]])] += 3 - d
                    else: q.append((nb, d + 1))
            if cnt: owner[y, x] = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if exact_ties else cnt.most_common(1)[0][0]


def mountain_passes(geo, is_land, elev, cities):
    """A city walled in by mountains gets a pass: the fewest mountain hexes between it and the main open land (the largest
    connected land that is not mountain) of its landmass become hills (elev 2 -> 1). cities: [(name, (x, y))]. Asserts that
    afterwards every city on a landmass that holds the main open land reaches it over land that is not mountain (an island
    keeps its own land). Returns [(name, [the hexes made hills])] for the cities that needed a pass."""
    W, H, neighbors = geo.W, geo.H, geo.grid.neighbors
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
        return comp, max(range(len(sizes)), key=sizes.__getitem__)
    comp, main = open_land(); passes = []
    for name, t in cities:
        if comp[t] == main: continue
        dist = {t: 0}; prev = {}; pq = [(0, t)]; end = None
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]: continue
            if comp.get(u) == main: end = u; break
            for v in neighbors(*u):
                if not is_land[v[1], v[0]]: continue
                nd = d + (1 if elev[v[1], v[0]] == 2 else 0)
                if nd < dist.get(v, 1 << 30): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
        if end is None: continue   # an island: its own land is all it has
        cut = []
        while end != t:
            if elev[end[1], end[0]] == 2: elev[end[1], end[0]] = 1; cut.append(end)
            end = prev[end]
        passes.append((name, cut))
        print(f'  pass dug to {name}: {len(cut)} mountain hexes made hills')
    comp, main = open_land(); landmass = {}
    for name, t in cities:   # every city of the main landmass reaches the main open land
        if t not in landmass:
            seen = {t}; q = deque([t])
            while q:
                u = q.popleft()
                for v in neighbors(*u):
                    if v not in seen and is_land[v[1], v[0]]: seen.add(v); q.append(v)
            for u in seen: landmass[u] = any(comp.get(w) == main for w in seen)
    walled = [name for name, t in cities if landmass[t] and comp[t] != main]
    assert not walled, f'cities walled in by mountains: {walled}'
    return passes


def thin_cities(geo, order, pos, need, is_key, absorb, fits, radius=2, movable=lambda j: True):
    """Thin a city list under a spacing rule, moving a key town rather than losing it.

    order: town indices, most important first. pos: {index: hex} of each town's real position (a moved town's entry is updated).
    need(i, j): the least hex distance between towns i and j. is_key(i): a town that must not be merged away, true or a rank (a
    town of a higher rank makes one of a lower rank give way: an event town before a KEEP town). absorb(i, h, pool):
    merge or drop town i (pool: {index: hex} of the towns kept so far). fits(i, x, y): may town i stand on that hex (land, terrain,
    bank, side, water for a port); a list of such predicates is tried in turn, the strictest first.
    A town too close to a kept one is absorbed. A key town instead moves to the nearest hex within `radius` that fits and keeps the
    rule, if it can without crowding a key town still to come (else without that care); with none, and a single key town in its way
    that may move (movable(j): not a capital, say), both move (each at most `radius` from its real hex, the least total move, sparing
    the key towns to come if they can); else the towns in its way give way (absorbed) if all rank below it (non-key towns, for a
    plain true); if not, the town is reported as lost and absorbed.
    Returns (kept, moved {index: (from hex, to hex)}, gave_way [index], lost [(index, [the kept towns in its way])]).
    """
    kept, moved, gave_way, lost, orig = [], {}, [], [], {}
    fits = fits if isinstance(fits, (list, tuple)) else [fits]
    center, neighbors = geo.grid.center, geo.grid.neighbors
    def ring(h, r):
        """The hexes within r of h, nearest first."""
        seen = {h}; edge = [h]
        for _ in range(r):
            edge = [nb for t in edge for nb in neighbors(*t) if nb not in seen and not seen.add(nb)]
        cx, cy = center(*h)
        return sorted(seen, key=lambda t: (hexdist(h, t), (center(*t)[0] - cx) ** 2 + (center(*t)[1] - cy) ** 2, t))
    for n, i in enumerate(order):
        h = pos.get(i)
        if h is None: continue
        def clash(t, i=i): return [j for j in kept if hexdist(t, pos[j]) < need(i, j)]
        if not clash(h): kept.append(i); continue
        if is_key(i):
            lo, la = geo.lonlat(*h)
            later = [j for j in order[n + 1:] if is_key(j) and pos.get(j) is not None]
            def clear(t, i=i): return all(hexdist(t, pos[j]) >= need(i, j) for j in later)
            t = None
            for f in fits:
                for care in (True, False):
                    t = geo.find_tile(lo, la, lambda x, y, i=i, f=f, care=care: f(i, x, y) and not clash((x, y)) and (not care or clear((x, y))), radius)
                    if t is not None: break
                if t is not None: break
            if t is not None: moved[i] = (h, t); orig[i] = h; pos[i] = t; kept.append(i); continue
            c = clash(h)
            if len(c) == 1 and is_key(c[0]) and movable(c[0]):   # one key town in the way: move both, each within `radius` of its real hex
                j = c[0]; hj = orig.get(j, pos[j]); others = [k for k in kept if k != j]; best = None
                for f in fits:
                    for t in ring(h, radius):
                        if not f(i, *t) or any(hexdist(t, pos[k]) < need(i, k) for k in others): continue
                        for tj in ring(hj, radius):
                            if hexdist(t, tj) >= need(i, j) and f(j, *tj) and all(hexdist(tj, pos[k]) >= need(j, k) for k in others):
                                score = ((not clear(t)) + (not all(hexdist(tj, pos[k]) >= need(j, k) for k in later)), hexdist(h, t) + hexdist(hj, tj))
                                if best is None or score < best[0]: best = (score, t, tj)
                    if best: break
                if best:
                    _, t, tj = best; orig.setdefault(j, hj); pos[j] = tj
                    if tj != hj: moved[j] = (hj, tj)
                    else: moved.pop(j, None)
                    moved[i] = (h, t); pos[i] = t; kept.append(i); continue
            if all(is_key(j) < is_key(i) for j in c):
                for j in c: kept.remove(j); gave_way.append(j); moved.pop(j, None)
                kept.append(i); pool = {k: pos[k] for k in kept}
                for j in c: absorb(j, pos[j], pool)
                continue
            lost.append((i, c))
        absorb(i, h, {j: pos[j] for j in kept})
    return kept, moved, gave_way, lost


def civ_pop(popk): return int(max(3, min(24, round(4.2 * math.log(popk * 1000) - 40))))


class Railways:
    """Railways between city tiles over land: the cheapest path, where hills, forest and marsh cost more and track already laid
    costs less; mountains only if there is no other way (the track then levels them to hills). kind is the route laid: RAILROAD,
    or ROAD for a road network (a tile that already has a railroad keeps it)."""
    ROAD, RAILROAD = 0, 1   # the rows of the Routes table

    def __init__(self, geo, is_land, elev, feature, route, city_at, kind=RAILROAD):
        self.neighbors = geo.grid.neighbors
        self.is_land, self.elev, self.feature, self.route, self.city_at = is_land, elev, feature, route, city_at
        self.kind = kind

    def path(self, src, dst, pass_mountains=False):
        is_land, elev, feature, route = self.is_land, self.elev, self.feature, self.route
        def cost(x, y):
            if not is_land[y, x] or (elev[y, x] == 2 and not pass_mountains): return None
            c = 1.0 + (0.8 if elev[y, x] == 1 else 0) + (0.4 if feature[y, x] in (FOREST, MARSH) else 0) + (6.0 if elev[y, x] == 2 else 0)
            if route[y, x] != NONE: c *= 0.4
            return c
        dist = {src: 0}; prev = {}; pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if u == dst: break
            if d > dist.get(u, 1e9): continue
            for v in self.neighbors(*u):
                c = cost(*v)
                if c is None: continue
                nd = d + c
                if nd < dist.get(v, 1e9): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
        if dst not in prev: return None
        path = [dst]
        while path[-1] != src: path.append(prev[path[-1]])
        return path[::-1]

    def lay(self, src, dst, label, max_len=None):
        """Lay the route from src to dst; with max_len, a path longer than that many hexes (a detour around a sea or a navigable
        river) is not laid. Returns the path or None."""
        elev, feature = self.elev, self.feature
        what = 'rail' if self.kind == self.RAILROAD else 'road'
        p = self.path(src, dst)
        if p is None:
            p = self.path(src, dst, pass_mountains=True)
            if p is None: print(f'  !! no {what} path', *label); return None
            if max_len is not None and len(p) - 1 > max_len: print(f'  !! {what} path too long', *label, len(p) - 1); return None
            for x, y in p:
                if elev[y, x] == 2: elev[y, x] = 1; feature[y, x] = NONE
        if max_len is not None and len(p) - 1 > max_len: print(f'  !! {what} path too long', *label, len(p) - 1); return None
        for x, y in p:
            if (x, y) not in self.city_at and self.route[y, x] != self.RAILROAD: self.route[y, x] = self.kind
        return p


# ============================================================== scenario records of the .Civ5Map
def unit_records(units, UID, PROMOS, CIVIL, AIR, city_at):
    """The unit block: units [{type, owner, x, y, promos}] chained per tile (military first, then air, then civilians); a city's
    first military unit garrisons it. Returns (unit_data, tile_units)."""
    tile_units = defaultdict(list)
    for i, u in enumerate(units): tile_units[(u['x'], u['y'])].append(i)
    for t in tile_units: tile_units[t].sort(key=lambda i: (units[i]['type'] in CIVIL, units[i]['type'] in AIR, i))
    ucap = pow2(len(units) + 1); urec = bytearray(); next_of = {}
    for t, lst in tile_units.items():
        for a, b in zip(lst, lst[1:]): next_of[a] = b
    for i in range(ucap):
        if i < len(units):
            u = units[i]; tp = u['type']; t = (u['x'], u['y']); status = 0
            if tp not in CIVIL: status |= 0x01
            if t in city_at and tp not in AIR and tp not in CIVIL and tile_units[t][0] == i: status |= 0x04
            # experience is written as 0: pre-placed promotions stay, but nobody starts with a promotion pending
            urec += struct.pack('<HHIIIBBBB', next_of.get(i, 0xFFFF), 0xFFFF, 0, 100000, UID[tp], u['owner'], 0, status, 0)
            urec += bitset(['PROMOTION_' + p for p in u['promos']], {p: i2 for i2, p in enumerate(PROMOS)}, 64)
        else:
            urec += struct.pack('<HHIIIBBBB', i + 1 if i + 1 < ucap else 0xFFFF, 0xFFFF, 0, 0, 0xFFFFFFFF, 0, 0, 0, 0) + bytes(64)
    return struct.pack('<I', len(units)) + bytes(urec), tile_units


def city_records(CITIES, city_buildings, BID):
    """The city block: CITIES [(name, lon, lat, owner, population in thousands, tags)], buildings from city_buildings(index)."""
    ccap = pow2(len(CITIES) + 1); crec = bytearray()
    for i in range(ccap):
        if i < len(CITIES):
            name, lo, la, pl, popk, tags = CITIES[i]
            crec += cfix(name, 64) + struct.pack('<BBHI', pl, 0, civ_pop(popk), 100000) + bitset(city_buildings(i), BID, 64)
        else: crec += bytes(136)
    return struct.pack('<I', len(CITIES)) + bytes(crec)


def contact_pairs(P, CS):
    """Every major with every other major and with every city-state."""
    majors = [(i, j) for i in range(P) for j in range(i)]
    return majors + [(i, P + k) for i in range(P) for k in range(CS)]


def player_records(PLAYERS, PLAYER_POLICIES, POLICIES, CITIES, city_tiles, CITY_STATES, cs_tiles, teams=None):
    """The player records: the majors (policies, names, gold, capital) then the city-states (capital at cs_tiles[i]).
    teams: the team index of each major (default: its own index); majors that share an index form one game team (always at
    peace, at war and peace together, shared vision), as Rome and Byzantium in Firaxis' Fall of Rome map. The indices must run
    0, 1, ... without gaps; the city-states take the indices after them. The map keeps one team record and one row of the
    relation matrices per player (write_map writes players + city-states teams); the indices left over stay unused."""
    P = len(PLAYERS); player_data = b''
    if teams is None: teams = list(range(P))
    assert len(teams) == P and sorted(set(teams)) == list(range(max(teams) + 1)), teams
    cs_team0 = max(teams) + 1
    for i, p in enumerate(PLAYERS):
        cap = city_tiles[next(ci for ci, c in enumerate(CITIES) if c[3] == i and 'cap' in c[5])]
        player_data += bitset(PLAYER_POLICIES[i], {n: k for k, n in enumerate(POLICIES)}, 32)
        player_data += cfix(p['leader'], 64) + cfix(p['name'], 64) + cfix(p['civ'], 64) + cfix(p['color'], 64) + cfix('ERA_MODERN', 64) + cfix('HANDICAP_PRINCE', 64)
        player_data += struct.pack('<IIIIBB2s', 0, p['gold'], cap[0], cap[1], teams[i], 1, b'\0\0')
    for i, (key, name, mtype, trait, lo, la, popk) in enumerate(CITY_STATES):
        t = cs_tiles[i]
        player_data += bytes(32) + cfix('', 64) + cfix('', 64) + cfix(mtype, 64) + cfix('PLAYERCOLOR_MINOR_WHITE', 64) + cfix('ERA_MODERN', 64) + cfix('HANDICAP_CHIEFTAIN', 64)
        player_data += struct.pack('<IIIIBB2s', 0, 200, t[0], t[1], cs_team0 + i, 0, b'\0\0')
    return player_data


def plot_records(W, H, city_at, tile_units, owner, improvement, route):
    """Per tile: city, first unit, owner, improvement, route and the route's owner."""
    route_owner = np.where(route != NONE, owner, NONE).astype(np.uint8)
    plot_data = bytearray()
    for y in range(H):
        for x in range(W):
            cid = city_at.get((x, y), 0xFFFF); uid = tile_units[(x, y)][0] if (x, y) in tile_units else 0xFFFF
            plot_data += struct.pack('<HHBBBB', cid, uid, owner[y, x], improvement[y, x], route[y, x], route_owner[y, x] if route[y, x] != NONE else NONE)
    return bytes(plot_data)


# ============================================================== mod files
ART_STYLES = {'EUROPEAN': ('ARTSTYLE_EUROPEAN', '_EURO', 'EUROPEAN '), 'ASIAN': ('ARTSTYLE_ASIAN', '_ASIA', 'ASIAN ')}


def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def rules_xml(comment, year, prefix, PCOL, PLAYERS, CITY_STATES, MCOL, wonders_off, civ_style=None, cs_style=lambda key: 'EUROPEAN'):
    """The rules file of a scenario: world wonders, the Manhattan Project and the Apollo Program pushed to Future Tech, the
    calendar parked (the scenario's Lua keeps the date), START_YEAR, the faction colours PCOL {key: (icon, background)}, the
    donor civs recoloured (and restyled with civ_style), the city-states with colours MCOL and styles cs_style(key)."""
    rules = ['<?xml version="1.0" encoding="utf-8"?>', f'<!-- {comment} -->', '<GameData>', '  <Buildings>']
    for w in wonders_off: rules.append(f'    <Update><Where Type="{w}" /><Set PrereqTech="TECH_FUTURE_TECH" /></Update>')
    rules += ['  </Buildings>', '  <Projects>', '    <Update><Where Type="PROJECT_MANHATTAN_PROJECT" /><Set TechPrereq="TECH_FUTURE_TECH" /></Update>',
              '    <Update><Where Type="PROJECT_APOLLO_PROGRAM" /><Set TechPrereq="TECH_FUTURE_TECH" /></Update>', '  </Projects>',
              '  <GameSpeed_Turns>', '    <Delete GameSpeedType="GAMESPEED_STANDARD" />',
              '    <Row><GameSpeedType>GAMESPEED_STANDARD</GameSpeedType><MonthIncrement>1</MonthIncrement><TurnsPerIncrement>100000</TurnsPerIncrement></Row>',
              '    <Delete GameSpeedType="GAMESPEED_QUICK" />',
              '    <Row><GameSpeedType>GAMESPEED_QUICK</GameSpeedType><MonthIncrement>1</MonthIncrement><TurnsPerIncrement>100000</TurnsPerIncrement></Row>',
              '  </GameSpeed_Turns>', '  <Defines>', f'    <Update><Where Name="START_YEAR" /><Set Value="{year}" /></Update>', '  </Defines>', '  <Colors>']
    for k, (icon, bg) in PCOL.items():
        for suf, h in (('ICON', icon), ('BG', bg)):
            r, g, b = rgb(h); rules.append(f'    <Row><Type>COLOR_PLAYER_{prefix}_{k}_{suf}</Type><Red>{r:.3f}</Red><Green>{g:.3f}</Green><Blue>{b:.3f}</Blue><Alpha>1</Alpha></Row>')
    rules += ['  </Colors>', '  <PlayerColors>']
    for k in PCOL: rules.append(f'    <Row><Type>PLAYERCOLOR_{prefix}_{k}</Type><PrimaryColor>COLOR_PLAYER_{prefix}_{k}_ICON</PrimaryColor><SecondaryColor>COLOR_PLAYER_{prefix}_{k}_BG</SecondaryColor><TextColor>COLOR_PLAYER_WHITE_TEXT</TextColor></Row>')
    rules += ['  </PlayerColors>', '  <Civilizations>']
    style = ''
    if civ_style:
        st, suffix, pre = ART_STYLES[civ_style]; style = f' ArtStyleType="{st}" ArtStyleSuffix="{suffix}" ArtStylePrefix="{pre}"'
    for p in PLAYERS: rules.append(f'    <Update><Where Type="{p["civ"]}" /><Set DefaultPlayerColor="{p["color"]}"{style} /></Update>')
    rules += ['  </Civilizations>', '  <MinorCivilizations>']
    for i, (key, name, mtype, trait, lo, la, popk) in enumerate(CITY_STATES):
        tk = f'TXT_KEY_CITYSTATE_{prefix}_{key}'; st, suffix, pre = ART_STYLES[cs_style(key)]
        rules.append(f'    <Row><Type>{mtype}</Type><Description>{tk}</Description><Civilopedia>{tk}</Civilopedia><ShortDescription>{tk}</ShortDescription><Adjective>{tk}</Adjective>'
                     f'<ArtDefineTag>ART_DEF_CIVILIZATION_MINOR</ArtDefineTag><DefaultPlayerColor>{MCOL[i]}</DefaultPlayerColor>'
                     f'<ArtStyleType>{st}</ArtStyleType><ArtStyleSuffix>{suffix}</ArtStyleSuffix><ArtStylePrefix>{pre}</ArtStylePrefix><MinorCivTrait>{trait}</MinorCivTrait></Row>')
    rules += ['  </MinorCivilizations>', '  <MinorCivilization_CityNames>']
    for key, name, mtype, trait, lo, la, popk in CITY_STATES: rules.append(f'    <Row><MinorCivType>{mtype}</MinorCivType><CityName>TXT_KEY_CITY_{prefix}_{key}</CityName></Row>')
    rules += ['  </MinorCivilization_CityNames>', '  <MinorCivilization_Flavors>']
    for key, name, mtype, trait, lo, la, popk in CITY_STATES:
        for fl, v in (('FLAVOR_CITY_DEFENSE', 9), ('FLAVOR_DEFENSE', 9), ('FLAVOR_GROWTH', 4), ('FLAVOR_GOLD', 5), ('FLAVOR_PRODUCTION', 5)):
            rules.append(f'    <Row><MinorCivType>{mtype}</MinorCivType><FlavorType>{fl}</FlavorType><Flavor>{v}</Flavor></Row>')
    rules += ['  </MinorCivilization_Flavors>', '</GameData>', '']
    return '\n'.join(rules)


def leader_art(here, out_dir, prefix, title, leaders_xml, LEADER_ART):
    """Copy the DDS files of art/out (built by art/build_art.py) and art/src/CREDITS.txt into the mod and write the static
    leader scenes and leaders_xml: portrait atlas, faction emblem atlases and Dawn of Man images for LEADER_ART
    [(leader, civilization, key)] (the Firaxis Civil War technique). Returns (art_files, scene_files), empty without art/out."""
    art = os.path.join(here, 'art', 'out'); art_files = []
    if os.path.isdir(art):
        for f in sorted(glob.glob(os.path.join(art, '*.dds'))):
            shutil.copy(f, os.path.join(out_dir, os.path.basename(f))); art_files.append(os.path.basename(f))
        shutil.copy(os.path.join(here, 'art', 'src', 'CREDITS.txt'), os.path.join(out_dir, 'CREDITS.txt'))
    scene_files = []
    if art_files:
        for i, (ld, cv, key) in enumerate(LEADER_ART):
            fn = f'{prefix}_{key}_Scene.xml'; scene_files.append(fn)
            open(os.path.join(out_dir, fn), 'w').write(f'<?xml version="1.0" encoding="utf-8"?>\n<LeaderScene FallbackImage="{prefix}_Scene_{key}.dds">\n</LeaderScene>\n')
        lx = ['<?xml version="1.0" encoding="utf-8"?>', f'<!-- {title}: static leader scenes, portrait atlas, faction emblems and Dawn of Man images (Firaxis Civil War technique). -->', '<GameData>', '  <IconTextureAtlases>']
        for size in (256, 128, 64): lx.append(f'    <Row><Atlas>{prefix}_LEADER_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Leaders{size}.dds</Filename><IconsPerRow>{len(LEADER_ART)}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
        for size in (256, 128, 80, 64, 45, 32): lx.append(f'    <Row><Atlas>{prefix}_CIV_COLOR_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_CivColor{size}.dds</Filename><IconsPerRow>{len(LEADER_ART)}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
        for size in (128, 64, 48, 32, 24, 16): lx.append(f'    <Row><Atlas>{prefix}_CIV_ALPHA_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_CivWhite{size}.dds</Filename><IconsPerRow>{len(LEADER_ART)}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
        lx += ['  </IconTextureAtlases>', '  <Leaders>']
        for i, (ld, cv, key) in enumerate(LEADER_ART): lx.append(f'    <Update><Where Type="{ld}" /><Set ArtDefineTag="{prefix}_{key}_Scene.xml" PortraitIndex="{i}" IconAtlas="{prefix}_LEADER_ATLAS" /></Update>')
        lx += ['  </Leaders>', '  <Civilizations>']
        for i, (ld, cv, key) in enumerate(LEADER_ART): lx.append(f'    <Update><Where Type="{cv}" /><Set PortraitIndex="{i}" IconAtlas="{prefix}_CIV_COLOR_ATLAS" AlphaIconAtlas="{prefix}_CIV_ALPHA_ATLAS" DawnOfManImage="{prefix}_DOM_{key}.dds" /></Update>')
        lx += ['  </Civilizations>', '</GameData>', '']
        open(os.path.join(out_dir, leaders_xml), 'w').write('\n'.join(lx))
    return art_files, scene_files


def modinfo_files(out_dir, base, ui_files, art_files, scene_files):
    """The <Files> rows of the modinfo (with MD5s) for the mod `base` (Spain1936: Spain1936.Civ5Map, Spain1936_Rules.xml, ...)
    and the UpdateDatabase line of its leaders file (empty without art). Returns (files_xml, leaders_db)."""
    def filerow(fn, imp): return f'    <File md5="{md5(os.path.join(out_dir, fn))}" import="{imp}">{fn}</File>'
    files_xml = '\n'.join([filerow(f'{base}.Civ5Map', 1), filerow(f'{base}_Rules.xml', 0)] + [filerow(fn, 0) for fn in ui_files if os.path.exists(os.path.join(out_dir, fn))]
                          + ([filerow(f'{base}_Leaders.xml', 0), filerow('CREDITS.txt', 0)] if art_files else []) + [filerow(f, 1) for f in scene_files] + [filerow(f, 1) for f in art_files])
    leaders_db = f'      <UpdateDatabase>{base}_Leaders.xml</UpdateDatabase>\n' if art_files else ''
    return files_xml, leaders_db


# ============================================================== preview
def draw_rivers(preview, river):
    d, pcorners = preview.draw, preview.pcorners
    H, W = river.shape
    for y in range(H):
        for x in range(W):
            rv = river[y, x]
            if not rv & 7: continue
            pc = pcorners(x, y)
            if rv & 1: d.line([pc[0], pc[5]], fill=(40, 90, 255), width=1)
            if rv & 2: d.line([pc[4], pc[5]], fill=(40, 90, 255), width=1)
            if rv & 4: d.line([pc[3], pc[4]], fill=(40, 90, 255), width=1)


def draw_roads(preview, route, city_at, neighbors, fill=(135, 80, 35), width=2):
    """Roads (Railways.ROAD) as brown lines from hex centre to hex centre: each road hex to its road, railway and city neighbours."""
    d, pcenter = preview.draw, preview.pcenter
    H, W = route.shape
    for y in range(H):
        for x in range(W):
            if route[y, x] != Railways.ROAD: continue
            for v in neighbors(x, y):
                vx, vy = v
                if v in city_at or (route[vy, vx] == Railways.RAILROAD) or (route[vy, vx] == Railways.ROAD and (vy, vx) > (y, x)):
                    d.line([pcenter(x, y), pcenter(vx, vy)], fill=fill, width=width)


def draw_units(preview, units, OCOL, BARB, NAVAL, CIVIL, AIR, outline=lambda owner: (0, 0, 0)):
    """Barbarians as black triangles, ships as rings, land units as squares in their owner's colour; no air units or civilians."""
    d, pcenter = preview.draw, preview.pcenter
    for u in units:
        cx, cy = pcenter(u['x'], u['y']); oc = OCOL.get(u['owner'], (160, 160, 160))
        if u['owner'] == BARB: d.polygon([(cx - 3, cy + 3), (cx + 3, cy + 3), (cx, cy - 3)], fill=(0, 0, 0), outline=(255, 255, 255))
        elif u['type'] in NAVAL: d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], outline=oc)
        elif u['type'] not in CIVIL and u['type'] not in AIR: d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=oc, outline=outline(u['owner']))


def draw_cities(preview, CITIES, city_tiles, label_popk):
    """Cities as white dots (the majors' capitals magenta), named when capitals or of at least label_popk thousand."""
    d, pcenter = preview.draw, preview.pcenter
    for ci, (name, lo, la, pl, popk, tags) in enumerate(CITIES):
        cx, cy = pcenter(*city_tiles[ci])
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255) if 'cap' not in tags or pl >= 32 else (255, 0, 255), outline=(0, 0, 0))
        if popk >= label_popk or 'cap' in tags: d.text((cx + 4, cy - 5), name, fill=(255, 255, 255))
