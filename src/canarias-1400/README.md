# Canarias 1400

The Canary Islands before the Castilian conquest, as a Civilization V (Brave New World) scenario. Seven islands, seven native
peoples, each starting from a Settler and a Warrior (its own warrior where the Warrior is replaced) in the Ancient era at its historical seat of power. Stock rules, normal
barbarians, Quick costs, **one turn = one year from 1400**, development capped at the Classical era, domination victory only. No events and no armies: one generator, one text file, one SQL file, a load screen, and art generated with FLUX.

The mod has two scenarios, two entries in Mods > Single Player > Scenarios: **Canarias 1400**, the historical one described here, and
**Canarias 1400: Unbound**, the same islands and peoples with no historical limit (see [Unbound](#canarias-1400-unbound)).

![Canarias 1400 map preview](Canarias1400_preview.png)

*Generator preview: gold squares are the starting positions, magenta squares the natural wonders, white dots resources,
light blue the coast and the shallow sills between islands.*

## Peoples

Each people is a stock civilization renamed, with its unique ability kept and re-described and its own unique unit and building.

| Island | People, leader | Donor civ | Ability as flavoured |
|---|---|---|---|
| Tenerife (Achinet) | Guanches, Bencomo | Shoshone | Spirit of Achinet: bigger starting territory, +15% combat at home |
| Gran Canaria (Tamaran) | Canarii, Tenesor Semidan | Egypt | Granaries of Valeron: +20% wonder production |
| La Palma (Benahoare) | Benahoaritas, Tanausu | Ethiopia | Lords of the Caldera: +20% combat against bigger civilizations |
| La Gomera | Gomeros, Hautacuperche | Inca | Paths of the Whistlers: hills cost no movement, cheap improvements |
| El Hierro (Esero) | Bimbaches, Armiche | Celts | Water of the Garoe: faith from unimproved forest |
| Fuerteventura (Erbania) | Majos of Erbania, Guize | Morocco | Walls of Erbania: gold and culture from trade routes |
| Lanzarote (Titerogaka) | Majos of Titerogaka, Guadarfia | Carthage | Harbours of the Majos: free harbour in every coastal city, food from fishing boats |

The leaders are the names of the conquest era (1402-1496), used a century early as the faces of their peoples; the
civilopedia entries say who they were. City lists use the native cantons, menceyatos and toponyms. The leaders have their own
portraits, diplomacy scenes, Dawn of Man images and emblems (see Art).

The abilities are the donors' own, in both scenarios, but for one part: Carthage's crossing of mountains after a Great General
(Hannibal's Alps) is switched off for Lanzarote, which gets +1 food from Fishing Boats instead (the fish and shellfish of the Majo
shore). The AI personalities are the donor leaders', with two changes in the islands' spirit: Armiche of El Hierro (Boudicca) gets
offence 4 (stock 7) and defence 7 (6), the Bimbaches being the smallest and most peaceful people of the archipelago; Guadarfia of
Lanzarote (Dido) gets offence 5 (7), defence 7 (5) and naval 4 (7), a people without boats that lived under the slave raids.

### Unique units and buildings

The donors' own unique units and buildings are unhooked and replaced by Ancient-era ones of the islands. They are SQL clones of the
stock Spearman, Archer, Warrior, Scout, Work Boat, Monument, Granary, Walls, Shrine, Circus and Water Mill (3D models, techs and
upgrade paths stay), with their own stats, promotions, icons and civilopedia text (`text/uniques.py`, `ui/Canarias1400_Uniques.sql`).
Of the donors' unique improvements only the Inca Terrace Farm stays, as La Gomera's Bancales; Morocco's Kasbah belongs to the barbarians,
who build nothing, so Fuerteventura does not get it in Unbound either, and Polynesia's Moai is nobody's (Polynesia is not in the game).

![Unit and building icons](art/preview_uniques.png)

| People | Unit | Building |
|---|---|---|
| Guanches | **Sigone** (Spearman): 12 strength, Drill I (+15% in rough terrain) | **Tagoror** (Monument): +1 happiness, no maintenance |
| Canarii | **Tirador** (Archer): 6 / 8 strength for the same cost | **Cenobio** (Granary): +3 food, +1 food from Sheep too |
| Benahoaritas | **Magado** (Warrior): 9 strength, Cover I (+25% vs ranged) | **Cuevas** (Walls): +8 defence, +75 HP, no maintenance |
| Gomeros | **Silbador** (Scout): 6 strength, Sentry (+1 sight) | **Bancales**: the Terrace Farm improvement |
| Bimbaches | **Mariscador** (Work Boat): 25 production, 5 moves | **Aranfaybo** (Shrine): +2 faith, +1 food |
| Majos of Erbania | **Ahepa** (Spearman): 42 production, Shock I (+15% in open terrain) | **Gambuesa** (Circus): no horses or ivory needed, +1 production from Sheep |
| Majos of Titerogaka | **Guard of Zonzamas** (Warrior): Amphibious (no penalty attacking from the sea) | **Mareta** (Water Mill): no river needed, 1 gold maintenance |

#### Religion

The thirteen stock religions are the cults of the islands' gods, with their own symbols: Achaman, Magec, Chaxiraxi, Achuguayo,
Achuhucanac, Acoran, Alcorac, Abora, Orahan, Eraoranhan, Moneiba, Chijoraji, Guayota (thirteen with the two Reformation
religions). Names and the large icons are replaced; the small inline symbol
in text comes from the game's font and stays.

![Religion symbols](art/preview_religions.png)

## Development cap

In the historical scenario research stops at the end of the Classical era: the Medieval and later technologies stay in the tree but
cannot be researched, with one exception, Guilds, for trading posts. The cap is not in the database, which the Unbound scenario shares:
`ui/Canarias1400_Scenario.lua` refuses those techs (`GameEvents.PlayerCanEverResearch`, `PlayerCanResearch`, `GoodyHutCanResearch`) in
the historical scenario only. No Astronomy means no caravels and no ocean crossing, so the war between the islands is fought by embarked
Classical armies (spearmen, swordsmen, composite bowmen, catapults) and triremes; no Printing Press means no World Congress, and with no archaeology, hotels or music there is no
tourism to speak of, so the cultural victory is off too. Domination is the only victory; the time victory is not listed, so the
game does not end at the turn limit.
The coal, oil, aluminium and uranium of the map stay hidden: their techs are beyond the cap. There are no horses.

## Social policies

In the historical scenario the nine stock policy branches give way to the three of Firaxis' Paradise Found scenario, with the same
effects and icons (`tools/paradise_policies.py`), under Guanche names (the mechanics are the Polynesian scenario's, unchanged), plus a
faith and a trade branch made from the stock Piety and Commerce policies; the three ideologies are unreachable. Both sets are in the
database and the scenario script closes the other one (`GameEvents.PlayerCanAdoptPolicyBranch`, which the AI and free policies go
through too): the historical scenario plays with these five branches, Unbound with the nine stock ones and the ideologies. The stock
policy screen expects the nine stock branches, so the mod carries its own (`ui/SocialPolicyPopup.lua/.xml`, built from the game's file
by `tools/build_policy_screen.py`) with both sets of boxes, the Paradise Found panels from the Polynesia DLC over the stock ones; it shows
the set of the running scenario. The Hanging Gardens, the Pyramids and the Statue of Zeus need Beñesmen, Pintaderas and Guayres in the
historical scenario and Tradition, Liberty and Honor in Unbound (`GameEvents.PlayerCanConstruct`).

| Branch | Policies |
|---|---|
| **Beñesmen** (−33% unhappiness from population in the capital) | Guañameñe: policies 10% cheaper. Tagoror: +1 production in every city. Lucha: +1 happiness per city. Gofio: +10 happiness. Guatatiboa: +2 happiness per luxury type. |
| **Pintaderas** (+2 culture from Monuments and Temples) | Tajaraste: golden ages need 25% less happiness. Harimaguadas: +100% science from Libraries and Observatories. Tamarco: +2 culture per city. Petroglyphs: +3 culture in the capital. Tara: half of the excess happiness becomes culture. |
| **Guayres** (+15 XP for new land units) | Mariscadores: +1 movement embarked. Menceyes: Great Generals appear twice as fast. Guatimac: Great People appear twice as fast. Tabona: melee units get Medic. Magado: triple culture from kills. |

Two of them differ from Paradise Found, whose effects would do nothing here: Tagoror (gold gifts to city-states, and there are no
city-states on the map) and Petroglyphs (culture from improvements that already yield culture, the Moai).

## Canarias 1400: Unbound

The second entry plays the same map, peoples, uniques and art with no historical limit:

- every era to the end of the tech tree: no tech cap;
- the nine stock policy branches and the three ideologies instead of the Paradise Found branches;
- religions as in the historical scenario (the cults of the islands), tourism and archaeology, the World Congress;
- domination, science, culture and diplomatic victory, and **no turn limit** (no time victory);
- coal, oil (on land and offshore), aluminium and uranium on every island;
- its own calendar at Standard costs: four years a turn to 1560, two to 1800, one to 1950, half a year to 2050 (turn 510) and on
  (the game repeats the last step).

What stays: the islands have no horses, so the mounted units of the Ancient to Medieval eras and the Stable still need Astronomy; the
Lancer and the Cavalry keep their own techs.

How the two scenarios share one database: each load screen (`ui/Canarias1400LoadScreen.lua`, `ui/Canarias1400UnboundLoadScreen.lua`,
written by `tools/unbound.py`) picks its own map file (`Canarias1400.Civ5Map`, `Canarias1400_Unbound.Civ5Map`: the same map, each
header with its own victories, options and speed), a game speed of the mod's own (`GAMESPEED_CAN1400_HISTORICAL`: Quick costs, one
year a turn as before; `GAMESPEED_CAN1400_UNBOUND`: Standard costs, the calendar above), the victories and the World
Congress option, and no turn limit. The game speed is kept in the save, and the scenario script and the policy screen read it to tell the two apart.

## Map

160 x 83 hexes, 3 km per hex, real geography: land, relief and bathymetry all come from the NOAA ETOPO 2022 relief model at
15 arc-seconds, nothing is moved or shrunk. Island sizes in hexes: Tenerife 261, Fuerteventura 213, Gran Canaria 201, Lanzarote 110,
La Palma 92, La Gomera 46, El Hierro 32, plus La Graciosa and Lobos. The hex size is the `CA_HEX_KM` environment variable (default 3.06);
a 2.5 km version with 196 x 101 hexes crashed the game at the start of the game, 160 wide runs (see the pipeline notes in the root README). Terrain follows altitude and exposure: desert and plains
on the arid eastern islands and the southern slopes, grass and laurel forest on the trade-wind slopes of the western islands, pine
forest above 900 m, lava desert above 2000 m, mountains on the peaks and in the deepest ravines. There are no rivers.

One natural wonder per island at its real site: Teide (Mt. Fuji), Roque Nublo (Mt. Kailash), Caldera de Taburiente (Grand Mesa),
Garajonay (Sri Pada), Garoe (Fountain of Youth), Tindaya (Uluru), La Corona (Krakatoa).

Resources are placed by the generator and balanced per island: every island has iron, the big islands more. Coal, oil (on land and
offshore), aluminium and uranium come last, after the ruins, at seeded random spots of fitting terrain, one or two of each per island
(38 in all), hidden in the historical scenario. There are no horses, and
no mounted units: the islands had none, so every mounted unit up to the Medieval era, every unit that needs Horses and the Stable
are moved to Astronomy, beyond the historical cap, which keeps them from the barbarians too. Luxuries follow the islands' real exports (orchil dye and salt in the
east, wine and spices in the west), food is goats (sheep), barley (wheat) and fish. Ancient ruins are placed by the generator too.

**Contact.** The peoples had no boats, and the scenario keeps that: everybody builds their island first. The real channels are
deep ocean, which would delay all contact until Astronomy, so the generator lays a shallow sill (coast tiles) along the shortest
crossing between neighbouring islands: Optics lets embarked units cross from the Classical era on. Set `CROSSINGS = []` in the
generator for the strictly bathymetric version.

## Art

![Leader portraits](art/preview_faces.png)

![Emblems: coloured discs for the diplomacy screens, white glyphs for unit flags and borders](art/preview_emblems.png)

Every people has a static diplomacy scene, a round portrait, a Dawn of Man image, an emblem (coloured disc for the
diplomacy screens, white glyph for unit flags and borders), a unit icon and a building icon, all generated with Black Forest Labs' FLUX.2-dev through the
Together AI image API by `art/generate_art.py` (prompts in the script: goat-skin tamarco cloaks, the real landscape of each
island, flat emblems after pintadera stamps, spirals and the Tindaya footprints). The portrait and the Dawn of Man image are cut from the scene, so the face is the same on every screen. The script writes every variant to
`art/gen/` (not committed) with contact sheets; `art/build_art.py pick` copies the variants chosen in its `SELECT` table to
`art/src/`, and `art/build_art.py` turns them into the DDS atlases and scenes in `art/out/` with ImageMagick, keeping the
processed pieces (faces, emblem discs and glyphs, scenes, Dawn of Man images) in `art/cut/`. Both `art/src/` and `art/cut/` are committed.
The generator wires the art in when `art/out/` exists. API key: `TOGETHER_API_KEY` or `~/.together_api_key`.

## Installing

Copy `mod/Canarias 1400 (v 2)` to the Civilization V `MODS` folder, enable it in the Mods menu and start it from the
scenario button: choose Canarias 1400 or Canarias 1400: Unbound, an island and a difficulty.

## Files

- `gen_canarias1400.py`: map, starts, wonders, resources, scenario header and `.modinfo`. Input: `data/etopo_ca.tif` from `tools/fetch_data.py` (repository root).
- `text/build_text.py`, `text/ru.py`, `text/uniques.py`: EN + RU text (peoples, leaders, abilities, Dawn of Man, civilopedia, dialogue, cities,
  wonders, unique units and buildings), the database rows (city lists, colours, start year), the SQL for the uniques, the two game speeds and the policy tree (`ui/Canarias1400_Policies.sql`) and the policy screen (`ui/SocialPolicyPopup.lua/.xml`).
- `ui/Canarias1400LoadScreen.lua/.xml`, `ui/Canarias1400UnboundLoadScreen.lua/.xml`: the two scenario entries with island and difficulty choice (the Lua written by `text/build_text.py` through `tools/unbound.py`).
- `ui/Canarias1400_Scenario.lua/.xml`: the limits of the historical scenario (tech cap, policy sets, the wonders of the branches), written by `text/build_text.py` through `tools/unbound.py`.
- `art/generate_art.py`, `art/build_art.py`, `art/src/`, `art/cut/`: generated leader art, its build and the processed pieces.

Rebuild: `python3 tools/build.py canarias-1400` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).
