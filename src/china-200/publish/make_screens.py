#!/usr/bin/env python3
"""Workshop and CivFanatics page images for China 200, composed from the art build's intermediates (art/tmp: the diplomacy scenes,
round portraits and emblem discs that art/build_art.py makes from art/src), the generator's map preview and the scenario text
(text/build_text.py, text/events_text.py, ui/China200_Events.lua) with Pillow.

  python3 src/china-200/art/build_art.py             # first: fills art/tmp (not committed)
  python3 src/china-200/publish/make_screens.py      -> publish/cover.jpg (1024x1024), publish/screens/*.jpg (1920x1080)

The cover (seven portraits, the map, the title), a map card with the seven sides, one card per side (scene, emblem, leader, ability,
starting position, Dawn of Man) and two timelines of the dated events (200-219, 220-280). The leaders stand on the left of the
generated scenes, so the side cards use them mirrored (art/tmp/scene_<KEY>m.png), with the text panel over the landscape."""
import os, re, shutil, sys
from PIL import Image, ImageDraw, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOD, '..', '..', 'tools'))
from page_images import W, H, INK, INK2, GOLD, BG, font, rgb, wrap, block, label, fit, Pages  # noqa: E402
sys.path.insert(0, os.path.join(MOD, 'text'))
import events_text, build_text, uniques   # noqa: E402  (pure data; build_text writes nothing on import)
pages = Pages(MOD, 'China 200', 'China200')
SIDES = [('CAO', 'China'), ('YUAN', 'Greece'), ('SUN', 'England'), ('LIUBIAO', 'Siam'), ('LIUZHANG', 'Inca'), ('MA', 'Mongolia'), ('ZHANG', 'Ethiopia')]
PCOL = {'CAO': ('#E8E8F0', '#1F3F8C'), 'YUAN': ('#3A2A0A', '#E0B832'), 'SUN': ('#F5E6C8', '#A11E1E'), 'LIUBIAO': ('#F2F2F2', '#6B4A8C'),
        'LIUZHANG': ('#F5F0D0', '#2E7D3A'), 'MA': ('#2A2A2A', '#D9D2C0'), 'ZHANG': ('#F7E9B0', '#3E6470'), 'COURT': ('#FFFFFF', '#B8962E')}
START = {'CAO': 'Xu with the Emperor, the Central Plain, Yan, Xu and Yu provinces, Huainan, Nanyang, Luoyang and Guanzhong; Cao Cao\'s army at Guandu facing Yuan Shao across the Yellow River. At war with Hebei; at peace with Sun and Ma Teng until Red Cliffs and Tong Pass.',
         'YUAN': 'Ye and the four northern provinces, Ji, Qing, You and Bing; Yuan Shao\'s main army at Liyang on the north bank of the Yellow River. At war with the Han Court; friend of Liu Biao.',
         'SUN': 'Wu and the lower Yangtze, Kuaiji, Danyang, Yuzhang and Lujiang; the fleet at Chaisang. Sun Ce dies on the first turn. At war with Jing over Huang Zu.',
         'LIUBIAO': 'Xiangyang and Jing province, the Han and the middle Yangtze with their fleets; the army besieging rebel Changsha. At war with Jiangdong; friend of Yuan Shao.',
         'LIUZHANG': 'Chengdu and the Sichuan basin, the Three Gorges and the south-west to Yongchang. At war with Zhang Lu; Zhao Wei\'s rebellion is coming.',
         'MA': 'Mei and western Guanzhong, Jicheng and Liang; the best cavalry in China. At peace with the Han Court; Han Sui is an ally.',
         'ZHANG': 'Nanzheng and the Hanzhong valley with Xicheng and Shangyong, walled by mountains, Yangping Pass held. At war with Liu Zhang.'}
SIDE_NAME = {k: build_text.EXTRA_EN[f'TXT_KEY_C200_SIDE_{k}'] for k in ('CAO', 'YUAN', 'SUN', 'LIUBIAO', 'LIUZHANG', 'MA', 'ZHANG')}
SIDE_NAME['COURT'] = 'Imperial Court'
F = {k: dict(build_text.F[k], dawn=build_text.F[k]['dawn'].split('[NEWLINE]')[0]) for k, _ in SIDES}   # the first paragraph of the Dawn of Man
lua = open(os.path.join(MOD, 'ui', 'China200_Events.lua'), encoding='utf-8').read()
EVENTS = [(int(y), int(m), s, i) for y, m, s, i in re.findall(r'year = (\d+), month = (\d+), side = "([A-Z]+)", id = "([A-Z_0-9]+)"', lua)]
SEASON = ['spring'] * 3 + ['summer'] * 3 + ['autumn'] * 3 + ['winter'] * 3


