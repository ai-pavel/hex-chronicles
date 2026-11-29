# Indonesia 1500

The archipelago and the Malay Peninsula in 1500, a decade before the first European ships, as a Civilization V (Brave New World)
scenario built with the Canarias 1400 and Hawaii 1778 pipeline. A sandbox: no scripted events and no Europeans. Eight kingdoms and
sultanates each start from **a Settler and a Spearman in the Ancient era** at their historical seat of power, as in Canarias 1400 and
Hawaii 1778; eighteen more polities are city-states with their cities. Stock rules and
stock social policies, normal barbarians, **one turn = one year from 1500**, development capped at the end of the Medieval era plus
Astronomy (ocean crossing, the jong) and Gunpowder, domination victory only (no time victory, so the game does not end at the turn limit).

The mod has two scenarios, two entries in Mods > Single Player > Scenarios: **Indonesia 1500**, the historical one described here, and
**Indonesia 1500: Unbound**, the same archipelago with no historical limit (see [Unbound](#indonesia-1500-unbound)). In the historical
scenario the tech cap is not in the database, which the two share: `ui/Indonesia1500_Scenario.lua` refuses the Renaissance and later
techs but Astronomy and Gunpowder (`GameEvents.PlayerCanEverResearch`, `PlayerCanResearch`, `GoodyHutCanResearch`) in the historical
scenario only. Quick costs, as before.

![Indonesia 1500 map preview](Indonesia1500_preview.png)

*Generator preview: gold squares are the starting positions of the eight majors, white circles the city-states, magenta squares the natural
wonders, white dots resources, light blue the coast and the sills between islands.*

## Sides

| Island and region | Side, leader | Donor civ | Ability as flavoured |
|---|---|---|---|
| East Java (Daha) | Majapahit, Ranawijaya | Indonesia | Nusantara: the donor's Spice Islanders unchanged (the first three cities on other islands get two unique luxuries each and cannot be razed) |
| Central Java, north coast (Demak) | Demak, Raden Patah | Arabia | The Nine Saints: trade routes spread the religion with double pressure, caravans +50% range, double oil |
| West Java (Pakuan) | Sunda, Sri Baduga Maharaja | Inca | Tatar Parahyangan: units ignore hills, cheap improvements in the uplands |
| Malay Peninsula and the Strait (Malacca) | Malacca, Mahmud Shah | Venice | Bandar of the Winds: double trade routes, trains no Settlers and cannot annex cities (conquests become puppets), the Shahbandar can buy a city-state |
| Northern tip of Sumatra (Banda Aceh) | Aceh, Ali Mughayat Syah | Ottomans | Lords of the Northern Gate: melee ships may capture the ships they defeat, cheap naval upkeep |
| North-west Borneo (Brunei) | Brunei, Bolkiah | Denmark | The Fleets of Nakhoda Ragam: embarked units move faster and land cheaply, free pillage |
| South Sulawesi, Gulf of Bone (Malangke) | Luwu, Dewaraja | Russia | Land of Iron: double iron, horses and uranium, production from strategic resources |
| North Maluku (Ternate, the Halmahera coast) | Ternate, Bayan Sirrullah | Polynesia | Lord of the Four Mountains: embark and cross ocean from the start |

Each major starts from a Settler and a Spearman, both on its start hex at the historical seat of power: Daha, Demak, Pakuan, Malacca,
Banda Aceh, Brunei, Malangke and Ternate, each the first name of its side's city list, on a flat hex without jungle or marsh where the
capital can be founded at once. No technology beyond Agriculture, which everyone has. Malacca (Venice) cannot train Settlers, but its
starting Settler founds Malacca as any other; the city-states start with their cities (size 3, Monument and Walls), a Warrior and a
Worker. Starts and city-states stand at least four hexes apart.

The abilities are the donors' own and work the same in both scenarios. Demak's double oil (Arabia) and Luwu's double uranium (Russia)
only come into play in Unbound, where those resources can be revealed; the trait texts name them. Ternate's donor trait (Polynesia) also
had a combat bonus next to Moai, which nobody can build here; it is taken out. One AI personality is changed: Dewaraja of Luwu
(Catherine) gets naval 6 (stock 3) and science 6 (8), the Bugis being seafarers rather than scholars.

City-states (18): Samudera Pasai, Kedah, Patani, Pahang, Minangkabau, Jambi, Palembang, Negara Daha (Banjar), Kutai, Sulu, Gowa-Tallo,
Bone, Blambangan, Bali (Gelgel), Bima, Wehali, Bacan and Banda. Tidore shares Ternate's hex at 30 km per hex and is left out.

The leaders are the rulers of about 1500 where the sources name them: Ranawijaya of the 1486 inscriptions at Daha, Raden Patah of Demak,
Sri Baduga of the Batutulis stone, Mahmud Shah of Malacca, Bolkiah of Brunei, Dewaraja of Luwu and Bayan Sirrullah of Ternate. Aceh's
Ali Mughayat Syah reigned from about 1514-1520, a decade or two after the start, as the island mods use names of the conquest era.

### Unique units and buildings

![Unit and building icons](art/preview_uniques.png)

| Side | Unit | Building |
|---|---|---|
| Majapahit | **Bhayangkara**: the donor's Kris Swordsman under the name of Gajah Mada's guard | **Candi**: the donor's own, for Majapahit's temples |
| Demak | **Jong** (Caravel): 24 strength instead of 20 | **Masjid Agung** (Temple): +1 culture |
| Sunda | **Pasukan Kujang** (Pikeman): 17 strength, Cover I | **Parit** (Walls): +8 defence and +75 HP; and the donor's Terrace Farm as the **Sawah** (rice terraces on hills) |
| Malacca | **Penjajap** and **Shahbandar**: Venice's Great Galleass and Merchant of Venice renamed | **Gudang** (Market): +2 gold |
| Aceh | **Gajah Perang** (Knight): a war elephant, 25 strength, slower | **Kuta** (Castle): +1 culture |
| Brunei | **Pahlawan**: Denmark's Berserker renamed | **Kampong Ayer** (Lighthouse): no maintenance, +1 production on sea tiles |
| Luwu | **To Warani** (Longswordsman): 22 strength, Shock I | **Panre Bessi** (Forge): +2 production from Iron |
| Ternate | **Kora-kora** (Galleass): +1 move, 25% cheaper | **Dusun Cengkeh** (Market): +1 gold from Spices and Citrus |

The clones are SQL copies of stock rows (`text/uniques.py`, `ui/Indonesia1500_Uniques.sql`); the other donors' uniques are unhooked one
by one, and Polynesia's Moai cannot be built (it belongs to the barbarians, who build nothing, so Ternate does not get it in Unbound
either).

### Religion

The thirteen stock religions are renamed for the archipelago, with their own symbols: Siwa-Buddha, Tantrayana, Islam, Agama Tirtha,
Sunda Wiwitan, Dewata SeuwaE, Aluk To Dolo, Mulajadi na Bolon, Ranying Hatalla, Marapu, Nitu, Koreri and Tengger. Founding is left to
play. Names and the large icons are replaced; the small inline symbol in text comes from the game's font and stays.

![Religion symbols](art/preview_religions.png)

## Indonesia 1500: Unbound

The second entry plays the same map, kingdoms, city-states, uniques and art with no historical limit:

- every era to the end of the tech tree: no tech cap;
- the World Congress, tourism and archaeology;
- domination, science, culture and diplomatic victory, and **no turn limit** (no time victory);
- coal, oil (on land and offshore), aluminium and uranium over the archipelago;
- its own calendar at Standard costs: three years a turn to 1650, two to 1850, one to 1970, half a year to 2050 (turn 430) and on
  (the game repeats the last step).

Malacca (Venice) gets its Shahbandar with Optics, as in the stock game, in both scenarios. Brunei (Denmark)
does not get the Danish Ski Infantry, in either scenario. Ternate has no unique improvement: Polynesia's Moai stays
with the barbarians in both scenarios.

How the two scenarios share one database: each load screen (`ui/Indonesia1500LoadScreen.lua`, `ui/Indonesia1500UnboundLoadScreen.lua`,
written by `tools/unbound.py`) picks its own map file (`Indonesia1500.Civ5Map`, `Indonesia1500_Unbound.Civ5Map`: the same map, each
header with its own victories, options and speed), a game speed of the mod's own (`GAMESPEED_IDN1500_HISTORICAL`: Quick costs, one year
a turn as before; `GAMESPEED_IDN1500_UNBOUND`: Standard costs, the calendar above), the victories and the World Congress
option, and no turn limit. The game speed is kept in the save, and the scenario script reads it to tell the two apart.

