#!/usr/bin/env python3
"""Oman 1698: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

The western Indian Ocean: Oman and the Gulf, Yemen, the Horn of Africa and the Swahili coast from Mogadishu to Kilwa, with Pemba and Zanzibar.
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='Oman 1698', base='Oman1698', year=1698, box=(32, 60, -12, 27),
      description='1698: Arabia and the Swahili coast at ~{km} km per hex. Terrain only.')
