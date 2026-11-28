# Russia 1918

![Map preview](Russia1918_preview.png)

*Generator preview: Reds red, White South white, Siberia green, Northern Region blue, Ukraine yellow, Poland purple, the Ottoman Empire orange, city-states grey; black triangles are
insurgent (barbarian) units, white dots cities, magenta dots capitals, dark dots railways.*

The Russian Civil War from **1 June 1918**, **one turn = one week**, Quick speed, on a 121 x 86 hex map (about 47 km per hex)
from Congress Poland and East Prussia to Irkutsk and from Murmansk to the Caucasus, Erzurum and Samarkand. The frame is the theatre of
war: two or three hexes of air beyond the westernmost Polish towns, Irkutsk, Murmansk and the south of the Caucasus (Erzurum, Erivan,
Baku); Transcaspia south of Krasnovodsk, Persia and eastern Anatolia beyond Erzurum lie outside. The Albers projection is centred on 52 E,
which turns the map so that the Caucasus and Samarkand lie along the bottom edge. No turn limit and no stock victory: the team that holds the original capitals of the five war sides and Irkutsk as well wins (`CheckVictory` in `ui/Russia1918_Events.lua`); when Siberia loses Omsk its capital moves to Irkutsk; once the Reds have lost Moscow, the permanent peace among the three White governments ends.

## Factions

| Faction | Donor civ | Why | Capital | At start |
|---|---|---|---|---|
| Russian SFSR (Lenin) | Russia | double Horses and Iron, +1 production on strategic resources: the arsenals of the centre | Moscow | central Russia, the Volga, the North Caucasus, Turkestan; the biggest but greenest army |
| White South (Denikin) | Germany | captured barbarians join, cheap land units | Novocherkassk | the Don, the Kuban and Crimea; few units, all veterans |
| Siberia (Kolchak) | Shoshone | +15% in own territory, forest moves like road there | Omsk | Samara to Irkutsk along the Trans-Siberian, the Orenburg and Ural Cossacks; the Czechoslovak Legion |
| Northern Region (Yudenich) | England | fast navy, city-state influence lasts longer | Arkhangelsk | Murmansk and Arkhangelsk with the Allied landing force (two months early) |
| Ukrainian State (Skoropadsky) | Ethiopia | +20% against larger civs | Kiev | all of Ukraine, the Donbass and Belgorod under German garrisons that leave in November |

Neutral powers (AI only; the load screen offers the five war sides): Poland (Pilsudski; Poland donor) with Warsaw, Congress Poland, Galicia with Lwow,
Grodno and Brest, and the Ottoman Empire (Sultan Mehmed V Reshad, who reigned until his death on 3 July 1918; Ottoman donor) with Constantinople as capital,
Ankara and Samsun, Erzurum, Trebizond and Sivas in Anatolia (Erzincan and Kars merge into Erzurum) and Batum, the provinces of 1878 that Brest-Litovsk gave back (Ardahan merges into
Kars). The turned frame takes in the Bosporus, so Constantinople, the Ottoman capital until 1922 (the Allies occupied it
only from November 1918), is the capital. Both are at locked peace with every side and city-state from the start: nobody can
declare war on them and they declare war on nobody, and their capitals do not count for victory. Trade, deals and open borders with them stay open.
Poland keeps its ability (Miracle on the Vistula), its Uhlans and its Officer School; the Ottomans keep their donor's trait (prize ships, cheap naval
upkeep: nothing that matters here), their Janissary and Sipahi are unhooked. If a deal ever hands one of them the original capital of a war side or
Irkutsk, its locked peace with the war sides ends for good (`CheckNeutrals`) and they may take the city back by war.

Abilities whose stock effect is dead in the scenario were replaced in v2 (`text/uniques.py`, `TRAITS`): Siberia's wider borders for founded
cities (nobody founds a city) became movement through friendly forest as along a road; the Northern Region's extra spy (spies come with
era changes, and research is off) became slower decay and faster recovery of city-state influence; Poland's free policy per era (the era
never changes) became Miracle on the Vistula. The Reds' text now says what the stock effect is (double Horses and Iron, +1 production on
strategic resources), not "double strategic resources".

Unique units and buildings (`text/uniques.py`, cloned from the stock rows by `ui/Russia1918_Uniques.sql`; the donors' own uniques are unhooked, and the
event units stay the stock types the events name). Every base unit is buildable with the scenario's techs (Cavalry is obsolete with Combustion,
Riflemen with Replaceable Parts, so neither is a base):

