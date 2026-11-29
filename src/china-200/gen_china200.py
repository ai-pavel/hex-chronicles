#!/usr/bin/env python3
"""China 200: Civilization V scenario map of China in Jian'an 5 (200 AD), on the eve of Guandu.

Region: 103-122 E on 25 N and 102-124 E on 40 N, 24.4-40.8 N, from Chengdu and Jincheng to the Yellow Sea west of Korea and from
Dai and Ji to Guiyang, 64 hexes wide (about 30 km per hex, 68 rows). The Yangtze from the sea up to Jiangzhou and Bodao, the Han up to Xiangyang, the Xiang up to Linxiang (Changsha) and the
Gan up to Nanchang are burnt into the map as one-hex-wide water channels joined to the sea; the Yellow River (along its Eastern Han
course below Mengjin), the Wei, the Huai and the rest are ordinary rivers.
Data: Natural Earth 10m (land, lakes, rivers), NOAA ETOPO 2022 relief, Koppen-Geiger climate; the cities are the commandery seats
of the Hou Hanshu treatise on commanderies with its 140 AD census, scaled for the wars of the 190s.
Sides (200 AD): the Han Court of Cao Cao (China donor), Hebei of Yuan Shao (Greece), Jiangdong of Sun Quan (England), Jing of Liu Biao
(Siam), Yi of Liu Zhang (Inca), Xiliang of Ma Teng (Mongolia), Hanzhong of Zhang Lu (Ethiopia); three city-states; barbarians.
One turn = one year; Quick speed; domination only, no timed victories.
"""
import heapq, json, os, re, shutil, struct, sys
from collections import Counter, deque
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from hexgrid import HexPreview, hexdist, rnd  # noqa: E402
from civ5map import bitset, cfix, relbits, team_records, tile_bytes, write_map  # noqa: E402
from scenario_map import (AlbersMap, etopo_sampler, koppen_sampler, hex_samples, trace_rivers, river_test, own_coastal_water, civ_pop,  # noqa: E402
                          Railways, draw_roads, unit_records, city_records, contact_pairs, plot_records, rules_xml, leader_art, modinfo_files, mountain_passes, thin_cities,
                          draw_rivers, draw_units, draw_cities, NONE, TERRAINS, FEATURES, WONDERS, RESOURCES, RID,
                          GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN, JUNGLE, MARSH, FLOOD, FOREST)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('HEX_DATA', os.path.join(HERE, '..', '..', 'data'))        # tools/fetch_data.py
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
CACHE = os.environ.get('HEX_CACHE', os.path.join(DATA, 'cache'))                    # hex sampling cache
MOD_NAME = 'China 200'
PREFIX = 'C200'
OUT_DIR = os.path.join(HERE, 'mod', 'China 200 (v 3)')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MAP = os.path.join(OUT_DIR, 'China200.Civ5Map')
OUT_PNG = os.path.join(HERE, 'China200_preview.png')

# ============================================================== projection / grid (Albers equal-area conic)
geo = AlbersMap(lon0=110.0, lats=(25.0, 38.0), lat_origin=31.0, box=(103.157, 122.165, 24.964, 40.275), width=64)
LON_MIN, LON_MAX, LAT_MIN, LAT_MAX = geo.box
W, H, HW = geo.W, geo.H, geo.HW
assert W <= 160 and H <= 114, (W, H)   # the largest maps tested in the game
proj, hex_ll, lonlat, find_tile = geo.proj, geo.hex_ll, geo.lonlat, geo.find_tile
center, neighbors = geo.grid.center, geo.grid.neighbors

# ============================================================== sides
# Major players (map slot order). Donor civs are chosen for their traits; names and leaders are replaced by the text file.
PLAYERS = [
    dict(key='CAO', civ='CIVILIZATION_CHINA', leader='Cao Cao', name='Han Court', color='PLAYERCOLOR_C200_CAO', gold=600),
    dict(key='YUAN', civ='CIVILIZATION_GREECE', leader='Yuan Shao', name='Hebei', color='PLAYERCOLOR_C200_YUAN', gold=800),
    dict(key='SUN', civ='CIVILIZATION_ENGLAND', leader='Sun Quan', name='Jiangdong', color='PLAYERCOLOR_C200_SUN', gold=400),
    dict(key='LIUBIAO', civ='CIVILIZATION_SIAM', leader='Liu Biao', name='Jing', color='PLAYERCOLOR_C200_LIUBIAO', gold=600),
    dict(key='LIUZHANG', civ='CIVILIZATION_INCA', leader='Liu Zhang', name='Yi', color='PLAYERCOLOR_C200_LIUZHANG', gold=500),
    dict(key='MA', civ='CIVILIZATION_MONGOL', leader='Ma Teng', name='Xiliang', color='PLAYERCOLOR_C200_MA', gold=300),
    dict(key='ZHANG', civ='CIVILIZATION_ETHIOPIA', leader='Zhang Lu', name='Hanzhong', color='PLAYERCOLOR_C200_ZHANG', gold=300),
]
PIDX = {p['key']: i for i, p in enumerate(PLAYERS)}
CAO, YUAN, SUN, LIUBIAO, LIUZHANG, MA, ZHANG = range(7)
NP = len(PLAYERS)
BARB = 96
# city-states: key, capital (city name), minor civ type, trait, lon, lat (filled from the city table)
CITY_STATES = [
    ('XIONGNU', 'Pingyang', 'MINOR_CIV_C200_XIONGNU', 'MINOR_TRAIT_MILITARISTIC'),      # the Southern Xiongnu court of Huchuquan
    ('HANSUI', 'Jincheng', 'MINOR_CIV_C200_HANSUI', 'MINOR_TRAIT_MILITARISTIC'),        # Han Sui at Jincheng (Yunwu), Ma Teng's partner
    ('SONGJIAN', 'Fuhan', 'MINOR_CIV_C200_SONGJIAN', 'MINOR_TRAIT_CULTURED'),           # Song Jian, "King of the Pacified River"
]
NCS = len(CITY_STATES)
CSIDX = {c[0]: i for i, c in enumerate(CITY_STATES)}
HOLDER = dict(PIDX, **{c[0]: 32 + i for i, c in enumerate(CITY_STATES)})

# ============================================================== cities
# The commandery seats of 200 AD and the towns the events name: name | hanzi | lon | lat | holder | 140 AD census of the commandery
# or commanderies the city stands for (persons, thousands; Hou Hanshu, treatise on commanderies) | cities sharing that figure | war
# factor | tags (cap: side capital; fort: walled stronghold; port: on open water or a channel; E W N S: the bank of a channel).
# Population in 200 = census / share * factor: about 0.1 for the ravaged Central Plain (Luoyang burned in 190, Nanyang, Runan,
# Chen, Yingchuan), 0.2-0.4 for Yan, Xu, Guanzhong, Qing and Ji, 0.4-0.8 for the south and Yi, which took in refugees, 1 or more on
# the thinly registered frontier. Coordinates are the Han seats' modern positions.
CITY_TABLE = """
Luoyang|洛陽|112.62|34.72|CAO|1011|1|0.05|fort
Huai|懷|113.40|35.10|CAO|802|1|0.25|
Anyi|安邑|111.22|35.10|CAO|770|1|0.25|
Huayin|華陰|110.08|34.56|CAO|100|1|0.4|fort
Chang'an|長安|108.88|34.31|CAO|431|1|0.25|fort
Xu|許|113.80|34.07|CAO|1437|1|0.15|cap fort
Chen|陳|114.88|33.73|CAO|1548|1|0.1|
Runan|平輿|114.63|32.96|CAO|2101|1|0.1|
Qiao|譙|115.78|33.85|CAO|683|2|0.25|
Pei|相|116.78|33.90|CAO|493|2|0.25|
Lu|魯|116.98|35.60|CAO|849|1|0.25|
Chenliu|陳留|114.62|34.70|CAO|869|1|0.2|
Puyang|濮陽|115.02|35.70|CAO|603|1|0.25|fort
Changyi|昌邑|116.10|35.20|CAO|1712|1|0.15|
Xiapi|下邳|117.95|34.10|CAO|611|1|0.3|fort
Kaiyang|開陽|118.35|35.10|CAO|1277|1|0.25|
Huaiyin|淮陰|119.02|33.60|CAO|410|1|0.4|
Wan|宛|112.53|33.00|CAO|2440|1|0.1|fort
Shouchun|壽春|116.78|32.57|CAO|432|1|0.2|fort
Hefei|合肥|117.25|31.85|CAO|60|1|1.0|
Ye|鄴|114.35|36.33|YUAN|884|1|0.5|cap fort
Xindu|信都|115.55|37.55|YUAN|1257|1|0.4|
Nanpi|南皮|116.70|38.03|YUAN|1741|1|0.3|
Lunu|盧奴|115.00|38.52|YUAN|658|1|0.4|
Yuanshi|元氏|114.52|37.77|YUAN|631|1|0.4|
Yijing|易京|116.00|39.00|YUAN|300|1|0.3|fort
Ji|薊|116.35|39.88|YUAN|1350|1|0.3|
Dai|代|114.65|39.85|YUAN|177|1|0.6|
Tuyin|土垠|118.20|39.80|YUAN|53|1|1.0|
Feiru|肥如|118.95|39.98|YUAN|82|1|1.0|
Jinyang|晉陽|112.48|37.72|YUAN|200|1|0.7|
Zhangzi|長子|112.87|36.12|YUAN|127|1|0.7|fort
Yinguan|陰館|112.80|39.20|YUAN|249|1|0.4|
Linzi|臨淄|118.35|36.85|YUAN|1769|1|0.25|
Pingyuan|平原|116.43|37.17|YUAN|1763|1|0.25|
Dongpingling|東平陵|117.35|36.70|YUAN|689|1|0.3|
Huang|黃|120.50|37.60|YUAN|484|1|0.4|port
Wu|吳|120.62|31.32|SUN|701|1|0.6|cap
Wancheng|皖|116.57|30.63|SUN|425|1|0.3|fort
Wanling|宛陵|118.75|30.95|SUN|631|1|0.4|
Moling|秣陵|118.78|32.05|SUN|100|1|0.8|port S
Kuaiji|山陰|120.58|30.00|SUN|300|1|0.6|
Yin|鄞|121.50|29.70|SUN|80|1|0.8|port
Zhang'an|章安|121.38|28.72|SUN|60|1|0.8|port
Dongye|東冶|119.30|26.08|SUN|40|1|1.0|port
Jian'an|建安|118.32|27.03|SUN|40|1|1.0|
Chaisang|柴桑|115.97|29.68|SUN|200|1|0.6|port S
Nanchang|南昌|115.89|28.68|SUN|900|1|0.4|port E
Luling|廬陵|114.85|26.85|SUN|300|1|0.5|
Gan|贛|114.93|25.85|SUN|100|1|0.6|
Xiangyang|襄陽|112.14|32.02|LIUBIAO|300|1|0.8|cap fort port S
Jiangling|江陵|112.19|30.35|LIUBIAO|448|1|0.6|fort port N
Yiling|夷陵|111.29|30.70|LIUBIAO|100|1|0.6|port N
Xiakou|夏口|114.30|30.60|LIUBIAO|265|1|0.6|fort port N
Baqiu|巴丘|113.10|29.37|LIUBIAO|150|1|0.6|port S
Changsha|臨湘|112.97|28.20|LIUBIAO|1059|1|0.25|port E
Lingling|泉陵|111.60|26.43|LIUBIAO|1002|1|0.15|
Guiyang|郴|113.03|25.78|LIUBIAO|501|1|0.25|
Wuling|臨沅|111.70|29.03|LIUBIAO|251|1|0.4|
Chengdu|成都|104.06|30.67|LIUZHANG|1350|1|0.4|cap
Fu|涪|104.73|31.47|LIUZHANG|509|1|0.5|
Jiameng|葭萌|105.65|32.32|LIUZHANG|80|1|0.8|fort
Langzhong|閬中|105.97|31.58|LIUZHANG|300|1|0.5|
Dangqu|宕渠|106.90|31.00|LIUZHANG|200|1|0.5|
Jiangzhou|江州|106.55|29.57|LIUZHANG|586|1|0.5|port N
Yufu|魚復|109.50|31.05|LIUZHANG|100|1|0.6|fort port N
Nan'an|南安|103.76|29.56|LIUZHANG|250|1|0.5|
Bodao|僰道|104.62|28.77|LIUZHANG|160|1|0.5|port N
Mei|郿|107.76|34.27|MA|93|1|0.6|cap fort
Jicheng|冀|105.25|34.74|MA|130|1|0.8|
Linjing|臨涇|107.25|35.60|MA|48|1|1.0|
Xiabian|下辨|105.70|33.75|MA|82|1|0.8|
Nanzheng|南鄭|107.03|33.07|ZHANG|267|1|0.6|cap fort
Xicheng|西城|109.03|32.68|ZHANG|60|1|0.8|
Shangyong|上庸|110.20|32.20|ZHANG|40|1|1.0|
Pingyang|平陽|111.52|36.08|XIONGNU|100|1|0.6|cap
Jincheng|允吾|102.75|36.25|HANSUI|19|1|1.5|cap
Fuhan|枹罕|103.20|35.60|SONGJIAN|30|1|1.0|cap
"""
POP_CAP = 230   # thousands: no city starts above population 12 (civ_pop), a Classical start
CITIES = []
for line in CITY_TABLE.strip().split('\n'):
    name, zh, lo, la, holder, census, share, factor, tags = line.split('|')
    popk = float(census) / int(share) * float(factor)
    CITIES.append((name, float(lo), float(la), HOLDER[holder], min(popk, POP_CAP), tags))
