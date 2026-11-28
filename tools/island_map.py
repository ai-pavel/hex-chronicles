"""The machinery the island scenarios (Canarias 1400, Hawaii 1778) share: an equirectangular grid of km-sized hexes over the
islands, land, elevation and depth sampled from one ETOPO raster, islands as connected land masses, shallow sills between them,
natural wonders at their real sites, per-island resource placement, the scenario records of the .Civ5Map, the leader-art XML,
the modinfo file list and the preview.

    geo = IslandMap((lon_min, lon_max, lat_min, lat_max), lat0, ky, hex_km)
    landfrac, emean, emax, emin, depth = geo.sample(etopo_at)
    island, centres = geo.label_islands(is_land, ISLANDS, emax)

Everything a scenario decides for itself (climate, which resources where, players, uniques) stays in its generator. A scenario
without city-states passes empty lists, which gives the same map as before they were supported.
"""
import glob, math, os, shutil, struct, sys
from collections import defaultdict, deque
import numpy as np
from hexgrid import HexGrid, HexPreview, hexdist, rnd
from civ5map import bitset, cfix, md5, pow2

NONE = 0xFF
TERRAINS = ['TERRAIN_GRASS', 'TERRAIN_PLAINS', 'TERRAIN_DESERT', 'TERRAIN_TUNDRA', 'TERRAIN_SNOW', 'TERRAIN_COAST', 'TERRAIN_OCEAN']
GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN = range(7)
FEATURES = ['FEATURE_ICE', 'FEATURE_JUNGLE', 'FEATURE_MARSH', 'FEATURE_OASIS', 'FEATURE_FLOOD_PLAINS', 'FEATURE_FOREST', 'FEATURE_FALLOUT']
ICE, JUNGLE, MARSH, OASIS, FLOOD, FOREST, FALLOUT = range(7)
WONDERS = ['FEATURE_CRATER', 'FEATURE_FUJI', 'FEATURE_MESA', 'FEATURE_REEF', 'FEATURE_VOLCANO', 'FEATURE_GIBRALTAR', 'FEATURE_GEYSER', 'FEATURE_FOUNTAIN_YOUTH',
           'FEATURE_POTOSI', 'FEATURE_EL_DORADO', 'FEATURE_SRI_PADA', 'FEATURE_MT_SINAI', 'FEATURE_MT_KAILASH', 'FEATURE_ULURU', 'FEATURE_LAKE_VICTORIA', 'FEATURE_KILIMANJARO', 'FEATURE_SOLOMONS_MINES']
WID = {w.split('_', 1)[1]: i for i, w in enumerate(WONDERS)}
MOUNTAIN_WONDERS = {'FUJI', 'VOLCANO', 'SRI_PADA', 'MT_KAILASH', 'KILIMANJARO', 'MT_SINAI', 'GIBRALTAR'}


def pick(x, y, salt, wts):
    """A key of wts {key: weight} drawn by the tile's deterministic random number."""
    r = rnd(x, y, salt); s = sum(wts.values()) or 1; acc = 0; last = None
    for k, v in wts.items():
        acc += v / s; last = k
        if r < acc: return k
    return last


