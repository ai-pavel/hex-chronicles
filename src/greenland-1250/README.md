# Greenland 1250

![Map preview](Greenland1250_preview.png)

*Generator preview, terrain only: pale blue the inland ice (impassable snow mountains), brown tundra, light grey snow, green grassland and
teal marsh in the far south-west; triangles mountains, dots hills; white drift ice on the sea.*

About **1250** the Thule people, the ancestors of the Inuit, cross Smith Sound from Ellesmere Island into north-west Greenland. With dog
sledges, kayaks, umiaks and the harpoon for seal and whale they spread south and east along the coasts within a few generations, and the
Late Dorset, who had the island before them, disappear. The scenario is a sandbox of these prehistoric peoples on the ice-free coast and in
the fjords, the inland ice closed to all of them; it runs to **1721**, **one turn = two years**. This stage holds the map alone; peoples,
camps, units and events come next.

## Map

- Albers equal-area conic in a polar setting: central meridian 40 W, standard parallels 64 and 80 N. At these latitudes the cone is almost
  flat, so the projection is nearly azimuthal about the pole and keeps Greenland's shape; the scale is within 1% from 60 to 81 N and 3.6%
  too large at Peary Land.
- Frame: the projected rectangle from Cape Farewell (59.5 N) to 83.7 N and from the Ellesmere shore of Smith Sound and Nares Strait to the
  sea off Scoresby Sund and Northeast Greenland. Iceland's north-west corner, which falls inside it, is left out.
- **57 x 114** hexes, about **27.5 km** per hex (the north-south span sets the scale; 114 rows is the tested limit).
- Inland ice from the Koppen-Geiger ice cap class (EF): snow mountains, impassable. A hex on the shore never belongs to it, so the coast is
  passable all the way round, and the ice-free lands of the far north (Peary Land, Johannes V. Jensen Land, Wulff and Nyeboe Land) are
  drawn ice-free but for the Hans Tausen ice cap. The ice caps of Ellesmere Island are inland ice too.
- The ice-free strip is tundra with snow (more of it in the far north), hills and mountains from the relief of ETOPO 2022 (bedrock under
  the ice); the high ranges of the east coast stay mountains off the shore. Any pocket of open land walled in by mountains is joined to the
  coast through the ranges (never through the inland ice). A few hexes of grassland and marsh in the inner fjords of the far south-west.
- Opened by hand: the Vaigat strait (Disko Island is an island), the Ilulissat icefjord off Disko Bay (a water hex full of ice) and Hall
  Bredning, the inner basin of Scoresby Sund.
- Sea ice (impassable): the Arctic Ocean and Lincoln Sea north of 81.5 N, Kane Basin and the channels north of it, the middle pack of Baffin
  Bay and the drift ice of the East Greenland Current down the east coast round Cape Farewell. Smith Sound and the North Water, the water
  along every shore, Scoresby Sund and the west coast south of Disko Bay stay open.
- A terrain .Civ5Map with no players: `mod/Greenland 1250 (v 1)/Greenland1250.Civ5Map`.

## Rebuild

From the repository root, with the inputs in `data/` (`tools/fetch_data.py`, which exports `etopo_gl.tif`):

    python3 src/greenland-1250/gen_greenland1250.py

The per-hex samples are cached in `data/cache/greenland1250_sample_57x114.pkl`; set `G1250_NOCACHE=1` to resample.
