#!/usr/bin/env python3
"""Workshop and CivFanatics page images for China 1928, composed from the art build's intermediates (art/tmp: the static
diplomacy scenes, round portraits and emblem discs that art/build_art.py makes from art/src), the generator's map preview and the
scenario text (text/build_text.py, text/events_text.py, ui/China1928_Events.lua) with Pillow.

  python3 src/china-1928/art/build_art.py             # first: fills art/tmp (not committed)
  python3 src/china-1928/publish/make_screens.py      -> publish/cover.jpg (1024x1024), publish/screens/*.jpg (1920x1080)

The cover (six portraits, the map, the title), a map card with the six sides and the city-states, one card per side (scene, emblem,
leader, ability, starting position, Dawn of Man), and a timeline of the dated events."""
import os, re, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOD, '..', '..', 'tools'))
from page_images import W, H, INK, INK2, GOLD, BG, font, rgb, wrap, block, label, fit, date_text, Pages  # noqa: E402
sys.path.insert(0, os.path.join(MOD, 'text'))
import events_text, build_text, uniques   # noqa: E402  (pure data; build_text writes nothing on import)
pages = Pages(MOD, 'China 1928', 'China1928')
SIDES = [('NAN', 'Chiang', 'China'), ('GMJ', 'Feng', 'Zulu'), ('SHX', 'Yan', 'Russia'), ('FT', 'Zhang', 'Germany'), ('GX', 'Li', 'Ethiopia'), ('CCP', 'Mao', 'Shoshone')]
PCOL = {'NAN': ('#FFFFFF', '#1F3C99'), 'GMJ': ('#F2E6C8', '#556B2F'), 'SHX': ('#F5D76E', '#7B4A22'), 'FT': ('#1A1A1A', '#E8B400'), 'GX': ('#FFFFFF', '#1E8A8A'), 'CCP': ('#FFD700', '#C8102E'),
        'JAPAN': ('#FFFFFF', '#BC002D')}
START = {'NAN': 'Jiangsu, Zhejiang, Anhui, Jiangxi, Fujian, Hunan and eastern Shandong from Nanjing, with Shanghai and Qingdao: the Central Army, gunboats and a few aircraft.',
         'GMJ': 'Henan, Shaanxi, Gansu, Ningxia and western Shandong from Kaifeng, with Xi\'an, Lanzhou and Jinan: a large, drilled and poor army astride the Longhai railway.',
         'SHX': 'Shanxi behind its passes, and since June Beiping, Tianjin, the Hebei plain, Chahar and Suiyuan, from Taiyuan.',
         'FT': 'The three provinces of Manchuria, Rehe and the eastern Mongol leagues from Mukden: the arsenal, an air force, tanks and a navy, between the Kwantung Army and the Soviet railway.',
         'GX': 'Guangxi from Nanning, and Hubei with Wuhan through the Wuhan Political Council; Bai Chongxi\'s troops still stand at Tangshan in Hebei.',
         'CCP': 'Jinggangshan on the Hunan-Jiangxi border and Fang Zhimin\'s base at Hengfeng, with guerrilla bands in the hills of four provinces. At war with all five armies.'}
# the side colours of the map preview (gen_china1928.py OCOL, CS_COL, FREE_COL), for the legend swatches
MAPCOL = {'NAN': (38, 78, 200), 'GMJ': (112, 142, 46), 'SHX': (150, 92, 42), 'FT': (238, 192, 24), 'GX': (30, 172, 168), 'CCP': (214, 32, 46), 'CS': (150, 150, 150), 'FREE': (226, 221, 205)}
CS = ['Japan', 'Soviet Union', 'Mongolian People\'s Republic', 'Sichuan', 'Chongqing', 'Yunnan', 'Guizhou', 'Guangdong', 'Qinghai', 'Hong Kong', 'Macau', 'Weihaiwei', 'French Indochina']
SIDE_NAME = {k: build_text.EXTRA_EN[f'TXT_KEY_CHN1928_SIDE_{k}'] for k in ('NAN', 'GMJ', 'SHX', 'FT', 'GX', 'CCP', 'BARB', 'JAPAN', 'SOVIET')}
F = {k: dict(build_text.F[k], dawn=build_text.F[k]['dawn'].split('[NEWLINE]')[0]) for k, *_ in SIDES}   # the first paragraph of the Dawn of Man
lua = open(os.path.join(MOD, 'ui', 'China1928_Events.lua'), encoding='utf-8').read()
EVENTS = re.findall(r'date = "([0-9-]+)", side = "([A-Z]+)", id = "([A-Z_0-9]+)"', lua)


