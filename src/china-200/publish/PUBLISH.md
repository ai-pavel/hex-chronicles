# Publishing China 200

Everything a release needs, in order. The texts at the bottom are ready to paste. The route is the Russia 1918 one
(`src/russia-1918/publish/PUBLISH.md`).

## 1. Build and check

```
python3 tools/build.py china-200 --screens   # all of the below in one go, log in dist/logs/china-200.log
```

or step by step:

```
python3 src/china-200/art/build_art.py pick         # only if the chosen variants changed: art/gen -> art/src
python3 src/china-200/art/build_art.py              # the 40 DDS textures into art/out and the pieces into art/tmp and art/cut
python3 src/china-200/text/build_text.py            # only if the text, events or uniques changed
python3 src/china-200/gen_china200.py               # needs data/ and data/xml from an INSTALLED game (see the root README)
python3 tools/city_spacing.py --check src/china-200 # no two cities closer than 4 hexes
python3 tools/pack_civ5mod.py src/china-200         # checks every MD5, writes dist/China 200 (v 3).civ5mod (59 files, 14.5 MB unpacked)
python3 src/china-200/publish/make_screens.py       # cover.jpg (1024x1024) and the ten 1920x1080 page images in publish/screens/
```

The generator reads `TECH_ERAS.json`, `WORLD_WONDERS.txt` and `LEADER_DIALOG_KEYS.txt` from `data/xml` and `etopo_cn.tif` from `data/`;
regenerate the map only with the game installed, and check that `git status` shows no change in the map afterwards. For a text-only
release, run `build_text.py` and the generator (it copies `ui/` into `mod/` and refreshes the MD5s in the modinfo).

## 2. Versioning

- The mod id `7c1f4e92-0200-4b6d-9a35-2e8d61c0f4a7` in `gen_china200.py` and `ui/China200LoadScreen.lua` never changes. Each release
  bumps `version="N"` in the modinfo template and the `OUT_DIR` folder name `China 200 (v N)`.
- Tag the release commit: `git tag china-200-v1`.

## 3. Steam Workshop (the main channel)

Uploads go only through ModBuddy, part of the free *Sid Meier's Civilization V SDK* (Steam, Library, Tools), Windows only;
a Parallels VM on the Mac works. ModBuddy is needed only as the uploader: the Workshop item is the `.civ5mod` package itself.

1. Copy `dist/China 200 (v 3).civ5mod`, `publish/cover.jpg` and `publish/screens/` to the Windows side.
2. ModBuddy, Tools, *Publish to Steam Workshop*, *Upload new mod*, pick the `.civ5mod`.
3. Title `China 200`, preview image `cover.jpg`, the description below, tags *Scenario*, *Map*, *Civilizations*, *Leaders*,
   visibility *Public*.
4. On the new item's page, *Add/edit images & videos*, upload the ten cards from `publish/screens/` in their numbered order (the
   map first), then two or three real in-game screenshots: the load screen, an event popup, the fleets on the Yangtze.
5. Later versions: the same wizard, *Update mod*, with the new package; Steam keeps the item id.

## 4. Outside Steam

- Install instructions for players of the `.civ5mod`: drop it into the `MODS` folder; the game unpacks it when the Mods menu opens.
- **CivFanatics** (forums.civfanatics.com/resources, category *Civ5 - Modpacks*, scenario tag): same file, the cover, the ten
  cards, in-game screenshots, the description. Post a thread in the Civ5 Creation & Customization forum linking the resource.

## 5. Rights to state

- Scripts and data files in this repository: MIT (`LICENSE`). Map data: Natural Earth and NOAA ETOPO 2022 (public domain),
  Koppen-Geiger climate classes (Kottek et al. 2006, free for use with attribution).
- Leader scenes: AI paintings (FLUX.2-dev) after public-domain portraits from Wikimedia Commons (the Sancai Tuhui and Qing
  editions of the Sanguo yanyi), and one generated from a text prompt (Zhang Lu); unit and building icons generated with FLUX.2-dev.
  Sources and licences in `CREDITS.txt` inside the mod. The AI images are not covered by the MIT licence. The leaders are historical
  figures; the dialogue lines are invented and the description says so.
- Unit, building and UI art: Firaxis / 2K, as for every Civ5 mod; the mod ships no Firaxis files.

## Description (Steam Workshop and CivFanatics; Steam renders the BBCode)

