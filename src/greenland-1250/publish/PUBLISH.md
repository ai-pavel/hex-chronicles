# Publishing Greenland 1250

Everything a release needs, in order. The texts at the bottom are ready to paste. The route is the Hawaii and Indonesia one
(`src/indonesia-1500/publish/PUBLISH.md`); only the mod's own facts differ.

## 1. Build and check

```
python3 tools/build.py greenland-1250 --screens         # all of the below in one go, log in dist/logs/greenland-1250.log
```

or step by step:

```
python3 src/greenland-1250/art/generate_art.py          # only for new art: FLUX.2-dev variants into art/gen (needs TOGETHER_API_KEY)
python3 src/greenland-1250/art/build_art.py pick        # only after changing SELECT: the chosen variants into art/src
python3 src/greenland-1250/art/build_art.py             # the DDS textures into art/out (not committed)
python3 src/greenland-1250/text/build_text.py           # the text, the rules and the uniques into ui/
python3 src/greenland-1250/gen_greenland1250.py         # the map, the Little Ice Age data in ui/Greenland1250_Climate.lua, the mod folder
python3 tools/city_spacing.py --check src/greenland-1250
python3 tools/pack_civ5mod.py src/greenland-1250        # checks every MD5, writes dist/Greenland 1250 (v 2).civ5mod
python3 src/greenland-1250/publish/make_screens.py      # cover.jpg and the six 1920x1080 page images in publish/screens/
```

The pack script refuses to pack if a listed file is missing, an MD5 differs, an unlisted file lies in the mod folder, or the
modinfo still has a placeholder author.

## 2. Versioning

- The mod id `3f8a2d61-1250-4e7b-b5c9-6d0e1a4c9f27` never changes: Steam and the game's save files are keyed on it.
- Each release bumps `version="N"` in the modinfo (the `MODINFO` template in `gen_greenland1250.py`) and the folder name
  `Greenland 1250 (v N)` (`OUT_DIR` in the generator); the game ignores a new build under an old version number.
- Tag the release commit: `git tag greenland-1250-v2`.

## 3. Steam Workshop

