#!/usr/bin/env python3
"""Build the China 200 art with ImageMagick from the chosen sources.

  python3 build_art.py pick      copy the variants named in SELECT from art/gen (generate_art.py output) into art/src; the scenes are
                                 brought to 1792x1024 (the Kontext repaints come out at 1328x800)
  python3 build_art.py           build art/out from art/src: round portrait atlases (faces cut from the scenes), emblem atlases (colour
                                 + white) with the side's character, unit, unit-flag and building icon atlases, diplomacy fallback scenes
                                 (2048x1024) and Dawn of Man images (1024x1024), all DDS; the processed pieces go to art/cut and the
                                 preview rows to art/preview_*.png
  python3 build_art.py preview   contact sheet of the processed faces, emblems and icons in art/tmp
"""
import os, subprocess, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(HERE, 'gen'); SRC = os.path.join(HERE, 'src'); OUT = os.path.join(HERE, 'out'); TMP = os.path.join(HERE, 'tmp'); CUT = os.path.join(HERE, 'cut')
for d in (SRC, OUT, TMP, CUT): os.makedirs(d, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'text')); import uniques
PREFIX = 'C200'
def M(*args):
    # no creation and modification dates in the PNG files, so that a rebuild leaves them byte for byte the same
    r = subprocess.run(['magick', '-define', 'png:exclude-chunks=date,time'] + [str(a) for a in args], capture_output=True, text=True)
    if r.returncode: raise SystemExit('magick failed: ' + ' '.join(map(str, args)) + '\n' + r.stderr)

# slot order = the generator's PLAYERS order; (icon colour, disc colour) as PCOL in gen_china200.py; the character on the banner:
# the surname for Cao, Yuan, Sun and Ma, the province for Liu Biao (Jing) and Liu Zhang (Yi), who would otherwise share 劉, and the
# surname for Zhang Lu
LEADERS = [('CAO', 'Cao Cao', '#E8E8F0', '#1F3F8C', '曹'), ('YUAN', 'Yuan Shao', '#3A2A0A', '#E0B832', '袁'), ('SUN', 'Sun Quan', '#F5E6C8', '#A11E1E', '孫'),
           ('LIUBIAO', 'Liu Biao', '#F2F2F2', '#6B4A8C', '荊'), ('LIUZHANG', 'Liu Zhang', '#F5F0D0', '#2E7D3A', '益'), ('MA', 'Ma Teng', '#2A2A2A', '#D9D2C0', '馬'),
           ('ZHANG', 'Zhang Lu', '#F7E9B0', '#3E6470', '張')]
