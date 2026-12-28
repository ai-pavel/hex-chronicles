#!/usr/bin/env python3
"""India 1739: the terrain of the coming-soon scenario, a .Civ5Map with no players and the preview PNG of its page on the site.

The subcontinent from the Khyber to Bengal and from Kashmir to the Maldives: the passes of Afghanistan and Baluchistan by which Nader Shah came,
the Indus and the Ganges, the Deccan plateau, the coasts of Malabar and Coromandel, Ceylon and the Maldive atolls (Arabia and Iran are left out).
Built by tools/terrain_map.py from Natural Earth, NOAA ETOPO 2022 and Koppen-Geiger; sides, cities and events come later.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from terrain_map import build  # noqa: E402

build(__file__, title='India 1739', base='India1739', year=1739, box=(63, 97, -1, 37),
      force_land=[(73.2, 6.9), (73.4, 5.6), (73.5, 4.2), (73.4, 3.0), (73.5, 1.9), (73.15, -0.6)],   # the Maldives, north to south
      description='1739: India at ~{km} km per hex, from the Khyber to Bengal and from Kashmir to the Maldives. Terrain only.')
