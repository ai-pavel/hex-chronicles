#!/usr/bin/env python3
"""Spain 1936 leader and side art (ImageMagick): round portraits in Civ-style rings, emblem discs, white glyphs, static diplomacy scenes and Dawn of Man images."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
from leader_portraits import M, build, dirs  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, TMP = dirs(HERE)
# key, portrait (None = emblem portrait), face crop (size,x,y), flag stripe colours, emblem file, disc colour
LEADERS = [
    ('Azana',    'azana.jpg',    (640, 110, 50),   ('#F1BF00', '#5B2A6E'), 'emb_rep.png',   '#5B2A6E'),
    ('Franco',   'franco.jpg',   (1000, 75, 70),   ('#AA151B', '#F1BF00'), 'emb_nat.png',   '#AA151B'),
    ('Mola',     'mola.jpg',     (600, 315, 20),   ('#F2F2F2', '#C8102E'), 'emb_north.png', '#F2F2F2'),
    ('Companys', 'companys.jpg', (800, 30, 130),   ('#FCDD09', '#DA121A'), 'emb_cat.png',   '#FCDD09'),
    ('Aguirre',  'aguirre.jpg',  (230, 4, 8),      ('#D52B1E', '#00843D'), 'emb_euz.png',   '#00843D'),
    ('Durruti',  'durruti.jpg',  (640, 130, 90),   ('#E30613', '#141414'), 'emb_cnt.png',   '#141414'),
]
# Franco's photo is the only colour one: shown in grey like the other five, so the leader screens match
GREY = {'franco.jpg'}
for img in sorted(GREY): M(os.path.join(SRC, img), '-colorspace', 'Gray', '-colorspace', 'sRGB', os.path.join(TMP, 'grey_' + img))
def photo(img): return os.path.join(TMP, 'grey_' + img) if img in GREY else os.path.join(SRC, img)
# white glyphs for the unit flags and the alpha atlas: flags are drawn as simple shapes, the Republican arms as a silhouette
GLYPH = {'Franco': 'bands', 'Mola': 'saltire', 'Companys': 'bars', 'Aguirre': 'ikurrina', 'Durruti': 'diagonal'}
def glyph(leader, raw, wht):
    mode = GLYPH.get(leader[0])
    if mode == 'bands':      # the red-yellow-red flag: a broad middle band between two thin ones
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'rectangle 66,150 446,180', '-draw', 'rectangle 66,206 446,306', '-draw', 'rectangle 66,332 446,362', wht)
    elif mode == 'saltire':    # the Cross of Burgundy
        M('-size', '512x512', 'xc:none', '-stroke', 'white', '-strokewidth', '70', '-draw', 'line 90,110 422,402', '-draw', 'line 422,110 90,402', wht)
    elif mode == 'bars':       # the four bars of the Senyera
        M('-size', '512x512', 'xc:none', '-fill', 'white', *sum([['-draw', f'rectangle 66,{140 + 64 * i} 446,{172 + 64 * i}'] for i in range(4)], []), wht)
    elif mode == 'ikurrina':   # saltire and cross
        M('-size', '512x512', 'xc:none', '-stroke', 'white', '-strokewidth', '44', '-draw', 'line 80,120 432,392', '-draw', 'line 432,120 80,392', '-strokewidth', '60', '-draw', 'line 256,90 256,422', '-draw', 'line 70,256 442,256', wht)
    elif mode == 'diagonal':   # the red-and-black flag of the CNT-FAI: its black half
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'polygon 86,110 426,110 426,402', wht)
    return mode is not None

build(HERE, 'ESP1936', LEADERS, glyph, photo=photo)