def cover():
    S = 1024; img = Image.new('RGBA', (S, S), BG + (255,)); draw = ImageDraw.Draw(img)
    for i, (key, donor) in enumerate(SIDES):
        p = pages.piece(f'face_{key}.png', 128); img.paste(p, (round(36 + i * (S - 72 - 128) / 6), 26), p)
    m = pages.preview(); h = 660; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, ((S - m.width) // 2, 168))
    t = font(92, 'b'); draw.text(((S - draw.textlength('China 200', font=t)) / 2, 838), 'China 200', font=t, fill=INK)
    s = f'The Three Kingdoms from the eve of Guandu, one turn = one year, seven sides, {len(EVENTS)} dated events'; f = fit(draw, s, 32, S - 30)
    draw.text(((S - draw.textlength(s, font=f)) / 2, 952), s, font=f, fill=INK2)
    pages.save(img, 'cover.jpg', cover=True)

def map_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    t = font(68, 'b'); draw.text(((W - draw.textlength('China 200', font=t)) / 2, 22), 'China 200', font=t, fill=INK)
    s = '116 x 114 hexes from Dunhuang to Lelang and from Liaodong to Jiaozhi, about 30 km per hex, as of Jian\'an 5 (200 AD). Colours: the seven sides, grey the city-states; bright blue: the navigable rivers; black triangles: barbarians; squares: the forts at the passes.'
    for i, l in enumerate(wrap(draw, s, font(23), 1650)): draw.text(((W - draw.textlength(l, font=font(23))) / 2, 104 + i * 30), l, font=font(23), fill=INK2)
    m = pages.preview(); h = 880; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, (60, 180))
    x, y = 60 + m.width + 50, 182; width = W - x - 50
    for key, donor in SIDES:
        em = pages.piece(f'emb_{key}.png', 64); img.paste(em, (x, y), em)
        draw.text((x + 80, y - 2), F[key]['civ_short'], font=font(27, 'b'), fill=INK); draw.text((x + 80, y + 32), f"{F[key]['leader']}  ·  {donor}", font=font(20), fill=INK2); y += 76
    y = label(draw, (x, y + 8), 'The rivers') + 2
    y = block(draw, (x, y), 'The Yangtze up to Chongqing and Yibin, the Han up to Xiangyang, the Xiang up to Changsha and the Gan up to Nanchang are water one hex wide, joined to the sea: war boats reach Jiangling, Xiakou and Chaisang, and an army crosses the Yangtze by embarking. The Yellow River runs in its Eastern Han bed, north of Puyang.', font(20), width, INK2, 5)
    y = label(draw, (x, y + 12), 'City-states') + 2
    block(draw, (x, y), 'Liaodong, the Wuhuan, the Southern Xiongnu, Han Sui, Song Jian, the Qiang, the Hexi commanderies, Nanzhong and Shi Xie\'s Jiaozhou.', font(20), width, INK2, 5)
    pages.save(img, '01_map.jpg')

def side_card(n, key, donor):
    # a mirrored copy of the scene and the emblem under a key of their own, so that the leader stands right of the text panel
    shutil.copy(os.path.join(pages.TMP, f'emb_{key}.png'), os.path.join(pages.TMP, f'emb_{key}m.png'))
    ImageOps.mirror(Image.open(os.path.join(pages.TMP, f'scene_{key}.png'))).save(os.path.join(pages.TMP, f'scene_{key}m.png'))
    pages.side_card(n, key, key + 'm', donor, F[key], START[key], 'In 200 AD', [u for u in uniques.UNITS + uniques.BUILDINGS if u['side'] == key])

def events_card(n, y0, y1, title):
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    rows = [e for e in EVENTS if y0 <= e[0] <= y1]
    t = font(58, 'b'); head = f'{title}: {len(rows)} dated events'
    draw.text(((W - draw.textlength(head, font=t)) / 2, 24), head, font=t, fill=INK)
    s = 'One turn is one year; an event of the winter months arrives with the next year. Armies, fleets, generals, wars and alliances; no event gives or takes a city.'
    draw.text(((W - draw.textlength(s, font=font(22))) / 2, 98), s, font=font(22), fill=INK2)
    cols = 4; cw = (W - 100) // cols; per = -(-len(rows) // cols); fz = font(21); fb = font(19, 'b')
    for k, (yr, mo, side, eid) in enumerate(rows):
        c, r = divmod(k, per); x = 50 + c * cw; y = 160 + r * (860 // per)
        draw.rectangle((x, y + 6, x + 12, y + 18), fill=rgb(PCOL[side][1]), outline=rgb('#888888'))
        draw.text((x + 22, y), f'{yr}, {SEASON[mo - 1]}', font=fb, fill=GOLD)
        draw.text((x + 160, y), events_text.EVENTS[eid][0], font=fit(draw, events_text.EVENTS[eid][0], 21, cw - 175, ''), fill=INK2)
    x = 50; y = 1032
    for side in ('CAO', 'YUAN', 'SUN', 'LIUBIAO', 'LIUZHANG', 'MA', 'ZHANG', 'COURT'):
        draw.rectangle((x, y + 6, x + 12, y + 18), fill=rgb(PCOL[side][1]), outline=rgb('#888888')); draw.text((x + 20, y), SIDE_NAME[side], font=font(19), fill=INK2)
        x += 32 + draw.textlength(SIDE_NAME[side], font=font(19))
    pages.save(img, f'{n:02d}_events_{y0}.jpg')

cover()
map_card()
for n, (key, donor) in enumerate(SIDES, 2): side_card(n, key, donor)
events_card(9, 200, 219, '200-219')
events_card(10, 220, 280, '220-280')
