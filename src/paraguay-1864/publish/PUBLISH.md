# Publishing Paraguay 1864

Everything a release needs, in order. The texts at the bottom are ready to paste. The route is the Russia 1918 one
(`src/russia-1918/publish/PUBLISH.md`).

## 1. Build and check

```
python3 tools/build.py paraguay-1864 --screens   # all of the below in one go, log in dist/logs/paraguay-1864.log
```

or step by step:

```
python3 src/paraguay-1864/art/build_art.py            # the 25 DDS textures into art/out and the pieces into art/tmp (neither committed)
python3 src/paraguay-1864/text/build_text.py          # only if the text or events changed
python3 src/paraguay-1864/gen_paraguay1864.py         # only if the map changed: needs data/ and data/xml from an INSTALLED game (see below)
python3 tools/pack_civ5mod.py src/paraguay-1864       # checks every MD5, writes dist/Paraguay 1864 (v 5).civ5mod (42 files, 9.3 MB unpacked)
python3 src/paraguay-1864/publish/make_screens.py     # cover.jpg (1024x1024) and the seven 1920x1080 page images in publish/screens/
```

The generator reads `TECHS_THROUGH_INDUSTRIAL.txt`, `WORLD_WONDERS.txt` and `LEADER_DIALOG_KEYS.txt` from `data/xml` and `etopo_py.tif` from
`data/`; regenerate the map only with the game installed, and check that `git status` shows no change in the map afterwards. For a
text-only release, run `build_text.py`, copy `ui/` into `mod/` and refresh the MD5s in the modinfo instead (the `filerow` lines in
`tools/scenario_map.py` show which files are listed), or simply rerun the generator.

## 2. Versioning

- The mod id in `gen_paraguay1864.py` never changes. Each release bumps `version="N"` in the modinfo template and the
  `OUT_DIR` folder name `Paraguay 1864 (v N)`.
- Tag the release commit: `git tag paraguay-1864-v1`.

## 3. Steam Workshop (the main channel)

Uploads go only through ModBuddy, part of the free *Sid Meier's Civilization V SDK* (Steam, Library, Tools), Windows only;
a Parallels VM on the Mac works. ModBuddy is needed only as the uploader: the Workshop item is the `.civ5mod` package itself.

1. Copy `dist/Paraguay 1864 (v 5).civ5mod`, `publish/cover.jpg` and `publish/screens/` to the Windows side.
2. ModBuddy, Tools, *Publish to Steam Workshop*, *Upload new mod*, pick the `.civ5mod`.
3. Title `Paraguay 1864`, preview image `cover.jpg`, the description below, tags *Scenario*, *Map*, *Civilizations*, *Leaders*,
   visibility *Public*.
4. On the new item's page, *Add/edit images & videos*, upload the seven cards from `publish/screens/` in their numbered
   order (the map first), then two or three real in-game screenshots: the load screen, an event popup, the ironclads before Humaita.
5. Later versions: the same wizard, *Update mod*, with the new package; Steam keeps the item id.

## 4. Outside Steam

- Install instructions for players of the `.civ5mod`: drop it into the `MODS` folder; the game unpacks it when the Mods menu opens.
- **CivFanatics** (forums.civfanatics.com/resources, category *Civ5 - Modpacks*, scenario tag): same file, the cover, the seven
  cards, in-game screenshots, the description. Post a thread in the Civ5 Creation & Customization forum linking the resource.

## 5. Rights to state

- Scripts and data files in this repository: MIT (`LICENSE`). Map data: Natural Earth and NOAA ETOPO 2022 (public domain),
  Koppen-Geiger climate classes (Kottek et al. 2006, free for use with attribution).
- Portraits and flags: Wikimedia Commons, public domain except the flag of the Colorado party (vectorised by Froztbyte, CC BY-SA 3.0): the
  textures made from it are shared under the same licence, and the attribution is in `CREDITS.txt` inside the mod and in the description
  below. The portraits are of real historical figures; the dialogue lines are invented and the description says so.
- Unit, building and UI art: Firaxis / 2K, as for every Civ5 mod; the mod ships no Firaxis files.

## Description (Steam Workshop and CivFanatics; Steam renders the BBCode)

