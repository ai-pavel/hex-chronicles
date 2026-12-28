#!/usr/bin/env python3
"""Inca 1438: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

The Andes from Quito to the Maule: the coastal desert and its river oases, the valley of Cuzco, Lake Titicaca and the Altiplano, the edge of the Amazon forest.
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Inca 1438', base='Inca1438', year=1438, box=(-82, -63, -36, 2),
      description='1438: the Andes at ~{km} km per hex, from Quito to the Maule. Terrain only.')
