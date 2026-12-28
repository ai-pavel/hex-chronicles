#!/usr/bin/env python3
"""Rhodesia 1972: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

Rhodesia and Zambia between the Zambezi and the Limpopo: Lake Kariba, the Eastern Highlands, the Victoria Falls, with the edges of Mozambique and Botswana.
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Rhodesia 1972', base='Rhodesia1972', year=1972, box=(21, 36, -23, -8),
      description='1972: Rhodesia and Zambia at ~{km} km per hex. Terrain only.')
