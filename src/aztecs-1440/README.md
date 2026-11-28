# Aztecs 1440

![Map preview](Aztecs1440_preview.png)

*Generator preview, terrain only: green grassland, tan plains, dark forest, deep green jungle, teal marsh; triangles mountains (white the
snow peaks), dots hills; blue lines rivers.*

The Triple Alliance from the accession of Moctezuma I in **1440** to the eve of Cortes: Tenochtitlan, Texcoco and Tlacopan push out of the
Valley of Mexico against the Tarascans of Michoacan, the cities of Puebla-Tlaxcala, the Totonacs and Huastecs of the Gulf coast, the
peoples of Guerrero, the Mixtec and Zapotec kingdoms of Oaxaca and on to Soconusco. Only the Aztecs are playable; **one turn = one year**.
This stage holds the map alone; sides, cities, units and events come next.

## Map

- Albers equal-area conic, central meridian 97.75 W, standard parallels 16 and 21 N.
- Box 104-91.5 W, 14.5-22.5 N: Colima and Lake Chapala to Soconusco and Tabasco, the Panuco to the Pacific.
- **148 x 114** hexes, about **9.1 km** per hex.
- Relief from ETOPO 2022, climate from Koppen-Geiger, coasts, rivers and Lake Chapala from Natural Earth 10m; the modern reservoirs
  (Infiernillo, Angostura, Malpaso, Temascal, Valsequillo, the Lerma dams) are left out. The lakes of the Valley of Mexico (Zumpango,
  Xaltocan, Texcoco, Xochimilco, Chalco), Patzcuaro, Cuitzeo and Catemaco are drawn by hand; Tenochtitlan's hex stays land.
- The roads out of the Valley of Mexico, to Michoacan, to the Gulf by Orizaba and Perote, to Oaxaca and the Isthmus, to Acapulco and to the
  Huasteca are kept open as hills through the mountains; any other pocket of open land walled in by mountains gets a pass.
- A terrain .Civ5Map with no players: `mod/Aztecs 1440 (v 1)/Aztecs1440.Civ5Map`.

## Rebuild

From the repository root, with the inputs in `data/` (`tools/fetch_data.py`, which exports `etopo_mx.tif`):

    python3 tools/build.py aztecs-1440      # the map and the city spacing check

The per-hex samples are cached in `data/cache/aztecs1440_sample_148x114.pkl`; set `A1440_NOCACHE=1` to resample.
