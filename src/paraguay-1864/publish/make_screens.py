#!/usr/bin/env python3
"""Workshop and CivFanatics page images for Paraguay 1864, composed from the art build's intermediates (art/tmp: the static
diplomacy scenes, round portraits and emblem discs that art/build_art.py makes from art/src), the generator's map preview and the
scenario text (text/build_text.py, text/events_text.py, ui/Paraguay1864_Events.lua) with Pillow.

  python3 src/paraguay-1864/art/build_art.py             # first: fills art/tmp (not committed)
  python3 src/paraguay-1864/publish/make_screens.py      -> publish/cover.jpg (1024x1024), publish/screens/*.jpg (1920x1080)

The cover (five portraits, the map, the title), a map card with the five sides, one card per side (scene, emblem, leader, ability,
starting position, Dawn of Man), and a timeline of the dated events."""
import os, re, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOD, '..', '..', 'tools'))
from page_images import W, H, INK, INK2, GOLD, BG, font, rgb, wrap, block, label, fit, date_text, Pages  # noqa: E402
sys.path.insert(0, os.path.join(MOD, 'text'))
import events_text, build_text, uniques   # noqa: E402  (pure data; build_text writes nothing on import)
pages = Pages(MOD, 'Paraguay 1864', 'Paraguay1864')
SIDES = [('PAR', 'Lopez', 'Japan'), ('BRA', 'Pedro', 'England'), ('ARG', 'Mitre', 'Morocco'), ('COL', 'Flores', 'Mongolia'), ('BLA', 'Aguirre', 'Ethiopia')]
PCOL = {'PAR': ('#D52B1E', '#0038A8'), 'BRA': ('#FEDF00', '#009B3A'), 'ARG': ('#FFFFFF', '#5B9BD5'), 'COL': ('#FFD200', '#B5121B'), 'BLA': ('#2B5797', '#F2F2F2')}
START = {'PAR': 'The republic between the Paraguay and the Parana from Asuncion, Humaita closing the river, Fuerte Olimpo on the Chaco bank; the army of Cerro Leon, Barrios\'s river column before Coimbra, Resquin\'s horse at Concepcion. At war with Brazil, friend of the Blancos.',
         'BRA': 'Rio Grande do Sul from Porto Alegre, Parana, Santa Catarina and the weak posts of southern Mato Grosso; the Army of the South and Tamandare\'s squadron at Paysandu and on the Plata. At war with Paraguay and the Blancos, allied with Flores.',
         'ARG': 'Buenos Aires, Santa Fe, Entre Rios and Corrientes from Buenos Aires, a small army and two steamers. Neutral, at locked peace with everyone until Paraguay declares war in March 1865.',
         'COL': 'The north and the interior of the Banda Oriental from Salto; Flores\'s army besieging Paysandu beside the Brazilians. At war with the Blancos, allied with Brazil.',
         'BLA': 'Montevideo, the south and the Uruguay river towns; Leandro Gomez\'s garrison in besieged Paysandu, Saa\'s and Munoz\'s horsemen in the field. At war with Brazil and the Colorados, friend of Paraguay.'}
SIDE_NAME = {k: build_text.EXTRA_EN[f'TXT_KEY_PAR1864_SIDE_{k}'] for k in ('PAR', 'BRA', 'ARG', 'COL', 'BLA', 'BARB')}
F = {k: dict(build_text.F[k], dawn=build_text.F[k]['dawn'].split('[NEWLINE]')[0]) for k, *_ in SIDES}   # the first paragraph of the Dawn of Man
lua = open(os.path.join(MOD, 'ui', 'Paraguay1864_Events.lua'), encoding='utf-8').read()
EVENTS = re.findall(r'date = "([0-9-]+)", side = "([A-Z]+)", id = "([A-Z_0-9]+)"', lua)
WORDS = {45: 'Forty-five', 46: 'Forty-six', 47: 'Forty-seven', 48: 'Forty-eight'}