class IslandMap:
    """Equirectangular projection at lat0 (ky km per degree of latitude), hexes hex_km wide over the lon/lat box."""

    def __init__(self, box, lat0, ky, hex_km):
        self.box = LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = box
        self.KX = 111.32 * math.cos(math.radians(lat0)); self.KY = ky
        self.XMAX, self.YMAX = self.proj(LON_MAX, LAT_MAX)
        self.HW = HW = hex_km; self.W = W = int(round(self.XMAX / HW)); self.HR = HR = HW / math.sqrt(3); self.ROWH = 1.5 * HR
        self.H = H = int(math.ceil((self.YMAX - 2 * HR) / self.ROWH)) + 1
        print(f'grid {W}x{H} = {W*H} tiles, hex {HW:.1f} km, extent {self.XMAX:.0f} x {self.YMAX:.0f} km')
        self.grid = HexGrid(W, H, HW)

    def proj(self, lon, lat): return (lon - self.box[0]) * self.KX, (lat - self.box[2]) * self.KY
    def lonlat(self, px, py): return self.box[0] + px / self.KX, self.box[2] + py / self.KY
    def hex_ll(self, lon, lat): return self.grid.hex_at(*self.proj(lon, lat))

    def ring(self, t, r):
        """The tiles within r hexes of t."""
        W, H = self.W, self.H
        return [(x, y) for y in range(max(0, t[1] - r), min(H, t[1] + r + 1)) for x in range(max(0, t[0] - r), min(W, t[0] + r + 1)) if hexdist((x, y), t) <= r]

    def find_tile(self, lon, lat, pred, radius=3):
        """The first tile satisfying pred(x, y) breadth-first from the hex of (lon, lat), up to radius hexes away."""
        h0 = self.hex_ll(lon, lat)
        if h0 is None: return None
        seen = {h0}; q = deque([(h0, 0)])
        while q:
            t, d = q.popleft()
            if pred(*t): return t
            if d >= radius: continue
            for nb in self.grid.neighbors(*t):
                if nb not in seen: seen.add(nb); q.append((nb, d + 1))
        return None

    def sample(self, etopo_at):
        """Per hex from about 40 ETOPO samples: land fraction, mean / max / min elevation of its land, mean depth of its sea."""
        W, H, HW, HR = self.W, self.H, self.HW, self.HR
        SAMP = np.array([(i, j) for i in np.linspace(-0.45, 0.45, 7) for j in np.linspace(-0.5, 0.5, 7) if abs(i) * 2 + abs(j) <= 1.15])
        landfrac = np.zeros((H, W)); emean = np.zeros((H, W)); emax = np.zeros((H, W)); emin = np.zeros((H, W)); depth = np.zeros((H, W))
        print('sampling hexes...')
        for y in range(H):
            for x in range(W):
                cx, cy = self.grid.center(x, y)
                lo, la = self.lonlat(cx + SAMP[:, 0] * HW, cy + SAMP[:, 1] * 2 * HR)
                e = etopo_at(lo, la); land = e > 0
                landfrac[y, x] = land.mean()
                if land.any(): emean[y, x] = e[land].mean(); emax[y, x] = e[land].max(); emin[y, x] = e[land].min()
                if (~land).any(): depth[y, x] = e[~land].mean()
        return landfrac, emean, emax, emin, depth

    def label_islands(self, is_land, ISLANDS, emax):
        """island[y, x]: the index in ISLANDS [(key, name, (lon, lat))] of the land mass a tile belongs to (each mass goes to the
        ISLANDS centre nearest its own), -1 at sea. Returns (island, centres {index: (x, y) mean of its hex centres})."""
        W, H, center, neighbors = self.W, self.H, self.grid.center, self.grid.neighbors
        island = np.full((H, W), -1, int); seen = set()
        for y in range(H):
            for x in range(W):
                if not is_land[y, x] or (x, y) in seen: continue
                comp = []; q = deque([(x, y)]); seen.add((x, y))
                while q:
                    t = q.popleft(); comp.append(t)
                    for nb in neighbors(*t):
                        if is_land[nb[1], nb[0]] and nb not in seen: seen.add(nb); q.append(nb)
                cx = sum(center(*t)[0] for t in comp) / len(comp); cy = sum(center(*t)[1] for t in comp) / len(comp)
                k = min(range(len(ISLANDS)), key=lambda i: (self.proj(*ISLANDS[i][2])[0] - cx) ** 2 + (self.proj(*ISLANDS[i][2])[1] - cy) ** 2)
                for t in comp: island[t[1], t[0]] = k
        centres = {}
        for i, (k, name, _) in enumerate(ISLANDS):
            ys, xs = np.where(island == i)
            if not len(xs): print(f'  {name}: no hexes (merged into a neighbour)'); continue
            centres[i] =(float(np.mean([center(x, y)[0] for x, y in zip(xs, ys)])), float(np.mean([center(x, y)[1] for x, y in zip(xs, ys)])))
            print(f'  {name}: {len(xs)} hexes ({len(xs) * self.HW * self.HW * math.sqrt(3) / 2:.0f} km2), highest {emax[island == i].max():.0f} m')
        return island, centres

    def shore(self, island, is_land, i):
        return [(x, y) for y in range(self.H) for x in range(self.W) if island[y, x] == i and any(not is_land[b, a] for a, b in self.grid.neighbors(x, y))]

    def cut_sills(self, island, IKEY, CROSSINGS, is_land, terrain):
        """Shallow sills: coast tiles along the shortest crossing between each pair of CROSSINGS, walked greedily by hex distance and
        widened to about two tiles, so that embarked units can cross after Optics (the real channels are deep ocean)."""
        neighbors = self.grid.neighbors
        for a, b in CROSSINGS:
            sa, sb = self.shore(island, is_land, IKEY[a]), self.shore(island, is_land, IKEY[b])
            ta, tb = min(((p, q) for p in sa for q in sb), key=lambda pq: hexdist(*pq))
            cur = ta; path = []
            while cur != tb:
                cur = min(neighbors(*cur), key=lambda n: (hexdist(n, tb), rnd(n[0], n[1], 'sill'))); path.append(cur)
            for t in path:
                for u in [t] + neighbors(*t):
                    if not is_land[u[1], u[0]] and rnd(u[0], u[1], 'sillw') < 0.7: terrain[u[1], u[0]] = COAST
            for t in path:
                if not is_land[t[1], t[0]]: terrain[t[1], t[0]] = COAST

    def place_wonders(self, NATURAL_WONDERS, island, IKEY, is_land, wonder, feature, elev, terrain, to_plains):
        """NATURAL_WONDERS [(island key, name, donor wonder, (lon, lat), needs coast)] on the nearest fitting tile of their island.
        to_plains = (terrains, wonders): those wonders turn those terrains under them to plains. Returns {name: tile}."""
        neighbors = self.grid.neighbors; wonder_tiles = {}
        for key, name, w, (lon, lat), coast in NATURAL_WONDERS:
            def ok(x, y, coast=coast, key=key):
                if not is_land[y, x] or island[y, x] != IKEY[key] or wonder[y, x] != NONE: return False
                if coast and not any(not is_land[b, a] for a, b in neighbors(x, y)): return False
                return True
            t = self.find_tile(lon, lat, ok, 4)
            if t is None: raise SystemExit('no tile for wonder ' + name)
            wonder[t[1], t[0]] = WID[w]; feature[t[1], t[0]] = NONE; elev[t[1], t[0]] = 2 if w in MOUNTAIN_WONDERS else 0
            if terrain[t[1], t[0]] in to_plains[0] and w in to_plains[1]: terrain[t[1], t[0]] = PLAINS
            wonder_tiles[name] = t
        print(f'  {len(wonder_tiles)} natural wonders placed')
        return wonder_tiles


