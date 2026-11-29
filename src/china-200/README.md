# China 200

![Map preview](China200_preview.png)

*Generator preview: the Han Court blue, Hebei yellow, Jiangdong red, Jing purple, Yi green, Xiliang white, Hanzhong slate, the city-states
grey; bright blue the navigable rivers; black triangles barbarians, squares the forts at the passes; white dots cities, magenta dots
capitals, brown lines roads.*

China in **Jian'an 5 (200 AD)**, on the eve of Guandu, **one turn = one year**, Quick speed, on a 64 x 68 hex map (about 30 km per hex)
from Longxi and Chengdu to the Yellow Sea and from Dai and Ji to Guiyang: the frame stands two or three hexes beyond the outermost towns of the
seven sides, and in the east takes in the Bohai, Shandong and the Yellow Sea and stops at the mouth of the Yalu, west of Korea. Liaodong, the
Wuhuan of Liaoxi, the Hexi corridor, Nanzhong and Jiaozhou lie off the map. Domination victory only, no turn limit; dated events run from
Guandu to 280; no event ends a side: the map decides who falls.

## Sides

| Side | Donor civ | Why | Capital | At start |
|---|---|---|---|---|
| Han Court (Cao Cao) | China | Great Generals 50% faster and stronger: Cao Cao wrote the oldest surviving commentary on Sunzi | Xu | Xu with Emperor Xian, the Central Plain, Yan, Xu and Yu provinces, Huainan, Nanyang, Luoyang and Guanzhong; Cao Cao's army at Guandu, Zhong Yao at Chang'an, Zhang Xiu at Wan, Zang Ba in Langya |
| Hebei (Yuan Shao) | Greece | city-state influence lasts: four generations of the Three Excellencies and their clients, the Wuhuan chiefs he named | Ye | the four northern provinces, Ji, Qing (Yuan Tan), You (Yuan Xi) and Bing (Gao Gan); the main army at Liyang on the north bank of the Yellow River |
| Jiangdong (Sun Quan) | England | +2 movement for ships and embarked armies: the Yangtze fleets | Wu | Wu, Kuaiji, Danyang, Yuzhang and Lujiang; the fleet at Chaisang; Sun Ce, who dies on the first turn, at Dantu |
| Jing (Liu Biao) | Siam | +50% culture from friendly city-states: the refuge of the north's scholars | Xiangyang | Jing province, the Han and the middle Yangtze, Huang Zu's fleet at Xiakou, the army besieging rebel Changsha |
| Yi (Liu Zhang) | Inca | hills cost nothing to enter: the basin ringed by mountains and its plank roads | Chengdu | the Sichuan basin and the Three Gorges |
| Xiliang (Ma Teng) | Mongolia | +1 movement for mounted units: the Liang cavalry and their Qiang allies | Mei | western Guanzhong, Jicheng (Hanyang), Anding and Wudu |
| Hanzhong (Zhang Lu) | Ethiopia | +20% against sides with more cities: a mountain valley state | Nanzheng | the Hanzhong valley with Xicheng and Shangyong, Yangping Pass |

The sides keep the names of 200; Wei, Shu-Han, Wu and Jin appear in the events as they are proclaimed. Liu Bei is not a side: he serves
Jing as a Great General from 201 (Xinye), goes to Yi in 211 and from 212 the side of Yi stands for his conquest of Shu and for Shu-Han, with
Liu Zhang staying its leader, as Cao Cao stays the Han Court's after 220 and Yuan Shao Hebei's after 202. The Han Court carries Wei and Jin,
Jiangdong Wu, and Jing the Jing of Liu Qi, Liu Bei and Guan Yu from 208 to 219.

City-states: the Southern Xiongnu (Huchuquan; Pingyang), Han Sui (Jincheng) and Song Jian (Fuhan). Han Sui is Ma Teng's ally and joins his
war at Tong Pass; the Xiongnu lean to Yuan Shao. Barbarians: the Shanyue of Danyang, Kuaiji and Jian'an, the Black Mountain bands of the
Taihang, the Xianbei beyond Dai and Yanmen, the Wuling Man, the Yi of Zhuti south of Bodao, the Di and Qiang of Wudu and Longxi, the Yellow
Turbans of Runan and Qing, and Zhang Xian's rebels at Changsha; the Nanzhong rising of 223 appears as rebels by Bodao.