```
[h1]Paraguay 1864[/h1]
The War of the Triple Alliance from 13 December 1864, the day Paraguay declared war on Brazil, one turn = two weeks. Five sides on a 64 x 113 map from Corumba to Buenos Aires and from the Chaco to the Atlantic, with navigable rivers, the towns and railways of 1864, and forty-five dated events that arrive on their historical fortnight whoever is playing.

[b]The sides[/b]
Paraguay (Francisco Solano Lopez), at war with the Empire of Brazil (Pedro II), which is at war, with Venancio Flores's Colorados, against the Blanco government of Montevideo (Atanasio Aguirre), Paraguay's friend. Argentina (Bartolome Mitre) is neutral; in May 1865 the Treaty of the Triple Alliance makes Brazil, Argentina and the Colorados friends. Nothing is locked: any side may declare war on any other or make peace at any time. Whoever holds Asuncion, Montevideo, Buenos Aires and Cerro Cora, Lopez's last refuge in the north, wins. The peoples of the Chaco are barbarians.

[b]Unique units and buildings[/b]
Every side builds its own: Paraguay's chatas and casemate batteries, Brazil's Voluntarios da Patria and Naval Arsenal, Argentina's Line Battalions and the Customs House of Buenos Aires, the Colorados' Lanceros Orientales and Estancias, the Blancos' Guardia Nacional and Ciudadela. The donor civilizations' own units and buildings are gone.

[b]The map[/b]
About 20 km per hex, built from Natural Earth and NOAA ETOPO relief with the Koppen climate. The Parana and the Paraguay up to Corumba, the upper Parana up to Encarnacion and the Uruguay up to Sao Borja are water one hex wide, joined to the Rio de la Plata: steamers and ironclads can reach Humaita, Asuncion and Corumba, and an army crosses a river by embarking. 86 towns with estimated populations, the Paraguayan railway to Paraguari, the cart roads between the towns, the marshes of the Pantanal, the Ibera and the Neembucu, the dry forest of the Chaco and the campos of the Banda Oriental and Rio Grande.

[b]The rules[/b]
The techs of 1864, research off: Musketmen, Riflemen, Lancers, Cavalry, Cannon, steamers and, for Brazil by event, ironclads. No Settlers, no Archaeologists, no Great Scientists. No world wonders, no religion, no happiness, no leagues, no city-states. The top panel shows the real date. Domination victory only, no turn limit; once Paraguay and the Blancos have lost every capital, the alliance ends and the allies may fight each other for the last ones.

[b]The events[/b]
The Marques de Olinda, Coimbra, Dourados and the south of Mato Grosso; war with Argentina, the invasion of Corrientes, Estigarribia in Rio Grande do Sul, Riachuelo, Yatay, the surrender of Uruguaiana before the Emperor; the Voluntarios da Patria, the siege of Montevideo, the raid on Jaguarao, the Treaty of the Triple Alliance, Basualdo and Toledo; the ironclads, Paso de la Patria, Tuyuti, Curuzu, Curupayty, Caxias, cholera, the retreat from Laguna, the montoneras, the passages of Curupayty and Humaita, the fall of Humaita, San Fernando, the Dezembrada, Asuncion, the Count of Eu, the Cordillera and Cerro Cora. Event texts are neutral and factual.

[b]Requirements[/b]
Civilization V with Gods & Kings and Brave New World. Windows and Mac. Single player. English and Russian text. Start the scenario from Mods -> Single Player -> Scenarios. Enable this mod alone.

[b]Known limits and simplifications[/b]
The Blanco government does not hand Montevideo to Flores in February 1865 as it did; it fights on until conquered. Entre Rios is part of Argentina, its unreliability shown by the Basualdo and Toledo desertions. Bolivia is left out. At 20 km per hex many towns are merged into their neighbours. No multiplayer. The AI plays with the stock logic.

Portraits and flags: Wikimedia Commons, public domain, except the flag of the Colorado party (Froztbyte, CC BY-SA 3.0). The leaders are historical figures, their dialogue is invented. Map data: Natural Earth, NOAA ETOPO 2022, Koppen-Geiger. Unit and building art: Firaxis.

[b]Changelog[/b]

v5 (2026-11-29): on the loading screen the leader stands at the left of the picture, clear of the text panel that used to cover half of the face. Saved games of v4 do not carry over.

v4 (2026-11-29): the donor abilities that did nothing here are replaced. Paraguay loses the culture from atolls and fishing boats (there are no atolls and Paraguay has no sea resource) and its infantry moves double through forest and jungle instead; the Colorados lose the bonus against city-states (there are none) and their mounted units get Shock I instead, next to the +1 movement; Brazil has no extra spy, and its text now names the +2 movement for embarked land units as well as for ships. The Moroccan Kasbah is gone from Argentina. Pedro II plays a more offensive war (offence and military training 6). Saved games of v3 do not carry over.

v3 (2026-11-28): nothing is locked: every side may make war or peace at any time, and no event declares a war (Paraguay's declaration on Argentina is gone; the Treaty of the Triple Alliance makes Brazil, Argentina and the Colorados friends). Victory: whoever holds Asuncion, Montevideo, Buenos Aires and Cerro Cora wins; Cerro Cora, Lopez's last refuge on the Aquidaban, is on the map, and Paraguay's capital moves there once Asuncion is lost. Cart roads of the 1860s join the towns; cities stand at least four hexes apart (Humaita keeps its hex, a few towns move); the texts carry no apostrophes. 45 dated events. Saved games of v2 do not carry over.

v2 (2026-11-28): the Piety branch of social policies is closed: there is no religion in the scenario.

v1 (2026-11-28): first release. Five sides with their own unique units and buildings, navigable rivers, the railways of 1864, forty-seven dated events.
```