class Resources:
    """Resource placement per island, kept 2 hexes from the tiles in `keep_clear` (starts and city-states)."""

    def __init__(self, geo, RID, island, is_land, terrain, wonder, resource, resamt, keep_clear):
        self.geo, self.RID, self.island, self.is_land, self.terrain = geo, RID, island, is_land, terrain
        self.wonder, self.resource, self.resamt, self.keep_clear = wonder, resource, resamt, keep_clear

    def place(self, res, t, amt=1):
        self.resource[t[1], t[0]] = self.RID[res]; self.resamt[t[1], t[0]] = amt

    def candidates(self, i, pred):
        island, resource, wonder = self.island, self.resource, self.wonder
        return [(x, y) for y in range(self.geo.H) for x in range(self.geo.W) if island[y, x] == i and resource[y, x] == NONE and wonder[y, x] == NONE and pred(x, y)]

    def spread(self, i, res, n, pred, amt=1, salt='', mind=3):
        """Up to n of res on island i where pred(x, y), in a deterministic random order, at least mind hexes apart."""
        cs = sorted(self.candidates(i, pred), key=lambda t: rnd(t[0], t[1], res + salt)); placed = []
        for t in cs:
            if len(placed) >= n: break
            if all(hexdist(t, u) >= mind for u in placed) and all(hexdist(t, s) >= 2 for s in self.keep_clear): placed.append(t); self.place(res, t, amt)
        return len(placed)

    def sea(self, i, quota):
        """The sea resources of island i: quota {resource: count} on free coast tiles within two hexes of it, 3 hexes apart."""
        geo, island, is_land, terrain, resource = self.geo, self.island, self.is_land, self.terrain, self.resource
        W, H = geo.W, geo.H; near = []
        for y in range(H):
            for x in range(W):
                if is_land[y, x] or terrain[y, x] != COAST or resource[y, x] != NONE: continue
                if any(0 <= a < W and 0 <= b < H and island[b, a] == i for a, b in geo.ring((x, y), 2)): near.append((x, y))
        sea = sorted(near, key=lambda t: rnd(t[0], t[1], 'sea')); placed = []
        for res, q in quota.items():
            for t in sea:
                if q <= 0: break
                if resource[t[1], t[0]] == NONE and all(hexdist(t, u) >= 3 for u in placed): self.place(res, t); placed.append(t); q -= 1


