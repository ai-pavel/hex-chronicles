# South Africa 1899

![Map preview](SouthAfrica1899_preview.png)

*Generator preview, terrain only: green grassland, tan plains, pale desert, light green flood plains, dark forest, teal marsh, grey
tundra; triangles mountains, dots hills; blue lines rivers.*

The Second Boer War from **11 October 1899**, when the South African Republic (the Transvaal) and the Orange Free State went to war with
the British Cape Colony and Natal; **one turn = one week**. The map runs from the Cape to the Limpopo and from the mouth of the Orange to
Delagoa Bay: the two Boer republics, the Cape Colony, Natal, Basutoland and Swaziland, the south of Bechuanaland with Mafeking, and
Portuguese Lourenco Marques. This stage holds the map alone; sides, cities, units and events come next.

## Map

- Albers equal-area conic, central meridian 24.8 E, standard parallels 25 and 32 S, origin 28.5 S.
- Box 16.4-33.2 E, 34.9-22.1 S: Cape Agulhas to the Limpopo at Beitbridge, the Orange mouth to Delagoa Bay; Mafeking (25.85 S) sits 33
  rows below the top edge.
- **118 x 114** hexes, about **14.7 km** per hex: the 12.8 degrees of latitude from Agulhas to the Limpopo fill the 114 rows.
- Relief from ETOPO 2022 (`data/etopo_za.tif`, 0.01 degree), climate from Koppen-Geiger, coasts and rivers from Natural Earth 10m. The
  Maloti of Basutoland, the Drakensberg scarp above Natal, the Cape fold ranges and the Transvaal escarpment come out as mountains; the
  Great Escarpment of the Karoo, the northern Drakensberg and the Natal midlands as hills; the highveld flat grassland, the Karoo,
  Namaqualand and the Kalahari edge desert and plains, with flood plains along the lower Orange.
- Rivers on hex edges: the Orange, Vaal, Limpopo, Caledon, Tugela, Molopo, Marico, Great Kei, Pongola and Maputo from Natural Earth; the
  Modder, Riet, Great Fish, Komati-Incomati, Olifants, the two Crocodiles, Buffalo, Klip, Sundays and Breede drawn by hand. A mountain hex
  on a river is a hill, so the Senqu valley through Basutoland and the gorges stay passable.
- The lines of 1899 are kept open as hills through the mountains: the Cape Town line over the Hex River pass to Beaufort West, Kimberley and
  Mafeking; the Midland and East London lines to Bloemfontein; the Natal line over Laing's Nek; Van Reenen's Pass to Harrismith; the
  Delagoa Bay line down the Elands valley to Lourenco Marques; the Outeniqua road and Meiringspoort. Any other pocket of open land walled in
  by mountains gets a pass.
- The 20th-century dams (Gariep, Vanderkloof, Vaal Dam, Bloemhof, Pongolapoort) are left out; Lake St Lucia is drawn by hand.
- A terrain .Civ5Map with no players: `mod/South Africa 1899 (v 1)/SouthAfrica1899.Civ5Map`.

## Rebuild

From the repository root, with the inputs in `data/` (`tools/fetch_data.py`, which exports `etopo_za.tif`):

    python3 tools/build.py south-africa-1899      # the map and the city spacing check

The per-hex samples are cached in `data/cache/southafrica1899_sample_118x114.pkl`; set `SA1899_NOCACHE=1` to resample.
