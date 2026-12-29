#!/usr/bin/env python3
"""Campaign map and terrain preview. Coastlines traced from Dishonored_world_map.webp (2223 x 1400).
The small world silhouette runs from y=95 to 285, the detailed inset from y=10
to 834 relative to its crop at (160,525). Fit the inset to that silhouette.
"""

from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from hexgrid import HexGrid
from scenario_map import NONE, COAST, OCEAN, GRASS, PLAINS, TUNDRA, SNOW, DESERT, JUNGLE, FOREST, MARSH, trace_rivers
from terrain_map import save_preview
from scenario import populate


def isle(x, y):
    scale = 190 / 824
    return east((242 + x * scale) * 800 / 2223, (95 + (y - 10) * scale) * 800 / 2223)


def east(x, y):
    # World chart coordinates at 800 px wide, cropped to a 760 x 443 viewport.
    return x - 4.2, y - 23.1


def trace(frame, points):
    return [frame(*map(int, pair.split(","))) for pair in points.split()]


# Coastlines manually traced around the lettering, decorations and calendar.
LANDS = {
    "TYVIA": trace(
        isle,
        "40,10 78,11 85,29 131,22 154,29 162,19 179,33 175,69 151,78 152,95 180,78 183,123 202,149 190,163 212,184 251,197 264,189 246,217 197,201 195,222 163,205 145,242 104,220 105,193 70,199 72,246 42,294 22,277 49,231 9,211 6,170 19,154 50,148 20,108 38,73 24,46",
    ),
    "MORLEY": trace(
        isle,
        "274,114 295,92 329,120 307,151 335,169 339,193 376,199 388,228 374,237 409,276 391,307 402,338 370,316 346,294 305,285 298,262 281,250 296,205 315,193 285,177",
    ),
    "GRISTOL": trace(
        isle,
        "156,328 170,293 195,300 211,273 237,285 249,268 276,294 318,308 310,338 347,322 359,364 343,374 379,398 367,440 379,481 414,519 457,531 500,505 466,561 462,584 519,613 506,643 446,640 390,665 391,633 259,621 234,589 242,559 200,546 230,482 211,444 180,449 152,487 135,459 144,428 169,412 171,357",
    ),
    "SERKONOS": trace(
        isle,
        "350,670 374,667 386,692 371,710 402,732 420,748 449,742 460,756 486,740 510,758 545,765 532,795 478,834 435,808 387,785 343,761 338,726 361,704",
    ),
    "PANDYSSIA": trace(
        east,
        "494,51 532,58 554,70 566,91 594,73 594,105 586,130 594,154 574,145 550,143 572,161 564,174 579,181 561,211 529,221 517,238 543,260 559,248 595,265 611,297 639,315 664,313 692,322 719,305 706,323 677,330 648,320 611,316 590,278 562,268 543,283 565,291 582,332 555,350 581,372 618,381 657,364 704,362 714,339 731,343 709,385 661,410 613,421 573,444 537,452 514,442 491,449 461,434 424,447 401,430 378,437 392,413 376,399 389,379 369,355 390,338 382,306 355,311 350,290 365,300 389,283 396,255 383,238 395,217 387,204 405,185 411,158 437,130 473,104 476,115 456,129 470,144 490,143 497,123 487,107 515,110 510,95 531,87 494,65",
    ),
}
ISLETS = [
    trace(isle, s)
    for s in (
        "442,716 473,713 468,732 443,730",
        "548,764 558,743 566,769 553,790",
        "570,747 594,743 580,766 566,761",
        "526,610 540,623 528,640",
    )
]
RIVERS = {
    f"isles{i}": trace(isle, s)
    for i, s in enumerate(
        [
            "81,17 61,54 75,91 125,121 150,175 133,211 144,244",
            "306,146 342,214 362,240 349,270 368,318",
            "208,310 230,366 225,403 248,463 245,511 253,567 237,602",
            "348,370 311,403 277,421 246,462",
            "286,453 301,506 366,542 391,573 397,616 412,652",
            "364,716 376,738 359,773",
            "483,749 442,767 418,806",
        ]
    )
}
for i, s in enumerate(
    [
        "550,92 535,131 515,165 483,171 458,161 417,166 393,192",
        "495,228 473,239 455,260 425,268 378,277",
        "516,229 513,256 529,269 568,282",
        "440,303 463,326 481,357 472,391 501,416 499,451",
        "406,356 446,346 481,357",
        "563,394 553,414 572,448",
        "668,379 649,392 626,414",
    ]
):
    RIVERS["east" + str(i)] = trace(east, s)