def place_huts(geo, is_land, elev, wonder, resource, owner, keep_clear, IMPROVEMENTS):
    """Ancient ruins, placed here rather than by the game's randomiser: about one per 25 land tiles, unowned, 3 hexes from the tiles
    in keep_clear and 4 from each other. Returns the improvement array."""
    improvement = np.full((geo.H, geo.W), NONE, np.uint8); huts = []
    for y in range(geo.H):
        for x in range(geo.W):
            if is_land[y, x] and elev[y, x] < 2 and wonder[y, x] == NONE and resource[y, x] == NONE and rnd(x, y, 'hut') < 0.08 \
               and all(hexdist((x, y), s) >= 3 for s in keep_clear) and owner[y, x] == NONE and all(hexdist((x, y), h) >= 4 for h in huts):
                improvement[y, x] = IMPROVEMENTS.index('IMPROVEMENT_GOODY_HUT'); huts.append((x, y))
    print(f'  {len(huts)} ancient ruins')
    return improvement


# ============================================================== scenario records of the .Civ5Map
def unit_records(units, UID, city_at):
    """The unit block: units [{type, owner, x, y}] chained per tile; settlers and workers are civilians, a warrior in a city its garrison.
    Returns (unit_data, tile_units)."""
    tile_units = defaultdict(list)
    for i, u in enumerate(units): tile_units[(u['x'], u['y'])].append(i)
    next_of = {}
    for lst in tile_units.values():
        for a, b in zip(lst, lst[1:]): next_of[a] = b
    ucap = pow2(len(units) + 1); urec = bytearray()
    for i in range(ucap):
        if i < len(units):
            u = units[i]
            status = 0x01 if u['type'] not in ('SETTLER', 'WORKER') else 0
            if (u['x'], u['y']) in city_at and u['type'] == 'WARRIOR': status |= 0x04   # garrison
            urec += struct.pack('<HHIIIBBBB', next_of.get(i, 0xFFFF), 0xFFFF, 0, 100000, UID[u['type']], u['owner'], 0, status, 0)
            urec += bytes(64)
        else:
            urec += struct.pack('<HHIIIBBBB', i + 1 if i + 1 < ucap else 0xFFFF, 0xFFFF, 0, 0, 0xFFFFFFFF, 0, 0, 0, 0) + bytes(64)
    return struct.pack('<I', len(units)) + bytes(urec), tile_units


def city_records(CITY_STATES, BUILDINGS):
    """One size-3 city with a monument and walls per city-state (named after its key); the majors start without cities."""
    ccap = pow2(len(CITY_STATES) + 1); crec = bytearray(); BID = {b: i for i, b in enumerate(BUILDINGS)}
    for i in range(ccap):
        if i < len(CITY_STATES):
            crec += cfix(CITY_STATES[i][0].title(), 64) + struct.pack('<BBHI', 32 + i, 0, 3, 100000) + bitset(['BUILDING_MONUMENT', 'BUILDING_WALLS'], BID, 64)
        else: crec += bytes(136)
    return struct.pack('<I', len(CITY_STATES)) + bytes(crec)


