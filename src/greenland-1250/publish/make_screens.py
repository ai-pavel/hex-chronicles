#!/usr/bin/env python3
"""Workshop and CivFanatics page images for Greenland 1250, composed from the art build's intermediates (art/tmp: the diplomacy scenes,
round portraits and emblem discs that art/build_art.py makes from art/src), the generator's previews and map_layout.json, and the
scenario text (text/build_text.py, text/uniques.py) with Pillow.

  python3 src/greenland-1250/art/build_art.py          # first: fills art/tmp (not committed)
  python3 src/greenland-1250/publish/make_screens.py   -> publish/cover.jpg (1024x1024), publish/screens/*.jpg (1920x1080)

The cover (four portraits, the map, the title), a map card with the four peoples, the city-states, the natural wonders and the
resources, one card per people (scene, emblem, leader, ability, unique, starting position, Dawn of Man) and a card on the Little
Ice Age (the five waves on the map, with the counts of the generator). The leaders stand on the left of the generated scenes, so
the cards use them mirrored (art/tmp/scene_<KEY>m.png), with the text panel over the landscape."""
import json, os, shutil, sys
from PIL import Image, ImageDraw, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(MOD, '..', '..', 'tools'))
from page_images import W, H, INK, INK2, GOLD, BG, font, rgb, wrap, block, label, fit, Pages  # noqa: E402
sys.path.insert(0, os.path.join(MOD, 'text'))
import build_text, uniques   # noqa: E402  (pure data; build_text writes nothing on import)
pages = Pages(MOD, 'Greenland 1250', 'Greenland1250')
LAYOUT = json.load(open(os.path.join(MOD, 'map_layout.json')))
SIDES = [('AVANERSUAQ', 'Shoshone'), ('DISKO', 'Polynesia'), ('WEST', 'Inca'), ('SOUTHEAST', 'Carthage')]
START = {'AVANERSUAQ': 'Uummannaq at Thule on the North Water, with two Settlers, a Worker and the dog sledge. The iron of the Cape York meteorites lies to the south-east, the Tuniit of Inglefield Land to the north.',
         'DISKO': 'Sermermiut beside the Ilulissat icefjord, with a Settler, a Worker and a Scout; the bowhead whales in the bay, Disko Island across it, the narwhal fjords of Uummannaq to the north.',
         'WEST': 'Nuuk at the mouth of its fjord, with a Settler, a Worker and a Scout; the caribou lands of Kangerlussuaq to the north, the empty grassy fjords and the hot springs of the far south.',
         'SOUTHEAST': 'Ammassalik on the east coast behind the drift ice, with two Settlers, a Worker and a Scout; Scoresby Sund far to the north, Cape Farewell far to the south.'}
F = {k: dict(build_text.EN[k], dawn=build_text.EN[k]['dawn'].split('[NEWLINE]')[0]) for k, _ in SIDES}   # the first paragraph of the Dawn of Man
CITY_STATES = ', '.join(name for key, mtype, trait, name, city in build_text.CITY_STATES)
CLIMATE = LAYOUT['climate']; RES = LAYOUT['resources']


