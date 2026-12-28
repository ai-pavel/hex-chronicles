#!/usr/bin/env python3
"""Caribbean 1716: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

The Caribbean from Florida to Trinidad: the Bahamas, Cuba, Hispaniola, Jamaica, Puerto Rico, the Lesser Antilles and the Spanish Main.
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Caribbean 1716', base='Caribbean1716', year=1716, box=(-86, -59, 9.5, 27.5),
      description='1716: the Caribbean at ~{km} km per hex, from Florida to Trinidad. Terrain only.')