FONT, FONT_INDEX = '/System/Library/Fonts/Supplemental/Songti.ttc', 2   # macOS Songti TC Bold (traditional forms)
def char_mask(ch, out):
    """The character white on black, trimmed and centred at 400 px in a 512 square (Pillow: ImageMagick cannot pick a face of a .ttc)."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(FONT, 520, index=FONT_INDEX); img = Image.new('L', (700, 700), 0); ImageDraw.Draw(img).text((350, 350), ch, font=f, fill=255, anchor='mm')
    img = img.crop(img.getbbox()); s = 400 / max(img.size); img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    canvas = Image.new('L', (512, 512), 0); canvas.paste(img, ((512 - img.width) // 2, (512 - img.height) // 2)); canvas.save(out)
UNIT_KEYS = [u['key'] for u in uniques.UNITS]                      # icon order = PortraitIndex order in the generator
BLD_KEYS = [b['key'] for b in uniques.BUILDINGS]
# chosen variant per key and kind (art/gen/<KEY>_<kind>_<n>.png)
SELECT = {'CAO': dict(scene=31), 'YUAN': dict(scene=31), 'SUN': dict(scene=32), 'LIUBIAO': dict(scene=30), 'LIUZHANG': dict(scene=32), 'MA': dict(scene=32), 'ZHANG': dict(scene=21),
          'HUBAO': dict(unit=2), 'XIANDENG': dict(unit=2), 'MENGCHONG': dict(unit=2), 'LOUCHUAN': dict(unit=2), 'DONGZHOU': dict(unit=2), 'XILIANG': dict(unit=1), 'GUIZU': dict(unit=2),
          'TUNTIAN': dict(building=22), 'WUBAO': dict(building=21), 'SHIPYARD': dict(building=21), 'ACADEMY': dict(building=22), 'DUJIANGYAN': dict(building=22),
          'PASTURE': dict(building=22), 'YISHE': dict(building=22), 'COURT': dict(building=22)}
# face square in the 1792x1024 scene: (size, x, y), set by looking at each scene
FACE = {'CAO': (380, 237, 40), 'YUAN': (320, 153, 0), 'SUN': (380, 163, 170), 'LIUBIAO': (300, 330, 50), 'LIUZHANG': (300, 137, 130), 'MA': (240, 240, 50), 'ZHANG': (320, 195, 50)}

stage = sys.argv[1] if len(sys.argv) > 1 else 'all'
if stage == 'pick':
    for k, sel in SELECT.items():
        for kind, v in sel.items():
            src = os.path.join(GEN, f'{k}_{kind}_{v}.png')
            if not os.path.exists(src): raise SystemExit('missing ' + src)
            if kind == 'scene': M(src, '-resize', '1792x1024^', '-gravity', 'center', '-extent', '1792x1024', os.path.join(SRC, f'{k}_scene.png'))
            else: shutil.copy(src, os.path.join(SRC, f'{k}_{kind}.png'))
    print('picked into', SRC); sys.exit(0)

RING = ['-compose', 'over', '(', '-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', '#2a1f12', '-strokewidth', '20', '-draw', 'circle 256,256 256,60', ')', '-composite',
        '(', '-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', '#c9a227', '-strokewidth', '6', '-draw', 'circle 256,256 256,54', ')', '-composite']
def round_frame(sq, out):
    M(sq, '(', '-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'circle 256,256 256,66', ')', '-compose', 'CopyOpacity', '-composite', *RING,
      '(', '-size', '512x512', 'xc:none', '-fill', 'none', '-stroke', '#7a5c1e', '-strokewidth', '4', '-draw', 'circle 256,256 256,70', ')', '-composite', out)
def glyph_from(src, mask, out, fill, size=400):
    M(src, '-colorspace', 'Gray', '-blur', '0x1', '-threshold', '55%', '-negate', '-trim', '+repage', '-background', 'black', '-gravity', 'center', '-resize', f'{size}x{size}', '-extent', '512x512', mask)
    M('-size', '512x512', f'xc:{fill}', mask, '-alpha', 'off', '-compose', 'CopyOpacity', '-composite', out)
def disc(bg): return ['-size', '512x512', 'xc:none', '-fill', bg, '-draw', 'circle 256,256 256,66', '-fill', 'none', '-stroke', '#2a1f12', '-strokewidth', '20', '-draw', 'circle 256,256 256,60',
                      '-stroke', '#c9a227', '-strokewidth', '6', '-draw', 'circle 256,256 256,54']

# ---- 1. round portraits cut from the scenes
faces = []
for k, name, icon, bg, ch in LEADERS:
    sq = os.path.join(TMP, f'facesq_{k}.png'); f = os.path.join(TMP, f'face_{k}.png'); size, x, y = FACE[k]
    M(os.path.join(SRC, f'{k}_scene.png'), '-crop', f'{size}x{size}+{x}+{y}', '+repage', '-filter', 'Lanczos', '-resize', '512x512', '-unsharp', '0x1+0.5+0', sq)
    round_frame(sq, f); faces.append(f)
# ---- 2. emblems: the side's character, white for the alpha atlas, in the icon colour on the side's disc for the colour atlas
emblems = []
for k, name, icon, bg, ch in LEADERS:
    mask = os.path.join(TMP, f'embmask_{k}.png'); glyph = os.path.join(TMP, f'glyph_{k}.png'); col = os.path.join(TMP, f'emb_{k}.png'); wht = os.path.join(TMP, f'embw_{k}.png')
    char_mask(ch, mask)
    M('-size', '512x512', 'xc:white', mask, '-alpha', 'off', '-compose', 'CopyOpacity', '-composite', glyph)
    M(*disc(bg), '(', glyph, '-resize', '290x290', '-fill', icon, '-colorize', '100', ')', '-gravity', 'center', '-compose', 'over', '-composite', col)
    M(glyph, '-background', 'none', '-gravity', 'center', '-resize', '440x440', '-extent', '512x512', wht)
    emblems.append((col, wht))
# ---- 3. unit icons (silhouettes turned into white glyphs, on the side's disc) and building icons (painted, round frame)
COLOR_OF = {k: (icon, bg) for k, name, icon, bg, ch in LEADERS}
unit_icons = []; unit_glyphs = []
for u in uniques.UNITS:
    k = u['key']; gw = os.path.join(TMP, f'unitw_{k}.png'); g = os.path.join(TMP, f'unit_{k}.png'); icon, bg = COLOR_OF[u['side']]
    glyph_from(os.path.join(SRC, f'{k}_unit.png'), os.path.join(TMP, f'umask_{k}.png'), gw, 'white', 340)
    M(*disc(bg), '(', gw, '-fill', icon, '-colorize', '100', ')', '-gravity', 'center', '-compose', 'over', '-composite', g)
    unit_icons.append(g); unit_glyphs.append(gw)
bld_icons = []
for k in BLD_KEYS:
    sq = os.path.join(TMP, f'bsq_{k}.png'); b = os.path.join(TMP, f'bld_{k}.png')
    # the generated icons carry a painted rounded frame of their own: cut it away before the round frame goes on
    M(os.path.join(SRC, f'{k}_building.png'), '-gravity', 'center', '-crop', '80%x80%+0+0', '+repage', '-resize', '512x512^', '-extent', '512x512', sq)
    M(sq, '(', '-size', '512x512', 'xc:none', '-fill', 'white', '-draw', 'circle 256,256 256,66', ')', '-compose', 'CopyOpacity', '-composite', *RING, b); bld_icons.append(b)
if stage == 'preview':
    sheet = os.path.join(TMP, 'contact.png')
    M(*faces, '+append', os.path.join(TMP, 'row1.png')); M(*[c for c, w in emblems], '+append', os.path.join(TMP, 'row2.png'))
    M(*sum([['(', w, '-background', '#444', '-flatten', ')'] for c, w in emblems], []), '+append', os.path.join(TMP, 'row3.png'))
    M(*unit_icons, '+append', os.path.join(TMP, 'row4.png')); M(*bld_icons, '+append', os.path.join(TMP, 'row5.png'))
    M(*[os.path.join(TMP, f'row{i}.png') for i in range(1, 6)], '-background', '#444', '-append', '-resize', '1400x', sheet)
    print('preview', sheet); sys.exit(0)

def dds(png, out, fmt='dxt5'): M(png, '-define', f'dds:compression={fmt}', '-define', 'dds:mipmaps=0', out)
def atlas(items, sizes, name):
    for size in sizes:
        row = os.path.join(TMP, f'{name}_{size}.png')
        M(*sum([['(', f, '-resize', f'{size}x{size}', ')'] for f in items], []), '-background', 'none', '+append', row)
        dds(row, os.path.join(OUT, f'{PREFIX}_{name}{size}.dds'))
atlas(faces, (256, 128, 64), 'Leaders')
atlas([c for c, w in emblems], (256, 128, 80, 64, 45, 32), 'CivColor')
atlas([w for c, w in emblems], (128, 64, 48, 32, 24, 16), 'CivWhite')
atlas(unit_icons, (256, 128, 80, 64, 45, 32), 'Units')
atlas(unit_glyphs, (32,), 'UnitFlags')
atlas(bld_icons, (256, 128, 64, 45), 'Buildings')
# ---- 4. diplomacy fallback scene (2048x1024) and Dawn of Man image (1024x1024), both from the scene
for k, name, icon, bg, ch in LEADERS:
    scene_src = os.path.join(SRC, f'{k}_scene.png'); scene = os.path.join(TMP, f'scene_{k}.png'); dom = os.path.join(TMP, f'dom_{k}.png')
    M(scene_src, '-resize', '2048x', '-gravity', 'center', '-extent', '2048x1024',
      '(', '-size', '2048x14', f'xc:{icon}', ')', '-gravity', 'south', '-geometry', '+0+14', '-composite', '(', '-size', '2048x14', f'xc:{bg}', ')', '-gravity', 'south', '-geometry', '+0+0', '-composite', scene)
    dds(scene, os.path.join(OUT, f'{PREFIX}_Scene_{k}.dds'), 'dxt1')
    size, fx, fy = FACE[k]; dx = max(0, min(1792 - 1024, fx + size // 2 - 512))
    M('-size', '1024x1024', 'gradient:#1a2230-#0b0f16', '(', scene_src, '-crop', f'1024x1024+{dx}+0', '+repage', '(', '-size', '1024x1024', 'gradient:white-black', ')', '-compose', 'CopyOpacity', '-composite', ')',
      '-compose', 'over', '-gravity', 'center', '-composite', '(', '-size', '1024x12', f'xc:{icon}', ')', '-gravity', 'south', '-geometry', '+0+12', '-composite', '(', '-size', '1024x12', f'xc:{bg}', ')', '-gravity', 'south', '-geometry', '+0+0', '-composite', dom)
    dds(dom, os.path.join(OUT, f'{PREFIX}_DOM_{k}.dds'), 'dxt1')
# ---- 5. the pieces for the repository and the README rows
for k, name, icon, bg, ch in LEADERS:
    shutil.copy(os.path.join(TMP, f'face_{k}.png'), os.path.join(CUT, f'{k}_face.png')); shutil.copy(os.path.join(TMP, f'emb_{k}.png'), os.path.join(CUT, f'{k}_emblem.png'))
    shutil.copy(os.path.join(TMP, f'embw_{k}.png'), os.path.join(CUT, f'{k}_glyph.png'))
    M(os.path.join(TMP, f'scene_{k}.png'), '-quality', '92', os.path.join(CUT, f'{k}_scene.jpg')); M(os.path.join(TMP, f'dom_{k}.png'), '-quality', '92', os.path.join(CUT, f'{k}_dom.jpg'))
for k in UNIT_KEYS: shutil.copy(os.path.join(TMP, f'unit_{k}.png'), os.path.join(CUT, f'{k}_unit.png'))
for k in BLD_KEYS: shutil.copy(os.path.join(TMP, f'bld_{k}.png'), os.path.join(CUT, f'{k}_building.png'))
M(*sum([['(', f, '-resize', '200x200', ')'] for f in faces], []), '-background', 'none', '+append', os.path.join(HERE, 'preview_faces.png'))
M(*sum([['(', c, '-resize', '200x200', ')'] for c, w in emblems], []), '-background', 'none', '+append', os.path.join(TMP, 'prow1.png'))
M(*sum([['(', w, '-resize', '200x200', '-background', '#3a3a3a', '-flatten', ')'] for c, w in emblems], []), '+append', os.path.join(TMP, 'prow2.png'))
M(os.path.join(TMP, 'prow1.png'), os.path.join(TMP, 'prow2.png'), '-background', 'none', '-append', os.path.join(HERE, 'preview_emblems.png'))
M(*sum([['(', u, '-resize', '160x160', ')'] for u in unit_icons], []), *sum([['(', b, '-resize', '160x160', ')'] for b in bld_icons], []), '-background', 'none', '+append', os.path.join(HERE, 'preview_uniques.png'))
print('art written to', OUT, 'and', CUT); print(sorted(os.listdir(OUT)))