def cover():
    S = 1024; img = Image.new('RGBA', (S, S), BG + (255,)); draw = ImageDraw.Draw(img)
    for i, (key, donor) in enumerate(SIDES):
        p = pages.piece(f'face_{key}.png', 150); img.paste(p, (round(60 + i * (S - 120 - 150) / 3), 22), p)
    m = pages.preview(); h = 650; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, ((S - m.width) // 2, 186))
    t = font(92, 'b'); draw.text(((S - draw.textlength('Greenland 1250', font=t)) / 2, 846), 'Greenland 1250', font=t, fill=INK)
    s = 'Four Thule peoples, the inland ice, five waves of the Little Ice Age'; f = fit(draw, s, 32, S - 30)
    draw.text(((S - draw.textlength(s, font=f)) / 2, 956), s, font=f, fill=INK2)
    pages.save(img, 'cover.jpg', cover=True)


def map_card():
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    t = font(68, 'b'); draw.text(((W - draw.textlength('Greenland 1250', font=t)) / 2, 22), 'Greenland 1250', font=t, fill=INK)
    s = (f"{LAYOUT['W']} x {LAYOUT['H']} hexes from Cape Farewell to Peary Land, about 27.5 km per hex. Pale blue: the inland ice, impassable; white on the sea: "
         'the pack and drift ice. Gold squares: the capitals of the four peoples, coloured their land; white circles: the city-states; magenta: the natural wonders; dots: resources.')
    for i, l in enumerate(wrap(draw, s, font(23), 1700)): draw.text(((W - draw.textlength(l, font=font(23))) / 2, 104 + i * 30), l, font=font(23), fill=INK2)
    m = pages.preview(); h = 880; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, (80, 180))
    x, y = 80 + m.width + 60, 182; width = W - x - 60
    for key, donor in SIDES:
        em = pages.piece(f'emb_{key}.png', 64); img.paste(em, (x, y), em)
        draw.text((x + 80, y - 2), F[key]['civ_short'], font=font(27, 'b'), fill=INK); draw.text((x + 80, y + 32), f"{F[key]['leader']}  ·  {donor}", font=font(20), fill=INK2); y += 80
    y = label(draw, (x, y + 8), 'City-states') + 2
    y = block(draw, (x, y), CITY_STATES + '. Nobody has met anybody at the start, and nothing of the map is known.', font(21), width, INK2, 5)
    y = label(draw, (x, y + 14), 'Natural wonders') + 2
    y = block(draw, (x, y), 'The Ilulissat Icefjord off Disko Bay and the Uunartoq Hot Springs in the far south.', font(21), width, INK2, 5)
    y = label(draw, (x, y + 14), 'Resources') + 2
    block(draw, (x, y), f"Seals ({RES['CRAB']}), fish ({RES['FISH']}), whales ({RES['WHALE']}), narwhal ({RES['PEARLS']}), walrus ivory ({RES['IVORY']}), soapstone ({RES['MARBLE']}), "
                        f"caribou ({RES['DEER']}), musk oxen ({RES['SHEEP']}) and the meteorite iron of Cape York ({RES['IRON']} hexes). No bronze, no iron working: the Ancient era, without Bronze Working, is all there is to research.",
          font(21), width, INK2, 5)
    pages.save(img, '01_map.jpg')


def side_card(n, key, donor):
    # a mirrored copy of the scene and the emblem under a key of their own, so that the leader stands right of the text panel
    shutil.copy(os.path.join(pages.TMP, f'emb_{key}.png'), os.path.join(pages.TMP, f'emb_{key}m.png'))
    ImageOps.mirror(Image.open(os.path.join(pages.TMP, f'scene_{key}.png'))).save(os.path.join(pages.TMP, f'scene_{key}m.png'))
    pages.side_card(n, key, key + 'm', donor, F[key], START[key], 'In 1250', [u for u in uniques.UNITS + uniques.BUILDINGS if u['people'] == key])


def ice_age_card(n):
    img = Image.new('RGBA', (W, H), BG + (255,)); draw = ImageDraw.Draw(img)
    t = font(60, 'b'); head = 'The Little Ice Age'
    draw.text(((W - draw.textlength(head, font=t)) / 2, 22), head, font=t, fill=INK)
    s = 'Five waves, from 1300 to 1650. The life of the Inuit moves to the south-west, as it did in history.'
    draw.text(((W - draw.textlength(s, font=font(24))) / 2, 98), s, font=font(24), fill=INK2)
    m = Image.open(os.path.join(MOD, 'Greenland1250_climate.png')).convert('RGBA'); h = 900; m = m.resize((round(m.width * h / m.height), h), Image.LANCZOS)
    img.paste(m, (80, 160))
    x, y = 80 + m.width + 60, 160; width = W - x - 60
    for k, year in enumerate(build_text.WAVES):
        title, text = build_text.WAVE_EN[k]
        draw.text((x, y), f'{year}', font=font(30, 'b'), fill=GOLD); draw.text((x + 100, y), title, font=font(30, 'b'), fill=INK); y += 42
        y = block(draw, (x, y), f"{CLIMATE['snow'][k]} hexes of tundra turn to snow, {CLIMATE['ice'][k]} hexes of sea freeze over, {CLIMATE['loss'][k]} hunting grounds of the north are lost.",
                  font(22), width, INK2, 5) + 18
    y = label(draw, (x, y + 4), 'On the map') + 2
    y = block(draw, (x, y), 'Snow (lilac) and sea ice (blue) of each wave, darker for the later waves; red crosses: the seals, walrus and whales that disappear.', font(21), width, INK2, 5)
    y = label(draw, (x, y + 14), 'Never') + 2
    block(draw, (x, y), f"Ice on the water next to land, so every coastal camp keeps its shore; snow on a city or an improved hex; ice on a unit. In all {sum(CLIMATE['snow'])} of {CLIMATE['tundra']} hexes of northern and eastern tundra and {sum(CLIMATE['loss'])} of {CLIMATE['game']} northern hunting grounds.",
          font(21), width, INK2, 5)
    pages.save(img, f'{n:02d}_little_ice_age.jpg')


cover()
map_card()
for n, (key, donor) in enumerate(SIDES, 2): side_card(n, key, donor)
ice_age_card(2 + len(SIDES))