def player_records(PLAYERS, prefix, starts, POLICIES, CITY_STATES, city_tiles):
    P = len(PLAYERS); player_data = b''
    for i, p in enumerate(PLAYERS):
        player_data += bitset([], {n: k for k, n in enumerate(POLICIES)}, 32)
        player_data += cfix(p['leader'], 64) + cfix(p['name'], 64) + cfix(p['civ'], 64) + cfix(f"PLAYERCOLOR_{prefix}_{p['key']}", 64) + cfix('ERA_ANCIENT', 64) + cfix('HANDICAP_PRINCE', 64)
        player_data += struct.pack('<IIIIBB2s', 0, 0, starts[i][0], starts[i][1], i, 1, b'\0\0')
    for i, (key, mtype, trait, pos) in enumerate(CITY_STATES):
        player_data += bytes(32) + cfix('', 64) + cfix('', 64) + cfix(mtype, 64) + cfix('PLAYERCOLOR_MINOR_WHITE', 64) + cfix('ERA_ANCIENT', 64) + cfix('HANDICAP_CHIEFTAIN', 64)
        player_data += struct.pack('<IIIIBB2s', 0, 0, city_tiles[i][0], city_tiles[i][1], P + i, 0, b'\0\0')
    return player_data


def plot_records(geo, city_at, tile_units, owner, improvement):
    plot_data = bytearray()
    for y in range(geo.H):
        for x in range(geo.W):
            uid = tile_units[(x, y)][0] if (x, y) in tile_units else 0xFFFF
            plot_data += struct.pack('<HHBBBB', city_at.get((x, y), 0xFFFF), uid, owner[y, x], improvement[y, x], NONE, NONE)
    return bytes(plot_data)


# ============================================================== mod files
RELIGIONS = ['BUDDHISM', 'CHRISTIANITY', 'CONFUCIANISM', 'HINDUISM', 'ISLAM', 'JUDAISM', 'SHINTO', 'SIKHISM', 'TAOISM', 'TENGRIISM', 'ZOROASTRIANISM', 'ORTHODOXY', 'PROTESTANTISM']


def copy_files(here, out_dir, ui_files, vfs_files):
    """The ui/ files and CREDITS.txt into the mod, then the DDS files of art/out. Returns the art file names."""
    for fn in ui_files + vfs_files: shutil.copy(os.path.join(here, 'ui', fn), os.path.join(out_dir, fn))
    shutil.copy(os.path.join(here, 'CREDITS.txt'), os.path.join(out_dir, 'CREDITS.txt'))
    art_files = []
    for f in sorted(glob.glob(os.path.join(here, 'art', 'out', '*.dds'))):
        shutil.copy(f, os.path.join(out_dir, os.path.basename(f))); art_files.append(os.path.basename(f))
    return art_files