| Side | Unit | Building |
|---|---|---|
| Russian SFSR | Tachanka (Gatling Gun, 3 moves) | Military Commissariat (Barracks, +15% land unit production, no upkeep) |
| White South | Coloured Regiment (Great War Infantry, 54 strength, Shock I, +10% cost) | Cossack Stanitsa (Stable, +15 XP for mounted units, no upkeep) |
| Siberia | Armoured Train (Artillery, 30 strength, 3 moves, +10% cost) | Railway Workshops (Workshop, +3 production, upkeep 1) |
| Northern Region | Mark V Tank (Landship, 65 strength, 3 moves) | Allied Supply Base (Seaport, +2 production, 200 production) |
| Ukrainian State | Serdiuk Division (Great War Infantry, 52 strength, Cover I, 340 production) | Sugar Refinery (Windmill, +2 gold) |
| Poland (neutral) | Uhlans (Lancer, 32 strength, 200 production) | Officer School (Military Academy, no Armory needed, 200 production, no upkeep) |

The setup script's production queues ask for each side's own unique where it has one of the queued class, and the mounted slot asks for the
Lancer class (stock Cavalry cannot be built after Combustion).

City-states (11): Finland, Estonia, Latvia, Lithuania (Vilna, where the Taryba sat), Germany (Konigsberg), Romania (Kishinev as Bessarabia), Georgia, Azerbaijan, Armenia,
Bukhara and Khiva. Makhno, the Basmachi, Dagestani murids and later Grigoriev's and Antonov's risings are raging barbarians; the
empty steppe and taiga more than seven hexes from a city belong to nobody and breed partisans.

Relations: the RSFSR is at permanent war with the three White governments; the Whites have permanent peace, open borders and a friendship among themselves.
Ukraine starts neutral; an event brings the Soviet-Ukrainian war (December 1918), and the AI is free to make its own wars and peace otherwise.
Poland and the Ottoman Empire are at locked peace with everybody.

Victory: the stock domination victory is off (it would need Warsaw and Constantinople too, and would end the game at Omsk while Siberia fights on from
Irkutsk). `ui/Russia1918_Events.lua` checks every turn and declares the winner (`Game.SetWinner`, domination) as soon as one team holds the original
capitals of the five war sides, its own included, and Irkutsk; a capital held by a neutral, a city-state or the insurgents blocks it.

## Rules

- Techs through the Industrial era plus Flight, Combustion, Replaceable Parts, Railroad and Refrigeration; research is off (no new weapons appear by
  science, only by events). Units: Great War Infantry, Riflemen, Cavalry, Artillery, Gatling guns, a few Triplanes and WWI bombers, the Baltic Fleet,
  Caspian and White Sea gunboats; British tanks arrive by event.
- Nobody builds Settlers or Archaeologists, and no Great Scientists are born (`tools/scenario_rules.py`); a tech that arrives anyway is taken back.
- No world wonders, no religion, no happiness, no leagues, raging barbarians, policy saving on.
- 117 cities with 1917 populations: the full list of 245 towns is thinned so that no two cities stand closer than four hexes, whatever their sides (three free hexes between any two); the more important town is kept and the other merges its population into the nearest kept city of its side (Rostov and Taganrog into Novocherkassk, Kalisz and Czestochowa into Lodz, Kovno into Vilna, Bialystok into Grodno, Simferopol into Sevastopol; where towns compete, the one that mattered in 1918-1920 wins).
  Lodz stands south-west of its own hex, four hexes from Warsaw and from Krakow (on its own hex it was three from Warsaw); Helsinki
  stands two hexes inland, four hexes from Reval across the Gulf of Finland. In the Caucasus Tiflis, Erivan, Kars, Erzurum and Trebizond
  stand on hexes that read as mountain at this scale (the Kura valley, the Ararat plain, the plateaus, the Pontic coast): the hex becomes hills, so
  the town keeps its place. Kars merges into Erzurum, Brest-Litovsk into Lublin, Novorossiysk into Ekaterinodar, Simbirsk into Kazan and Tarnopol
  into Vinnitsa; the Galician Army of the Act of Unity (1919) musters at Kolomyia.
  A city that the mountains still wall in after the railways are laid gets a pass (`mountain_passes` in `tools/scenario_map.py`): Trebizond (two
  hexes). The 1918 railway network is drawn line by line, strategic resources balanced so every side can keep its cavalry and
  gunboats supplied.
