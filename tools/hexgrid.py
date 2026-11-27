"""The hex geometry the map generators share: Civilization V's grid of pointy-top hexes in rows, odd rows shifted half a hex
to the east, row 0 at the bottom (the south).

    grid = HexGrid(W, H, HW, XMIN, YMIN)       W x H hexes, HW map units wide, the grid's south-west corner at (XMIN, YMIN)
    grid.center / corners / neighbors / hex_at / ckey
    hexdist, across, rnd                       need no grid
    preview = HexPreview(W, H, S, bg)          a PIL image of the grid at S pixels per hex, for the *_preview.png files

A generator binds the grid's methods to the plain names its code uses (center = grid.center, ...).
"""
import hashlib, math


class HexGrid:
    def __init__(self, width, height, hw, x0=0.0, y0=0.0):
        self.W, self.H, self.hw, self.x0, self.y0 = width, height, hw, x0, y0
        self.hr = hw / math.sqrt(3); self.rowh = 1.5 * self.hr      # corner radius, row pitch

    def center(self, x, y):
        return self.x0 + (x + 0.5 + 0.5 * (y & 1)) * self.hw, self.y0 + self.hr + y * self.rowh

    def corners(self, x, y):
        cx, cy = self.center(x, y); hr = self.hr
        return [(cx + hr * math.cos(math.radians(30 + 60 * k)), cy + hr * math.sin(math.radians(30 + 60 * k))) for k in range(6)]

    def neighbors(self, x, y):
        W, H = self.W, self.H
        cand = [(x + 1, y), (x - 1, y), (x, y + 1), (x + 1, y + 1), (x, y - 1), (x + 1, y - 1)] if y & 1 else \
               [(x + 1, y), (x - 1, y), (x - 1, y + 1), (x, y + 1), (x - 1, y - 1), (x, y - 1)]
        return [(a, b) for a, b in cand if 0 <= a < W and 0 <= b < H]

    def hex_at(self, px, py):
        """The hex whose centre is nearest the map point (px, py), or None off the grid."""
        W, H = self.W, self.H
        ry = int(round((py - self.y0 - self.hr) / self.rowh)); best = None
        for yy in range(ry - 1, ry + 2):
            if not 0 <= yy < H: continue
            rx = int(round((px - self.x0) / self.hw - 0.5 - 0.5 * (yy & 1)))
            for xx in range(rx - 1, rx + 2):
                if not 0 <= xx < W: continue
                cx, cy = self.center(xx, yy); d = (cx - px) ** 2 + (cy - py) ** 2
                if best is None or d < best[0]: best = (d, xx, yy)
        return (best[1], best[2]) if best else None

    def ckey(self, p):
        """A hashable key for a hex corner point, shared by the hexes that meet there."""
        return (int(round(p[0] / self.hw * 100)), int(round(p[1] / self.hw * 100)))


def hexdist(a, b):
    def cube(x, y):
        q = x - (y - (y & 1)) // 2; return q, y, -q - y
    aq, ar, as_ = cube(*a); bq, br, bs = cube(*b)
    return max(abs(aq - bq), abs(ar - br), abs(as_ - bs))


def across(x, y, side):
    """The hex across the E, SE or SW edge of (x, y): the three edges a .Civ5Map river flag can mark."""
    if side == 'E': return (x + 1, y)
    if side == 'SE': return (x + 1, y - 1) if y & 1 else (x, y - 1)
    return (x, y - 1) if y & 1 else (x - 1, y - 1)


def rnd(x, y, salt):
    """A stable pseudo-random number in [0, 1) for a hex and a salt, so that a rebuild reproduces the map exactly."""
    return int.from_bytes(hashlib.md5(f'{x},{y},{salt}'.encode()).digest()[:4], 'little') / 2 ** 32


class HexPreview:
    """A preview image of a W x H grid at S pixels per hex: .img, .draw, and the pixel centre and corners of a hex."""
    def __init__(self, width, height, S, background):
        from PIL import Image, ImageDraw
        self.S = S
        self.img = Image.new('RGB', (int((width + 0.5) * S) + 2, int(height * S * 0.866 + S) + 2), background)
        self.draw = ImageDraw.Draw(self.img)

    def pcenter(self, x, y):
        S = self.S
        return (x + 0.5 + 0.5 * (y & 1)) * S + 1, self.img.size[1] - (y * 0.866 * S + 0.577 * S) - 1

    def pcorners(self, x, y, f=1.0):
        cx, cy = self.pcenter(x, y); r = self.S / math.sqrt(3) * f
        return [(cx + r * math.cos(math.radians(30 + 60 * k)), cy - r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
