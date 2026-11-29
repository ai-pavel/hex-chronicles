"""The leader and side art of the historical scenarios (ImageMagick): round portraits in Civ-style rings, emblem discs, white
glyphs, static diplomacy scenes and Dawn of Man images, written as DDS atlases into <mod>/art/out and work files into art/tmp.

    from leader_portraits import M, build
    build(art_dir, 'ESP1936', LEADERS, glyph)

LEADERS: [(key, portrait file or None for an emblem portrait, face crop (size, x, y), flag stripe colours (c1, c2), emblem file,
disc colour)], in player order. glyph(leader, raw, wht) draws the white glyph of a leader into wht and returns True, or returns
False for the default: the emblem (raw, already centred on 512 x 512) as a white silhouette.
"""
import os, subprocess


def M(*args):
    # no creation and modification dates in the PNG files, so that a rebuild leaves them byte for byte the same
    r = subprocess.run(['magick', '-define', 'png:exclude-chunks=date,time'] + [str(a) for a in args], capture_output=True, text=True)
    if r.returncode: raise SystemExit('magick failed: ' + ' '.join(map(str, args)) + '\n' + r.stderr)


RING = ['(', '-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', '#2a1f12', '-strokewidth', '20', '-draw', 'circle 256,256 256,60', ')', '-composite',
        '(', '-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', '#c9a227', '-strokewidth', '6', '-draw', 'circle 256,256 256,54', ')', '-composite',
        '(', '-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', '#7a5c1e', '-strokewidth', '4', '-draw', 'circle 256,256 256,70', ')', '-composite']


def dirs(art_dir):
    """(src, out, tmp) of an art folder; out and tmp are created."""
    src, out, tmp = (os.path.join(art_dir, d) for d in ('src', 'out', 'tmp'))
    os.makedirs(out, exist_ok=True); os.makedirs(tmp, exist_ok=True)
    return src, out, tmp