HANZI = {l.split('|')[0]: l.split('|')[1] for l in CITY_TABLE.strip().split('\n')}
CS_POS = {c[0]: (c[1], c[2]) for c in CITIES}
CITY_STATES = [(k, cap, mt, tr, *CS_POS[cap], next(c[4] for c in CITIES if c[0] == cap)) for k, cap, mt, tr in CITY_STATES]
names = [c[0] for c in CITIES]; assert len(names) == len(set(names)), [n for n in names if names.count(n) > 1]
for i in range(NP): assert sum(1 for c in CITIES if c[3] == i and 'cap' in c[5]) == 1, PLAYERS[i]['key']
for i in range(NCS): assert sum(1 for c in CITIES if c[3] == 32 + i and 'cap' in c[5]) == 1, CITY_STATES[i][0]

# ============================================================== rasters
print('rasterizing land / lakes...')
LAND = geo.rasterize(json.load(open(f'{DATA}/ne_10m_land.geojson'))['features'], lambda f: 255) > 127
# natural lakes only: Hongze, Gaoyou, Weishan and Dongping formed after the Yellow River took the Huai in 1194, the rest are reservoirs.
# Dongting and Poyang are taken as Natural Earth draws them; in Han times Dongting was part of the larger Yunmeng marshes and the
# Pengli marsh lay north of today's Poyang.
LAKE_NAMES = {'Tai Hu', 'Poyang Hu', 'Daguan Hu', 'Long Hu', 'Po Hu', 'Chao Hu', 'Dongting Hu', 'Hong Hu', 'Liangzi Hu'}
LAKES = geo.rasterize(json.load(open(f'{DATA}/ne_10m_lakes.geojson'))['features'], lambda f: 255 if f['properties'].get('name') in LAKE_NAMES else None) > 127
FACT = np.zeros(LAND.shape, np.uint8)   # holders come from the cities, not from regions

print('loading ETOPO / Koppen...')
etopo_at = etopo_sampler(f'{DATA}/etopo_cn.tif', 84.0, 52.0, 0.05, 1040, 700)   # bbox 84..136 E, 17..52 N at 0.05 deg
kop_at = koppen_sampler(f'{DATA}/koppen/Koeppen-Geiger-ASCII.txt', geo.box)
landfrac, lakefrac, emean, emax, relief, depth, fact, clim = hex_samples(geo, os.path.join(CACHE, f'china200_sample_{W}x{H}_' + '_'.join(f'{v:g}' for v in geo.box) + '.pkl'), 'C200_NOCACHE',
                                                                          LAND, FACT, etopo_at, kop_at, LAKES)

# ============================================================== type lists
terrain = np.full((H, W), OCEAN, np.uint8); elev = np.zeros((H, W), np.uint8); feature = np.full((H, W), NONE, np.uint8)
wonder = np.full((H, W), NONE, np.uint8); resource = np.full((H, W), NONE, np.uint8); resamt = np.zeros((H, W), np.uint8); river = np.zeros((H, W), np.uint8)
is_lake = (lakefrac >= 0.5)
is_land = (landfrac >= 0.45) & ~is_lake

# ============================================================== terrain classification
# (lon0, lon1, lat0, lat1, marsh probability): the Yunmeng marshes between Jiangling and Xiakou, the Pengli marsh, the shores of Tai Hu
# and Dongting, the lowlands of the lower Huai, the Daye marsh of Shanyang and Jiyin, the lakes of central Hebei, the Yellow River
# mouth
MARSH_BOXES = [(112.3, 114.3, 29.6, 30.9, 0.40), (115.8, 117.0, 29.0, 30.3, 0.30), (119.8, 121.2, 30.8, 31.8, 0.30), (111.8, 113.2, 28.5, 29.6, 0.30),
               (117.5, 119.8, 32.6, 34.0, 0.30), (115.8, 116.4, 35.1, 35.6, 0.60), (115.8, 117.2, 38.0, 39.2, 0.25), (118.0, 119.2, 37.2, 38.2, 0.30)]
# farmed and cleared: the North China Plain, the Wei valley (Guanzhong), the Chengdu plain, the loess plateau
CLEARED = [(112.5, 119.8, 33.0, 40.2, 0.04), (107.0, 110.5, 34.0, 34.8, 0.04), (103.5, 105.0, 30.2, 31.5, 0.06), (104.0, 112.0, 34.6, 39.5, 0.06)]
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
        rl, mn = relief[y, x], emean[y, x]
        if rl >= 900 or (mn >= 3500 and rl >= 650): elev[y, x] = 2
        elif rl >= 300 or (mn >= 1000 and rl >= 160): elev[y, x] = 1
        comp = clim[y][x]; tot = sum(comp.values()) or 1
        def frac(pred): return sum(v for k, v in comp.items() if pred(k)) / tot
        fA = frac(lambda k: k.startswith('A')); fCw = frac(lambda k: k.startswith('Cw')); fCf = frac(lambda k: k.startswith('Cf') or k.startswith('Cs'))
        fD = frac(lambda k: k.startswith('D')); fBS = frac(lambda k: k.startswith('BS')); fBW = frac(lambda k: k.startswith('BW'))
        fET = frac(lambda k: k == 'ET'); fEF = frac(lambda k: k == 'EF')
        wts = {GRASS: fA * 0.7 + fCf * 0.75 + fCw * 0.6 + fD * 0.35, PLAINS: fA * 0.3 + fCf * 0.25 + fCw * 0.4 + fD * 0.65 + fBS * 0.85,
               DESERT: fBW + fBS * 0.15, TUNDRA: fET, SNOW: fEF}
        if mn >= 3800: wts[TUNDRA] += 0.5          # the Tibetan plateau
        if mn >= 5000: wts[SNOW] += 1.0
        r = rnd(x, y, 'terr'); sw = sum(wts.values()) or 1; acc = 0; t = GRASS
        for k, v in wts.items():
            acc += v / sw
            if r < acc: t = k; break
        terrain[y, x] = t
        if elev[y, x] == 2 or t in (SNOW,): continue
        pf = fCf * 0.30 + fCw * 0.30 + fD * 0.18 + fA * 0.20 + fBS * 0.05 + (0.15 if elev[y, x] == 1 else 0)
        cl = boxval(CLEARED, lo, la)
        if cl is not None and elev[y, x] == 0: pf = cl
        if t in (DESERT, TUNDRA): pf = 0.03 if t == TUNDRA else 0
        pj = 0
        if elev[y, x] == 0 and t == GRASS: pj = fA * 0.55 + (fCw * 0.35 if la < 24.0 else 0)
        pm = boxval(MARSH_BOXES, lo, la, 0) if elev[y, x] == 0 and t != DESERT else 0
        r2 = rnd(x, y, 'feat')
        if r2 < pm: feature[y, x] = MARSH; terrain[y, x] = GRASS              # marsh and jungle stand on grassland only
        elif r2 < pm + pj: feature[y, x] = JUNGLE; terrain[y, x] = GRASS
        elif r2 < pm + pj + pf: feature[y, x] = FOREST

# ============================================================== passes
# The Qinling, the Daba, the Taihang and the gorges are walls of mountains at this scale. The roads that the history of 200-280 runs on
# stay open as hills: the Baoxie and Chencang roads from Hanzhong to the Wei valley, the Ziwu road, the Jinniu road over Jiange from
# Hanzhong to Chengdu, the Mici road to Langzhong, the Wu Pass from Nanyang to Chang'an, the Hu Pass and the Jingxing Pass across the
# Taihang, and the road along the Three Gorges.
PASSES = {
    'Baoxie road': [(107.03, 33.07), (107.05, 33.45), (107.35, 33.95), (107.76, 34.27)],
    'Chencang road': [(106.75, 33.20), (106.50, 33.70), (106.80, 34.10), (107.15, 34.37)],
    'Ziwu road': [(107.80, 33.00), (108.40, 33.40), (108.75, 33.90), (108.88, 34.31)],
    'Jinniu road': [(107.03, 33.07), (106.30, 32.95), (105.80, 32.55), (105.65, 32.32), (105.55, 32.00), (104.73, 31.47)],
    'Mici road': [(107.03, 33.07), (106.80, 32.40), (105.97, 31.58)],
    'Wu Pass': [(112.53, 33.00), (111.50, 33.40), (110.70, 33.65), (109.80, 34.05), (108.88, 34.31)],
    'Hu Pass': [(114.35, 36.33), (113.70, 36.30), (112.87, 36.12)],
    'Jingxing Pass': [(114.52, 37.77), (113.90, 38.00), (113.20, 37.85), (112.48, 37.72)],
    'Qishan road': [(105.70, 33.75), (105.25, 34.40), (105.25, 34.74)],
    'Three Gorges': [(111.29, 30.70), (110.40, 30.95), (109.50, 31.05), (108.40, 30.85), (107.40, 29.85), (106.55, 29.57)],
}
def hex_path(a, b):
    """The straight hex line from a to b."""
    (x0, y0), (x1, y1) = center(*a), center(*b); n = max(1, int(np.hypot(x1 - x0, y1 - y0) / (0.25 * HW))); out = []
    for i in range(n + 1):
        h = geo.grid.hex_at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
        if h and (not out or out[-1] != h): out.append(h)
    return out
