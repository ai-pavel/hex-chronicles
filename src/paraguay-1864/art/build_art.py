#!/usr/bin/env python3
"""Paraguay 1864 leader and side art (ImageMagick): round portraits in Civ-style rings, emblem discs, white glyphs, static diplomacy scenes and Dawn of Man images."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
from leader_portraits import M, build, dirs  # noqa: E402
HERE = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, TMP = dirs(HERE)
# key, portrait, face crop (size,x,y), flag stripe colours, emblem file, disc colour (player order of gen_paraguay1864.py)
LEADERS = [
    ('Lopez',   'lopez.jpg',   (460, 130, 90),   ('#D52B1E', '#0038A8'), 'emb_par.png', '#D9C79A'),
    ('Pedro',   'pedro.jpg',   (420, 350, 520),  ('#009B3A', '#FEDF00'), 'emb_bra.png', '#F2D200'),
    ('Mitre',   'mitre.jpg',   (1100, 150, 0),   ('#74ACDF', '#FFFFFF'), 'emb_arg.png', '#1F4E8C'),
    ('Flores',  'flores.jpg',  (900, 540, 90),   ('#C8102E', '#FFD200'), 'emb_col.png', '#F2F2F2'),
    ('Aguirre', 'aguirre.jpg', (230, 40, 15),    ('#FFFFFF', '#75AADB'), 'emb_bla.png', '#1F3A5F'),
]
# the photographs of Pedro II and the engraving of Flores are sepia, the Aguirre print is grey-blue: all five are shown in grey
GREY = {'pedro.jpg', 'flores.jpg', 'aguirre.jpg', 'lopez.jpg', 'mitre.jpg'}
for img in sorted(GREY): M(os.path.join(SRC, img), '-colorspace', 'Gray', '-colorspace', 'sRGB', os.path.join(TMP, 'grey_' + img))
def photo(img): return os.path.join(TMP, 'grey_' + img) if img in GREY else os.path.join(SRC, img)


def star(cx, cy, r1, r2):
    """The points of a five-pointed star, point up."""
    import math
    pts = []
    for k in range(10):
        r = r1 if k % 2 == 0 else r2; a = math.radians(-90 + 36 * k)
        pts.append(f'{cx + r * math.cos(a):.0f},{cy + r * math.sin(a):.0f}')
    return 'polygon ' + ' '.join(pts)


def sun(cx, cy, r, ray_in, ray_out, n=16):
    """A disc with n straight rays (the Sun of May)."""
    import math
    out = ['-draw', f'circle {cx},{cy} {cx + r},{cy}']
    for k in range(n):
        a = math.radians(360 * k / n)
        out += ['-draw', f'line {cx + ray_in * math.cos(a):.0f},{cy + ray_in * math.sin(a):.0f} {cx + ray_out * math.cos(a):.0f},{cy + ray_out * math.sin(a):.0f}']
    return out


# white glyphs for the unit flags and the alpha atlas, drawn as simple shapes
GLYPH = {'Lopez': 'star', 'Pedro': 'lozenge', 'Mitre': 'sun', 'Flores': 'banner', 'Aguirre': 'bars'}
def glyph(leader, raw, wht):
    mode = GLYPH.get(leader[0])
    if mode == 'star':        # the star of the arms of the Republic of Paraguay
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', star(256, 268, 200, 80), wht)
    elif mode == 'lozenge':   # the yellow lozenge of the imperial flag
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'polygon 256,96 446,256 256,416 66,256', wht)
    elif mode == 'sun':       # the Sun of May
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-stroke', 'white', '-strokewidth', '22', *sun(256, 256, 92, 120, 205), wht)
    elif mode == 'banner':    # the red divisa of the Colorados: a banner with the sun cut out at the hoist
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'rectangle 66,126 446,386', '-fill', 'black', '-stroke', 'black', '-strokewidth', '14',
          *sun(170, 256, 46, 58, 96, 12), '-fill', 'none', '-transparent', 'black', wht)
    elif mode == 'bars':      # the white-over-blue flag of the Defenders of the Laws (the Blancos)
        M('-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'rectangle 66,126 446,236', '-draw', 'rectangle 66,276 446,386', wht)
    return mode is not None

build(HERE, 'PAR1864', LEADERS, glyph, photo=photo, dom_left=True)   # the Dawn of Man faces clear of the load screen's text panel
