#!/usr/bin/env python3
"""Siberia 1582: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

Northern Siberia from the Urals to the Pacific, north of 56.5 degrees: the Khanate of Sibir on the Tobol and Irtysh, the taiga and tundra of the Ob,
Yenisei and Lena, the north of Lake Baikal, Yakutia, the Sea of Okhotsk, Kamchatka and Chukotka to Cape Dezhnev (the southern steppe is left out).
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Siberia 1582', base='Siberia1582', year=1582, box=(58, 190.5, 56.5, 78), ice_lat=73,
      description='1582: Siberia at ~{km} km per hex, from the Urals to the Pacific. Terrain only.')
