# Publishing Indonesia 1500

Everything a release needs, in order. The texts at the bottom are ready to paste. The route is the Hawaii one
(`src/hawaii-1778/publish/PUBLISH.md`); only the mod's own facts differ.

## 1. Build and check

```
python3 tools/build.py indonesia-1500 --screens   # all of the below in one go, log in dist/logs/indonesia-1500.log
```

or step by step:

```
python3 src/indonesia-1500/art/build_art.py            # the DDS textures into art/out (not committed)
python3 src/indonesia-1500/text/build_text.py          # only if the text or rules changed
python3 src/indonesia-1500/gen_indonesia1500.py        # only if the map changed (needs data/, see the root README)
python3 tools/pack_civ5mod.py src/indonesia-1500       # checks every MD5, writes dist/Indonesia 1500 (v 3).civ5mod
python3 src/indonesia-1500/publish/make_screens.py     # cover.jpg and the ten 1920x1080 page images in publish/screens/
```

The pack script refuses to pack if a listed file is missing, an MD5 differs, an unlisted file lies in the mod folder, or the
modinfo still has a placeholder author.

## 2. Versioning

- The mod id `5b1e7c3a-1500-4d2f-9a86-0c4e2b7f1d53` never changes: Steam and the game's save files are keyed on it.
- Each release bumps `version="N"` in the modinfo (the `MODINFO` template in `gen_indonesia1500.py`) and the folder name
  `Indonesia 1500 (v N)`; the game ignores a new build under an old version number.
- Tag the release commit: `git tag indonesia-1500-v3`.

## 3. Steam Workshop

Uploads go only through ModBuddy (the free *Sid Meier's Civilization V SDK*, Windows only; a Parallels VM on the Mac works).

1. Copy `dist/Indonesia 1500 (v 3).civ5mod`, `publish/cover.jpg` and `publish/screens/` to the Windows side.
2. ModBuddy, Tools, *Publish to Steam Workshop*, *Upload new mod*, pick the `.civ5mod`.
3. Title `Indonesia 1500`, preview image `cover.jpg`, the description below, tags *Scenario*, *Map*, *Civilizations*,
   *Leaders*, visibility *Public*.
4. On the new item's page, *Add/edit images & videos*, upload the ten cards from `publish/screens/` in their numbered order.
5. Add the item's link as `"steam"` in the mod's entry in `site/mods.json`.

## 4. Outside Steam

- The download site (`site/build_site.py --deploy`) serves the `.civ5mod` zipped. Players drop it into the `MODS` folder;
  the game unpacks it when the Mods menu opens.
- **CivFanatics** (forums.civfanatics.com/resources, category *Civ5 - Modpacks*, scenario tag): same file, the cover, the
  cards and the description.

## 5. Licences to state

- Scripts and data files in this repository: MIT (`LICENSE`).
- Map relief: NOAA ETOPO 2022, public domain. Rivers: Natural Earth, public domain. Climate: Koppen-Geiger (Kottek et al. 2006).
- Leader art and the unique icons: generated with FLUX.2-dev through Together AI (Black Forest Labs dev-model licence,
  non-commercial; a free mod fits). Keep the credit line.
- Unit, building and UI art: Firaxis / 2K, as for every Civ5 mod; the mod ships no Firaxis files.

## Description (Steam Workshop, CivFanatics and the download site; Steam renders the BBCode)

```
[h1]Indonesia 1500[/h1]
The archipelago and the Malay Peninsula in 1500, a decade before the first European ships. Eight kingdoms and sultanates each start from a Settler and a Spearman in the Ancient era at their historical seat of power; eighteen more polities are city-states. A sandbox in the style of Canarias 1400 and Hawaii 1778: no scripted events, the whole archipelago to win.

[b]The sides[/b]
On Java the old Hindu-Buddhist kingdom of Majapahit at Daha, the rising Muslim sultanate of Demak and the kingdom of Sunda at Pakuan; Malacca on the Strait, Aceh at the northern tip of Sumatra, Brunei on Borneo, Luwu of the iron of Lake Matano on Sulawesi and Ternate of the cloves in Maluku. Each has its own ability, unique unit and building, city list, leader portrait, diplomacy scene and emblem. City-states from Samudera Pasai and Patani to Bali, Bima and Banda.

[b]The map[/b]
160 x 80 hexes, 30 km per hex, built from the NOAA ETOPO 2022 relief model with Koppen-Geiger climate and Natural Earth rivers: rainforest over Sumatra, Borneo and New Guinea, open rice country on Java and Bali, savanna in Nusa Tenggara, snow on Puncak Jaya. Ten natural wonders at their real sites (Krakatau, Bromo, Dieng, Lake Toba, Kelimutu, Puncak Jaya, Gunung Agung, Rinjani, Gunung Ledang, Kinabalu). Pepper, gold, iron and horses where history had them. Shallow sills across the deep eastern straits let embarked units cross after Optics.

[b]Two scenarios[/b]
[b]Indonesia 1500[/b]: stock Brave New World rules and social policies, one turn = one year from 1500, development capped at the end of the Medieval era plus Astronomy and Gunpowder, the world religions renamed for the archipelago, domination victory only.
[b]Indonesia 1500: Unbound[/b]: the same archipelago with no historical limit: every era to the end of the tech tree, coal, oil, aluminium and uranium on the map, the World Congress, domination, science, culture and diplomatic victory, and no turn limit. The calendar reaches 2050 after 430 turns, three years a turn at first and half a year at the end, and goes on.

[b]Requirements[/b]
Civilization V with Gods & Kings and Brave New World. Windows and Mac. Single player. Start either scenario from Mods -> Single Player -> Scenarios. Enable this mod alone; it replaces civilizations and religions and will clash with other scenario mods.

[b]Known limits[/b]
No events, no multiplayer. The AI plays the archipelago with the stock logic.

Relief: NOAA ETOPO 2022 (public domain). Leader art: generated with FLUX.2-dev; no portraits of these rulers survive, the faces are imagined. Unit and building art: Firaxis.

[b]Changelog[/b]

v3 (2026-11-28): a second scenario, Indonesia 1500: Unbound: no tech cap, the World Congress, coal, oil, aluminium and uranium on the map, every victory but time and no turn limit, its own calendar from 1500 to 2050 and on. The historical scenario plays as before; its tech cap moved from the database to a script that reads the scenario's game speed. Polynesia's Moai goes to the barbarians instead of an unreachable tech, so Ternate never builds it, and Ternate's dead combat bonus near Moai is taken out. The Inca Terrace Farm is Sunda's Sawah; the trait texts of Demak and Luwu now name their double oil and uranium (Unbound), and Luwu has a more seafaring AI personality. Both scenarios now start from scratch like Canarias 1400 and Hawaii 1778: each side from a Settler and a Spearman in the Ancient era at its historical seat (Daha, Demak, Pakuan, Malacca, Banda Aceh, Brunei, Malangke, Ternate), with no founded cities and no Classical technologies; the city-states keep their cities. Malacca's Shahbandar comes with Optics again.

v2 (2026-11-28): the sides start without contact: nobody has met anybody, so the archipelago is explored as on the other island maps.

v1 (2026-11-28): first release. Eight sides with founded cities, eighteen city-states, generated leader art, renamed religions, Medieval cap.
```
