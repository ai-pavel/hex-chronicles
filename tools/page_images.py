"""Workshop and CivFanatics page images of the historical scenarios with Pillow: fonts, colours, text layout, the pieces the art
build leaves in <mod>/art/tmp and the side card every scenario draws alike (scene, emblem, leader, ability, uniques, starting
position, Dawn of Man). The cover, the map card and the events timeline differ per scenario and stay in its publish/make_screens.py.

    pages = Pages(mod_dir, 'Spain 1936', 'Spain1936')
    pages.piece('face_Azana.png', 136); pages.preview(); pages.save(img, 'cover.jpg'); pages.side_card(...)
"""
import os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FONTS = '/System/Library/Fonts/Supplemental/'
INK = (240, 220, 176); INK2 = (200, 190, 170); GOLD = (214, 172, 94); BG = (29, 22, 18); PANEL = (16, 12, 10)


def font(size, style=''): return ImageFont.truetype(FONTS + {'': 'Georgia.ttf', 'b': 'Georgia Bold.ttf', 'i': 'Georgia Italic.ttf'}[style], size)
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def wrap(draw, text, f, width):
    lines, line = [], ''
    for word in text.split():
        t = (line + ' ' + word).strip()
        if draw.textlength(t, font=f) <= width: line = t
        else: lines.append(line); line = word
    return lines + [line]


def block(draw, xy, text, f, width, fill, gap=7, max_y=None):
    """Draw wrapped text from xy; returns the y below it. With max_y, cut to the lines that fit above it, ending on an ellipsis."""
    x, y = xy; lines = wrap(draw, text, f, width)
    if max_y is not None:
        n = max(1, (max_y - y) // (f.size + gap))
        if n < len(lines): lines = lines[:n]; lines[-1] = lines[-1].rstrip(',;:') + ' ...'
    for l in lines: draw.text((x, y), l, font=f, fill=fill); y += f.size + gap
    return y


def label(draw, xy, text): draw.text(xy, text.upper(), font=font(22, 'b'), fill=GOLD); return xy[1] + 34


def fit(draw, text, size, width, style='b'):
    """The largest font from `size` down in steps of 2 that sets text within width."""
    f = font(size, style)
    while draw.textlength(text, font=f) > width: f = font(f.size - 2, style)
    return f


def cover_fit(img, w, h):
    """Scale img to cover w x h and crop the middle."""
    s = max(w / img.width, h / img.height); img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2; return img.crop((x, y, x + w, y + h))


def date_text(d): y, m, dd = d.split('-'); return f"{int(dd)} {['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(m) - 1]} {y}"


class Pages:
    """The page images of one mod: mod_dir/art/tmp in, mod_dir/publish/screens out."""

    def __init__(self, mod_dir, title, base):
        self.MOD, self.title, self.base = mod_dir, title, base
        self.TMP = os.path.join(mod_dir, 'art', 'tmp'); self.OUT = os.path.join(mod_dir, 'publish', 'screens'); os.makedirs(self.OUT, exist_ok=True)

    def piece(self, name, size): return Image.open(os.path.join(self.TMP, name)).convert('RGBA').resize((size, size), Image.LANCZOS)
    def preview(self): return Image.open(os.path.join(self.MOD, f'{self.base}_preview.png')).convert('RGBA')

    def save(self, img, name, cover=False):
        """Save as JPEG into publish/screens (publish/ itself with cover)."""
        path = os.path.join(self.MOD, 'publish', name) if cover else os.path.join(self.OUT, name)
        img.convert('RGB').save(path, quality=90, optimize=True); print('wrote', os.path.relpath(path, self.MOD))

    def side_card(self, n, key, leader, donor, f, start, start_label, unique_items):
        """Card n of a side: its diplomacy scene behind a dark panel, the emblem, names, ability, unique unit and building
        (unique_items: dicts with name and help), the starting position under start_label, and the Dawn of Man text."""
        img = cover_fit(Image.open(os.path.join(self.TMP, f'scene_{leader}.png')).convert('RGBA'), W, H)
        alpha = np.clip((1060 - np.arange(W)) / 240, 0, 1) ** 1.5 * 0.9   # dark panel on the left; the portraits stand on the right of every scene
        mask = Image.fromarray((np.tile(alpha, (H, 1)) * 255).astype('uint8'), 'L')
        img.paste(Image.new('RGBA', (W, H), PANEL + (255,)), (0, 0), mask)
        draw = ImageDraw.Draw(img); x0, width = 90, 780
        img.paste(self.piece(f'emb_{leader}.png', 150), (x0, 60), self.piece(f'emb_{leader}.png', 150))
        tf = fit(draw, f['civ_short'], 62, width - 175); draw.text((x0 + 175, 62 + (62 - tf.size) * 2 // 3), f['civ_short'], font=tf, fill=INK)
        draw.text((x0 + 178, 140), f['civ_long'], font=fit(draw, f['civ_long'], 28, width - 178, 'i'), fill=INK2)
        draw.text((x0 + 178, 178), f"{f['leader']}  ·  on the {donor} slot", font=font(28), fill=INK2)
        y = label(draw, (x0, 270), 'Ability')
        draw.text((x0, y), f['trait_short'], font=fit(draw, f['trait_short'], 40, width), fill=INK); y += 56
        y = block(draw, (x0, y), re.sub(r'\[ICON_\w+\] ?', '', f['trait']), font(26), width, INK2) + 24
        y = label(draw, (x0, y), 'Unique unit and building')
        for u in unique_items:
            draw.text((x0, y), u['name'], font=font(26, 'b'), fill=INK); y += 34
            y = block(draw, (x0, y), re.sub(r' ?\[ICON_\w+\]', '', u['help']), font(22), width, INK2, 5) + 8
        y = label(draw, (x0, y + 16), start_label); y = block(draw, (x0, y), start, font(26), width, INK2) + 24
        y = label(draw, (x0, y), 'Dawn of Man'); block(draw, (x0, y), f['dawn'], font(23, 'i'), width, INK2, 6, max_y=H - 70)
        draw.text((W - 40 - draw.textlength(self.title, font=font(26, 'b')), H - 56), self.title, font=font(26, 'b'), fill=GOLD)
        self.save(img, f'{n:02d}_{key.lower()}.jpg')