The abilities are the donors' own, with their dead parts out of the texts and the database (`RULES` in `text/uniques.py`): England loses
its extra spy (no spies in the Classical era), and Jiangdong's text names the +2 movement for embarked land units, which matters on a
Yangtze crossed by embarking; Siam's +50% covers food, culture and faith from friendly city-states, but with no maritime or religious
city-state only Song Jian's culture can arrive, so the text says culture. The AI personalities are the donor leaders', with three changes:
Cao Cao (Wu Zetian) gets offence 8 (stock 5), military training 7 (4) and war bias 6 (4), the aggressor of 200; Sun Quan (Elizabeth)
offence 6 (3), for the campaigns against Huang Zu; Liu Zhang (Pachacuti) offence 4 (6), defence 7 (5) and war bias 3 (5), a passive
ruler behind his passes.

Unique units and buildings (`text/uniques.py`, cloned from the stock rows by `ui/China200_Uniques.sql`; the donors' own uniques, the
Mongol Khan among them, are unhooked; the event units stay the stock types the events name):

| Side | Unit | Building |
|---|---|---|
| Han Court | Tiger and Leopard Cavalry (Horseman, 14 strength, Shock I, 85 production) | Tuntian Colony (Granary, +1 production) |
| Hebei | Xiandeng Crossbowmen (Composite Bowman, 12 ranged strength, Cover I) | Fortified Manor (Barracks, +3 defence, no maintenance) |
| Jiangdong | Mengchong (Trireme, 13 strength, 50 production) | Jiangdong Shipyard (Lighthouse, +15 XP for ships) |
| Jing | Louchuan (Trireme, 15 strength, 3 moves) | Xiangyang Academy (Library, +2 culture) |
| Yi | Dongzhou Soldiers (Swordsman, 60 production) | Dujiangyan Channels (Water Mill, +3 food) |
| Xiliang | Xiliang Cavalry (Horseman, 15 strength, 90 production) | Horse Pasture (Stable, 80 production, no maintenance) |
| Hanzhong | Ghost Soldiers (Spearman, Drill I, 50 production) | Charity Lodge (Monument, +1 food, no maintenance) |

Of the donors' unique improvements only the Inca Terrace Farm can be built (Construction is known), and it stays with Yi as the
**Terraced Fields of Shu**: the banked fields of the red hills around the Sichuan basin, with their own name, help and civilopedia text in
English and Russian (`TERRACE` in `text/uniques.py`). It keeps the stock rules (hills only, no fresh water needed, +1 food and +1 more for
each adjacent mountain) and the stock stepped-terrace model.

**The Imperial Court** stands in Xu: +4 culture, +4 gold, +5 defence, +50 hit points and +25% Great General points. Nobody can build it; it
passes to whoever takes Xu, and the events done in the Emperor's name go to its holder: the Chancellorship of 208 (a free policy), the Duke of
Wei (a Golden Age), the King of Wei (a free policy) and the abdication of 220, which gives a Golden Age and ends the court.

Relations in 200, all set in the map: the Han Court and Hebei at war; Jiangdong and Jing at war over Huang Zu; Yi and Hanzhong at war;
Hebei and Jing are friends with open borders; the other pairs are at peace. Nothing is locked: every side may declare war on any other or
make peace at any time. Events declare the historical wars and alliances: Jiangdong and Jing allied from Red Cliffs to 219, Yi and
Jiangdong at war from 221 and allied from 223, Hanzhong allied with the Han Court after Zhang Lu's surrender in 215.

## Rules

- All Ancient and Classical techs (Bronze Working, Iron Working, Horseback Riding, Mathematics, Construction, Engineering, Optics and the rest);
  research is off. Units: Spearmen, Swordsmen, Composite Bowmen (the Han crossbowmen), Horsemen, Catapults (traction trebuchets), Triremes
  (river war boats), Great Generals.
- Nobody builds Settlers or Archaeologists, and no Great Scientists are born (`tools/scenario_rules.py`); a tech that arrives anyway is taken back.
- No world wonders, no religion, no happiness, no leagues, policy saving on; ordinary (not raging) barbarians. City and unit art Asian for every
  side and city-state. The top panel shows "Jian'an 5 (200)" and so on until 219, then the year alone (Wei, Shu-Han and Wu kept different
  reign names); the engine calendar is parked.