- Weekly events (see `ui/Russia1918_Events.lua`): compulsory service and the Latvian Riflemen, Trotsky at Sviyazhsk, the First Cavalry Army; the Second
  Kuban campaign, British tanks at Novorossiysk, the Moscow Directive, Mamontov's raid, Wrangel; Komuch, Kolchak's coup, British supplies via
  Vladivostok, the spring offensive; the Allied landing at Arkhangelsk, the Polar Bears, the Northern Corps, the Allied evacuation, Yudenich's march on
  Petrograd; the German withdrawal and the Directory, the Act of Unity, the Warsaw agreement, Petliura's Kiev offensive; the news of neutral Poland
  (independence, Haller's Blue Army, the Greater Poland Army; no war with Poland can happen); Grigoriev's mutiny and the Tambov rising as barbarian
  spawns. Units
  spawn in the named city if the side holds it, otherwise in its city nearest the named one, otherwise in its capital.
- The top panel shows the real date and the week number; the engine calendar is parked.

## Files

- `gen_russia1918.py`: map, scenario and mod wrapper (regions from Natural Earth admin-1 mapped to the June 1918 fronts, ETOPO relief, Koppen climate,
  rivers, cities, railways, units, strategic balance (for the war sides), the neutrals and the city-states, mountain passes, `.modinfo`). Hex sampling is cached in `data/cache/`; set `RU_NOCACHE=1` to redo it.
- `text/build_text.py`, `text/ru.py`, `text/events_text.py`, `text/uniques.py`: EN + RU text for leaders, dialogue, the Ottoman city list, city-states, events and the
  unique units and buildings; `build_text.py` also writes `ui/Russia1918_Uniques.sql` (the uniques and the replaced abilities).
- `art/build_art.py`, `art/src/`: portrait and emblem sources with credits, ImageMagick build (output DDS is not committed).
- `ui/Russia1918LoadScreen.lua/.xml`: scenario entry with side and difficulty choice; `ui/Russia1918_Production.lua`: production queues (each side's own unit of the queued class), unit names,
  White friendship, calendar; `ui/Russia1918_Events.lua`: dated events.

Rebuild: `python3 tools/build.py russia-1918` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).

## Art

Leader portraits (Lenin 1920, Denikin 1918, Kolchak 1919, Yudenich, Skoropadsky 1918, Pilsudski, Mehmed V by Carl Pietzner, 1918) and faction emblems (the 1918 RSFSR seal with a hammer and sickle glyph, the imperial eagle, the Siberian white-green flag, St Andrew's ensign, the Ukrainian State arms, the Polish eagle, the Ottoman flag) come from Wikimedia Commons, all public domain; sources in `art/src/CREDITS.txt`. `art/build_art.py` makes the round portraits in Civ-style rings, the emblem discs, the white glyphs, the static diplomacy scenes and the Dawn of Man images with ImageMagick.

## Known simplifications

- Crimea is the White South's from the start. In June 1918 it was held by the Germans, with Sulkevich's Crimean Regional Government from
  25 June and the Hetman claiming it; the Volunteer Army came in November 1918 and held it, but for the spring of 1919, until Wrangel left in
  November 1920.
- At this scale the Chongar shore of the Sivash would make a second neck beside Perekop and the Taman peninsula would close the Kerch Strait:
  `FORCE_SEA` in the generator keeps both under water, so Crimea hangs on one hex at Perekop; the generator asserts that and that every Crimean
  hex is the White South's.
- The Dardanelles and the Bosporus are open water (`FORCE_SEA`): ships sail from the Aegean through the Sea of Marmara into the Black
  Sea past Constantinople, not through the city. Trebizond stands on the coast, and the road from Sivas to Trebizond is kept open as
  hills over the Pontic mountains.
- Poland and the Ottoman Empire are neutral players so that the borders are not empty and can be traded with; the Polish-Soviet war of 1919-1920,
  the Ottoman advance into Armenia and the Army of Islam's march on Baku (September 1918) are not modelled. The Ottoman land ends eight hexes from
  its towns; central Anatolia belongs to nobody.
- Arkhangelsk is Allied from turn 1 (historically 2 August); Minsk and eastern Belarus are Red though German troops held them until December; Komuch and
the Siberian Government are one faction from the start; Bessarabia is the Romanian city-state's territory; East Prussia is a German city-state.
