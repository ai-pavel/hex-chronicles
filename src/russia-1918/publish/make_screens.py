#!/usr/bin/env python3
"""Workshop and CivFanatics page images for Russia 1918, composed from the art build's intermediates (art/tmp: the static
diplomacy scenes, round portraits and emblem discs that art/build_art.py makes from art/src), the generator's map preview and the
scenario text (text/build_text.py, text/events_text.py, ui/Russia1918_Events.lua) with Pillow.

  python3 src/russia-1918/art/build_art.py             # first: fills art/tmp (not committed)
  python3 src/russia-1918/publish/make_screens.py      -> publish/cover.jpg (1024x1024), publish/screens/*.jpg (1920x1080)

The cover (the five war leaders, the map, the title), a map card with the five war sides, the two neutral powers and the city-states,
one card per side (scene, emblem, leader, ability, unique unit and building, starting position, Dawn of Man), and a timeline of the
dated events. Poland and the Ottoman Empire are AI-only neutrals: they get no side card and appear only as neutral powers.
build_text.py reads LEADER_DIALOG_KEYS.txt from $HEX_XML on import."""
import os, re, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOD, '..', '..', 'tools'))
from page_images import W, H, INK, INK2, GOLD, BG, font, rgb, wrap, block, label, fit, date_text, Pages  # noqa: E402
sys.path.insert(0, os.path.join(MOD, 'text'))
import events_text, build_text, uniques   # noqa: E402  (pure data; build_text writes nothing on import)
pages = Pages(MOD, 'Russia 1918', 'Russia1918')
SIDES = [('RED', 'Lenin', 'Russia'), ('SOUTH', 'Denikin', 'Germany'), ('SIB', 'Kolchak', 'Shoshone'), ('NORTH', 'Yudenich', 'England'), ('UKR', 'Skoropadsky', 'Ethiopia')]
PCOL = {'RED': ('#FFD700', '#B00000'), 'SOUTH': ('#1F4E9A', '#F2F2F2'), 'SIB': ('#FFFFFF', '#2E7D32'), 'NORTH': ('#FFFFFF', '#0B3D91'), 'UKR': ('#FFD500', '#005BBB')}
START = {'RED': 'Central Russia, the Volga, the North Caucasus and Turkestan from Moscow: the biggest army, and the greenest.',
         'SOUTH': 'The Don and the Kuban from Novocherkassk: few units, all veterans. Permanent peace and open borders with the other Whites.',
         'SIB': 'Samara to Irkutsk along the Trans-Siberian from Omsk, the Orenburg and Ural Cossacks, the Czechoslovak Legion.',
         'NORTH': 'Murmansk and Arkhangelsk with the Allied landing force, two months early. The Royal Navy on the White Sea.',
         'UKR': 'All of Ukraine, the Donbass and Belgorod from Kiev, under German garrisons that leave in November. Neutral at start; the Reds attack in December 1918.'}
CS = ['Finland', 'Estonia', 'Latvia', 'Lithuania (Vilna)', 'Germany (Konigsberg)', 'Romania (Kishinev)', 'Georgia', 'Azerbaijan', 'Armenia', 'Bukhara', 'Khiva']
NEUTRAL = ('Poland (Pilsudski) and the Ottoman Empire (Sultan Mehmed V: Constantinople, Ankara, Samsun, Sivas, Trebizond, Erzurum and Batum): AI powers at locked peace '
           'with everybody. Nobody can declare war on them; they trade and sign open borders, and their capitals do not count for victory.')
SIDE_NAME = {k: build_text.EXTRA_EN[f'TXT_KEY_RUS1918_SIDE_{k}'] for k in ('RED', 'SOUTH', 'SIB', 'NORTH', 'UKR', 'POL', 'TUR', 'BARB')}
F = {k: dict(build_text.F[k], dawn=build_text.F[k]['dawn'].split('[NEWLINE]')[0]) for k, *_ in SIDES}   # the first paragraph of the Dawn of Man
lua = open(os.path.join(MOD, 'ui', 'Russia1918_Events.lua'), encoding='utf-8').read()
EVENTS = re.findall(r'date = "([0-9-]+)", side = "([A-Z]+)", id = "([A-Z_0-9]+)"', lua)