```
[h1]China 200[/h1]
The Three Kingdoms from the eve of Guandu: China in Jian'an 5 (200 AD), one turn = one year. Seven sides and three city-states on a 64 x 68 map from Longxi and Chengdu to the Yellow Sea and from Dai and Ji to Guiyang, with the Yangtze navigable, the commandery seats of the Han, and 80 dated events from Guandu to 280 that arrive in their historical year whoever is playing.

[b]The sides[/b]
The Han Court of Cao Cao, who holds Emperor Xian at Xu, against Yuan Shao's Hebei, the four provinces of the north, across the Yellow River at Guandu. Sun Quan's Jiangdong on the lower Yangtze (Sun Ce dies on the first turn), Liu Biao's Jing on the Han and the middle Yangtze, Liu Zhang's Yi in the Sichuan basin, Ma Teng's Xiliang in the north-west and Zhang Lu's Hanzhong, the state of the Five Pecks of Rice church. Liu Bei is not a side: he serves Jing and then Yi as a Great General, and Yi carries his Shu-Han. City-states: the Southern Xiongnu, Han Sui and Song Jian. Barbarians: the Shanyue, the Black Mountain bands, the Xianbei, the Wuling Man and others.

[b]The Imperial Court[/b]
Xu holds the Emperor. The Imperial Court gives culture, gold and defence to whoever holds the city, and the events done in the Emperor's name, from the Chancellorship of 208 to the abdication of 220, go to its holder.

[b]Unique units and buildings[/b]
Every side builds its own: the Tiger and Leopard Cavalry and the Tuntian Colony, the Xiandeng Crossbowmen and the Fortified Manor, the Mengchong and the Jiangdong Shipyard, the Louchuan tower ship and the Xiangyang Academy, the Dongzhou Soldiers and the Dujiangyan Channels, the Xiliang Cavalry and the Horse Pasture, the Ghost Soldiers and the Charity Lodge.

[b]The map[/b]
About 30 km per hex, built from Natural Earth and NOAA ETOPO relief with the Koppen climate. The Yangtze up to Chongqing and Yibin, the Han up to Xiangyang, the Xiang up to Changsha and the Gan up to Nanchang are water one hex wide, joined to the sea: war boats reach Jiangling, Xiakou and Chaisang, and an army crosses the Yangtze by embarking. The Yellow River runs in its Eastern Han bed. The Qinling and the Taihang are walls of mountains with the old roads open through them: the Baoxie and Chencang roads, Jiange, the Wu Pass, and the Han roads join the commandery seats. 72 cities with populations from the 140 AD census, scaled for the wars of the 190s.

[b]The rules[/b]
All Ancient and Classical techs, research off: spearmen, swordsmen, crossbowmen, cavalry, trebuchets and river war boats. No Settlers, no Archaeologists, no Great Scientists. No world wonders, no religion, no happiness, no leagues. The top panel shows the Han reign year. Domination victory only, no turn limit.

[b]The events[/b]
Baima, Wuchao and Guandu, the death of Sun Ce, Zhao Wei's rebellion, Liu Bei at Xinye, the fall of Ye, White Wolf Mountain, the three visits, Huang Zu, Changban, Red Cliffs, Jiangling, Tong Pass, Liu Bei in Yi, Ruxu, Chengdu, Xiaoyao Ford, Zhang Lu's surrender, Mount Dingjun, the flood at Fan, Lü Meng in white, the deaths of Cao Cao and Liu Bei, the end of the Han and the three emperors, Yiling, the southern campaign, the Northern Expeditions, Wuzhang, Xiangping, the Gaoping tombs, Hefei New City and Jin; no event announces a side's fall, the map decides it. Dates and outcomes follow the Sanguozhi and the Zizhi tongjian, not the novel; event texts are neutral and factual. No event gives or takes a city.

[b]Requirements[/b]
Civilization V with Gods & Kings and Brave New World. Windows and Mac. Single player. English and Russian text. Start the scenario from Mods -> Single Player -> Scenarios. Enable this mod alone.

[b]Known limits and simplifications[/b]
At 30 km per hex some commandery seats are represented by a neighbouring town, and Ma Teng's base Huaili, next to Chang'an, by Mei. Liu Bei serves as a Great General rather than a side. The modern coast and lakes are used. No multiplayer. The AI plays with the stock logic.

Leader scenes: AI repaintings of public-domain portraits from Wikimedia Commons (Sancai Tuhui, Qing editions of the Sanguo yanyi); unit and building icons AI-generated. The leaders are historical figures, their dialogue is invented. Map data: Natural Earth, NOAA ETOPO 2022, Koppen-Geiger. Unit and building art: Firaxis.

[b]Changelog[/b]

v3 (2026-11-29): the donor abilities say what they do. Jiangdong has no extra spy (there are no spies in the Classical era), and its text now names the +2 movement for embarked land units as well as for ships; Jing gets +50% culture from friendly city-states, the only part of its bonus that can arrive (there are no maritime or religious city-states). The Inca Terrace Farm, which Yi can build on the hills of Sichuan, is now the Terraced Fields of Shu with its own text. Cao Cao plays for war as the aggressor of 200 (offence 8, military training 7, war bias 6), Sun Quan is more offensive and Liu Zhang more defensive. Saved games of v2 do not carry over.

v2 (2026-11-28): the map is cropped to the theatre of the war (64 x 68 hexes of about 30 km): Buwei, Qiongdu, Korea and the city-states of Liaodong, the Wuhuan, the Qiang, Hexi, Nanzhong and Jiaozhou are gone, and the events that used them are reworked; roads run along the ten historical passes and between the commandery seats; cities stand at least four hexes apart (a few key towns move a hex); no event announces a side's surrender or fall any more (Liu Cong, Zhang Lu, Shu, Wu): the map decides. 80 dated events. Saved games of v1 do not carry over.

v1 (2026-11-28): first release. Seven sides and nine city-states with their own unique units and buildings, the Imperial Court, navigable rivers, 84 dated events from 200 to 280.
```