## Map

160 x 80 hexes, 30 km per hex (`ID_HEX_KM`), from the tip of Aceh to the Bird's Head and from Patani to Rote, on an equirectangular
grid (the equator runs through the middle of the map, where a conic projection degenerates). Land, relief and bathymetry come from
NOAA ETOPO 2022 (`data/etopo_id.tif`), the climate from Koppen-Geiger: rainforest (jungle) over Sumatra, Borneo, the Peninsula,
Sulawesi, Maluku and New Guinea, open rice country on Java and Bali, savanna in Nusa Tenggara and the south of New Guinea, peat swamps
in east Sumatra and south Borneo, snow on Puncak Jaya. Fifteen rivers from Natural Earth, the Musi, Batang Hari, Kapuas, Barito,
Mahakam and Brantas among them. Islands too small for a hex that carried a city, a wonder or a spice are forced to land (Ternate,
Bacan, Banda, Ambon, Krakatau, Selayar, Buton, Sangihe, Makian).

Ten natural wonders at their real sites: Krakatau (Krakatoa), Bromo (Barringer Crater), Dieng (Old Faithful), Lake Toba (Lake Victoria),
Kelimutu (Fountain of Youth), Puncak Jaya (Mt. Kilimanjaro), Gunung Agung (Mt. Kailash), Rinjani (Sri Pada), Gunung Ledang (King
Solomon's Mines) and Kinabalu (Mt. Fuji).

Resources at their historical sources, all stock resources under their stock names: iron in Luwu and around Lake Matano, central
Sulawesi, south-east Borneo and a little elsewhere; horses in Bima, Sumbawa, Sumba, Java and south Sulawesi; spices along the pepper
coasts of Sumatra, Banten and Banjar and in Banda and Ambon; citrus on Ternate, Makian and Bacan; gold of the Minangkabau, Pahang, west
Borneo, Banjar and Gorontalo; diamonds (gems), ivory, camphor (truffles), sandalwood (incense), sappanwood (dye), cotton, sugar, salt,
pearls and whales; rice (wheat) and cattle on Java and Bali. Majapahit's donor trait still hands out the game's own Cloves, Pepper and
Nutmeg in play. Coal (14), oil (18, on land and offshore), aluminium (10) and uranium (6) come last, after the ruins, at seeded random
spots of fitting terrain at least five hexes apart and never next to a city; hidden in the historical scenario.

**Crossings.** The Sunda Shelf (the Java Sea, the Strait of Malacca, the Karimata Strait) is shallow coast. East of the Wallace line
shallow sills run along the shortest crossing between neighbouring islands (Borneo to Sulawesi, Sulawesi to Maluku, Seram to Banda,
Kai and Aru, Timor to Wetar and others), so embarked units can cross after Optics. Set `CROSSINGS = []` in the generator for the
strictly bathymetric version.

## Art

![Leader portraits](art/preview_faces.png)

![Emblems](art/preview_emblems.png)

Scenes, emblems and icons generated with FLUX.2-dev through the Together AI image API (`art/generate_art.py`), chosen variants in
`art/src/`, built with ImageMagick by `art/build_art.py` (portraits and Dawn of Man images are cut from the scenes), processed pieces
in `art/cut/`. No portraits of these rulers survive; the faces are imagined.

## Installing

Copy `mod/Indonesia 1500 (v 3)` to the Civilization V `MODS` folder, enable it in the Mods menu and start it from the scenario
button: choose Indonesia 1500 or Indonesia 1500: Unbound, a side and a difficulty.

## Files

- `gen_indonesia1500.py`: map, starts, city-states, wonders, resources, ruins, scenario header and `.modinfo`. Inputs: `data/etopo_id.tif`, Natural Earth rivers and Koppen-Geiger from `tools/fetch_data.py`.
- `text/build_text.py`, `text/ru.py`, `text/uniques.py`: EN + RU text and the database rows (city lists, city-states, colours, start year) and the SQL for the uniques and the two game speeds.
- `ui/Indonesia1500LoadScreen.lua/.xml`, `ui/Indonesia1500UnboundLoadScreen.lua/.xml`: the two scenario entries with side and difficulty choice (the Lua written by `text/build_text.py` through `tools/unbound.py`).
- `ui/Indonesia1500_Scenario.lua/.xml`: the tech cap of the historical scenario, written by `text/build_text.py` through `tools/unbound.py`.
- `art/generate_art.py`, `art/build_art.py`, `art/src/`, `art/cut/`: generated art, its build and the processed pieces.

Rebuild: `python3 tools/build.py indonesia-1500` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).
