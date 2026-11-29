#!/usr/bin/env python3
"""Russia 1918 leader and faction art (ImageMagick): round portraits in Civ-style rings, emblem discs, white glyphs, static diplomacy scenes and Dawn of Man images."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
from leader_portraits import M, build, dirs  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, TMP = dirs(HERE)
# key, portrait (None = emblem portrait), face crop (size,x,y), flag stripe colours, emblem file, disc colour
LEADERS = [
    ('Lenin',       'lenin.jpg',       (1500, 150, 120), ('#B00000', '#FFD700'), 'emb_red.png',   '#8B0000'),
    ('Denikin',     'denikin.jpg',     (518, 0, 0),      ('#FFFFFF', '#1F4E9A'), 'emb_white.png', '#F2F2F2'),
    ('Kolchak',     'kolchak.jpg',     (1000, 80, 160),  ('#FFFFFF', '#2E7D32'), 'emb_sib.png',   '#2E7D32'),
    ('Yudenich',    'yudenich.jpg',    (800, 50, 60),    ('#FFFFFF', '#0B3D91'), 'emb_north.png', '#0B3D91'),
    ('Skoropadsky', 'skoropadsky.jpg', (500, 12, 30),    ('#005BBB', '#FFD500'), 'emb_ukr.png',   '#005BBB'),
    ('Pilsudski',   'pilsudski.jpg',   (1100, 300, 60),  ('#FFFFFF', '#DC143C'), 'emb_pol.png',   '#DC143C'),
    ('Mehmed',      'mehmed.jpg',      (860, 150, 70),   ('#E30A17', '#FFFFFF'), 'emb_tur.png',   '#C8102E'),
]
GLYPH = {'Lenin': ('file', 'glyph_red.png'), 'Kolchak': ('triangle', None), 'Yudenich': ('saltire', None), 'Pilsudski': ('light', None), 'Mehmed': ('crescent', None)}
def glyph(leader, raw, wht):
    key, img, crop, cols, emb, disc = leader
    mode, gfile = GLYPH.get(key, (None, None))
    if mode == 'file':      # separate glyph image (gold hammer and sickle on a red square): knock the red out, then paint white
        M(os.path.join(SRC, gfile), '-fuzz', '15%', '-transparent', 'srgb(204,0,0)', '-background', 'none', '-gravity', 'center', '-resize', '440x440', '-extent', '512x512', '-fill', 'white', '-colorize', '100', wht)
    elif mode == 'light':   # bright parts of the emblem become the glyph (the white eagle on the red shield)
        M(os.path.join(SRC, emb), '-background', 'black', '-flatten', '-colorspace', 'Gray', '-threshold', '60%', '-gravity', 'center', '-resize', '440x440', '-extent', '512x512', '-background', 'black', '-flatten',
          '(', '+clone', ')', '-alpha', 'off', '-compose', 'CopyOpacity', '-composite', '-fill', 'white', '-colorize', '100', wht)
    elif mode == 'crescent':   # the Ottoman flag: its white crescent and star, cut out of the red and trimmed to fill the glyph
        M(os.path.join(SRC, emb), '-background', 'black', '-flatten', '-colorspace', 'Gray', '-threshold', '60%', '-trim', '+repage', '-resize', '420x420', '-gravity', 'center',
          '-background', 'black', '-extent', '512x512', '(', '+clone', ')', '-alpha', 'off', '-compose', 'CopyOpacity', '-composite', '-fill', 'white', '-colorize', '100', wht)
    elif mode == 'triangle':   # the Siberian flag: its green half as a glyph
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'polygon 66,150 446,362 66,362', wht)
    elif mode == 'saltire':    # St Andrew's cross
        M('-size', '512x512', 'xc:none', '-stroke', 'white', '-strokewidth', '70', '-draw', 'line 70,130 442,382', '-draw', 'line 442,130 70,382', wht)
    return mode is not None

build(HERE, 'RUS1918', LEADERS, glyph, dom_left=True)   # the Dawn of Man faces clear of the load screen's text panel