PASS_TILES = set()
for nm, pts in PASSES.items():
    hs = [hex_ll(lo, la) for lo, la in pts]; n = 0
    for a, b in zip(hs, hs[1:]):
        for x, y in hex_path(a, b):
            PASS_TILES.add((x, y))
            if is_land[y, x] and elev[y, x] == 2: elev[y, x] = 1; n += 1
            if is_land[y, x] and terrain[y, x] == SNOW: terrain[y, x] = TUNDRA
print(f'  passes: {len(PASSES)} roads kept open, {sum(1 for t in PASS_TILES if is_land[t[1], t[0]])} hexes')

# ============================================================== navigable rivers: one-hex-wide water channels
# The Yangtze from its mouth to Jiangzhou (Chongqing) and on to Bodao (Yibin), where the Min comes in; the Han from Xiakou to Xiangyang;
# the Xiang from the Yangtze through Dongting to Linxiang; the Gan from the Yangtze through Poyang to Nanchang. A channel follows the
# hexes its river crosses: the cheapest path through them between the waypoints (hexes the line touches cost 1, their neighbours 4, any
# other hex 12, open water 0.3). The Huai stays an ordinary river: its lower course and mouth of 200 differ from the line Natural Earth
# draws (shaped by the Yellow River after 1194), and a channel would cut the Xu and Yang provinces of the Han Court apart.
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
    if water: return find_tile(lon, lat, lambda x, y: not is_land[y, x] and terrain[y, x] in (COAST, OCEAN), 4)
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
YANGTZE = river_lines.get(('Yangtze', 1), []) + river_lines.get(('Chang Jiang', 1), [])
burn([(121.60, 31.50, True), (120.30, 31.95, False), (119.45, 32.25, False), (118.75, 32.10, False), (118.35, 31.55, False), (117.80, 30.95, False),
      (117.05, 30.50, False), (116.30, 29.90, False), (115.95, 29.75, False), (115.40, 29.85, False), (114.90, 30.40, False), (114.30, 30.55, False),
      (113.90, 30.00, False), (113.10, 29.45, False), (112.60, 29.70, False), (112.25, 30.25, False), (111.60, 30.40, False), (111.30, 30.65, False),
      (110.40, 30.90, False), (109.50, 30.98, False), (108.40, 30.80, False), (107.40, 29.75, False), (106.55, 29.52, False), (105.45, 28.88, False),
      (104.62, 28.75, False)], YANGTZE, 'Yangtze')
burn([(114.28, 30.55, True), (113.80, 30.55, False), (113.30, 30.60, False), (112.60, 31.15, False), (112.20, 31.70, False), (112.15, 32.05, False)],
     river_lines.get(('Han', 6), []), 'Han')
burn([(113.12, 29.42, True), (112.95, 29.00, False), (112.92, 28.60, False), (112.97, 28.22, False)], river_lines.get(('Xiang', 7), []), 'Xiang')
burn([(116.15, 29.75, True), (116.20, 29.35, False), (116.00, 28.95, False), (115.89, 28.70, False)], river_lines.get(('Gan', 6), []), 'Gan')
for t in channel:
    if resource[t[1], t[0]] != NONE: resource[t[1], t[0]] = NONE

# ============================================================== rivers (the stretches that are not channels)
# The Yellow River below Mengjin follows its Eastern Han course (from Wang Jing's works of 69-70 AD to the 11th century): north of Puyang,
# between Baima and Liyang, past Pingyuan to the sea near Qiansheng; Natural Earth's line of the modern river is cut below 112.9 E.
YELLOW_RIVER_HAN = [(112.60, 34.85), (113.05, 34.93), (113.40, 34.97), (113.85, 35.07), (114.20, 35.25), (114.55, 35.62), (114.95, 35.86),
                    (115.40, 36.06), (115.80, 36.36), (116.15, 36.75), (116.55, 37.08), (117.00, 37.30), (117.60, 37.55), (118.10, 37.75), (118.60, 37.90)]
print('tracing rivers...')
river_feats = [('Huang He (Han course)', YELLOW_RIVER_HAN)]
for (nm, rank), lines in sorted(river_lines.items()):
    if rank > 9 or 'Canal' in nm: continue
    for line in lines:
        part = []
        for lo, la in line:
            h = hex_ll(lo, la)
            wet = h is None or h in channel or any(nb in channel for nb in neighbors(*h))
            if nm == 'Huang' and lo > 112.9: wet = True   # the modern lower course
            if not wet and LON_MIN < lo < LON_MAX and LAT_MIN < la < LAT_MAX: part.append((lo, la)); continue
            if len(part) >= 3: river_feats.append((f'{nm or "r"}{len(river_feats)}', part))
            part = []
        if len(part) >= 3: river_feats.append((f'{nm or "r"}{len(river_feats)}', part))
trace_rivers(geo, river_feats, etopo_at, is_land, river)
has_river = river_test(geo, river)
for y in range(H):
    for x in range(W):
        if is_land[y, x] and terrain[y, x] == DESERT and elev[y, x] == 0 and feature[y, x] == NONE and has_river(x, y): feature[y, x] = FLOOD

# ============================================================== resources
def place_res(res, lon, lat, amt=1, water=False):
    def ok(x, y):
        if resource[y, x] != NONE: return False
        if water: return not is_land[y, x] and (x, y) not in channel and not is_lake[y, x]
        return is_land[y, x] and elev[y, x] != 2 and feature[y, x] != MARSH
    t = find_tile(lon, lat, ok, 2)
    if t is None: print('  !! no tile for', res, lon, lat); return
    resource[t[1], t[0]] = RID[res]; resamt[t[1], t[0]] = amt
    if res in ('IRON', 'COPPER', 'GOLD', 'GEMS', 'SILVER') and elev[t[1], t[0]] == 0 and rnd(*t, 'hill') < 0.6: elev[t[1], t[0]] = 1
    if res in ('WHEAT', 'HORSE', 'COW', 'SHEEP', 'SILK', 'CITRUS', 'SUGAR', 'WINE', 'BANANA') and feature[t[1], t[0]] in (FOREST, MARSH, JUNGLE): feature[t[1], t[0]] = NONE
HAND_RES = [
    # iron: the Han iron offices of Nanyang (Wan), Henan, Taishan, Pengcheng, Hedong and Linqiong in Shu
    ('IRON', 112.45, 33.10, 2), ('IRON', 113.10, 34.75, 2), ('IRON', 117.30, 36.10, 2), ('IRON', 117.30, 34.30, 2), ('IRON', 111.60, 35.40, 2), ('IRON', 103.46, 30.41, 2),
    # copper of Danyang and of Zhuti
    ('COPPER', 118.40, 31.00, 1), ('COPPER', 103.10, 26.10, 1),
    # salt: the salt lake of Anyi (Xie), the brine wells of Shu, the sea salt of Qi, Bohai and the Wu coast
    ('SALT', 110.95, 35.00, 1), ('SALT', 104.77, 29.35, 1), ('SALT', 118.80, 37.30, 1), ('SALT', 117.60, 38.40, 1), ('SALT', 120.90, 32.30, 1),
    # horses: Liang and the way to Hexi, Bing and the Xianbei borders, Anding, the Yan border
    ('HORSE', 105.80, 35.30, 2), ('HORSE', 102.30, 37.70, 2), ('HORSE', 112.30, 39.40, 2), ('HORSE', 114.70, 40.30, 2),
    ('HORSE', 107.40, 35.80, 2), ('HORSE', 117.00, 40.40, 2),
    # silk: the brocade of Shu, the silks of Qi and of Xiangyi (Chenliu), mulberries of Jing; lacquer and dyes of Shu and Jing as dye
    ('SILK', 104.10, 30.85, 1), ('SILK', 118.10, 36.70, 1), ('SILK', 115.00, 34.40, 1), ('SILK', 112.30, 30.50, 1), ('DYE', 103.80, 30.30, 1), ('DYE', 111.80, 29.30, 1),
    # oranges of Jiangling and Shu, the grape wine of Liang
    ('CITRUS', 112.00, 30.10, 1), ('CITRUS', 106.30, 29.80, 1), ('CITRUS', 119.80, 29.40, 1), ('WINE', 102.70, 37.80, 1),
    # wheat and millet of the north plain and Guanzhong
    ('WHEAT', 114.90, 35.30, 1), ('WHEAT', 116.40, 36.60, 1), ('WHEAT', 108.40, 34.50, 1), ('WHEAT', 115.10, 37.90, 1), ('WHEAT', 113.80, 34.40, 1),
    ('WHEAT', 116.20, 34.00, 1), ('WHEAT', 111.70, 35.60, 1),
    # stone and marble: Taishan, the Taihang
    ('MARBLE', 117.10, 36.10, 1), ('STONE', 113.50, 35.60, 1),
    # sea: the Bohai, the Yellow Sea, the Zhejiang and Fujian coast
    ('FISH', 119.30, 38.60, 1), ('FISH', 121.50, 37.90, 1), ('FISH', 120.30, 35.30, 1), ('FISH', 122.20, 30.20, 1), ('FISH', 120.30, 26.80, 1),
    ('CRAB', 121.60, 31.10, 1), ('WHALE', 123.00, 38.00, 1),
]
for res, lo, la, amt in HAND_RES: place_res(res, lo, la, amt, water=res in ('FISH', 'WHALE', 'CRAB', 'PEARLS'))
for y in range(H):
    for x in range(W):
        if resource[y, x] != NONE: continue
        r = rnd(x, y, 'scatter'); lo, la = lonlat(x, y)
        if is_land[y, x]:
            if elev[y, x] == 2: continue
            t, f = terrain[y, x], feature[y, x]
            if f in (FOREST, JUNGLE) and r < 0.05: resource[y, x] = RID['DEER']; resamt[y, x] = 1
            elif f == NONE and t == PLAINS and la > 33 and r < 0.06: resource[y, x] = RID['WHEAT']; resamt[y, x] = 1
            elif f == NONE and t == GRASS and r < 0.04: resource[y, x] = RID['COW']; resamt[y, x] = 1
            elif f == NONE and elev[y, x] == 1 and t in (PLAINS, TUNDRA) and r < 0.06: resource[y, x] = RID['SHEEP']; resamt[y, x] = 1
            elif f == MARSH and 0.95 < r < 0.97: resource[y, x] = RID['FUR']; resamt[y, x] = 1
            elif f in (NONE, FOREST) and la > 39 and 0.97 < r < 0.985: resource[y, x] = RID['FUR']; resamt[y, x] = 1
            elif f in (NONE, FOREST) and 0.985 < r < 0.99: resource[y, x] = RID['STONE']; resamt[y, x] = 1
        elif terrain[y, x] == COAST and (x, y) not in channel and not is_lake[y, x]:
            nl = sum(is_land[b, a] for a, b in neighbors(x, y))
            if (nl > 0 and r < 0.04) or (nl == 0 and r < 0.012): resource[y, x] = RID['FISH']; resamt[y, x] = 1

