#!/usr/bin/env python3
"""Mesoamerica 1502: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

Mesoamerica from the Bajio to Honduras: the Valley of Mexico and its lakes, the Purepecha highlands of Michoacan, Oaxaca, the Isthmus of Tehuantepec, Yucatan and the Maya lands.
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Mesoamerica 1502', base='Mesoamerica1502', year=1502, box=(-106, -86, 13.3, 23.3),
      description='1502: Mesoamerica at ~{km} km per hex, from the Bajio to Honduras. Terrain only.')
