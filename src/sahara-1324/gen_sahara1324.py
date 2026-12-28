#!/usr/bin/env python3
"""Sahara 1324: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

North Africa and the Sahel from the Atlantic to the Nile: the Maghreb, the desert of the caravans, Mali on the Niger bend, Kanem by Lake Chad and Mamluk Egypt.
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Sahara 1324', base='Sahara1324', year=1324, box=(-18, 36, 10, 38),
      description='1324: the Sahara and the Sahel at ~{km} km per hex, from the Atlantic to the Nile. Terrain only.')