# ============================================================== cities
# Thin the city list. The rule of every historical map, with no exceptions: no two cities closer than 4 hexes, whatever their sides.
# Towns are taken in order of importance (side capitals, city-state capitals, event towns (ui/China200_Events.lua), the rest by
# population); a town that breaks the rule joins the nearest kept city of its holder (population added), or is dropped if none is near;
# a key town (capital, event town) moves instead (tools/scenario_map.thin_cities). No event town may be merged away.
MIN_SPACING = 4          # between cities of the same side
MIN_SPACING_KEY = 4      # between two key towns of the same side
MIN_SPACING_FRONT = 4    # between cities of different sides, and the hard floor for any two cities
_lua = open(os.path.join(HERE, 'ui', 'China200_Events.lua'), encoding='utf-8').read()
EVENT_CITIES = set(re.findall(r'"([^"]+)"', ' '.join(re.findall(r'city = (\{[^}]*\}|"[^"]*")', _lua)))) | set(re.findall(r'walls = "([^"]+)"', _lua))
unknown = sorted(n for n in EVENT_CITIES if n not in names and n != 'Jianye')
assert not unknown, f'event towns missing from the city list: {unknown}'
approx = {c[0]: hex_ll(c[1], c[2]) for c in CITIES}
def is_key(c): return 'cap' in c[5] or c[0] in EVENT_CITIES
def tier(c): return 0 if 'cap' in c[5] and c[3] < 32 else 1 if 'cap' in c[5] else 2 if c[0] in EVENT_CITIES else 4
def spacing(a, b):
    if a[3] != b[3]: return MIN_SPACING_FRONT
    return MIN_SPACING_KEY if is_key(a) and is_key(b) else MIN_SPACING
order = sorted(range(len(CITIES)), key=lambda i: (tier(CITIES[i]), -CITIES[i][4], CITIES[i][0]))
def water_next(x, y): return any(not is_land[b, a] for a, b in neighbors(x, y))
kept = []; dropped = []; ABSORBED = {}
def absorb(i, h, pool):
    name, pl = CITIES[i][0], CITIES[i][3]
    same = [j for j in pool if CITIES[j][3] == pl and hexdist(h, pool[j]) <= 6]
    ABSORBED[name] = CITIES[min(same, key=lambda j: (hexdist(h, pool[j]), j))][0] if same else None
for i in order:
    if approx[CITIES[i][0]] is None: print('  !! off the map', CITIES[i][0])
# The channels split the land into masses: a town stays on its own bank, the land mass of its real position or, where that hex is now
# water, the mass found a quarter of a degree towards its bank tag.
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
    return land_id.get(h) if h and is_land[h[1], h[0]] else None
# A key town (capital, event town) too close to a kept city moves up to 2 hexes, to the nearest hex that keeps the rule (land, not
# mountain, its own bank, beside the water for a port); with none, the non-key towns in its way give way.
HOME = {i: bank_of(*c[:3], c[5]) for i, c in enumerate(CITIES) if is_key(c)}
def fits(i, x, y):
    return is_land[y, x] and elev[y, x] != 2 and ('port' not in CITIES[i][5] or water_next(x, y)) and (HOME[i] is None or land_id.get((x, y)) == HOME[i])
pos = {i: approx[c[0]] for i, c in enumerate(CITIES)}
kept, MOVED, GAVE_WAY, LOST = thin_cities(geo, order, pos, lambda i, j: spacing(CITIES[i], CITIES[j]), lambda i: is_key(CITIES[i]), absorb, fits,
                                          movable=lambda j: 'cap' not in CITIES[j][5])
for i in MOVED: approx[CITIES[i][0]] = pos[i]
# Place the kept cities in the same order, each on the nearest fitting land hex to its real position (a port beside open water or a
# channel); the rule is checked against the cities already placed, so it holds on the final plots.
city_tile_of = {}
for i in kept:
    name, lo, la, pl, popk, tags = CITIES[i]
    home = bank_of(name, lo, la, tags)
    if i in MOVED: lo, la = lonlat(*MOVED[i][1])   # a key town moved off its real hex to keep the rule
    def spaced(x, y, i=i): return all(hexdist((x, y), t) >= spacing(CITIES[i], CITIES[j]) for j, t in city_tile_of.items())
    def ok(x, y): return is_land[y, x] and elev[y, x] != 2 and spaced(x, y) and ('port' not in tags or water_next(x, y)) and (home is None or land_id.get((x, y)) == home)
    t = find_tile(lo, la, ok, 2)
    if t is None and 'port' in tags:
        t = find_tile(lo, la, lambda x, y: is_land[y, x] and elev[y, x] != 2 and spaced(x, y) and (home is None or land_id.get((x, y)) == home), 2)
        if t is not None: print('  !! port placed inland:', name)
    if t is None: dropped.append(i); print('  -- no room for', name); continue
    city_tile_of[i] = t
    feature[t[1], t[0]] = NONE; wonder[t[1], t[0]] = NONE
    if terrain[t[1], t[0]] in (SNOW, TUNDRA, DESERT) and not has_river(*t): terrain[t[1], t[0]] = PLAINS
for i in dropped: absorb(i, approx[CITIES[i][0]], city_tile_of)
extra = Counter()
for name, tgt in ABSORBED.items():
    if tgt: extra[tgt] += next(c[4] for c in CITIES if c[0] == name)
print('  key towns moved to keep the rule:', ', '.join(f'{CITIES[i][0]} {MOVED[i][0]}->{city_tile_of.get(i)} ({hexdist(MOVED[i][0], city_tile_of[i]) if i in city_tile_of else "-"} hex)' for i in MOVED) or 'none',
      '; gave way to a key town:', ', '.join(f'{CITIES[i][0]} -> {ABSORBED.get(CITIES[i][0])}' for i in GAVE_WAY) or 'none')
for i, c in LOST: print('  !! key town with no room, merged:', CITIES[i][0], '->', ABSORBED.get(CITIES[i][0]), '; in its way:', ', '.join(CITIES[j][0] for j in c))
idx = sorted(city_tile_of)
city_tiles = [city_tile_of[i] for i in idx]
CITIES = [(c[0], c[1], c[2], c[3], min(POP_CAP, c[4] + extra[c[0]]), c[5]) for c in (CITIES[i] for i in idx)]
city_at = {t: k for k, t in enumerate(city_tiles)}
CNAME = {c[0]: i for i, c in enumerate(CITIES)}
lost_events = sorted(n for n in EVENT_CITIES if n in ABSORBED)
assert not lost_events, f'event towns merged away: {[(n, ABSORBED[n]) for n in lost_events]}'
print(f'  cities: kept {len(CITIES)}, merged {sum(1 for v in ABSORBED.values() if v)}, dropped {sum(1 for v in ABSORBED.values() if not v)}')
print('  merges:', ', '.join(f'{n}->{t}' for n, t in sorted(ABSORBED.items()) if t) or 'none')
print('  dropped:', ', '.join(n for n, t in sorted(ABSORBED.items()) if not t) or 'none')
gaps = [(hexdist(city_tiles[a], city_tiles[b]), spacing(CITIES[a], CITIES[b]), CITIES[a][3] == CITIES[b][3], CITIES[a][0], CITIES[b][0])
        for a in range(len(CITIES)) for b in range(a + 1, len(CITIES))]
bad = [g for g in gaps if g[0] < g[1]]
assert not bad, f'cities too close: {bad}'
print(f'  city spacing (at least {MIN_SPACING_FRONT} between any two, {MIN_SPACING} within a side unless both are key towns): min {min(g[0] for g in gaps)} overall,',
      f'{min(g[0] for g in gaps if g[2])} within a side; key pairs at 3 within a side:', [(g[3], g[4]) for g in gaps if g[2] and g[0] == 3])
ports_inland = [c[0] for i, c in enumerate(CITIES) if 'port' in c[5] and not water_next(*city_tiles[i])]
assert not ports_inland, f'ports without water: {ports_inland}'
# the channel ports must reach the sea: every channel and port hex in one body of water with the mouth of the Yangtze
water_id = {}
for y0 in range(H):
    for x0 in range(W):
        if is_land[y0, x0] or (x0, y0) in water_id: continue
        water_id[(x0, y0)] = (x0, y0); q = deque([(x0, y0)])
        while q:
            for nb in neighbors(*q.popleft()):
                if not is_land[nb[1], nb[0]] and nb not in water_id: water_id[nb] = (x0, y0); q.append(nb)
mouth = water_id[find_tile(122.5, 31.0, lambda x, y: not is_land[y, x], 4)]
assert all(water_id[t] == mouth for t in channel), 'a channel is cut off from the sea'
for name in ('Xiangyang', 'Jiangling', 'Xiakou', 'Chaisang', 'Nanchang', 'Changsha', 'Jiangzhou', 'Bodao', 'Moling', 'Baqiu', 'Yufu', 'Yiling'):
    t = city_tiles[CNAME[name]]
    assert any(not is_land[b, a] and water_id[(a, b)] == mouth for a, b in neighbors(*t)), f'{name} has no water way to the sea'

# ============================================================== ownership
# Each land hex within 4 hexes of a city goes to the holder of the nearest city on the same land mass (ties to the earlier city in order
# of importance); land farther than that belongs to nobody: the Tibetan plateau, the Gobi and the Ordos, the hills of the south.
owner = np.full((H, W), NONE, np.uint8)
rank_of = {CNAME[c[0]]: k for k, c in enumerate(sorted(CITIES, key=lambda c: (tier(c), -c[4], c[0])))}
best = {}
for ci, t in enumerate(city_tiles):
    seen = {t: 0}; q = deque([t])
    while q:
        u = q.popleft(); d = seen[u]
        key = (d, rank_of[ci])
        if u not in best or key < best[u][0]: best[u] = (key, ci)
        if d >= 4: continue
        for v in neighbors(*u):
            if v not in seen and is_land[v[1], v[0]] and land_id.get(v) == land_id.get(t): seen[v] = d + 1; q.append(v)
for (x, y), (key, ci) in best.items(): owner[y, x] = CITIES[ci][3]
for ci, t in enumerate(city_tiles): owner[t[1], t[0]] = CITIES[ci][3]
own_coastal_water(geo, is_land, terrain, owner)

BUILDINGS = ['BUILDING_PALACE', 'BUILDING_MONUMENT', 'BUILDING_GRANARY', 'BUILDING_LIBRARY', 'BUILDING_MARKET', 'BUILDING_BARRACKS', 'BUILDING_WALLS',
             'BUILDING_AQUEDUCT', 'BUILDING_STABLE', 'BUILDING_LIGHTHOUSE', 'BUILDING_WATERMILL']
BID = {b: i for i, b in enumerate(BUILDINGS)}
def city_buildings(ci):
    """Han towns were walled; a monument and a granary in the larger ones, a market and a library in the great ones, barracks in the
    capitals and strongholds, a lighthouse in the larger ports, a water mill on the rivers of the larger towns."""
    name, lo, la, pl, popk, tags = CITIES[ci]; pop = civ_pop(popk); t = city_tiles[ci]; tags = tags.split()
    b = ['BUILDING_WALLS']
    if pop >= 5: b += ['BUILDING_MONUMENT']
    if pop >= 7: b += ['BUILDING_GRANARY']
    if pop >= 9: b += ['BUILDING_MARKET', 'BUILDING_LIBRARY']
    if pop >= 10 and has_river(*t): b += ['BUILDING_WATERMILL']
    if 'cap' in tags: b += ['BUILDING_PALACE', 'BUILDING_MONUMENT']
    if ('cap' in tags or 'fort' in tags) and pl < 32: b += ['BUILDING_BARRACKS']
    if pl == MA: b += ['BUILDING_STABLE']
    if water_next(*t) and 'port' in tags and pop >= 7: b += ['BUILDING_LIGHTHOUSE']
    return sorted(set(b))

# ============================================================== improvements
IMPROVEMENTS = ['IMPROVEMENT_FARM', 'IMPROVEMENT_MINE', 'IMPROVEMENT_PASTURE', 'IMPROVEMENT_CAMP', 'IMPROVEMENT_PLANTATION', 'IMPROVEMENT_QUARRY',
                'IMPROVEMENT_LUMBERMILL', 'IMPROVEMENT_TRADING_POST', 'IMPROVEMENT_FISHING_BOATS', 'IMPROVEMENT_FORT']