Uploads go only through ModBuddy (the free *Sid Meier's Civilization V SDK*, Windows only; a Parallels VM on the Mac works).

1. Copy `dist/Greenland 1250 (v 2).civ5mod`, `publish/cover.jpg` and `publish/screens/` to the Windows side.
2. ModBuddy, Tools, *Publish to Steam Workshop*, *Upload new mod*, pick the `.civ5mod`.
3. Title `Greenland 1250`, preview image `cover.jpg`, the description below, tags *Scenario*, *Map*, *Civilizations*,
   *Leaders*, visibility *Public*.
4. On the new item's page, *Add/edit images & videos*, upload the six cards from `publish/screens/` in their numbered order.
5. Add the item's link as `"steam"` in the mod's entry in `site/mods.json`.

## 4. Outside Steam

- The download site (`site/build_site.py --deploy`) serves the `.civ5mod` zipped. Players drop it into the `MODS` folder;
  the game unpacks it when the Mods menu opens.
- **CivFanatics** (forums.civfanatics.com/resources, category *Civ5 - Modpacks*, scenario tag): same file, the cover, the
  cards and the description.

## 5. Rights to state

- Scripts and data files in this repository: MIT (`LICENSE`).
- Map relief: NOAA ETOPO 2022, public domain. Land and lakes: Natural Earth, public domain. Climate: Koppen-Geiger (Kottek et
  al. 2006).
- All the art is AI-generated: the leader scenes, emblems and the icons of the uniques were made from text prompts with FLUX.2-dev
  through Together AI (Black Forest Labs dev-model licence, non-commercial; a free mod fits). The prompts are in
  `art/generate_art.py`, the credits in `art/src/CREDITS.txt`. Keep the credit line.
- The leaders and their names are invented; the scenes are imagined from the archaeology of the Thule culture.
- Unit, building and UI art: Firaxis / 2K, as for every Civ5 mod; the mod ships no Firaxis files.

## Description (Steam Workshop, CivFanatics and the download site; Steam renders the BBCode)

```
[h1]Greenland 1250[/h1]
Greenland from 1250 to 1721. The Thule people, the ancestors of the Inuit, have crossed Smith Sound from the west and spread along the ice-free coasts with the dog sledge, the kayak and the umiak. A sandbox of four prehistoric peoples on the coast and in the fjords, the inland ice closed to all of them, and the Little Ice Age coming. One turn = two years.

[b]The peoples[/b]
Avanersuaq in the far north-west, by the North Water, with the iron of the Cape York meteorites and its dog sledges; Disko Bay of the whalers and the kayaks, at the Ilulissat icefjord; the West Coast of the caribou fjords from Sisimiut to Nuuk, with its feast house; the South-East of Ammassalik behind the drift ice, with its umiaks. Each starts from a Settler and a Warrior, and has its own ability, unique, city list, leader portrait, diplomacy scene and emblem. The Late Dorset, the Tuniit of Inuit tradition, of Inglefield Land and of the north-east, and the Inuit of Scoresby Sund are city-states. Nobody knows anybody at the start, and nothing of the map is revealed.

[b]The map[/b]
57 x 114 hexes, about 27 km per hex, from Cape Farewell to Peary Land, built from the NOAA ETOPO 2022 relief model and the Koppen-Geiger climate on a polar projection. The inland ice is an impassable wall but for three long trails of snow across it, the way to fall on a neighbour from behind; the coast is tundra and snow, with the grassy inner fjords of the far south. Seals, walrus ivory, narwhal, whales, fish, caribou, musk oxen and soapstone; the Ilulissat Icefjord and the Uunartoq Hot Springs as natural wonders.

[b]The rules[/b]
Ancient era with research, capped at its end, without bronze or iron working: the only iron is the meteorite iron of Cape York. Faith and pantheons (renamed for the Inuit world: Sedna, the helping spirits, hunting taboos) but no founded religions. Tradition, Liberty and Honor; Piety closed. Sailing lets land units take to the coast. Domination victory, or the best score when the game ends in 1722.

[b]Greenland 1250: Unbound[/b]
A second scenario on the same map, with no historical limit: every era to the end of the tech tree, founded religions, coal, oil, aluminium and uranium off the inland ice, tourism, the World Congress, domination, science, culture and diplomatic victory, and no turn limit. Its calendar runs from 1250 to 2050 in 535 turns, five years a turn at first and half a year at the end, and goes on. The Little Ice Age comes all the same.

[b]The Little Ice Age[/b]
Five waves, in 1300, 1350, 1450, 1550 and 1650: snow covers the northern and eastern tundra, the pack ice of Baffin Bay and the drift ice of the east coast push south, and the seals, walrus and whales leave the north. The centre of life shifts to the south-west, as it did in history. The water along the shore never freezes, so no camp is cut off from the sea.

[b]Requirements[/b]
Civilization V with Gods & Kings and Brave New World. Windows and Mac. Single player. Start either scenario from Mods -> Single Player -> Scenarios. Enable this mod alone; it replaces civilizations and will clash with other scenario mods.

Relief: NOAA ETOPO 2022 (public domain). All art is AI-generated with FLUX.2-dev; no portraits of Thule people exist, so the leaders, their names and their faces are invented. Unit and building art: Firaxis.

[b]Changelog[/b]

v2 (2026-11-28): a second scenario, Greenland 1250: Unbound: no tech cap, founded religions, the World Congress, every victory but time and no turn limit, coal, oil, aluminium and uranium off the inland ice, its own calendar from 1250 to 2050; the Little Ice Age in both. The historical scenario plays as before; its limits moved from the database to a script that reads the scenario's game speed, and its map uses the Small world without religion slots. Disko Bay's dead combat bonus near Moai is taken out and its trait text names the +1 sight of embarked units; the South-East has a less aggressive AI personality. Both scenarios now start as Canarias 1400 and Hawaii 1778 do: each people from a Settler and a Warrior at its historical seat (Uummannaq, Sermermiut, Nuuk, Ammassalik), with no founded camp, Worker, scout or second Settler; the city-states keep their camps.

v1 (2026-11-28): first release. Four Thule peoples with founded camps and Settlers, three city-states, no contact at the start, Ancient era without bronze or iron working, pantheons only, five waves of the Little Ice Age, generated leader art.
```