def leader_art(here, out_dir, prefix, title, leaders_xml, PLAYERS, DONOR_LEADER, art_files):
    """The generated leader art wired in (Firaxis Civil War technique): static scenes, portrait atlas, civ symbols and Dawn of Man
    images, plus the unique unit, building and improvement icons and the religion symbols when art/build_art.py made them.
    Returns the scene files (none without art)."""
    NP = len(PLAYERS); scene_files = []
    if not art_files: return scene_files
    for p in PLAYERS:
        fn = f"{prefix}_{p['key']}_Scene.xml"; scene_files.append(fn)
        open(os.path.join(out_dir, fn), 'w').write(f'<?xml version="1.0" encoding="utf-8"?>\n<LeaderScene FallbackImage="{prefix}_Scene_{p["key"]}.dds">\n</LeaderScene>\n')
    lx = ['<?xml version="1.0" encoding="utf-8"?>', f'<!-- {title}: generated leader art wired in (Firaxis Civil War technique): static scenes, portrait atlas, civ symbols, Dawn of Man images. -->', '<GameData>', '  <IconTextureAtlases>']
    for size in (256, 128, 64): lx.append(f'    <Row><Atlas>{prefix}_LEADER_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Leaders{size}.dds</Filename><IconsPerRow>{NP}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
    for size in (256, 128, 80, 64, 45, 32): lx.append(f'    <Row><Atlas>{prefix}_CIV_COLOR_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_CivColor{size}.dds</Filename><IconsPerRow>{NP}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
    for size in (128, 64, 48, 32, 24, 16): lx.append(f'    <Row><Atlas>{prefix}_CIV_ALPHA_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_CivWhite{size}.dds</Filename><IconsPerRow>{NP}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
    lx += ['  </IconTextureAtlases>', '  <Leaders>']
    for i, p in enumerate(PLAYERS): lx.append(f'    <Update><Where Type="{DONOR_LEADER[p["key"]]}" /><Set ArtDefineTag="{prefix}_{p["key"]}_Scene.xml" PortraitIndex="{i}" IconAtlas="{prefix}_LEADER_ATLAS" /></Update>')
    lx += ['  </Leaders>', '  <Civilizations>']
    for i, p in enumerate(PLAYERS): lx.append(f'    <Update><Where Type="{p["civ"]}" /><Set PortraitIndex="{i}" IconAtlas="{prefix}_CIV_COLOR_ATLAS" AlphaIconAtlas="{prefix}_CIV_ALPHA_ATLAS" DawnOfManImage="{prefix}_DOM_{p["key"]}.dds" /></Update>')
    lx += ['  </Civilizations>']
    if f'{prefix}_Units256.dds' in art_files:   # unique unit and building icons (art/build_art.py)
        sys.path.insert(0, os.path.join(here, 'text')); import uniques
        nu = len(uniques.UNITS)   # one icon per unique unit, clones and renamed donor units alike
        lx += ['  <IconTextureAtlases>']
        for size in (256, 128, 80, 64, 45, 32): lx.append(f'    <Row><Atlas>{prefix}_UNIT_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Units{size}.dds</Filename><IconsPerRow>{nu}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
        lx.append(f'    <Row><Atlas>{prefix}_UNIT_FLAG_ATLAS</Atlas><IconSize>32</IconSize><Filename>{prefix}_UnitFlags32.dds</Filename><IconsPerRow>{nu}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
        nb = len([b for b in uniques.BUILDINGS if b['base']])
        for size in (256, 128, 64, 45): lx.append(f'    <Row><Atlas>{prefix}_BUILDING_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Buildings{size}.dds</Filename><IconsPerRow>{nb}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
        lx += ['  </IconTextureAtlases>', '  <Units>']
        # a unit with a base is the scenario's own (UNIT_<prefix>_<key>); one without renames a stock unit (unit_type)
        for i, u in enumerate(uniques.UNITS): lx.append(f'    <Update><Where Type="{f"UNIT_{prefix}_" + u["key"] if u["base"] else u["unit_type"]}" /><Set PortraitIndex="{i}" IconAtlas="{prefix}_UNIT_ATLAS" UnitFlagAtlas="{prefix}_UNIT_FLAG_ATLAS" UnitFlagIconOffset="{i}" /></Update>')
        lx += ['  </Units>', '  <Buildings>']
        for i, b in enumerate([b for b in uniques.BUILDINGS if b['base']]): lx.append(f'    <Update><Where Type="BUILDING_{prefix}_{b["key"]}" /><Set PortraitIndex="{i}" IconAtlas="{prefix}_BUILDING_ATLAS" /></Update>')
        lx += ['  </Buildings>']
        imps = [b for b in uniques.BUILDINGS if b.get('improvement')]
        if imps:
            lx += ['  <IconTextureAtlases>']
            for size in (256, 64): lx.append(f'    <Row><Atlas>{prefix}_IMPROVEMENT_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Improvements{size}.dds</Filename><IconsPerRow>{len(imps)}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
            for size in (64, 45): lx.append(f'    <Row><Atlas>{prefix}_ACTION_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Actions{size}.dds</Filename><IconsPerRow>{len(imps)}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>')
            lx += ['  </IconTextureAtlases>', '  <Improvements>'] + [f'    <Update><Where Type="{b["improvement"]}" /><Set PortraitIndex="{i}" IconAtlas="{prefix}_IMPROVEMENT_ATLAS" /></Update>' for i, b in enumerate(imps)]
            lx += ['  </Improvements>', '  <Builds>'] + [f'    <Update><Where Type="{b["build"]}" /><Set IconIndex="{i}" IconAtlas="{prefix}_ACTION_ATLAS" /></Update>' for i, b in enumerate(imps)] + ['  </Builds>']
    if f'{prefix}_Religions128.dds' in art_files:   # the stock religions become the islands' cults (names in the text file, symbols here)
        lx += ['  <IconTextureAtlases>'] + [f'    <Row><Atlas>{prefix}_RELIGION_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{prefix}_Religions{size}.dds</Filename><IconsPerRow>{len(RELIGIONS)}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>' for size in (128, 80, 64, 48, 32, 24, 16)]
        lx += ['  </IconTextureAtlases>', '  <Religions>'] + [f'    <Update><Where Type="RELIGION_{r}" /><Set PortraitIndex="{i}" IconAtlas="{prefix}_RELIGION_ATLAS" /></Update>' for i, r in enumerate(RELIGIONS)] + ['  </Religions>']
    lx += ['</GameData>', '']
    open(os.path.join(out_dir, leaders_xml), 'w').write('\n'.join(lx))
    print(f'  art: {len(art_files)} textures, {len(scene_files)} scenes')
    return scene_files


def modinfo_files(out_dir, base, ui_files, vfs_files, art_files, scene_files):
    """The <Files> rows of the modinfo with MD5s, and the UpdateDatabase line of the leaders file (empty without art)."""
    FILES = [(f'{base}.Civ5Map', 1)] + [(fn, 0) for fn in ui_files] + [(fn, 1) for fn in vfs_files] + [('CREDITS.txt', 0)]
    if art_files: FILES += [(f'{base}_Leaders.xml', 0)] + [(f, 1) for f in scene_files] + [(f, 1) for f in art_files]
    files_xml = '\n'.join(f'    <File md5="{md5(os.path.join(out_dir, fn))}" import="{imp}">{fn}</File>' for fn, imp in FILES)
    leaders_db = f'      <UpdateDatabase>{base}_Leaders.xml</UpdateDatabase>\n' if art_files else ''
    return files_xml, leaders_db


def draw_preview(path, geo, terrain, feature, elev, wonder, resource, PLAYERS, starts, wonder_tiles, CITY_STATES, city_tiles):
    """The preview PNG: terrain, relief, wonders (magenta), resources (white dots), starts (gold), city-states (white)."""
    W, H = geo.W, geo.H
    preview = HexPreview(W, H, 7, (24, 60, 120)); img, d = preview.img, preview.draw
    TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (170, 170, 150), SNOW: (240, 240, 240), COAST: (70, 140, 210), OCEAN: (24, 60, 120)}
    pcenter, pcorners = preview.pcenter, preview.pcorners
    for y in range(H):
        for x in range(W):
            col = TCOL[terrain[y, x]]
            if feature[y, x] == FOREST: col = tuple(int(c * 0.6) for c in col)
            if feature[y, x] == JUNGLE: col = (30, 110, 60)
            if feature[y, x] == OASIS: col = (60, 190, 120)
            d.polygon(pcorners(x, y), fill=col); cx, cy = pcenter(x, y)
            if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
            elif elev[y, x] == 1: d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], outline=(100, 70, 40))
            if wonder[y, x] != NONE: d.rectangle([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 0, 255))
            elif resource[y, x] != NONE: d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=(255, 255, 255))
    for p, s in zip(PLAYERS, starts):
        cx, cy = pcenter(*s); d.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 215, 0), outline=(0, 0, 0)); d.text((cx + 6, cy - 6), p['name'], fill=(255, 230, 120))
    for name, t in wonder_tiles.items():
        cx, cy = pcenter(*t); d.text((cx + 5, cy + 2), name, fill=(255, 150, 255))
    for (key, *_), t in zip(CITY_STATES, city_tiles):
        cx, cy = pcenter(*t); d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255), outline=(0, 0, 0)); d.text((cx + 6, cy - 6), key.title(), fill=(255, 255, 255))
    img.save(path); print('preview', path)