def build(art_dir, prefix, LEADERS, glyph, photo=None, scene_photo=None, emblem_size=lambda key: '300x300', dom_left=False):
    """photo(img): the file a portrait is cut from (default art/src/img); scene_photo(key, img): the file of the scene and the Dawn
    of Man image (default photo(img)); emblem_size(key): the size of the emblem on its disc. dom_left: Dawn of Man images of
    1024 x 768 (the size of the load screen's image) with the leader in the left 470 px, clear of the text panel, which the
    load screen shows from x = 488 to the right edge while the game loads; otherwise 1024 x 1024 with the leader in the centre."""
    SRC, OUT, TMP = dirs(art_dir)
    if photo is None: photo = lambda img: os.path.join(SRC, img)
    if scene_photo is None: scene_photo = lambda key, img: photo(img)
    faces = []; emblems = []
    for leader in LEADERS:
        key, img, crop, cols, emb, disc = leader
        raw = os.path.join(TMP, f'embraw_{key}.png'); col = os.path.join(TMP, f'emb_{key}.png'); wht = os.path.join(TMP, f'embw_{key}.png')
        M(os.path.join(SRC, emb), '-background', 'none', '-gravity', 'center', '-resize', emblem_size(key), '-extent', '512x512', raw)
        M('-size', '512x512', 'xc:none', '-fill', disc, '-draw', 'circle 256,256 256,66', *RING, raw, '-compose', 'over', '-composite', col)
        if not glyph(leader, raw, wht):
            M(raw, '-background', 'none', '-gravity', 'center', '-resize', '440x440', '-extent', '512x512', '-fill', 'white', '-colorize', '100', wht)
        emblems.append((col, wht))
        f = os.path.join(TMP, f'face_{key}.png')   # PNG32 below: a grey photo must not turn the gold ring grey
        if img:
            sz, x, y = crop; sq = os.path.join(TMP, f'facesq_{key}.png')
            M(photo(img), '-crop', f'{sz}x{sz}+{x}+{y}', '+repage', '-resize', '512x512', '-colorspace', 'sRGB', 'PNG32:' + sq)
            M(sq, '-colorspace', 'sRGB', '(', '-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'circle 256,256 256,66', ')', '-compose', 'CopyOpacity', '-composite', '-compose', 'over', *RING, 'PNG32:' + f)
        else:   # emblem portrait on the faction disc
            M('-size', '512x512', 'xc:none', '-fill', disc, '-draw', 'circle 256,256 256,66', '(', os.path.join(SRC, emb), '-background', 'none', '-resize', '260x260', ')', '-gravity', 'center', '-compose', 'over', '-composite', *RING, 'PNG32:' + f)
        faces.append(f)
    def dds(png, out, fmt='dxt5'): M(png, '-define', f'dds:compression={fmt}', '-define', 'dds:mipmaps=0', out)
    def row(files, size, out): M(*sum([['(', f, '-resize', f'{size}x{size}', ')'] for f in files], []), '-background', 'none', '+append', out)
    for size in (256, 128, 64):
        p = os.path.join(TMP, f'leaders_{size}.png'); row(faces, size, p); dds(p, os.path.join(OUT, f'{prefix}_Leaders{size}.dds'))
    for size in (256, 128, 80, 64, 45, 32):
        p = os.path.join(TMP, f'civcol_{size}.png'); row([c for c, w in emblems], size, p); dds(p, os.path.join(OUT, f'{prefix}_CivColor{size}.dds'))
    for size in (128, 64, 48, 32, 24, 16):
        p = os.path.join(TMP, f'civwht_{size}.png'); row([w for c, w in emblems], size, p); dds(p, os.path.join(OUT, f'{prefix}_CivWhite{size}.dds'))
    for i, (key, img, crop, (c1, c2), emb, disc) in enumerate(LEADERS):
        col, wht = emblems[i]; scene = os.path.join(TMP, f'scene_{key}.png'); dom = os.path.join(TMP, f'dom_{key}.png')
        src = scene_photo(key, img) if img else None
        subject = ['(', src, '-resize', 'x1000', ')', '-gravity', 'southeast', '-geometry', '+120+0', '-composite'] if img else \
                  ['(', os.path.join(SRC, emb), '-background', 'none', '-resize', '700x700', ')', '-gravity', 'east', '-geometry', '+200+0', '-composite']
        M('-size', '2048x1024', 'gradient:#1b1510-#3a2a1c', '(', '-size', '2048x1024', 'radial-gradient:#5a4428-#1b1510', '-alpha', 'set', '-channel', 'A', '-evaluate', 'set', '45%', '+channel', ')', '-compose', 'over', '-composite',
          '(', col, '-resize', '620x620', '-alpha', 'set', '-channel', 'A', '-evaluate', 'multiply', '0.18', '+channel', ')', '-gravity', 'west', '-geometry', '+160+0', '-composite', *subject,
          '(', '-size', '2048x14', f'xc:{c1}', ')', '-gravity', 'south', '-geometry', '+0+14', '-composite', '(', '-size', '2048x14', f'xc:{c2}', ')', '-gravity', 'south', '-geometry', '+0+0', '-composite', scene)
        dds(scene, os.path.join(OUT, f'{prefix}_Scene_{key}.dds'), 'dxt1')
        dsub = ['(', src, '-resize', '1024x1024^', '-gravity', 'north', '-extent', '1024x1024', '(', '-size', '1024x1024', 'gradient:white-black', ')', '-compose', 'CopyOpacity', '-composite', ')', '-compose', 'over', '-gravity', 'center', '-composite'] if img else \
               ['(', os.path.join(SRC, emb), '-background', 'none', '-resize', '640x640', ')', '-gravity', 'center', '-compose', 'over', '-composite']
        if dom_left:
            # the photo at the full height, cut to 470 px around its middle, fading out over its right 120 px
            dsub = ['(', src, '-resize', 'x768', '-gravity', 'center', '-crop', '470x768+0+0', '+repage', '-gravity', 'center', '-extent', '470x768',
                    '(', '-size', '768x120', 'gradient:white-black', '-rotate', '-90', '-size', '350x768', 'xc:white', '+swap', '+append', ')',
                    '-compose', 'CopyOpacity', '-composite', ')', '-compose', 'over', '-gravity', 'west', '-geometry', '+0+0', '-composite'] if img else \
                   ['(', os.path.join(SRC, emb), '-background', 'none', '-resize', '400x400', ')', '-gravity', 'west', '-geometry', '+40+0', '-compose', 'over', '-composite']
            M('-size', '1024x768', 'gradient:#3a2a1c-#120e0a', *dsub, '(', '-size', '1024x12', f'xc:{c1}', ')', '-gravity', 'south', '-geometry', '+0+12', '-composite', '(', '-size', '1024x12', f'xc:{c2}', ')', '-gravity', 'south', '-geometry', '+0+0', '-composite', dom)
        else: M('-size', '1024x1024', 'gradient:#3a2a1c-#120e0a', *dsub, '(', '-size', '1024x12', f'xc:{c1}', ')', '-gravity', 'south', '-geometry', '+0+12', '-composite', '(', '-size', '1024x12', f'xc:{c2}', ')', '-gravity', 'south', '-geometry', '+0+0', '-composite', dom)
        dds(dom, os.path.join(OUT, f'{prefix}_DOM_{key}.dds'), 'dxt1')
    # contact sheet: faces, emblems, glyphs on grey
    M(*faces, '+append', os.path.join(TMP, 'r1.png')); M(*[c for c, w in emblems], '+append', os.path.join(TMP, 'r2.png'))
    M(*sum([['(', w, '-background', '#444', '-flatten', ')'] for c, w in emblems], []), '+append', os.path.join(TMP, 'r3.png'))
    M(os.path.join(TMP, 'r1.png'), os.path.join(TMP, 'r2.png'), os.path.join(TMP, 'r3.png'), '-background', '#444', '-append', '-resize', '900x', os.path.join(TMP, 'contact.png'))
    print('art written:', sorted(os.listdir(OUT)))