IID = {b.split('_', 1)[1]: i for i, b in enumerate(IMPROVEMENTS)}
improvement = np.full((H, W), NONE, np.uint8); route = np.full((H, W), NONE, np.uint8)
RES_IMP = {'WHEAT': 'FARM', 'COW': 'PASTURE', 'SHEEP': 'PASTURE', 'HORSE': 'PASTURE', 'DEER': 'CAMP', 'FUR': 'CAMP', 'IVORY': 'CAMP',
           'IRON': 'MINE', 'COPPER': 'MINE', 'GOLD': 'MINE', 'SILVER': 'MINE', 'SALT': 'MINE', 'STONE': 'QUARRY', 'MARBLE': 'QUARRY',
           'SILK': 'PLANTATION', 'DYE': 'PLANTATION', 'CITRUS': 'PLANTATION', 'WINE': 'PLANTATION', 'INCENSE': 'PLANTATION', 'BANANA': 'PLANTATION',
           'SUGAR': 'PLANTATION', 'SPICES': 'PLANTATION', 'FISH': 'FISHING_BOATS', 'WHALE': 'FISHING_BOATS', 'CRAB': 'FISHING_BOATS', 'PEARLS': 'FISHING_BOATS'}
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
            if feature[y, x] in (FOREST, JUNGLE, MARSH): continue   # no lumber mills before Construction's successors; the woods stay
            elif elev[y, x] == 1:
                if r < 0.20 * dense: improvement[y, x] = IID['MINE']
            elif terrain[y, x] in (GRASS, PLAINS) or feature[y, x] == FLOOD:
                if r < dense * (0.85 if has_river(x, y) else 0.65): improvement[y, x] = IID['FARM']
                elif r < dense * 0.8: improvement[y, x] = IID['TRADING_POST']
# forts at the passes and fords the wars of the period turned on: Guandu, Hulao, Tong Pass, Yangping Pass, Jiange, Ruxu
FORTS = [('Guandu', 114.00, 34.72), ('Hulao', 113.20, 34.85), ('Tong Pass', 110.30, 34.60), ('Yangping Pass', 106.35, 33.15), ('Jiange', 105.55, 32.20), ('Ruxu', 118.20, 31.45)]
for nm, lo, la in FORTS:
    t = find_tile(lo, la, lambda x, y: is_land[y, x] and elev[y, x] != 2 and (x, y) not in city_at and resource[y, x] == NONE, 2)
    if t is None: print('  !! no tile for fort', nm); continue
    improvement[t[1], t[0]] = IID['FORT']; feature[t[1], t[0]] = NONE if feature[t[1], t[0]] in (MARSH, JUNGLE) else feature[t[1], t[0]]
print(f'  {int((improvement != NONE).sum())} improvements, {len(FORTS)} forts')

# ============================================================== roads
# The Han road system, as it stood in 200: the imperial roads from Luoyang and Chang'an (east through Hulao and Chenliu to Xu, Pei and the
# sea; north across the Yellow River at Baima to Ye and on along the foot of the Taihang to Ji; west through the Hangu and Tong passes to
# Chang'an and up the Wei to Longxi; south through Nanyang and Xiangyang to Jiangling), the plank roads of Shu over the Qinling and the
# Daba, the roads of the Central Plain between the commandery seats of Yan, Yu and Xu, and the roads of Jing and Yang along the Yangtze, the
# Xiang and the Gan, as the histories of 190-220 have the armies march them (Guandu, Changban, the Hanzhong and Yiling campaigns) and as the
# historical atlases draw the Eastern Han routes between the commandery seats. First the ten passes, laid hex by hex along their waypoints; then the
# commandery seats, each tied to its natural neighbours on the same bank (the Yangtze, the Han, the Xiang and the Gan are crossed by boat:
# no road spans a channel, and a path much longer than the straight line, round a channel or a bay, is not laid).
roads = Railways(geo, is_land, elev, feature, route, city_at, kind=Railways.ROAD)
def road_snap(lo, la):
    """A pass waypoint: the city within 2 hexes, else its own hex if land (a waypoint in a channel, as along the Three Gorges, is dropped)."""
    h = hex_ll(lo, la)
    near = [t for t in city_at if hexdist(t, h) <= 2]
    if near: return min(near, key=lambda t: (hexdist(t, h), t))
    return h if is_land[h[1], h[0]] else None
for nm, pts in PASSES.items():
    hs = [h for h in (road_snap(lo, la) for lo, la in pts) if h is not None]
    for a, b in zip(hs, hs[1:]):
        if a != b: roads.lay(a, b, (nm,), max_len=2 * hexdist(a, b) + 2)
ROAD = [
    # Yuan Shao's north: Ye - Handan - Changshan (Yuanshi) - Zhongshan - Zhuo - Ji along the Taihang; Ji - Juyong - Dai - Yanmen (Yinguan) -
    # Taiyuan (Jinyang); Ji - Yuyang - Liaoxi (Feiru); Ye - Anping (Xindu) - Bohai (Nanpi); Pingyuan - Qi (Linzi) - Donglai (Huang);
    # Jinyang - Shangdang (Zhangzi) and Jinyang - Pingyang down the Fen to Hedong (Anyi)
    ('Ye', 'Yuanshi'), ('Yuanshi', 'Yijing'), ('Yijing', 'Ji'), ('Ji', 'Dai'), ('Dai', 'Yinguan'), ('Yinguan', 'Jinyang'), ('Ji', 'Feiru'),
    ('Ye', 'Xindu'), ('Xindu', 'Nanpi'), ('Xindu', 'Yuanshi'), ('Nanpi', 'Pingyuan'), ('Pingyuan', 'Linzi'), ('Linzi', 'Huang'), ('Ye', 'Pingyuan'),
    ('Jinyang', 'Zhangzi'), ('Jinyang', 'Pingyang'), ('Pingyang', 'Anyi'),
    # the Central Plain: Luoyang - Hulao - Chenliu - Pei - Xiapi - Guangling (Huaiyin); Chenliu - Dong (Puyang) - Baima to Ye; Puyang -
    # Shanyang (Changyi) - Lu - Langya (Kaiyang) - Xiapi; Luoyang - Yingchuan (Xu) - Runan - Shouchun - Hefei; Chenliu - Xu; Xu - Qiao - Pei;
    # Qiao - Shouchun; Lu - Linzi into Qi
    ('Luoyang', 'Chenliu'), ('Chenliu', 'Puyang'), ('Puyang', 'Ye'), ('Puyang', 'Changyi'), ('Changyi', 'Lu'), ('Lu', 'Kaiyang'), ('Kaiyang', 'Xiapi'),
    ('Changyi', 'Pei'), ('Pei', 'Xiapi'), ('Xiapi', 'Huaiyin'), ('Luoyang', 'Xu'), ('Chenliu', 'Xu'), ('Xu', 'Qiao'), ('Qiao', 'Pei'), ('Xu', 'Runan'),
    ('Runan', 'Shouchun'), ('Qiao', 'Shouchun'), ('Shouchun', 'Hefei'), ('Lu', 'Linzi'),
    # the west: Luoyang - Hangu - Hongnong (Huayin) - Tong Pass - Chang'an; Hedong (Anyi) - the Puban ford - Huayin; Chang'an - Mei - Chencang
    # - Long road - Tianshui (Jicheng) - Longxi (Fuhan) - Jincheng; Chang'an - Beidi (Linjing); Jicheng - Wudu (Xiabian)
    ('Luoyang', 'Huayin'), ('Huayin', "Chang'an"), ('Anyi', 'Huayin'), ("Chang'an", 'Mei'), ('Mei', 'Jicheng'), ('Jicheng', 'Fuhan'), ('Fuhan', 'Jincheng'),
    ("Chang'an", 'Linjing'), ('Jicheng', 'Xiabian'),
    # Nanyang and the Han: Luoyang - Lushan - Wan; Wan - Xu; Wan - Xiangyang - Dangyang - Jiangling; Hanzhong (Nanzheng) - Xicheng - Shangyong
    # down the Han valley to Xiangyang
    ('Luoyang', 'Wan'), ('Wan', 'Xu'), ('Wan', 'Runan'), ('Wan', 'Xiangyang'), ('Xiangyang', 'Jiangling'), ('Nanzheng', 'Xicheng'), ('Xicheng', 'Shangyong'),
    ('Shangyong', 'Xiangyang'),
    # Shu: Jiameng (the Jinniu road) - Fu - Chengdu; Chengdu - Nan'an - Bodao down the Min; Chengdu - Jiangzhou; Langzhong - Dangqu -
    # Jiangzhou down the Jialing and the Qu; Jiangzhou - Yufu (the Three Gorges road) - Yiling - Jiangling
    ('Jiameng', 'Fu'), ('Fu', 'Chengdu'), ('Chengdu', "Nan'an"), ("Nan'an", 'Bodao'), ('Chengdu', 'Jiangzhou'), ('Langzhong', 'Dangqu'),
    ('Dangqu', 'Jiangzhou'), ('Langzhong', 'Fu'), ('Jiangzhou', 'Yufu'), ('Yufu', 'Yiling'), ('Yiling', 'Jiangling'),
    # Jing south of the Yangtze: Xiakou - Baqiu - Changsha - Lingling - Guiyang along the Xiang; Changsha - Guiyang; Wuling west of Dongting
    ('Xiakou', 'Baqiu'), ('Baqiu', 'Changsha'), ('Changsha', 'Lingling'), ('Changsha', 'Guiyang'), ('Lingling', 'Guiyang'), ('Wuling', 'Lingling'),
    # Yang: Wu - Qu'e - Moling (Jianye) - Wanling; Wu - Qiantang - Kuaiji - Zhang'an; Chaisang - Yuzhang (Nanchang) - Luling - Gan up the Gan;
    # Jian'an - Dongye (Hou Guan); Lujiang (Wancheng) - Hefei north of the river; the crossings Chaisang - Xiakou along the south bank and
    # Changsha - Liling - Yichun - Luling into Yuzhang
    ('Wu', 'Moling'), ('Moling', 'Wanling'), ('Wu', 'Wanling'), ('Wu', 'Kuaiji'), ('Kuaiji', "Zhang'an"), ('Chaisang', 'Nanchang'), ('Nanchang', 'Luling'),
    ('Luling', 'Gan'), ("Jian'an", 'Dongye'), ('Kuaiji', "Jian'an"), ('Wancheng', 'Hefei'), ('Chaisang', 'Xiakou'), ('Changsha', 'Luling'),
]
road_pairs = set()
for a, b in ROAD:
    if a not in CNAME or b not in CNAME: print('  !! road endpoint missing', a, b); continue
    road_pairs.add((a, b) if a < b else (b, a))
for a, b in sorted(road_pairs):
    ta, tb = city_tiles[CNAME[a]], city_tiles[CNAME[b]]; roads.lay(ta, tb, (a, b), max_len=int(1.5 * hexdist(ta, tb)) + 2)
wild = int(((route == Railways.ROAD) & ((owner == NONE) | (owner == BARB))).sum())
print(f'  {int((route == Railways.ROAD).sum())} road tiles ({len(road_pairs)} road pairs, {len(PASSES)} passes), {wild} of them on unowned land')

