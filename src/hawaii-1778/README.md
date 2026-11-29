# Hawaii 1778

The Hawaiian Islands on the eve of contact, as a Civilization V (Brave New World) scenario built with the Canarias 1400 pipeline.
Five chiefdoms start from a Settler and a Warrior (the Koa for Kona) in the Ancient era at their historical seats, from scratch: canoes
and crossings come with Sailing and Optics. Three lesser islands are city-states. Stock
rules, normal barbarians, Quick costs, **one turn = one year from 1778**, development capped at the Classical era (plus Guilds, for trading posts), the Paradise Found policy tree, domination
victory only (no tourism to speak of before the Renaissance, so no cultural victory; no time victory, so the game does not end at the turn limit). No iron
and no horses: the islands had neither.

The mod has two scenarios, two entries in Mods > Single Player > Scenarios: **Hawaii 1778**, the historical one described here, and
**Hawaii 1778: Unbound**, the same islands and chiefdoms with no historical limit (see [Unbound](#hawaii-1778-unbound)). In the
historical scenario the tech cap is not in the database, which the two share: `ui/Hawaii1778_Scenario.lua` refuses the Medieval and
later techs but Guilds (`GameEvents.PlayerCanEverResearch`, `PlayerCanResearch`, `GoodyHutCanResearch`) in the historical scenario only.

![Hawaii 1778 map preview](Hawaii1778_preview.png)

*Generator preview: gold squares are the starting positions, white circles the city-states, magenta squares the natural wonders,
white dots resources, light blue the coast and the sills between islands.*

## Chiefdoms

| Island | Chiefdom, leader | Donor civ | Ability as flavoured |
|---|---|---|---|
| Hawaii, Kona and Kohala | Kona, Kamehameha | Polynesia | Voyagers of the Long Canoe: cross ocean from the start, melee and gunpowder units Amphibious |
| Hawaii, Hilo, Puna and Kau | Hilo, Keoua Kuahuula | Japan | Warriors of the Lua: full strength when damaged, culture from fishing boats, faith from rainforest |
| Maui with Lanai and Kahoolawe | Maui, Kahekili | Zulu | The Tattooed King: cheap melee upkeep, faster promotions |
| Oahu | Oahu, Kahahana | Carthage | Bays of the Gathering Place: free harbour in every coastal city, gold from fishing boats |
| Kauai with Niihau | Kauai, Kamakahelei | Ethiopia | The Unconquered Island: +20% combat against bigger civilizations |
| Molokai, Lanai, Niihau | city-states | | religious, maritime, maritime |

The Big Island is split as it was in 1782: Kamehameha's west against his cousin Keoua's east. Kamakahelei was the ruling chiefess
of Kauai when Cook anchored at Waimea in January 1778. City lists use the ahupuaa and districts of each island.

The abilities are the donors' own, with the parts that do not fit the islands replaced (the same in both scenarios, `text/uniques.py`):

- **Kona**: Polynesia's combat bonus near Moai goes with the Moai (see below); instead melee and gunpowder units have the Amphibious
  promotion, no penalty for attacking from the sea or across a river: the landings of Kamehameha's war canoes at Kepaniwai and Nuuanu.
  Ocean embarking and +1 sight for embarked units stay.
- **Hilo**: Japan's +2 culture from Atolls (there are none in the islands) becomes +1 faith from unimproved Jungle, the rainforest of
  Puna and Hilo under Kilauea; +1 culture from Fishing Boats stays.
- **Oahu**: Carthage's crossing of mountains after a Great General (Hannibal's Alps) is switched off; Oahu gets +1 gold from Fishing
  Boats instead, next to the free harbours.

The AI personalities are the donor leaders', with two changes: Kamehameha, the conqueror of the islands, gets offence 7 (stock 4)
and military training 6 (5); Kahahana on Dido gets offence 5 (7) and defence 7 (5), a king who held his island rather than raided.

### Unique units and buildings

![Unit and building icons](art/preview_uniques.png)

| Chiefdom | Unit | Building |
|---|---|---|
| Kona | **Koa**: the Polynesian Maori Warrior under its Hawaiian name and icon; its free promotion is the Haa War Dance (the haa is the Hawaiian war dance) | **Heiau** (Shrine): land units trained in the city start with 10 XP |
| Hilo | **Olohe** (Swordsman): 13 strength, needs no iron | **Puuhonua** (Shrine): +1 happiness |
| Maui | **Pololu** (Spearman): 12 strength, Shock I (+15% in open terrain) | **Halau**: the Zulu Ikanda under its Hawaiian name |
| Oahu | **Peleleu**: the Carthaginian Quinquereme as the war canoe, with its own icon | **Loko Ia** (Lighthouse): no maintenance, +1 food from Fish |
| Kauai | **Maa Slinger** (Archer): 30 production, withdraws from melee | **Loi Kalo** (Granary): +3 food, +1 food from Sugar |

The Olohe, Pololu, Maa, Heiau, Puuhonua, Loko Ia and Loi Kalo are SQL clones of stock rows (`text/uniques.py`, `ui/Hawaii1778_Uniques.sql`); the
other three are the donors' own uniques renamed. The unique units of Japan, the Zulus and Ethiopia, Ethiopia's Stele and Carthage's Forest
Elephant are unhooked, and Polynesia's Moai belongs to the barbarians, who build nothing: no Rapa Nui heads on the Kona coast and no
elephant on Oahu, in either scenario. Since there is no iron on the map, the Olohe is the only Swordsman anyone can build. Kona and Hilo both replace the Shrine (Pottery,
within the historical cap): the Heiau is the war god's temple of Puukohola, the Puuhonua the place of refuge.

### Religion

The thirteen stock religions are the cults of the Hawaiian gods, with their own symbols: Kane, Ku, Lono, Kanaloa, Pele, Hina, Laka,
Haumea, Papa, Kamapuaa, Kukailimoku, Kuula, Kamohoalii (thirteen with the two Reformation religions). Names and the large icons are replaced; the small inline symbol in text comes from the game's
font and stays.

![Religion symbols](art/preview_religions.png)

## Social policies

In the historical scenario the nine stock policy branches give way to the three of Firaxis' Paradise Found scenario, with the same
effects and icons (`tools/paradise_policies.py`), under their Hawaiian names, plus a faith and a trade branch made from the stock Piety
and Commerce policies; the three ideologies are unreachable. Both sets are in the database and the scenario script closes the other
one (`GameEvents.PlayerCanAdoptPolicyBranch`, which the AI and free policies go through too): the historical scenario plays with these
five branches, Unbound with the nine stock ones and the ideologies. The stock policy screen expects the nine stock branches, so the mod
carries its own (`ui/SocialPolicyPopup.lua/.xml`, built from the game's file by `tools/build_policy_screen.py`) with both sets of boxes,
the Paradise Found panels from the Polynesia DLC over the stock ones; it shows the set of the running scenario. The Hanging Gardens, the
Pyramids and the Statue of Zeus need Ceremony, The Arts and Honor in the historical scenario and Tradition, Liberty and Honor in Unbound
(`GameEvents.PlayerCanConstruct`).

| Branch | Policies |
|---|---|
| **Ceremony** (−33% unhappiness from population in the capital) | Kapu: policies 10% cheaper. Hookupu: gold gifts to city-states give 25% more influence. Heenalu: +1 happiness per city. Awa: +10 happiness. Luau: +2 happiness per luxury type. |
| **The Arts** (+2 culture from Monuments and Temples) | Hula: golden ages need 25% less happiness. Oli: +100% science from Libraries and Observatories. Kapa: +2 culture per city. Pohaku: +3 culture in the capital. Noeau: half of the excess happiness becomes culture. |
| **Honor** (+15 XP for new land units) | Poi: +1 movement embarked. Alii: Great Generals appear twice as fast. Mana: Great People appear twice as fast. Kahuna Healing: melee units get Medic. Haa: triple culture from kills. |

Pohaku is the one change to Paradise Found: its Stone Carving (+1 culture from each improvement that already yields culture) would have
nothing to work on without the Moai, so it gives +3 culture in the capital instead, as in Canarias 1400.

## Hawaii 1778: Unbound

The second entry plays the same map, chiefdoms, uniques and art with no historical limit:

- every era to the end of the tech tree: no tech cap;
- the nine stock policy branches and the three ideologies instead of the Paradise Found branches;
- religions (the Hawaiian gods), tourism and archaeology, the World Congress;
- domination, science, culture and diplomatic victory, and **no turn limit** (no time victory);
- coal, oil (on land and offshore), aluminium and uranium for every chiefdom, a little on the islands of the city-states;
- its own calendar at Standard costs: one year a turn to 1928, then half a year, to 2050 (turn 394) and on (the game repeats the
  last step);
- iron and horses, in the Unbound map file only: two of each for Kona and Hilo, one for Maui, Oahu and Kauai, a horse on Molokai and
  iron on Lanai (15 in all, placed like the late resources); the historical map has none.

What stays: the mounted units of the Ancient to Medieval eras and the Stable still need Astronomy; the Lancer and the Cavalry keep
their own techs. Maui (Zulu) does not get the Impi and Oahu (Carthage) not the Forest Elephant, in either scenario.

How the two scenarios share one database: each load screen (`ui/Hawaii1778LoadScreen.lua`, `ui/Hawaii1778UnboundLoadScreen.lua`,
written by `tools/unbound.py`) picks its own map file (`Hawaii1778.Civ5Map`, `Hawaii1778_Unbound.Civ5Map`: the same map, each header
with its own victories, options and speed), a game speed of the mod's own (`GAMESPEED_HI1778_HISTORICAL`: Quick costs, one year a turn
as before; `GAMESPEED_HI1778_UNBOUND`: Standard costs, the calendar above), the victories and the World Congress
option, and no turn limit. The game speed is kept in the save, and the scenario script and the policy screen read it to tell the two apart.

## Map

148 x 114 hexes, 4 km per hex (`HI_HEX_KM`), real geography from the NOAA ETOPO 2022 relief model at 15 arc-seconds. Island sizes in
hexes: Hawaii 747, Maui 135, Oahu 116, Kauai 107, Molokai 52, Lanai 28, Niihau 13, Kahoolawe 7. The climate follows the trade winds:
rainforest (jungle) on the windward lowlands, koa and ohia forest on the uplands, dry plains and desert on the leeward coasts of Kona,
Kihei and Ewa, the lava fields of Kau and Puna as desert, tundra above 2600 m and snow on Mauna Kea and Mauna Loa.

One natural wonder per island, two on the Big Island: Mauna Kea (Mt. Kilimanjaro), Kilauea (Krakatoa), Haleakala (Barringer Crater),
Leahi (Rock of Gibraltar), Waimea Canyon (Grand Mesa), Kalaupapa (Mt. Kailash), Keahiakawelo (Uluru).

Resources are placed by the generator: taro and breadfruit (Bananas), sweet potato (Wheat), pigs and fowl (Deer), stone, fish, whales,
pearls and crabs; sandalwood (Incense), salt, olena (Dye) and sugarcane as luxuries. Ancient ruins are placed by the generator.
Coal, oil (on land and offshore), aluminium and uranium come last, after the ruins, at seeded random spots of fitting terrain: one or
two of each for every chiefdom (the Big Island halved between Kona and Hilo), a few on the islands of the city-states (34 in all),
hidden in the historical scenario.

**Crossings.** Shallow sills (coast tiles) run along the shortest crossing between every pair of neighbouring islands, including the
long Kauai channel, so embarked units and canoes can cross once Optics is known; the real channels are deep ocean, which would need the
Astronomy, out of reach in the historical scenario. Set `CROSSINGS = []` in the generator for the strictly bathymetric version.

## Art

![Leader portraits](art/preview_faces.png)

![Emblems](art/preview_emblems.png)

Scenes, emblems and icons generated with FLUX.2-dev through the Together AI image API (`art/generate_art.py`), chosen variants in
`art/src/`, built with ImageMagick by `art/build_art.py` (portraits and Dawn of Man images are cut from the scenes), processed pieces
in `art/cut/`.

## Installing

Copy `mod/Hawaii 1778 (v 2)` to the Civilization V `MODS` folder, enable it in the Mods menu and start it from the scenario
button: choose Hawaii 1778 or Hawaii 1778: Unbound, a chiefdom and a difficulty.

## Files

- `gen_hawaii1778.py`: map, starts, city-states, wonders, resources, ruins, scenario header and `.modinfo`. Input: `data/etopo_hi.tif` from `tools/fetch_data.py`.
- `text/build_text.py`, `text/ru.py`, `text/uniques.py`: EN + RU text and the database rows (city lists, city-states, colours, start year), the SQL for the uniques, the two game speeds and the policy tree (`ui/Hawaii1778_Policies.sql`) and the policy screen (`ui/SocialPolicyPopup.lua/.xml`).
- `ui/Hawaii1778LoadScreen.lua/.xml`, `ui/Hawaii1778UnboundLoadScreen.lua/.xml`: the two scenario entries with chiefdom and difficulty choice (the Lua written by `text/build_text.py` through `tools/unbound.py`).
- `ui/Hawaii1778_Scenario.lua/.xml`: the limits of the historical scenario (tech cap, policy sets, the wonders of the branches), written by `text/build_text.py` through `tools/unbound.py`.
- `art/generate_art.py`, `art/build_art.py`, `art/src/`, `art/cut/`: generated art, its build and the processed pieces.

Rebuild: `python3 tools/build.py hawaii-1778` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).
