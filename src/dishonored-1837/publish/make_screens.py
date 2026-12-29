"""Compose the cover and gallery from the actual campaign map."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "tools")]
from campaign import BASE, COLORS, FACTIONS, OUT, TURNS
from city_spacing import cities
from dawn import SPEECHES
import dawn_cards
from hexgrid import HexPreview

BG, GOLD, INK = "#1a1613", "#e2b96a", "#f2e4c7"
FONTS = Path("/System/Library/Fonts/Supplemental")
chart = Image.open(HERE.parent / f"{BASE}_preview.png")
grid = HexPreview(152, 102, 9, BG)
assert grid.img.size == chart.size
ports = cities(OUT / f"{BASE}.Civ5Map")[1]
screens = HERE / "screens"
screens.mkdir(exist_ok=True)


def label(img, x, y, text, size, color=INK, style=" Bold", anchor="mm", outline=0):
    font = ImageFont.truetype(str(FONTS / f"Georgia{style}.ttf"), size)
    draw = ImageDraw.Draw(img)
    left, _, right, _ = draw.textbbox((x, y), text, font=font, anchor=anchor)
    assert left >= 0 and right <= img.width, text
    draw.text((x, y), text, font=font, fill=color, anchor=anchor,
              stroke_width=outline, stroke_fill=BG)


def card(title, number):
    img = Image.new("RGB", (1920, 1080), BG)
    label(img, 80, 88, title, 64, anchor="lm")
    label(img, 1840, 95, f"DISHONORED   /   1837      •      0{number}", 27, GOLD, anchor="rm")
    ImageDraw.Draw(img).line((80, 158, 1840, 158), GOLD, 2)
    return img


def cover():
    img = Image.new("RGB", (1024, 1024), BG)
    label(img, 512, 84, "T H E   I S L E S    •    P A N D Y S S I A", 32, GOLD)
    img.paste(chart.resize((960, 562), Image.Resampling.LANCZOS), (32, 155))
    label(img, 512, 819, "Dishonored 1837", 99, GOLD)
    label(img, 512, 934, "Four island powers race to East Cape", 44, style=" Italic")
    img.save(HERE / "cover.jpg", quality=94)


def world():
    img = card("Across the ocean", 1)
    img.paste(chart, (273, 210))
    draw = ImageDraw.Draw(img)
    for point, name, owner in ports:
        if owner < 4:
            continue
        x, y = grid.pcenter(*point)
        x, y = x + 273, y + 210
        draw.ellipse((x-9, y-9, x+9, y+9), GOLD, BG, 3)
        if name == "East Cape":
            label(img, x, y-36, name, 32, GOLD, outline=3)
    label(img, 625, 316, "The Isles", 39, outline=2)
    label(img, 656, 639, "152 × 102 hexes", 45)
    label(img, 656, 716, "Eight city-states", 35, style=" Italic")
    label(img, 656, 774, "Eight natural wonders", 35, style=" Italic")
    img.save(screens / "01_map.jpg", quality=92)


def isles():
    img = card("The four island powers", 2)
    img.paste(chart.crop((67, 9, 267, 209)).resize((800, 800), Image.Resampling.NEAREST), (80, 210))
    draw = ImageDraw.Draw(img)
    for i, faction in enumerate(sorted(FACTIONS.values(), key=lambda f: -f[1][1])):
        name, point, _, council, _, towns = faction[:6]
        fg, bg = COLORS[name]
        x, y = grid.pcenter(*point)
        yrow = 307 + i * 200
        for cx, cy in [(80 + (x-67)*4, 210 + (y-9)*4), (1020, yrow)]:
            draw.ellipse((cx-35, cy-35, cx+35, cy+35), bg, INK, 3)
            label(img, cx, cy-2, str(i+1), 38, fg)
        label(img, 1100, yrow-33, name.title(), 54, GOLD, anchor="lm")
        label(img, 1100, yrow+39, towns.split("|")[0] + "   ·   " + council, 36, style="", anchor="lm")
    img.save(screens / "02_isles.jpg", quality=92)


def factions():
    for faction in FACTIONS.values():
        key = faction[0]
        yield (key, key.title(), faction[3], faction[5].split("|")[0], COLORS[key][1],
               HERE / "art" / f"{key.lower()}.jpg", None, None)


def scoring():
    img = card("The race for Pandyssia", 7)
    rows = [
        ("400  /  200  /  100", "East Cape", "Bring a Great Admiral within three hexes of the port.",
         "The first three admirals retire and earn points in order of arrival."),
        ("300  /  600", "Treasure fleets", "Escort a treasure cart to your capital for 300 gold.",
         "Mercantilism doubles the payment. Captured carts count too."),
        ("12 gold per point", "Income", "Every 12 gold of gross income adds one point to your score.",
         "Treasure deliveries count towards this total."),
    ]
    for i, (value, heading, first, second) in enumerate(rows):
        y = 315 + i * 245
        draw = ImageDraw.Draw(img)
        draw.rectangle((80, y-97, 1840, y+104), "#28221c")
        label(img, 381, y, value, 55, GOLD)
        for offset, text in enumerate((heading, first, second)):
            label(img, 700, y-56+offset*58, text, 41 if not offset else 33,
                  style="" if offset else " Bold", anchor="lm")
    label(img, 960, 996, f"1837 – 1887     •     Highest total score after {TURNS} turns wins", 40, GOLD, " Italic")
    img.save(screens / "07_score.jpg", quality=92)


if __name__ == "__main__":
    cover()
    world()
    isles()
    dawn_cards.render(HERE, "Dishonored 1837", 3, SPEECHES, factions())
    scoring()