# ============================================================== units
UNITS = ['UNIT_SPEARMAN', 'UNIT_SWORDSMAN', 'UNIT_COMPOSITE_BOWMAN', 'UNIT_ARCHER', 'UNIT_HORSEMAN', 'UNIT_CATAPULT', 'UNIT_TRIREME', 'UNIT_GREAT_GENERAL', 'UNIT_WORKER']
UID = {u.split('_', 1)[1]: i for i, u in enumerate(UNITS)}
PROMOS = ['PROMOTION_DRILL_1', 'PROMOTION_SHOCK_1', 'PROMOTION_COVER_1']
AIR = set(); NAVAL = {'TRIREME'}; CIVIL = {'GREAT_GENERAL', 'WORKER'}
GARRISON = ['DRILL_1', 'COVER_1']   # the walled strongholds
VETERAN = ['SHOCK_1']                # the veterans of Guandu on both sides
DEPLOY = [   # (type, owner, lon, lat, promotions, count)
    # --- the Han Court: Cao Cao's army at Guandu, Liu Yan at Baima and Yu Jin at Yanjin, Xun Yu at Xu, Cao Ren against Runan, Zhong Yao at
    # Chang'an, Zhang Xiu at Wan, Zang Ba in Langya, Chen Deng at Guangling, Liu Fu at Shouchun
    ('SPEARMAN', CAO, 114.00, 34.72, VETERAN, 3), ('SWORDSMAN', CAO, 114.00, 34.72, VETERAN, 2), ('COMPOSITE_BOWMAN', CAO, 114.00, 34.72, [], 2),
    ('HORSEMAN', CAO, 114.00, 34.72, [], 2), ('CATAPULT', CAO, 114.00, 34.72, [], 1), ('GREAT_GENERAL', CAO, 114.00, 34.72, [], 1),
    ('SPEARMAN', CAO, 115.02, 35.70, GARRISON, 1), ('COMPOSITE_BOWMAN', CAO, 114.85, 35.62, [], 1), ('SWORDSMAN', CAO, 114.20, 35.10, [], 1),
    ('SPEARMAN', CAO, 113.80, 34.07, GARRISON, 1), ('HORSEMAN', CAO, 114.63, 33.10, [], 1), ('SWORDSMAN', CAO, 114.80, 33.40, [], 1),
    ('SPEARMAN', CAO, 108.88, 34.31, GARRISON, 1), ('HORSEMAN', CAO, 108.70, 34.40, [], 1), ('SWORDSMAN', CAO, 112.53, 33.00, [], 1), ('HORSEMAN', CAO, 112.53, 33.10, [], 1),
    ('SPEARMAN', CAO, 118.35, 35.10, [], 1), ('SWORDSMAN', CAO, 118.40, 35.30, [], 1), ('COMPOSITE_BOWMAN', CAO, 119.02, 33.60, [], 1), ('TRIREME', CAO, 120.00, 33.80, [], 1),
    ('SPEARMAN', CAO, 116.78, 32.57, [], 1), ('SPEARMAN', CAO, 112.62, 34.72, [], 1),
    ('WORKER', CAO, 113.80, 34.07, [], 2), ('WORKER', CAO, 114.62, 34.70, [], 1),
    # --- Hebei: Yuan Shao's main army at Liyang on the north bank, Shen Pei at Ye, Yuan Tan in Qing, Yuan Xi in You, Gao Gan in Bing
    ('SPEARMAN', YUAN, 114.55, 35.75, VETERAN, 4), ('SWORDSMAN', YUAN, 114.55, 35.75, VETERAN, 3), ('COMPOSITE_BOWMAN', YUAN, 114.55, 35.75, [], 3),
    ('HORSEMAN', YUAN, 114.55, 35.75, [], 3), ('CATAPULT', YUAN, 114.55, 35.75, [], 2), ('GREAT_GENERAL', YUAN, 114.55, 35.75, [], 1),
    ('SPEARMAN', YUAN, 114.35, 36.33, GARRISON, 2), ('SPEARMAN', YUAN, 118.35, 36.85, [], 2), ('COMPOSITE_BOWMAN', YUAN, 118.35, 36.85, [], 1),
    ('SPEARMAN', YUAN, 116.35, 39.88, [], 1), ('HORSEMAN', YUAN, 116.35, 39.88, [], 1), ('SPEARMAN', YUAN, 112.48, 37.72, [], 1), ('HORSEMAN', YUAN, 112.48, 37.72, [], 1),
    ('WORKER', YUAN, 114.35, 36.33, [], 2), ('WORKER', YUAN, 116.70, 38.03, [], 1),
    # --- Jiangdong: the garrison of Wu, Zhou Yu and Cheng Pu at Chaisang with the fleet, Sun Ben at Wancheng, Sun Ce with his guard at Dantu
    ('SPEARMAN', SUN, 120.62, 31.32, [], 1), ('SWORDSMAN', SUN, 120.62, 31.32, [], 1), ('SWORDSMAN', SUN, 118.75, 30.95, [], 1),
    ('SPEARMAN', SUN, 115.97, 29.68, [], 1), ('COMPOSITE_BOWMAN', SUN, 115.97, 29.68, [], 1), ('TRIREME', SUN, 115.97, 29.75, [], 2),
    ('SPEARMAN', SUN, 116.57, 30.63, GARRISON, 1), ('COMPOSITE_BOWMAN', SUN, 115.89, 28.68, [], 1), ('SPEARMAN', SUN, 120.58, 30.00, [], 1),
    ('SWORDSMAN', SUN, 119.40, 32.10, [], 1), ('GREAT_GENERAL', SUN, 119.40, 32.10, [], 1), ('TRIREME', SUN, 118.90, 32.15, [], 1),
    ('WORKER', SUN, 120.62, 31.32, [], 1),
    # --- Jing: Liu Biao's army at Xiangyang, Jiangling, Huang Zu's fleet at Xiakou, the army besieging Zhang Xian north of Changsha
    ('SPEARMAN', LIUBIAO, 112.14, 32.02, GARRISON, 3), ('COMPOSITE_BOWMAN', LIUBIAO, 112.14, 32.02, [], 1), ('HORSEMAN', LIUBIAO, 112.14, 32.02, [], 1), ('TRIREME', LIUBIAO, 112.20, 31.90, [], 1),
    ('SPEARMAN', LIUBIAO, 112.19, 30.35, [], 1), ('TRIREME', LIUBIAO, 112.20, 30.25, [], 1),
    ('SPEARMAN', LIUBIAO, 114.30, 30.60, GARRISON, 1), ('COMPOSITE_BOWMAN', LIUBIAO, 114.30, 30.60, [], 1), ('TRIREME', LIUBIAO, 114.20, 30.50, [], 2),
    ('SPEARMAN', LIUBIAO, 112.95, 28.60, [], 2), ('SWORDSMAN', LIUBIAO, 112.95, 28.60, [], 1),
    ('WORKER', LIUBIAO, 112.14, 32.02, [], 1),
    # --- Yi: Liu Zhang's garrisons; the Dongzhou soldiers at Fu; Jiameng facing Zhang Lu; the fleet at Jiangzhou
    ('SPEARMAN', LIUZHANG, 104.06, 30.67, [], 2), ('COMPOSITE_BOWMAN', LIUZHANG, 104.06, 30.67, [], 1), ('SWORDSMAN', LIUZHANG, 104.73, 31.47, [], 2),
    ('SPEARMAN', LIUZHANG, 105.65, 32.32, GARRISON, 1), ('COMPOSITE_BOWMAN', LIUZHANG, 105.65, 32.32, [], 1), ('SPEARMAN', LIUZHANG, 106.55, 29.57, [], 1),
    ('TRIREME', LIUZHANG, 106.55, 29.50, [], 1), ('SPEARMAN', LIUZHANG, 109.50, 31.05, GARRISON, 1), ('COMPOSITE_BOWMAN', LIUZHANG, 105.97, 31.58, [], 1),
    ('WORKER', LIUZHANG, 104.06, 30.67, [], 1),
    # --- Xiliang: Ma Teng's horse in western Guanzhong and at Jicheng
    ('HORSEMAN', MA, 107.76, 34.27, [], 2), ('SPEARMAN', MA, 107.76, 34.27, GARRISON, 1), ('GREAT_GENERAL', MA, 107.76, 34.27, [], 1),
    ('HORSEMAN', MA, 105.25, 34.74, [], 1), ('COMPOSITE_BOWMAN', MA, 105.25, 34.74, [], 1), ('HORSEMAN', MA, 107.25, 35.60, [], 1), ('SPEARMAN', MA, 105.70, 33.75, [], 1),
    ('WORKER', MA, 107.76, 34.27, [], 1),
    # --- Hanzhong: Zhang Lu's militia at Nanzheng and Yangping Pass, the towns of the upper Han
    ('SPEARMAN', ZHANG, 107.03, 33.07, GARRISON, 2), ('COMPOSITE_BOWMAN', ZHANG, 107.03, 33.07, [], 1), ('SPEARMAN', ZHANG, 106.35, 33.15, [], 1),
    ('ARCHER', ZHANG, 106.30, 33.05, [], 1), ('SPEARMAN', ZHANG, 109.03, 32.68, [], 1), ('SPEARMAN', ZHANG, 110.20, 32.20, [], 1),
    ('WORKER', ZHANG, 107.03, 33.07, [], 1),
    # --- barbarians: the Shanyue of Danyang, Kuaiji and Jian'an, the Black Mountain bands in the Taihang, the Xianbei beyond Dai and
    # Yanmen, the Wuling Man, the Yi of Zhuti south of Bodao, the Di and Qiang of Wudu and Longxi, the Yellow Turbans of Runan and Qing,
    # Zhang Xian's rebels at Changsha
    ('SPEARMAN', BARB, 119.30, 30.30, [], 1), ('SPEARMAN', BARB, 118.00, 29.80, [], 1), ('ARCHER', BARB, 119.60, 28.50, [], 1), ('SPEARMAN', BARB, 117.60, 27.60, [], 1),
    ('SPEARMAN', BARB, 113.80, 37.00, [], 1), ('ARCHER', BARB, 113.60, 36.60, [], 1), ('SPEARMAN', BARB, 113.90, 38.30, [], 1),
    ('HORSEMAN', BARB, 112.50, 40.40, [], 1), ('HORSEMAN', BARB, 115.00, 40.40, [], 1), ('HORSEMAN', BARB, 110.50, 40.30, [], 1),
    ('ARCHER', BARB, 110.50, 28.80, [], 1), ('SPEARMAN', BARB, 110.00, 28.00, [], 1),
    ('SPEARMAN', BARB, 103.80, 27.40, [], 1), ('ARCHER', BARB, 105.20, 27.20, [], 1),
    ('HORSEMAN', BARB, 104.60, 33.60, [], 1), ('HORSEMAN', BARB, 103.80, 34.60, [], 1),
    ('SPEARMAN', BARB, 114.90, 32.70, [], 1), ('SPEARMAN', BARB, 119.00, 36.30, [], 1),
    ('SPEARMAN', BARB, 113.15, 28.30, [], 1), ('SWORDSMAN', BARB, 112.80, 28.05, [], 1),
]
# every city-state keeps a garrison and a worker in its capital, a garrison in its other towns (horse for the steppe peoples)
HORSE_CS = {'XIONGNU', 'HANSUI'}
for i, (key, cap, mtype, trait, lo, la, popk) in enumerate(CITY_STATES):
    DEPLOY.append(('SPEARMAN', 32 + i, lo, la, GARRISON, 1)); DEPLOY.append(('HORSEMAN' if key in HORSE_CS else 'COMPOSITE_BOWMAN', 32 + i, lo, la, [], 1))
    DEPLOY.append(('WORKER', 32 + i, lo, la, [], 1))
for c in CITIES:
    if c[3] >= 32 and 'cap' not in c[5]: DEPLOY.append(('SPEARMAN', c[3], c[1], c[2], [], 1))
