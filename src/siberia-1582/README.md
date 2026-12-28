# Siberia 1582

1582 · Yermak's Cossacks cross the Urals. **Coming soon:** only the map exists so far; sides, units, events and text are still to come.

Yermak's few hundred Cossacks against the Khanate of Sibir: Kuchum's horsemen on the Irtysh, the fur tribute of the Khanty, Mansi and Evenks, and a continent of taiga, rivers and frost all the way to the Pacific and Cape Dezhnev.

<p align="center"><img src="Siberia1582_preview.png" alt="Siberia 1582 map" width="800"></p>

## Map

Northern Siberia from the Urals to the Pacific, north of 56.5 degrees: the Khanate of Sibir on the Tobol and Irtysh, the taiga and tundra of the Ob,
Yenisei and Lena, the north of Lake Baikal, Yakutia, the Sea of Okhotsk, Kamchatka and Chukotka to Cape Dezhnev (the southern steppe is left out).

160 x 86 hexes, about 42 km per hex. Terrain only: no players, cities or units yet.

Built by `tools/terrain_map.py` from Natural Earth land, lakes and rivers, the ETOPO 2022 relief and the Koppen-Geiger climate:

```
python3 gen_siberia1582.py      # -> mod/Siberia 1582 (v 1)/Siberia1582.Civ5Map and Siberia1582_preview.png
```