def cover():
    S = 1024; img = Image.new('RGBA', (S, S), BG + (255,)); draw = ImageDraw.Draw(img)
    for i, (key, leader, donor) in enumerate(SIDES):
        p = pages.piece(f'face_{leader}.png', 136); img.paste(p, (round(60 + i * (S - 120 - 136) / (len(SIDES) - 1)), 34), p)
    m = pages.preview(); w = S - 24; m = m.resize((w, round(m.height * w / m.width)), Image.LANCZOS)
    img.paste(m, ((S - m.width) // 2, 200))
    t = font(92, 'b'); draw.text(((S - draw.textlength('Russia 1918', font=t)) / 2, 832), 'Russia 1918', font=t, fill=INK)
    s = f'The Civil War, one turn = one week, five sides, {len(EVENTS)} dated events'; f = fit(draw, s, 34, S - 30)
    draw.text(((S - draw.textlength(s, font=f)) / 2, 948), s, font=f, fill=INK2)
    pages.save(img, 'cover.jpg', cover=True)

def map_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    t = font(68, 'b'); draw.text(((W - draw.textlength('Russia 1918', font=t)) / 2, 22), 'Russia 1918', font=t, fill=INK)
    s = '121 x 86 hexes from Congress Poland to Irkutsk and from Murmansk to the Caucasus and Samarkand, about 47 km per hex, as of 1 June 1918. Colours: the five war sides; purple: Poland, orange: the Ottoman Empire (neutral); grey: city-states; black triangles: insurgents; dots: the 1918 railways.'
    for i, l in enumerate(wrap(draw, s, font(23), 1600)): draw.text(((W - draw.textlength(l, font=font(23))) / 2, 104 + i * 30), l, font=font(23), fill=INK2)
    m = Image.open(os.path.join(MOD, 'Russia1918_preview.png')).convert('RGBA'); m = m.resize((1240, round(m.height * 1240 / m.width)), Image.LANCZOS)
    img.paste(m, (60, 180))
    x, y = 1350, 182
    for key, leader, donor in SIDES:
        em = pages.piece(f'emb_{leader}.png', 70); img.paste(em, (x, y), em)
        draw.text((x + 90, y - 2), F[key]['civ_short'], font=font(28, 'b'), fill=INK); draw.text((x + 90, y + 34), f"{F[key]['leader']}  ·  {donor}", font=font(20), fill=INK2); y += 84
    y = label(draw, (x, y + 10), 'Neutral powers') + 2
    y = block(draw, (x, y), NEUTRAL, font(21), 520, INK2, 5)
    y = label(draw, (x, y + 14), 'Eleven city-states') + 2
    y = block(draw, (x, y), ', '.join(CS) + '.', font(21), 520, INK2, 5)
    y = label(draw, (x, y + 14), 'Insurgents') + 2
    block(draw, (x, y), 'Makhno, the Basmachi, the Dagestani murids, later Grigoriev and Antonov: raging barbarians, bred by the empty steppe and taiga.', font(21), 520, INK2, 5)
    pages.save(img, '01_map.jpg')

def side_card(n, key, leader, donor):
    pages.side_card(n, key, leader, donor, F[key], START[key], 'On 1 June 1918', [u for u in uniques.UNITS + uniques.BUILDINGS if u['side'] == key])

def events_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    words = {33: 'Thirty-three'}; title = f'{words.get(len(EVENTS), len(EVENTS))} dated events'
    t = font(60, 'b'); draw.text(((W - draw.textlength(title, font=t)) / 2, 24), title, font=t, fill=INK)
    s = 'Each arrives on its historical week whoever is playing: reinforcements, gold, generals, wars and withdrawals. The human player sees a popup.'
    draw.text(((W - draw.textlength(s, font=font(23))) / 2, 100), s, font=font(23), fill=INK2)
    cols = ['RED', 'SOUTH', 'SIB', 'NORTH', 'UKR']; cw = (W - 100) // 5
    for i, side in enumerate(cols):
        x = 50 + i * cw; y = 160
        draw.rectangle((x, y, x + cw - 16, y + 8), fill=rgb(PCOL[side][1])); y += 20
        draw.text((x, y), SIDE_NAME[side], font=font(26, 'b'), fill=INK); y += 44
        for d, sd, eid in EVENTS:
            if sd != side: continue
            draw.text((x, y), date_text(d), font=font(21, 'b'), fill=GOLD); y += 28
            y = block(draw, (x, y), events_text.EVENTS[eid][0], font(25), cw - 30, INK2, 3) + 14
    y = 950; draw.text((50, y), 'Neutral Poland:', font=font(22, 'b'), fill=INK)
    draw.text((250, y), '   '.join(f'{date_text(d)}  {events_text.EVENTS[eid][0]}' for d, sd, eid in EVENTS if sd == 'POL'), font=font(21), fill=INK2)
    y = 990; draw.text((50, y), 'Insurgents:', font=font(22, 'b'), fill=INK)
    draw.text((250, y), '   '.join(f'{date_text(d)}  {events_text.EVENTS[eid][0]}' for d, sd, eid in EVENTS if sd == 'BARB'), font=font(21), fill=INK2)
    pages.save(img, '07_events.jpg')

cover()
map_card()
for n, (key, leader, donor) in enumerate(SIDES, 2): side_card(n, key, leader, donor)
events_card()
