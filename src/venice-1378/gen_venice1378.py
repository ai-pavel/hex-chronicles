#!/usr/bin/env python3
"""Venice 1378: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

The seas of the War of Chioggia: Venice and its lagoon, Genoa and Liguria, Corsica and Sardinia, Istria and Dalmatia, Greece with Venetian Modon,
Coron, Negroponte and Crete, Genoese Chios and Tenedos at the mouth of the Dardanelles (Cyprus and inner Anatolia are left out).
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Venice 1378', base='Venice1378', year=1378, box=(6, 27, 34.8, 47.2),
      description='1378: Italy, the Adriatic and the Aegean at ~{km} km per hex. Terrain only.')