- The Yangtze from the sea up to Jiangzhou (Chongqing) and on to Bodao (Yibin), where the Min comes in, the Han up to Xiangyang, the Xiang
  through Dongting up to Linxiang (Changsha) and the Gan through Poyang up to Nanchang are burnt into the map as water one hex wide (101 hexes),
  joined to the sea. Each channel follows the hexes its Natural Earth river line crosses. River towns stand on their own bank; an army
  crosses the Yangtze by embarking. The Yellow River, the Wei, the Huai and the rest are ordinary rivers: the Yellow River was a barrier with
  fords, not a fleet route. Below Mengjin it follows its Eastern Han course (after Wang Jing's works of 69-70 AD), north of Puyang, between
  Baima and Liyang and past Pingyuan to the sea near Qiansheng, drawn from waypoints; the Natural Earth line of the modern river is cut there.
  The Huai is not a channel: its lower course and mouth of 200 differ from the modern line, shaped by the Yellow River after 1194.
- Lakes: Dongting, Poyang, Tai and Chao, as Natural Earth draws them (Dongting was then part of
  the larger Yunmeng marshes, and the Pengli marsh lay north of today's Poyang). Hongze, Gaoyou, Weishan and Dongping, which formed after 1194,
  and the reservoirs are left out. Marshes stand for Yunmeng, Pengli, the Daye marsh of Shanyang and the lakes of central Hebei.
- The Qinling, the Daba and the Taihang are walls of mountains at this scale; the roads the wars of the period ran on stay open as hills: the
  Baoxie, Chencang and Ziwu roads, the Jinniu road over Jiange, the Mici road, the Wu Pass, the Hu and Jingxing passes and the road along the
  Three Gorges. The generator asserts that Hanzhong reaches the Wei valley and Shu, and Ye the plateau of Shanxi, over land that is not
  mountain, and digs a hill pass to any city walled in by mountains. Roads run along these ten passes and between neighbouring
  commandery seats: the Han imperial roads from Luoyang and Chang'an, the plank roads of Shu, the roads of the Central Plain, Jing and Yang;
  a navigable river is crossed by boat, so no road spans it. Forts stand at Guandu, Hulao, Tong Pass, Yangping Pass, Jiange and Ruxu.
- 72 cities from a list of 78 commandery seats and event towns (75 for the seven sides, 3 for the city-states): no two cities closer than four
  hexes (120 km), whatever their sides (three free hexes between any two). A town that breaks the rule merges its population into the
  nearest kept city of its side: Huai into Luoyang, Chen into Runan, Dongpingling into Linzi, Lunu into Yuanshi, Tuyin into Feiru, Yin into
  Kuaiji. A capital or event town that would merge moves one or two hexes instead, to the nearest hex that keeps the rule: Jincheng a hex
  north-east, Pingyuan and Chang'an a hex south-east, Hefei a hex east, Yiling a hex north-west. The generator
  asserts the rule on the final city plots and that no event town is merged away.
- Populations: the 140 AD census of each commandery from the Treatise on Commanderies of the Hou Hanshu (Sima Biao's Xu Han zhi), scaled for the
  wars of the 190s: about a tenth for the ravaged Central Plain (Luoyang, Nanyang, Runan, Chen, Yingchuan), a quarter to two fifths for Yan, Xu,
  Guanzhong, Qing and Ji, two fifths to four fifths for the south and Yi, which had taken in refugees, and the full figure or more on the thinly
  registered frontier. No city starts above population 12.
- Land more than four hexes from a town belongs to nobody: the edge of the Tibetan plateau, the Ordos, the hills of Zangke south of Bodao.
- Yearly events (see `ui/China200_Events.lua`): 80 dated and 7 recurring levies, 69 of them up to Zhuge Liang's death in 234. An event of the
  winter months (the 10th to 12th lunar months) arrives at the start of the next year's turn. Units spawn in the first named city the side holds,
  otherwise in its city nearest the named one, otherwise in its capital; ships only in a coastal city. A few events need a city in given hands
  (Hefei, Ye, Xu for Wuchao, Changsha, Moling) and lapse otherwise. No event gives or takes a city: where history changed a city's master
  (the loan of Jing, Chengdu in 214), the event moves units and changes wars. No event announces a side's surrender or fall (Liu Cong's
  Jing in 208, Zhang Lu in 215, Shu in 263, Wu in 280): those are decided on the map.
  Event texts are neutral and say what the event changes in the game.

## Files

- `gen_china200.py`: map, scenario and mod wrapper (ETOPO relief, Koppen climate, the river channels, the Han course of the Yellow River, the
  passes, rivers, cities, ownership, units, strategic balance, the unique icon atlases, `.modinfo`). Hex sampling is cached in `data/cache/`
  (`HEX_CACHE` moves it); set `C200_NOCACHE=1` to redo it.
- `text/build_text.py`, `text/ru.py`, `text/events_text.py`, `text/uniques.py`: EN + RU text for leaders, dialogue, city-states, events, the
  calendar and the unique units and buildings; `build_text.py` also writes `ui/China200_Uniques.sql`.
- `art/generate_art.py` (Together AI), `art/build_art.py`, `art/src/` (the chosen sources and `CREDITS.txt`), `art/cut/` (the processed pieces),
  `art/ref/` (the Commons portraits); the AI variants in `art/gen/` and the DDS output in `art/out/` are not committed, the copies in `mod/` are.
- `ui/China200LoadScreen.lua/.xml`: scenario entry with side and difficulty choice; `ui/China200_Production.lua`: the turn-1 setup (the Imperial
  Court at Xu, the swap of placed stock buildings for each side's own, production queues, unit names, the four leaders' Great Generals,
  friendships and city-state ties, calendar); `ui/China200_Events.lua`: dated events.
- `publish/`: the Workshop cover, the page images (`make_screens.py`) and the publishing guide with the page text.

Rebuild: `python3 tools/build.py china-200` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images). After choosing other art
variants, run `python3 art/build_art.py pick` first.

## Art

Six of the seven leader scenes are painted by FLUX.2-dev after public-domain portraits from Wikimedia Commons as references: the Sancai
Tuhui woodcuts of Cao Cao and Sun Quan, a Qing print of Yuan Shao, and the plates of Liu Biao, Liu Zhang and Ma Teng from the Zengxiang quantu
Sanguo yanyi (1906). Zhang Lu has no traditional portrait; his scene comes from a text prompt. The faces are imagined. The emblems are the
side's character as on a Han army banner: 曹 袁 孫 荊 益 馬 張 (the province for Liu Biao and Liu Zhang, who would otherwise share 劉). The
unique unit and building icons were generated with FLUX.2-dev. File names, sources and licences are in `art/src/CREDITS.txt`; the AI images
are not covered by the MIT licence. The leaders are historical figures; their dialogue is invented.

## Design notes and known simplifications

- History over the novel: dates and outcomes follow the Sanguozhi with Pei Songzhi's notes and the Zizhi tongjian. Stories the novel tells but
  history also records stay (Guan Yu at Baima, Zhang Fei at Changban, Huang Gai's fire ships, Lü Meng in white, Meng Huo's seven captures from
  the Han Jin chunqiu in Pei's notes); the novel's inventions (the peach garden, the borrowed arrows, the east wind, the empty fort) do not appear.
- Ma Teng's base in 200 was Huaili (the Dianlue, in Pei's notes to the Sanguozhi), 35 km west of Chang'an: too close to it at 30 km per hex.
  Mei, his family's district in Youfufeng, stands for western Guanzhong. Jicheng, the seat of the court's Inspector of Liang (Wei Duan, then Wei
  Kang), is on Ma Teng's side: the inspectors held little beyond their walls.
- Some seats are represented by a nearby town to keep the spacing rule: Fu for Guanghan (seated at Luo, 40 km from Chengdu), Nan'an for Jianwei
  (Wuyang, 55 km from Chengdu), Huaiyin for Guangling, Xiakou for Jiangxia (seated at Xiling in 140; Huang Zu held Xiakou), Shouchun for Jiujiang
  (Yinling in 140, Shouchun again from 206). Guandu, Baima, Yanjin, Xinye, Fan, Changban, Chibi, Ruxu and Wuzhang appear in event text.
- Changsha starts in Liu Biao's hands with Zhang Xian's rebels outside it and his siege army north of it; the rising of 198-201 ends by event.
- Liu Bei, Zhuge Liang, Guan Yu, Zhou Yu, Lu Su, Lu Xun, Ma Chao, Zhang Liao, Huang Zhong and Sima Yi come and go as named Great Generals.
- The Huai mouth and the Han-era coast of the Yangtze delta are not redrawn; Natural Earth's modern coast and lakes are used.
- Event texts are neutral and state what the event changes in the game. The fall of the registered population from about 50 million (140) to
  under 8 million (the 260s) is told in the population figures, not turned into a game mechanic.