units = []
land_occ = set(); naval_occ = set(); civ_occ = set()
# a side's units stand on its own land and on nobody's land; the armies of the Guandu front also on each other's
ALLIES = {CAO: {CAO, YUAN}, YUAN: {YUAN, CAO}}
def place_unit(tp, pl, lo, la, promos):
    allies = ALLIES.get(pl, {pl})
    def ok(x, y):
        o = owner[y, x]
        if pl == BARB: return is_land[y, x] and elev[y, x] != 2 and (x, y) not in city_at and (x, y) not in land_occ and (x, y) not in civ_occ
        if tp in NAVAL: return (not is_land[y, x]) and (x, y) not in naval_occ and (o == NONE or o in allies) and water_id.get((x, y)) is not None
        if not is_land[y, x] or elev[y, x] == 2: return False
        if o != NONE and o not in allies: return False
        if (x, y) in city_at and CITIES[city_at[(x, y)]][3] != pl: return False
        if tp in CIVIL: return (x, y) not in civ_occ
        return (x, y) not in land_occ
    t = find_tile(lo, la, ok, 6 if pl == BARB or tp in NAVAL else 4)
    if t is None: print('  !! cannot place', tp, pl, lo, la); return
    if tp in NAVAL: naval_occ.add(t)
    elif tp in CIVIL: civ_occ.add(t)
    else: land_occ.add(t)
    units.append(dict(type=tp, owner=pl, x=t[0], y=t[1], promos=promos, xp=0))
for tp, pl, lo, la, promos, cnt in DEPLOY:
    for i in range(cnt): place_unit(tp, pl, lo, la, promos)
# at most one military and one civilian unit on a tile at the start (two military units on one tile crash the game on load)
per_tile = Counter((u['x'], u['y'], u['type'] in CIVIL) for u in units)
stacked = [k for k, n in per_tile.items() if n > 1]
assert not stacked, f'stacked units: {stacked}'
STR = {'SPEARMAN': 11, 'SWORDSMAN': 14, 'COMPOSITE_BOWMAN': 7, 'ARCHER': 5, 'HORSEMAN': 12, 'CATAPULT': 7, 'TRIREME': 10}
for pl in list(range(NP)) + [BARB]:
    us = [u for u in units if u['owner'] == pl]
    print(f"  {PLAYERS[pl]['key'] if pl != BARB else 'BARB'}: {len(us)} units, strength {sum(STR.get(u['type'], 0) for u in us)}, {dict(Counter(u['type'] for u in us))}")
print(f"  city-states: {sum(1 for u in units if 32 <= u['owner'] < 64)} units")

# ============================================================== strategic resource balance (horses for the horsemen, iron for the swordsmen and catapults)
UNIT_RES = {'HORSEMAN': 'HORSE', 'SWORDSMAN': 'IRON', 'CATAPULT': 'IRON'}
STRATEGIC = ('IRON', 'HORSE')
# reserve for the event units (ui/China200_Events.lua) and the side's first builds
EVENT_NEED = {CAO: {'HORSE': 6, 'IRON': 8}, YUAN: {'HORSE': 2, 'IRON': 2}, SUN: {'IRON': 6, 'HORSE': 1}, LIUBIAO: {'IRON': 3, 'HORSE': 1},
              LIUZHANG: {'IRON': 6, 'HORSE': 2}, MA: {'HORSE': 8, 'IRON': 1}, ZHANG: {'IRON': 1, 'HORSE': 1}}
DEPOSITS = {CAO: {'HORSE': [(115.5, 34.5), (109.2, 34.6)], 'IRON': [(113.5, 34.3), (117.6, 34.6)]},
            YUAN: {'HORSE': [(115.8, 39.3), (112.9, 38.5)], 'IRON': [(114.0, 37.2)]},
            SUN: {'IRON': [(119.3, 31.2), (116.3, 28.4)], 'HORSE': [(119.8, 31.9)]},
            LIUBIAO: {'IRON': [(112.6, 31.4), (112.3, 27.4)], 'HORSE': [(112.6, 32.4)]},
            LIUZHANG: {'IRON': [(104.4, 30.0), (105.4, 31.3)], 'HORSE': [(103.7, 31.2)]},
            MA: {'HORSE': [(106.6, 34.9), (107.9, 35.3)], 'IRON': [(106.0, 34.2)]},
            ZHANG: {'IRON': [(107.6, 33.0)], 'HORSE': [(106.6, 33.2)]}}
AMOUNT = {'HORSE': 3, 'IRON': 3}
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
            if r == 'IRON' and elev[t[1], t[0]] == 0: elev[t[1], t[0]] = 1
            if feature[t[1], t[0]] in (FOREST, MARSH, JUNGLE): feature[t[1], t[0]] = NONE
            sup[r] += AMOUNT[r]
for y in range(H):
    for x in range(W):
        if owner[y, x] != NONE and owner[y, x] < NP: improve_strategic(x, y)
for pl in range(NP):
    sup = supply_of(pl)
    print(f"  {PLAYERS[pl]['key']} strategic: " + ', '.join(f"{r} {sup[r]}/{need[pl][r]}" for r in STRATEGIC))
# a city walled in by mountains gets a pass: the fewest mountain hexes between it and the main open land of its landmass become hills
mountain_passes(geo, is_land, elev, [(c[0], city_tiles[ci]) for ci, c in enumerate(CITIES)])
# the passes: Hanzhong reaches the Wei valley and Shu over land that is not mountain
def land_path(a, b):
    seen = {a}; q = deque([a])
    while q:
        u = q.popleft()
        if u == b: return True
        for v in neighbors(*u):
            if v not in seen and is_land[v[1], v[0]] and elev[v[1], v[0]] != 2: seen.add(v); q.append(v)
    return False
for a, b in [('Nanzheng', 'Mei'), ('Nanzheng', "Chang'an"), ('Nanzheng', 'Jiameng'), ('Jiameng', 'Chengdu'), ('Wan', "Chang'an"), ('Ye', 'Zhangzi'), ('Yuanshi', 'Jinyang')]:
    assert land_path(city_tiles[CNAME[a]], city_tiles[CNAME[b]]), f'no passable road {a} - {b}'

# ============================================================== scenario data
# All Ancient and Classical techs (Bronze Working, Iron Working, Horseback Riding, Mathematics, Construction, Engineering, Optics, ...);
# research is off.
TECHS = sorted(t for t, e in json.load(open(f'{XMLDIR}/TECH_ERAS.json')).items() if e in ('ERA_ANCIENT', 'ERA_CLASSICAL'))
PLAYER_POLICIES = {k: [] for k in range(NP)}   # everybody starts with no policies: culture buys them from the first turn
POLICIES = sorted({p for v in PLAYER_POLICIES.values() for p in v})
VICTORIES = ['VICTORY_DOMINATION']
GAMEOPTIONS = ['GAMEOPTION_NO_GOODY_HUTS', 'GAMEOPTION_NO_LEAGUES', 'GAMEOPTION_NO_RELIGION', 'GAMEOPTION_NO_HAPPINESS',
               'GAMEOPTION_NO_TUTORIAL', 'GAMEOPTION_DISABLE_START_BIAS', 'GAMEOPTION_NO_SCIENCE', 'GAMEOPTION_POLICY_SAVING']

def player_records(cs_tiles, era='ERA_CLASSICAL'):
    """The player records (tools/scenario_map.player_records with the start era of 200 AD): the majors, then the city-states."""
    out = b''
    for i, p in enumerate(PLAYERS):
        cap = city_tiles[next(ci for ci, c in enumerate(CITIES) if c[3] == i and 'cap' in c[5])]
        out += bitset(PLAYER_POLICIES[i], {n: k for k, n in enumerate(POLICIES)}, 32)
        out += cfix(p['leader'], 64) + cfix(p['name'], 64) + cfix(p['civ'], 64) + cfix(p['color'], 64) + cfix(era, 64) + cfix('HANDICAP_PRINCE', 64)
        out += struct.pack('<IIIIBB2s', 0, p['gold'], cap[0], cap[1], i, 1, b'\0\0')
    for i, (key, cap_name, mtype, trait, lo, la, popk) in enumerate(CITY_STATES):
        t = cs_tiles[i]
        out += bytes(32) + cfix('', 64) + cfix('', 64) + cfix(mtype, 64) + cfix('PLAYERCOLOR_MINOR_WHITE', 64) + cfix(era, 64) + cfix('HANDICAP_CHIEFTAIN', 64)
        out += struct.pack('<IIIIBB2s', 0, 200, t[0], t[1], NP + i, 0, b'\0\0')
    return out

