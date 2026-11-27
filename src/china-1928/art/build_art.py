#!/usr/bin/env python3
"""China 1928 leader and side art (ImageMagick): round portraits in Civ-style rings, emblem discs, white glyphs, static diplomacy scenes and Dawn of Man images."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
from leader_portraits import M, build, dirs  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, TMP = dirs(HERE)
# key, portrait (None = emblem portrait), face crop (size,x,y), flag stripe colours, emblem file, disc colour
LEADERS = [
    ('Chiang', 'chiang.jpg', (620, 125, 40),   ('#FFFFFF', '#1F3C99'), 'emb_nan.png',      '#1F3C99'),
    ('Feng',   'feng.jpg',   (640, 250, 20),   ('#F2E6C8', '#556B2F'), 'emb_feng.png',     '#556B2F'),
    ('Yan',    'yan.jpg',    (1000, 360, 120), ('#F5D76E', '#7B4A22'), 'emb_yan.png',      '#E9DCC0'),
    ('Zhang',  'zhang.jpg',  (700, 300, 200),  ('#1A1A1A', '#E8B400'), 'emb_fengtian.png', '#E8B400'),
    ('Li',     'li.jpg',     (384, 0, 140),   ('#FFFFFF', '#1E8A8A'), 'emb_gx.png',       '#1E8A8A'),
    ('Mao',    'mao.jpg',    (400, 10, 20),    ('#FFD700', '#C8102E'), 'emb_ccp.png',      '#C8102E'),
]
# white glyphs for the unit flags and the alpha atlas: silhouettes of the star and the seal, simple shapes for the flags, the hammer and sickle
SUN = ['-draw', 'circle 256,256 256,166'] + sum([['-draw', 'polygon %d,%d %d,%d %d,%d' % (256 + 200 * math.cos(a0), 256 + 200 * math.sin(a0),
        256 + 110 * math.cos(a0 - 0.2618), 256 + 110 * math.sin(a0 - 0.2618), 256 + 110 * math.cos(a0 + 0.2618), 256 + 110 * math.sin(a0 + 0.2618))]
        for a0 in [i * 3.14159265 / 6 - 3.14159265 / 2 for i in range(12)]], [])
GLYPH = {'Chiang': ('sun', None), 'Zhang': ('stripes', None), 'Li': ('canton', None), 'Mao': ('keyed', 'glyph_ccp.png')}
def glyph(leader, raw, wht):
    mode, gfile = GLYPH.get(leader[0], (None, None))
    if mode == 'sun':         # the white sun of the Kuomintang emblem
        M('-size', '512x512', 'xc:none', '-fill', 'white', *SUN, wht)
    elif mode == 'stripes':   # the five stripes of the Beiyang flag
        M('-size', '512x512', 'xc:none', '-fill', 'white', *sum([['-draw', f'rectangle 66,{110 + 62 * i} 446,{148 + 62 * i}'] for i in range(5)], []), wht)
    elif mode == 'canton':    # the national flag: the canton with its sun, the red field as a frame
        M('-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', 'white', '-strokewidth', '28', '-draw', 'rectangle 70,120 442,392', '-stroke', 'none', '-fill', 'white',
          '-draw', 'rectangle 70,120 270,270', wht)
    elif mode == 'keyed':     # the yellow hammer and sickle on its red field
        M(os.path.join(SRC, gfile), '-fuzz', '35%', '-fill', 'none', '-opaque', '#CC0000', '-fill', 'white', '-colorize', '100', '-background', 'none', '-gravity', 'center', '-resize', '400x400', '-extent', '512x512', wht)
    return mode is not None
# the scenes and Dawn of Man images use the photograph only: Zhang's portrait is a scanned page with its frame and caption
SCENE_CROP = {'Zhang': '1170x1690+65+75'}
def scene_photo(key, img):
    if key not in SCENE_CROP: return os.path.join(SRC, img)
    src = os.path.join(TMP, f'photo_{key}.png'); M(os.path.join(SRC, img), '-crop', SCENE_CROP[key], '+repage', src); return src

build(HERE, 'CHN1928', LEADERS, glyph, scene_photo=scene_photo, emblem_size=lambda key: '250x250' if key == 'Yan' else '300x300')   # the square seal must fit the disc
