# Indonesia 1500

The archipelago and the Malay Peninsula in 1500, a decade before the first European ships, as a Civilization V (Brave New World)
scenario built with the Canarias 1400 and Hawaii 1778 pipeline. A sandbox: no scripted events and no Europeans. Eight kingdoms and
sultanates start in the **Medieval era with their cities already founded**; eighteen more polities are city-states. Stock rules and
stock social policies, normal barbarians, **one turn = one year from 1500**, development capped at the end of the Medieval era plus
Astronomy (ocean crossing, the jong) and Gunpowder, domination victory only (no time victory, so the game does not end at the turn limit).

![Indonesia 1500 map preview](Indonesia1500_preview.png)

*Generator preview: gold squares are the capitals of the eight majors, white circles the city-states, magenta squares the natural
wonders, white dots resources, light blue the coast and the sills between islands.*

## Sides

| Island and region | Side, leader | Donor civ | Ability as flavoured |
|---|---|---|---|
| East Java (Daha, Tuban) | Majapahit, Ranawijaya | Indonesia | Nusantara: the donor's Spice Islanders unchanged (the first three cities on other islands get two unique luxuries each and cannot be razed) |
| Central Java, north coast (Demak, Cirebon) | Demak, Raden Patah | Arabia | The Nine Saints: trade routes spread the religion with double pressure, caravans +50% range |
| West Java (Pakuan, Banten) | Sunda, Sri Baduga Maharaja | Inca | Tatar Parahyangan: units ignore hills, cheap improvements in the uplands |
| Malay Peninsula and the Strait (Malacca) | Malacca, Mahmud Shah | Venice | Bandar of the Winds: double trade routes, cannot found or annex cities (conquests become puppets), the Shahbandar can buy a city-state |
| Northern tip of Sumatra (Banda Aceh) | Aceh, Ali Mughayat Syah | Ottomans | Lords of the Northern Gate: melee ships may capture the ships they defeat, cheap naval upkeep |
| North-west Borneo (Brunei) | Brunei, Bolkiah | Denmark | The Fleets of Nakhoda Ragam: embarked units move faster and land cheaply, free pillage |
| South Sulawesi, Gulf of Bone (Malangke) | Luwu, Dewaraja | Russia | Land of Iron: double iron and horses, production from strategic resources |
| North Maluku (Ternate, the Halmahera coast) | Ternate, Bayan Sirrullah | Polynesia | Lord of the Four Mountains: embark and cross ocean from the start |

Each major starts with its cities (population 3 to 8), a Worker, a Spearman, a Composite Bowman, a Trireme and, except Malacca (Venice
cannot found cities), a Settler. All Ancient and Classical technologies are known.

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
| Sunda | **Pasukan Kujang** (Pikeman): 17 strength, Cover I | **Parit** (Walls): +8 defence and +75 HP |
| Malacca | **Penjajap** and **Shahbandar**: Venice's Great Galleass and Merchant of Venice renamed | **Gudang** (Market): +2 gold |
| Aceh | **Gajah Perang** (Knight): a war elephant, 25 strength, slower | **Kuta** (Castle): +1 culture |
| Brunei | **Pahlawan**: Denmark's Berserker renamed | **Kampong Ayer** (Lighthouse): no maintenance, +1 production on sea tiles |
| Luwu | **To Warani** (Longswordsman): 22 strength, Shock I | **Panre Bessi** (Forge): +2 production from Iron |
| Ternate | **Kora-kora** (Galleass): +1 move, 25% cheaper | **Dusun Cengkeh** (Market): +1 gold from Spices and Citrus |

The clones are SQL copies of stock rows (`text/uniques.py`, `ui/Indonesia1500_Uniques.sql`); the other donors' uniques are unhooked one
by one, and Polynesia's Moai cannot be built.

### Religion

The thirteen stock religions are renamed for the archipelago, with their own symbols: Siwa-Buddha, Tantrayana, Islam, Agama Tirtha,
Sunda Wiwitan, Dewata SeuwaE, Aluk To Dolo, Mulajadi na Bolon, Ranying Hatalla, Marapu, Nitu, Koreri and Tengger. Founding is left to
play. Names and the large icons are replaced; the small inline symbol in text comes from the game's font and stays.

![Religion symbols](art/preview_religions.png)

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
Nutmeg in play.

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

Copy `mod/Indonesia 1500 (v 2)` to the Civilization V `MODS` folder, enable it in the Mods menu and start it from the scenario
button: choose a side and a difficulty.

## Files

- `gen_indonesia1500.py`: map, cities, city-states, wonders, resources, ruins, scenario header and `.modinfo`. Inputs: `data/etopo_id.tif`, Natural Earth rivers and Koppen-Geiger from `tools/fetch_data.py`.
- `text/build_text.py`, `text/ru.py`, `text/uniques.py`: EN + RU text and the database rows (city lists, city-states, colours, calendar, tech cap) and the SQL for the uniques.
- `ui/Indonesia1500LoadScreen.lua/.xml`: scenario entry with side and difficulty choice.
- `art/generate_art.py`, `art/build_art.py`, `art/src/`, `art/cut/`: generated art, its build and the processed pieces.

Rebuild: `python3 tools/build.py indonesia-1500` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).
