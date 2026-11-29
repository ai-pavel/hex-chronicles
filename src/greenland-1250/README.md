# Greenland 1250

About **1250** the Thule people, the ancestors of the Inuit, cross Smith Sound from Ellesmere Island into north-west Greenland. With dog
sledges, kayaks, umiaks and the toggling harpoon for seal and whale they spread south and east along the coasts within a few
generations, and the Late Dorset, who had the island before them, disappear. A Civilization V (Brave New World) sandbox of these
prehistoric peoples on the ice-free coast and in the fjords, the inland ice closed to all of them, from **1250 to 1721** (the year Hans
Egede lands), **one turn = two years**. Four Thule peoples each start from a Settler and a Warrior at their historical seat, as in
Canarias 1400 and Hawaii 1778; three older or smaller peoples are city-states. **Nobody knows anybody** at the start and nothing of the map is revealed. Research is on but stops at the end of the
Ancient era, without bronze or iron working; faith founds **pantheons only**. The history is the climate: **five waves of the Little
Ice Age** (1300 to 1650) bring snow to the northern and eastern tundra, push the sea ice south and drive the game from the north, and
the centre of life moves to the south-west. Domination victory, or the best score at the turn limit in 1722.

The mod has two scenarios, two entries in Mods > Single Player > Scenarios: **Greenland 1250**, the historical one described here,
and **Greenland 1250: Unbound**, the same coasts and peoples with no historical limit and no turn limit (see
[Unbound](#greenland-1250-unbound)).

![Map preview](Greenland1250_preview.png)

*Generator preview: pale blue the inland ice (impassable snow mountains), the three trails over it a darker blue, brown tundra, light grey snow, green grassland and teal
marsh in the far south-west; white on the sea the pack and drift ice; triangles mountains, dots hills. Gold squares: the starting positions
of the four peoples; white circles: the city-states; magenta: the natural wonders; white dots: resources (brown:
the meteorite iron); orange specks: ancient ruins.*

## Sides

| Coast | People, leader | Donor civ | Ability as flavoured | Unique |
|---|---|---|---|---|
| The far north-west: Smith Sound, the North Water, Cape York (capital Uummannaq at Thule) | Avanersuaq, Aqqaluk | Shoshone | **The Thule Route**: founded cities start with more territory, combat bonus in own territory | **Qimusseq**, the dog sledge (Scout): 3 moves, strength 6, ignores terrain costs |
| Disko Bay, from the Uummannaq fjord to Ilulissat and Disko Island (capital Sermermiut) | Disko Bay, Malik | Polynesia | **Whalers of the Bay**: land units embark and cross open sea from the start, +1 sight embarked | **Qajaq**, the kayak (Trireme): 5 moves, 20% cheaper |
| The West Coast, from Sisimiut to Nuuk and the southern fjords (capital Nuuk) | The West Coast, Nukappiaq | Inca | **Caribou Trails**: hills cost no extra movement, improvements on hills free and half upkeep elsewhere | **Qaggiq**, the feast house (Monument): +1 faith, no maintenance |
| The South-East, Ammassalik (capital Ammassalik) | The South-East, Kunuk | Carthage | **The Umiak Coast**: a free Harbor in every coastal city (a connection over water) | **Umiaq**, the open skin boat (Work Boat): 5 moves, 25% cheaper |

Each people starts from a Settler and a Warrior on one hex at the historical centre of its group (Uummannaq, Sermermiut, Nuuk,
Ammassalik, each the first name of its city list), an open coastal tundra hex where the capital can be founded at once; nothing else,
so Avanersuaq's dog sledge comes only when it is built. The city-states start with their cities (size 2) and a Warrior. The leaders and their
names are invented (no ruler of the Thule people is known by name); the civilopedia says so. City lists use Greenlandic place names of
each coast; nothing in the scenario refers to the Norse.

The donors' own uniques are unhooked: the Pathfinder and the Comanche Riders of the Shoshone, the Maori Warrior of Polynesia, the
Slinger of the Inca, the Forest Elephant and the Quinquereme of Carthage. The Moai and the Terrace Farm are given to the barbarians,
who build nothing, so nobody has them (both would need Construction anyway). Carthage's crossing of mountains after a Great General is
switched off, so that the inland ice stays closed, and so is Polynesia's combat bonus next to Moai (Disko Bay could never use it).
The AI personalities are the donor leaders', except Kunuk of the South-East (Dido): offence 4 (stock 7) and defence 6 (5), the poorest
and most isolated people of the coast rather than its bully. No donor trait gives a free unit, so nothing fires while the scenario loads (the
crash of an early Indonesia build). Every side and city-state uses the Shoshone's city and unit art.

City-states, all three unknown at the start:
- **Tuniit of Inglefield Land** (cultured, city Inuarfissuaq): the Late Dorset, whom Inuit tradition calls the Tuniit, right on the
  Thule route from Ellesmere north of Avanersuaq.
- **Tuniit of the North-East** (militaristic, city Tuniit): the Late Dorset of the north-east coast.
- **Inuit of Scoresby Sund** (maritime, city Ittoqqortoormiit), in the great fjord of the east coast.

Barbarians are the stock ones as **Wandering Hunters** with their **Hunters Camps**.

![Emblems](art/preview_emblems.png)

![Unique units and building](art/preview_uniques.png)

## Rules

- **Era and research**: Ancient era start (everyone knows Agriculture). No tech after the Ancient era and no Bronze Working can be
  researched, so the tree ends with Masonry, Writing, Calendar, Sailing, Trapping and the Wheel. No bronze, no iron working: the only
  iron is the meteorite iron of Cape York. The cap is not in the database, which the Unbound scenario shares: `ui/Greenland1250_Scenario.lua`
  refuses those techs (`GameEvents.PlayerCanEverResearch`, `PlayerCanResearch`, `GoodyHutCanResearch`) in the historical scenario only.
  The coal, oil, aluminium and uranium of the map stay hidden: their techs are beyond the cap.
- **Iron**: three iron hexes (2 iron each) at Savissivik and Cape York on Avanersuaq's coast. Iron is revealed and mined with Mining
  instead of Bronze Working, which is beyond the cap. No unit of the Ancient era needs iron, so it gives production (+1 from the hex, more with a
  mine) and something to trade.
- **The sea**: Sailing lets land units embark onto the coast (Optics, beyond the cap, would otherwise be needed), and the Lighthouse
  (+1 food on sea tiles) comes with Sailing: on this coast the sea feeds the camps. Ocean is closed to everyone but Disko Bay.
- **Religion, pantheons only**: faith accumulates and pantheons are founded as usual. No religion can be founded: the historical map
  uses a world size of the mod's own, the stock Small world without religion slots (`WORLDSIZE_GL1250_HISTORICAL`), so the game
  spawns no Great Prophet either, and the scenario script refuses the founding of a religion (`GameEvents.PlayerCanFoundReligion`).
  The database keeps the stock religion rules, which the Unbound scenario uses. The ancient ruin that grants a Great Prophet's faith is
  taken out in both scenarios. Pantheon beliefs that fit are renamed: Sedna, Mother of the Sea (fishing boats), Hunting Taboos (camps),
  The Aurora Players (tundra), The Angakkuq (healing), Helping Spirits, Nanuq the Bear, Name Souls, Inuksuit, Sila the Breath of the
  World, Taqqiq the Moon Man, Siqiniq the Sun Woman, Amulets of the Newborn, The Winter Feast, Drum-Song Duels, Spirit of the Carvers.
- **Social policies**: Tradition, Liberty and Honor. Piety is closed (the scenario script, `GameEvents.PlayerCanAdoptPolicyBranch`,
  which the AI goes through too); the later branches need eras beyond the tech cap.
- **Victory**: domination (the capitals of the three other peoples; the city-states do not count) or time: the game ends after
  **236 turns**, at the turn of 1722, the first after 1721, and the best score wins. No culture, science or diplomatic victory (the load
  screen switches them off; no World Congress in the Ancient era anyway).
- **Calendar**: a game speed of the mod's own with Standard costs (`GAMESPEED_GL1250_HISTORICAL`), one turn = two years from 1250
  (GameSpeed_Turns: 24 months a turn, 236 turns).
- Stock world wonders of the Ancient era stay, as in the other sandboxes.

## Greenland 1250: Unbound

The second entry plays the same map, peoples, uniques, art and Little Ice Age with no historical limit:

- every era to the end of the tech tree: no tech cap;
- founded religions and Great Prophets (the stock Small world and the stock religion rules), Piety open;
- tourism and archaeology, the World Congress;
- domination, science, culture and diplomatic victory, and **no turn limit** (no time victory);
- coal (on hills, the tundra hills too: the coal of Disko Island), oil (on the tundra and snow flats and offshore), aluminium and
  uranium for every people, off the inland ice, the trails and the hexes of the climate waves;
- its own calendar, from 1250 to 2050 in 535 turns at Standard costs, and on: five years a turn to 1450, three to 1630, two to 1800,
  one to 1950, half a year to 2050.

What stays: the five waves of the Little Ice Age (they end in 1650; the script reads the year, not the turn), the meteorite iron
revealed by Mining, the three trails over the inland ice, Sailing for embarking and the Lighthouse, the uniques.

How the two scenarios share one database: each load screen (`ui/Greenland1250LoadScreen.lua`, `ui/Greenland1250UnboundLoadScreen.lua`,
written by `tools/unbound.py`) picks its own map file (`Greenland1250.Civ5Map`, `Greenland1250_Unbound.Civ5Map`: the same map, each
header with its own world size, victories, options and speed), a game speed of the mod's own (`GAMESPEED_GL1250_HISTORICAL`,
`GAMESPEED_GL1250_UNBOUND`), the victories, the turn limit and the World Congress option. The game speed is kept in the save, and the
scenario script reads it to tell the two apart.

## Map

- Albers equal-area conic in a polar setting: central meridian 40 W, standard parallels 64 and 80 N. At these latitudes the cone is almost
  flat, so the projection is nearly azimuthal about the pole and keeps Greenland's shape; the scale is within 1% from 60 to 81 N and 3.6%
  too large at Peary Land.
- Frame: the projected rectangle from Cape Farewell (59.5 N) to 83.7 N and from the Ellesmere shore of Smith Sound and Nares Strait to the
  sea off Scoresby Sund and Northeast Greenland. Iceland's north-west corner, which falls inside it, is left out.
- **57 x 114** hexes, about **27.5 km** per hex (the north-south span sets the scale; 114 rows is the tested limit), Small world size.
- Inland ice from the Koppen-Geiger ice cap class (EF): snow mountains, impassable. A hex on the shore never belongs to it, so the coast is
  passable all the way round, and the ice-free lands of the far north (Peary Land, Johannes V. Jensen Land, Wulff and Nyeboe Land) are
  drawn ice-free but for the Hans Tausen ice cap. The ice caps of Ellesmere Island are inland ice too.
- Three trails cross the inland ice as flat snow, one hex wide, without roads and without any harm to the units on them: a long, slow
  way to fall on a neighbour from behind. South: Nansen's crossing of 1888 from the east coast near Ammassalik to the Nuuk fjord
  (12 hexes of ice); centre: Disko Bay to Scoresby Sund (34); north: Avanersuaq to the north-east (36).
- The ice-free strip is tundra with snow (more of it in the far north), hills and mountains from the relief of ETOPO 2022 (bedrock under
  the ice); the high ranges of the east coast stay mountains off the shore. Any pocket of open land walled in by mountains is joined to the
  coast through the ranges (never through the inland ice), and every city reaches the open land of its landmass without crossing a
  mountain (tools/scenario_map.mountain_passes, which finds nothing to dig). A few hexes of grassland and marsh in the inner fjords of
  the far south-west.
- Opened by hand: the Vaigat strait (Disko Island is an island), the Ilulissat icefjord off Disko Bay and Hall Bredning, the inner basin
  of Scoresby Sund.
- Sea ice (FEATURE_ICE, impassable): the Arctic Ocean and Lincoln Sea north of 81.5 N, Kane Basin and the channels north of it, the
  middle pack of Baffin Bay and the drift ice of the East Greenland Current down the east coast round Cape Farewell. Smith Sound and the
  North Water, the water along every shore, Scoresby Sund and the west coast south of Disko Bay stay open.
- **Natural wonders**: the **Ilulissat Icefjord** (the Great Barrier Reef, the one water wonder) on the icefjord hex next to Sermermiut,
  and the **Uunartoq Hot Springs** (Old Faithful) on the tundra by Uunartoq island in the far south.
- **Resources** (renamed stock resources): seals (Crab, 47, more to the north), fish (16, most in the south-west), whales (9: the
  bowheads of Disko Bay and the North Water, Ammassalik, Scoresby Sund), narwhal (Pearls, 5: Inglefield Bredning, Smith Sound, Melville
  Bay, the Uummannaq fjord, Scoresby Sund), walrus ivory (Ivory, 6), soapstone (Marble, 4: the Nuuk fjords, Maniitsoq, Uummannaq,
  Ammassalik), caribou (Deer, 18, the west coast), musk oxen (Sheep, 14, the north and north-east), iron (3). Every start has a luxury
  within five hexes. Coal (8), oil (8, on land and offshore), aluminium (4) and uranium (4) come last, at seeded random spots of
  fitting terrain on the land nearest each start, never on the inland ice, a trail or a hex of a climate wave; hidden in the
  historical scenario.
- 49 ancient ruins on the unowned ice-free land.
- City spacing: at least 4 hexes between any two starts or cities.

## The Little Ice Age

![The five waves](Greenland1250_climate.png)

*The waves on the map: snow (lilac) and sea ice (blue), darker for the later waves; red crosses: game that disappears.*

`ui/Greenland1250_Climate.lua` applies five waves at the start of the turns of **1300, 1350, 1450, 1550 and 1650** (turns 25, 50, 100,
150, 200 of the historical scenario; in Unbound the first turn of that year or after), each with a short popup (EN/RU) that gives the counts. The hexes are chosen by the generator, which writes them into the
Lua's data block, so the waves are the same in every game:

| Wave | Snow on tundra | Sea ice | Game lost |
|---|---|---|---|
| 1300 The Cold Comes | 37 | 83 | 4 |
| 1350 The Ice Stays | 37 | 115 | 5 |
| 1450 The Hungry Years | 48 | 129 | 5 |
| 1550 The Great Cold | 48 | 101 | 4 |
| 1650 The Long Winter | 43 | 99 | 4 |

- **Snow**: 40% of the open tundra of the north (from 72 N) and of the east coast within three hexes of the sea (213 of 533 hexes),
  the northernmost first (7, 7, 9, 9 and 8% of it per wave).
- **Sea ice**: the pack of Baffin Bay moves half a degree south each wave (never into the North Water); the drift ice of the East
  Greenland Current grows one band of hexes out from the east coast each wave; from 1450 it also reaches round Cape Farewell into the
  far south-west.
- **Game**: 60% of the seals, walrus and whales north of 72 N on the east coast and 73 N on the west (22 of 37), the northernmost first;
  a fishing boat or camp on them goes too.
- **Never**: ice on a hex next to land (every coastal city keeps the water along its shore, so no harbour is closed), in Scoresby Sund,
  on a resource or a wonder; snow on a start hex, a city, a resource or a wonder. At the time of the wave the Lua also skips any hex that holds a
  unit, a city or an improvement.
- **Once only**: each wave is marked in the save data (Modding.OpenSaveData) before it is applied; a game loaded after a wave's turn
  catches up at the next turn start, and applying a wave twice changes nothing. The script touches no diplomacy.

## No contact

The map's five team-relation matrices (contact, war, peace and the others), the influence block and the visibility block are all zero
for all seven players (the generator asserts it after writing the map), as on Canarias and Hawaii. The load screen sets the speed, era,
difficulty, victories and turn limit and nothing else, and the climate script never touches diplomacy: the peoples meet as their units
find each other.

## Art

![Leader portraits](art/preview_faces.png)

Leader scenes, emblems and the unique icons were generated from text prompts with FLUX.2-dev through the Together AI image API
(`art/generate_art.py`, two variants each, the chosen ones in `art/build_art.py` SELECT and `art/src/`), and built with ImageMagick by
`art/build_art.py`: round portraits and Dawn of Man images cut from the scenes, emblems and unit icons as glyphs from black silhouettes.
The prompts describe Thule winter houses (semi-subterranean, stone and turf, a long entrance tunnel, no doors or windows), sealskin
summer tents on rings of stones, the umiak and the kayak of skin, clothing of caribou fur and sealskin, and no European goods. Credits in
`art/src/CREDITS.txt`.

## Files

- `gen_greenland1250.py`: terrain, sides, starts, city-states, units, resources, wonders, ruins, the Little Ice Age waves (into the Lua), the
  scenario records with no contact, previews, `map_layout.json` and the mod wrapper (`.modinfo`).
- `text/build_text.py`, `text/ru.py`, `text/uniques.py`: EN + RU text, the database rows (`ui/Greenland1250_Rules.xml`: city lists,
  colours, art style, city-states, start year) and the SQL of the uniques, the rules, the two game speeds and the world size of the
  historical map (`ui/Greenland1250_Uniques.sql`).
- `ui/Greenland1250LoadScreen.lua/.xml`, `ui/Greenland1250UnboundLoadScreen.lua/.xml`: the two scenario entries with the choice of people and difficulty (the Lua written by `text/build_text.py` through `tools/unbound.py`).
- `ui/Greenland1250_Scenario.lua/.xml`: the limits of the historical scenario (tech cap, pantheons only, Piety closed), written by `text/build_text.py` through `tools/unbound.py`.
- `ui/Greenland1250_Climate.lua/.xml`: the Little Ice Age.
- `art/generate_art.py`, `art/build_art.py`, `art/src/`, `art/cut/`: the generated art, its build and the processed pieces.
- `publish/PUBLISH.md`, `publish/make_screens.py`: release steps, texts and page images.

## Rebuild

From the repository root, with the inputs in `data/` (`tools/fetch_data.py`, which exports `etopo_gl.tif`):

    python3 tools/build.py greenland-1250 --screens

(art, text, map, Lua check, city spacing, package, copy into MODS, page images; log in `dist/logs/greenland-1250.log`). Step by step:
`art/build_art.py`, `text/build_text.py`, `gen_greenland1250.py`, `publish/make_screens.py`. The per-hex samples are cached in
`data/cache/greenland1250_sample_57x114.pkl`; set `G1250_NOCACHE=1` to resample.