def main():
    W, H, HW = 152, 102, 5
    grid = HexGrid(W, H, HW)
    geo = SimpleNamespace(grid=grid, W=W, H=H, HW=HW, proj=lambda x, y: (x, 443 - y))
    mask = Image.new("L", (7610, 4440))
    for i, outline in enumerate([*LANDS.values(), *ISLETS], 1):
        ImageDraw.Draw(mask).polygon([(round(x * 10), round(y * 10)) for x, y in outline], i)
    rows, cols = np.indices((H, W))
    x, y = grid.center(cols, rows)
    regions = np.asarray(mask)[np.rint((443 - y) * 10).astype(int), np.rint(x * 10).astype(int)]
    land = regions > 0
    # At this resolution a single coastal tile can close a strait or split an island.
    for region, name in enumerate(LANDS, 1):
        cells = {(int(i), int(j)) for j, i in zip(*np.nonzero(regions == region))}
        print(name, len(cells))
        todo = [cells.pop()]
        while todo:
            for a, b in grid.neighbors(*todo.pop()):
                if regions[b, a] and regions[b, a] != region:
                    raise ValueError(f"Closed strait near {name} at {(a, b)}")
                if (a, b) in cells:
                    cells.remove((a, b))
                    todo.append((a, b))
        if cells:
            raise ValueError(f"Disconnected {name}: {cells}")
    terrain = np.full((H, W), OCEAN, np.uint8)
    for j, i in zip(*np.nonzero(land)):
        for a, b in grid.neighbors(i, j):
            if not land[b, a]:
                terrain[b, a] = COAST

    # The chart has no elevation or climate data. Use stable, correlated fields for relief and vegetation.
    rng = np.random.default_rng(1837)

    def noise(radius):
        field = gaussian_filter(rng.normal(size=land.shape), radius)
        return field / field.std()

    relief, wet = noise(1.45), noise(3)
    # Give each island its own climate despite their proximity on the world grid.
    north = y + wet * 9
    for region, latitude in enumerate((388, 326, 255, 115), 1):
        north[regions == region] = latitude
    terrain[land] = GRASS
    terrain[land & (wet < -0.3)] = PLAINS
    terrain[land & (regions == 5) & (y > 108) & (y < 273) & (wet < -0.77)] = DESERT
    terrain[land & (north > 365)] = TUNDRA
    terrain[land & (north > 405)] = SNOW
    elev = np.zeros_like(terrain)
    elev[land & (relief > 0.82)] = 1
    elev[land & (relief > 1.45) & (regions == 5)] = 2
    feature = np.full_like(terrain, NONE)
    trees = land & (elev < 2) & (terrain != DESERT) & (terrain != SNOW) & (wet + rng.random(land.shape) > 0.74)
    feature[trees] = FOREST
    feature[trees & (north < 143)] = JUNGLE
    feature[trees & (wet > 1.55) & (elev == 0) & (north < 330)] = MARSH
    river = np.zeros_like(terrain)
    # Each traced line already runs downstream.
    trace_rivers(geo, RIVERS.items(), lambda x, y: np.zeros_like(x), land, river)
    populate(grid, regions, terrain, feature, elev, river)
    save_preview(HERE / "Dishonored1837_preview.png", terrain, feature, elev, river)


if __name__ == "__main__":
    main()