def cover():
    S = 1024; img = Image.new('RGBA', (S, S), BG + (255,)); draw = ImageDraw.Draw(img)
    for i, (key, leader, donor) in enumerate(SIDES):
        p = pages.piece(f'face_{leader}.png', 150); img.paste(p, (round(70 + i * (S - 140 - 150) / 4), 30), p)
    m = pages.preview(); m = m.crop((0, 0, m.width, m.height)); h = 640; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, ((S - m.width) // 2, 190))
    t = font(92, 'b'); draw.text(((S - draw.textlength('Paraguay 1864', font=t)) / 2, 834), 'Paraguay 1864', font=t, fill=INK)
    s = f'The War of the Triple Alliance, one turn = two weeks, five sides, {len(EVENTS)} dated events'; f = fit(draw, s, 34, S - 30)
    draw.text(((S - draw.textlength(s, font=f)) / 2, 950), s, font=f, fill=INK2)
    pages.save(img, 'cover.jpg', cover=True)

def map_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    t = font(68, 'b'); draw.text(((W - draw.textlength('Paraguay 1864', font=t)) / 2, 22), 'Paraguay 1864', font=t, fill=INK)
    s = '64 x 113 hexes from Corumba to Buenos Aires and from the Chaco to the Atlantic, about 20 km per hex, as of 13 December 1864. Colours: the five sides; bright blue: the navigable rivers; black triangles: the peoples of the Chaco; dots: the railways.'
    for i, l in enumerate(wrap(draw, s, font(23), 1600)): draw.text(((W - draw.textlength(l, font=font(23))) / 2, 104 + i * 30), l, font=font(23), fill=INK2)
    m = pages.preview(); h = 880; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, (120, 180))
    x, y = 120 + m.width + 70, 182; width = W - x - 60
    for key, leader, donor in SIDES:
        em = pages.piece(f'emb_{leader}.png', 70); img.paste(em, (x, y), em)
        draw.text((x + 90, y - 2), F[key]['civ_short'], font=font(28, 'b'), fill=INK); draw.text((x + 90, y + 34), f"{F[key]['leader']}  ·  {donor}", font=font(20), fill=INK2); y += 84
    y = label(draw, (x, y + 10), 'The rivers') + 2
    y = block(draw, (x, y), 'The Parana and the Paraguay up to Corumba, the upper Parana up to Encarnacion and the Uruguay up to Sao Borja are water one hex wide, joined to the Rio de la Plata: steamers, chatas and ironclads can reach Humaita, Asuncion and Corumba, and an army crosses a river by embarking.', font(21), width, INK2, 5)
    y = label(draw, (x, y + 14), 'The Chaco') + 2
    block(draw, (x, y), 'The Qom, Mocovi, Pilaga and the other peoples west of the Paraguay and on the Santa Fe frontier are barbarians; land more than four hexes from a town belongs to nobody.', font(21), width, INK2, 5)
    pages.save(img, '01_map.jpg')

def side_card(n, key, leader, donor):
    pages.side_card(n, key, leader, donor, F[key], START[key], 'On 13 December 1864', [u for u in uniques.UNITS + uniques.BUILDINGS if u['side'] == key])

def events_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    title = f'{WORDS.get(len(EVENTS), len(EVENTS))} dated events'
    t = font(60, 'b'); draw.text(((W - draw.textlength(title, font=t)) / 2, 24), title, font=t, fill=INK)
    s = 'Each arrives on its historical fortnight whoever is playing: armies, ironclads, gold, generals, wars and the alliance. No event makes peace.'
    draw.text(((W - draw.textlength(s, font=font(23))) / 2, 100), s, font=font(23), fill=INK2)
    cols = [('PAR', 2), ('BRA', 3), ('ARG', 1), ('COL', 1)]; cw = (W - 100) // 7; slot = 0   # Brazil's list takes three slots, Paraguay's two
    for side, span in cols:
        x = 50 + slot * cw; y = 160; slot += span
        draw.rectangle((x, y, x + span * cw - 16, y + 8), fill=rgb(PCOL[side][1])); y += 20
        draw.text((x, y), SIDE_NAME[side], font=fit(draw, SIDE_NAME[side], 26, span * cw - 20), fill=INK); y0 = y = y + 44
        rows = [(d, eid) for d, sd, eid in EVENTS if sd == side]
        if side == 'COL': rows += [(d, eid) for d, sd, eid in EVENTS if sd == 'BLA']
        per = -(-len(rows) // span)
        for k, (d, eid) in enumerate(rows):
            if k and k % per == 0: x += cw; y = y0
            draw.text((x, y), date_text(d), font=font(19, 'b'), fill=GOLD); y += 24
            y = block(draw, (x, y), events_text.EVENTS[eid][0], font(21), cw - 30, INK2, 3) + 9
    draw.text((50 + 6 * cw, 1040), 'Colorados, then Blancos', font=font(18, 'i'), fill=INK2)
    pages.save(img, '07_events.jpg')

cover()
map_card()
for n, (key, leader, donor) in enumerate(SIDES, 2): side_card(n, key, leader, donor)
events_card()