P = NP; CS = NCS; T = P + CS
unit_data, tile_units = unit_records(units, UID, PROMOS, CIVIL, AIR, city_at)
city_data = city_records(CITIES, city_buildings, BID)
contact = contact_pairs(P, CS)
# war in 200: Cao Cao and Yuan Shao, Sun and Liu Biao (the feud with Huang Zu since 191), Liu Zhang and Zhang Lu (the break of 200).
# Nothing is locked: every side may make war or peace with any other at any time. Open borders: Yuan Shao and Liu Biao, nominal allies.
war = [(CAO, YUAN), (SUN, LIUBIAO), (LIUZHANG, ZHANG)]
open_borders = [(YUAN, LIUBIAO)]
rel = relbits(contact, T) + relbits(war, T) + relbits([], T) + relbits(open_borders, T) + relbits([], T)
influence = bytes(P * 64 * 4)
visibility = b'\xff' * ((W * H * T + 7) // 8)
team_data = team_records(T, TECHS)
player_data = player_records([city_tiles[CNAME[c[1]]] for c in CITY_STATES])
plot_data = plot_records(W, H, city_at, tile_units, owner, improvement, route)

# ============================================================== write map
write_map(OUT_MAP, width=W, height=H, players=P, city_states=CS, name=MOD_NAME, world_size='WORLDSIZE_HUGE', speed='GAMESPEED_QUICK', year=200,
          description=('Jian\'an 5 (200 AD). China on the eve of Guandu at ~%d km per hex, from Longxi and Chengdu to the Yellow Sea and from Dai and Ji to Guiyang: '
                       'Cao Cao with the Han emperor at Xu against Yuan Shao, Sun Quan in Jiangdong, Liu Biao in Jing, Liu Zhang in Yi, Ma Teng in Xiliang '
                       'and Zhang Lu in Hanzhong, with three city-states. The Yangtze, the Han, the Xiang and the Gan are navigable. One turn is one year. '
                       'Domination only.' % int(round(HW))),
          terrains=TERRAINS, features=FEATURES, wonders=WONDERS, resources=RESOURCES,
          tiles=tile_bytes(W, H, terrain, resource, feature, river, elev, is_land, wonder, resamt),
          improvements=IMPROVEMENTS, units=UNITS, techs=TECHS, policies=POLICIES, buildings=BUILDINGS, promotions=PROMOS,
          unit_data=unit_data, city_data=city_data, victories=VICTORIES, options=GAMEOPTIONS,
          scenario=rel + influence + visibility + team_data + player_data + plot_data)
print('wrote', OUT_MAP, os.path.getsize(OUT_MAP), 'bytes;', len(CITIES), 'cities,', len(units), 'units')
land_n = int(is_land.sum()); print(f'land {land_n} ({land_n/(W*H):.1%}) channel {len(channel)} lake {int(is_lake.sum())} mountains {int((elev==2).sum())} hills {int((elev==1).sum())} forest {int((feature==FOREST).sum())} jungle {int((feature==JUNGLE).sum())} marsh {int((feature==MARSH).sum())} desert {int((terrain==DESERT).sum())} tundra {int((terrain==TUNDRA).sum())} snow {int((terrain==SNOW).sum())} grass {int(((terrain==GRASS)&is_land).sum())} plains {int(((terrain==PLAINS)&is_land).sum())}')
print('  owned tiles:', {PLAYERS[k]['key']: int((owner == k).sum()) for k in range(NP)}, 'city-states', int(((owner >= 32) & (owner < 96)).sum()))
print('  cities per side:', {PLAYERS[k]['key']: sum(1 for c in CITIES if c[3] == k) for k in range(NP)}, 'city-states', sum(1 for c in CITIES if c[3] >= 32))
json.dump(dict(W=W, H=H, cities={c[0]: dict(x=city_tiles[i][0], y=city_tiles[i][1], owner=int(c[3])) for i, c in enumerate(CITIES)}), open(os.path.join(HERE, 'map_layout.json'), 'w'), indent=0)

# ============================================================== mod wrapper
UI_FILES = ['China200LoadScreen.lua', 'China200LoadScreen.xml', 'China200_Production.lua', 'China200_Production.xml', 'China200_Events.lua', 'China200_Events.xml',
            'China200_Uniques.sql', 'China200_Text.xml']
for fn in UI_FILES:
    src = os.path.join(HERE, 'ui', fn)
    if os.path.exists(src): shutil.copy(src, os.path.join(OUT_DIR, fn))
    else: print('  !! missing ui file', fn)
WONDERS_OFF = [l.strip() for l in open(f'{XMLDIR}/WORLD_WONDERS.txt') if l.strip()]
PCOL = {'CAO': ('#E8E8F0', '#1F3F8C'), 'YUAN': ('#3A2A0A', '#E0B832'), 'SUN': ('#F5E6C8', '#A11E1E'), 'LIUBIAO': ('#F2F2F2', '#6B4A8C'),
        'LIUZHANG': ('#F5F0D0', '#2E7D3A'), 'MA': ('#2A2A2A', '#D9D2C0'), 'ZHANG': ('#F7E9B0', '#3E6470')}
MCOL = ['PLAYERCOLOR_MINOR_GOLDENROD', 'PLAYERCOLOR_MINOR_LIGHT_PURPLE', 'PLAYERCOLOR_MINOR_MIDDLE_CYAN']
open(os.path.join(OUT_DIR, 'China200_Rules.xml'), 'w').write(rules_xml('China 200: no world wonders, no Manhattan Project, no Apollo Program; yearly calendar parked; faction colours; Asian city and unit art for every side.',
                                                                    200, PREFIX, PCOL, PLAYERS, CITY_STATES, MCOL, WONDERS_OFF, civ_style='ASIAN', cs_style=lambda key: 'ASIAN'))
# --- leader art: static diplomacy scenes, portrait atlas, faction emblem atlases, Dawn of Man images, unique unit and building icons
LEADER_ART = [('LEADER_WU_ZETIAN', 'CIVILIZATION_CHINA', 'CAO'), ('LEADER_ALEXANDER', 'CIVILIZATION_GREECE', 'YUAN'), ('LEADER_ELIZABETH', 'CIVILIZATION_ENGLAND', 'SUN'),
              ('LEADER_RAMKHAMHAENG', 'CIVILIZATION_SIAM', 'LIUBIAO'), ('LEADER_PACHACUTI', 'CIVILIZATION_INCA', 'LIUZHANG'), ('LEADER_GENGHIS_KHAN', 'CIVILIZATION_MONGOL', 'MA'),
              ('LEADER_SELASSIE', 'CIVILIZATION_ETHIOPIA', 'ZHANG')]
art_files, scene_files = leader_art(HERE, OUT_DIR, PREFIX, MOD_NAME, 'China200_Leaders.xml', LEADER_ART)
if f'{PREFIX}_Units256.dds' in art_files:
    # the unique unit and building icons (tools/scenario_map.leader_art writes only the leader art; these rows follow tools/island_map.leader_art)
    sys.path.insert(0, os.path.join(HERE, 'text')); import uniques
    nu, nb = len(uniques.UNITS), len(uniques.BUILDINGS)
    lx = open(os.path.join(OUT_DIR, 'China200_Leaders.xml')).read().replace('</GameData>\n', '')
    lx += '  <IconTextureAtlases>\n'
    for size in (256, 128, 80, 64, 45, 32): lx += f'    <Row><Atlas>{PREFIX}_UNIT_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{PREFIX}_Units{size}.dds</Filename><IconsPerRow>{nu}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>\n'
    lx += f'    <Row><Atlas>{PREFIX}_UNIT_FLAG_ATLAS</Atlas><IconSize>32</IconSize><Filename>{PREFIX}_UnitFlags32.dds</Filename><IconsPerRow>{nu}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>\n'
    for size in (256, 128, 64, 45): lx += f'    <Row><Atlas>{PREFIX}_BUILDING_ATLAS</Atlas><IconSize>{size}</IconSize><Filename>{PREFIX}_Buildings{size}.dds</Filename><IconsPerRow>{nb}</IconsPerRow><IconsPerColumn>1</IconsPerColumn></Row>\n'
    lx += '  </IconTextureAtlases>\n  <Units>\n'
    for i, u in enumerate(uniques.UNITS): lx += f'    <Update><Where Type="UNIT_{PREFIX}_{u["key"]}" /><Set PortraitIndex="{i}" IconAtlas="{PREFIX}_UNIT_ATLAS" UnitFlagAtlas="{PREFIX}_UNIT_FLAG_ATLAS" UnitFlagIconOffset="{i}" /></Update>\n'
    lx += '  </Units>\n  <Buildings>\n'
    for i, b in enumerate(uniques.BUILDINGS): lx += f'    <Update><Where Type="BUILDING_{PREFIX}_{b["key"]}" /><Set PortraitIndex="{i}" IconAtlas="{PREFIX}_BUILDING_ATLAS" /></Update>\n'
    lx += '  </Buildings>\n</GameData>\n'
    open(os.path.join(OUT_DIR, 'China200_Leaders.xml'), 'w').write(lx)
FILES_XML, LEADERS_DB = modinfo_files(OUT_DIR, 'China200', UI_FILES, art_files, scene_files)
MODINFO = f'''<?xml version="1.0" encoding="utf-8"?>
<Mod id="7c1f4e92-0200-4b6d-9a35-2e8d61c0f4a7" version="3">
  <Properties>
    <Name>China 200</Name>
    <Teaser>China in 200 AD, on the eve of Guandu: Cao Cao and the Han emperor against Yuan Shao, with Sun Quan, Liu Biao, Liu Zhang, Ma Teng and Zhang Lu, on a {W}x{H} map with the Yangtze navigable. One turn is one year, to the fall of Wu in 280.</Teaser>
    <Description>China from Longxi and Chengdu to the Yellow Sea and from Dai and Ji to Guiyang in Jian'an 5 (200 AD). Cao Cao holds Emperor Xian at Xu as the Han Court (China donor) and faces Yuan Shao's Hebei (Greece) across the Yellow River at Guandu; Sun Quan's Jiangdong (England) holds the lower Yangtze, Liu Biao's Jing (Siam) the middle Yangtze and the Han, Liu Zhang's Yi (Inca) the Sichuan basin, Ma Teng's Xiliang (Mongolia) the north-west and Zhang Lu's Five Pecks of Rice church (Ethiopia) Hanzhong. The Southern Xiongnu, Han Sui and Song Jian are city-states. The Yangtze up to Chongqing and Yibin, the Han up to Xiangyang, the Xiang up to Changsha and the Gan up to Nanchang are navigable water. One turn is one year; dated events follow the Sanguozhi from Guandu to the fall of Wu in 280: Red Cliffs, Tong Pass, Hanzhong, Fan, Yiling, the Northern Expeditions, the founding of Wei, Shu-Han, Wu and Jin. The Imperial Court at Xu rewards whoever holds it. The leaders are historical figures; their dialogue is invented. Domination victory only. Start it from the Mods menu via the scenario button.</Description>
    <Authors>cryptoboy2283</Authors>
    <SpecialThanks>Natural Earth, NOAA ETOPO 2022, Koppen-Geiger, Wikimedia Commons</SpecialThanks>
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
      <UpdateDatabase>China200_Rules.xml</UpdateDatabase>
      <UpdateDatabase>China200_Uniques.sql</UpdateDatabase>
{LEADERS_DB}      <UpdateDatabase>China200_Text.xml</UpdateDatabase>
    </OnModActivated>
  </Actions>
  <EntryPoints>
    <EntryPoint type="Custom" file="China200LoadScreen.xml">
      <Name>China 200</Name>
      <Description>200 AD, the eve of Guandu: seven warlords of the late Han. Choose your side and difficulty.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="China200_Production.xml">
      <Name>China 200 setup</Name>
      <Description>The Imperial Court, production queues, unit names, friendships, the yearly calendar.</Description>
    </EntryPoint>
    <EntryPoint type="InGameUIAddin" file="China200_Events.xml">
      <Name>China 200 events</Name>
      <Description>Dated events of the Three Kingdoms, 200 to 280.</Description>
    </EntryPoint>
  </EntryPoints>
</Mod>
'''
open(os.path.join(OUT_DIR, 'China200.modinfo'), 'w').write(MODINFO)

# ============================================================== preview
S = 9
preview = HexPreview(W, H, S, (10, 30, 70)); img, d = preview.img, preview.draw
TCOL = {GRASS: (96, 168, 64), PLAINS: (196, 178, 96), DESERT: (236, 214, 150), TUNDRA: (170, 170, 150), SNOW: (240, 240, 240), COAST: (70, 140, 210), OCEAN: (20, 60, 130)}
OCOL = {CAO: (40, 70, 190), YUAN: (235, 190, 40), SUN: (200, 30, 40), LIUBIAO: (130, 80, 170), LIUZHANG: (40, 140, 60), MA: (235, 230, 215), ZHANG: (70, 120, 135), BARB: (0, 0, 0)}
pcenter, pcorners = preview.pcenter, preview.pcorners
for y in range(H):
    for x in range(W):
        col = TCOL[terrain[y, x]]
        if (x, y) in channel: col = (60, 120, 230)
        if feature[y, x] == FOREST: col = tuple(int(c * 0.6) for c in col)
        if feature[y, x] == JUNGLE: col = (30, 110, 50)
        if feature[y, x] == MARSH: col = (80, 150, 130)
        o = int(owner[y, x])
        if o != NONE and is_land[y, x]:
            oc = OCOL.get(o, (150, 150, 150)); col = tuple(int(c * 0.55 + k * 0.45) for c, k in zip(col, oc))
        d.polygon(pcorners(x, y), fill=col)
        cx, cy = pcenter(x, y)
        if elev[y, x] == 2: d.polygon([(cx - 3, cy + 2), (cx, cy - 3), (cx + 3, cy + 2)], fill=(70, 60, 60))
        elif elev[y, x] == 1: d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], outline=(100, 70, 40))
        if improvement[y, x] == IID['FORT']: d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], outline=(20, 20, 20))
draw_rivers(preview, river)
draw_roads(preview, route, city_at, neighbors)
draw_units(preview, units, OCOL, BARB, NAVAL, CIVIL, AIR, outline=lambda o: (0, 0, 0) if o != MA else (90, 90, 90))
draw_cities(preview, CITIES, city_tiles, 1e9)
img.save(OUT_PNG); print('wrote', OUT_PNG, img.size)