def cover():
    S = 1024; img = Image.new('RGBA', (S, S), BG + (255,)); draw = ImageDraw.Draw(img)
    for i, (key, leader, donor) in enumerate(SIDES):
        p = pages.piece(f'face_{leader}.png', 136); img.paste(p, (round(60 + i * (S - 120 - 136) / 5), 34), p)
    m = pages.preview(); m = m.crop((0, 30, m.width, m.height - 24)); h = 640; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, ((S - m.width) // 2, 186))
    t = font(92, 'b'); draw.text(((S - draw.textlength('China 1928', font=t)) / 2, 832), 'China 1928', font=t, fill=INK)
    n = len(EVENTS); s = f'The warlord era, one turn = one week, six sides, {n} dated events'; f = fit(draw, s, 34, S - 30)
    draw.text(((S - draw.textlength(s, font=f)) / 2, 948), s, font=f, fill=INK2)
    pages.save(img, 'cover.jpg', cover=True)

def map_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    t = font(68, 'b'); draw.text(((W - draw.textlength('China 1928', font=t)) / 2, 22), 'China 1928', font=t, fill=INK)
    s = '100 x 112 hexes from Yunnan to the Ussuri and from the Amur to Tonkin, about 36 km per hex, as of 10 October 1928. Land in the colour of its holder: the six sides as in the legend, grey: city-states, pale: nobody\'s land; black triangles: bandits; dark dots: the 1928 railways.'
    for i, l in enumerate(wrap(draw, s, font(23), 1600)): draw.text(((W - draw.textlength(l, font=font(23))) / 2, 104 + i * 30), l, font=font(23), fill=INK2)
    m = pages.preview(); h = 880; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, (60, 180))
    x, y = 60 + m.width + 50, 182; width = W - x - 50
    for key, leader, donor in SIDES:
        draw.rectangle((x, y + 8, x + 22, y + 62), fill=MAPCOL[key], outline=(0, 0, 0))   # the side's colour on the map
        em = pages.piece(f'emb_{leader}.png', 70); img.paste(em, (x + 34, y), em)
        draw.text((x + 124, y - 2), F[key]['civ_short'], font=font(28, 'b'), fill=INK); draw.text((x + 124, y + 34), f"{F[key]['leader']}  ·  {donor}", font=font(20), fill=INK2); y += 84
    draw.rectangle((x, y + 14, x + 22, y + 36), fill=MAPCOL['CS'], outline=(0, 0, 0)); y = label(draw, (x + 34, y + 10), 'Thirteen city-states') + 2
    y = block(draw, (x, y), ', '.join(CS) + '.', font(21), width, INK2, 5)
    draw.rectangle((x, y + 18, x + 22, y + 40), fill=MAPCOL['FREE'], outline=(0, 0, 0)); y = label(draw, (x + 34, y + 14), "Bandits in nobody's land") + 2
    block(draw, (x, y), 'The bandit armies of Henan and Shandong, the Red Spears, the honghuzi of Manchuria and the hill bandits of the south: raging barbarians, bred by the empty land between the towns.', font(21), width, INK2, 5)
    pages.save(img, '01_map.jpg')

def side_card(n, key, leader, donor):
    pages.side_card(n, key, leader, donor, F[key], START[key], 'On 10 October 1928', [u for u in uniques.UNITS + uniques.BUILDINGS if u['side'] == key])

def events_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    title = f'{len(EVENTS)} dated events, 1928-1937'
    t = font(60, 'b'); draw.text(((W - draw.textlength(title, font=t)) / 2, 24), title, font=t, fill=INK)
    s = 'Each arrives on its historical week whoever is playing: reinforcements, wars and truces, defections, cities changing hands, invasions. The human player sees a popup.'
    draw.text(((W - draw.textlength(s, font=font(23))) / 2, 100), s, font=font(23), fill=INK2)
    cols = [('NAN', 2, ('NAN',)), ('GMJ', 1, ('GMJ',)), ('SHX', 1, ('SHX',)), ('FT', 1, ('FT',)), ('GX', 1, ('GX',)), ('CCP', 2, ('CCP',)), ('JAPAN', 2, ('JAPAN', 'SOVIET'))]
    cw = (W - 100) // 10; slot = 0
    for side, span, keys in cols:
        x = 50 + slot * cw; y = 160; slot += span
        draw.rectangle((x, y, x + span * cw - 16, y + 8), fill=rgb(PCOL[side][1])); y += 20
        name = 'Japan and the Soviet Union' if side == 'JAPAN' else SIDE_NAME[side]
        draw.text((x, y), name, font=fit(draw, name, 24, span * cw - 20), fill=INK); y0 = y = y + 40
        rows = sorted([(d, eid) for d, sd, eid in EVENTS if sd in keys]); per = -(-len(rows) // span)
        for k, (d, eid) in enumerate(rows):
            if k and k % per == 0: x += cw; y = y0
            draw.text((x, y), date_text(d), font=font(17, 'b'), fill=GOLD); y += 21
            y = block(draw, (x, y), events_text.EVENTS[eid][0], font(18), cw - 22, INK2, 2) + 8
    y = 1030; draw.text((50, y), 'Rebels:', font=font(22, 'b'), fill=INK)
    draw.text((150, y), '   '.join(f'{date_text(d)}  {events_text.EVENTS[eid][0]}' for d, sd, eid in EVENTS if sd == 'BARB'), font=font(21), fill=INK2)
    pages.save(img, '08_events.jpg')

cover()
map_card()
for n, (key, leader, donor) in enumerate(SIDES, 2): side_card(n, key, leader, donor)
events_card()
