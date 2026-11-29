# Spain 1936

![Map preview](Spain1936_preview.png)

*Generator preview: Republic purple, Nationalists red, Army of the North white, Catalonia yellow, Basque Country green, CNT-FAI black, France blue, Portugal dark green, city-states grey;
black triangles are fugitive (barbarian) units, white dots cities, magenta dots the majors' capitals, dark dots railways.*

The Spanish Civil War from **25 July 1936**, one week after the rising, **one turn = one week**, Quick speed, on a 120 x 110 hex map
(about 11 km per hex) from Cape Finisterre to Menorca and from the Landes to the Rif. No turn limit: the side that holds the original capitals of all six war sides
wins; once the Republican sides have lost every capital, the permanent peace between the two Nationalist armies ends.

## Sides

| Side | Donor civ | Why | Capital | At start |
|---|---|---|---|---|
| Spanish Republic (Azana) | Russia | +1 production from strategic resources, double iron and horses: the arsenals and the industry | Madrid | New Castile, the Levante, eastern Andalusia, southern Extremadura, Asturias, Santander, Menorca; most of the fleet and the air force, few trained troops |
| Nationalists (Franco) | Zulu | cheap infantry, faster promotions: the Legion and the Regulares | Seville | Seville, Cadiz and Cordoba, the Granada pocket, the Alcazar of Toledo, Mallorca and Ibiza, Spanish Morocco with the Army of Africa |
| Army of the North (Mola) | Germany | cheap land units, captured barbarians join | Burgos | Old Castile and Leon, Galicia, Navarre, Alava, the Rioja, Caceres, western Aragon, Oviedo; the requetes and the Guadarrama columns |
| Catalonia (Companys) | Shoshone | +15% in own territory, Drill I for infantry: the militias of the Aragon sierras | Barcelona | the four Catalan provinces; Assault Guards and the first militias |
| Basque Country (Aguirre) | Ethiopia | +20% against larger sides | Bilbao | Biscay, Gipuzkoa and the Basque valleys of Alava |
| CNT-FAI (Durruti) | Aztec | culture from kills | Caspe | eastern Aragon behind the Durruti, Ascaso and Ortiz columns |

The abilities are the donors' own, with the parts that would do nothing in 1936 replaced (`RULES` in `text/uniques.py`): Franco's
half-price upkeep is for gun units (infantry and anti-aircraft guns) instead of melee units, which nobody has; Catalonia's extra territory
for founded cities (nobody founds cities) gives way to Drill I for its gun units, the Catalan columns having fought in the sierras of
Aragon and held the Pyrenees (a +10% production bonus was the other candidate, but the War Industries Commission already stands for
Catalan industry). Durruti (Montezuma) has war bias 5 instead of 8, so the CNT-FAI does not turn on the Republic at once; his offence 9
against the Nationalists stays. Portugal's Feitoria and France's Chateau belong to the barbarians, who build nothing.

Unique units and buildings (`text/uniques.py`, cloned from the stock rows by `ui/Spain1936_Uniques.sql`; the donors' own uniques are unhooked, and the
event units stay the stock types the events name):

| Side | Unit | Building |
|---|---|---|
| Spanish Republic | T-26 (Landship, 65 strength instead of 60) | War Commissariat (Military Academy, 200 production, no upkeep) |
| Nationalists | Spanish Legion (Great War Infantry, 52 strength, Drill I + Shock I, +10% cost) | Recruiting Office (Barracks, +20 land XP, no upkeep) |
| Army of the North | Requetes (Great War Infantry, Drill I) | Carlist War Junta (Armory, 120 production, no upkeep) |
| Catalonia | Blindat (Landship, 52 strength, 5 moves, 280 production) | War Industries Commission (Factory, +5 production, upkeep 2) |
| Basque Country | Gudaris (Great War Infantry, Drill I + Cover I, 340 production) | Iron Ring (Castle, +10 defence, +50 HP) |
| CNT-FAI | Confederal Militia (Great War Infantry, 46 strength, March, 240 production) | Collective (Workshop, +1 food, upkeep 1) |

Neutral powers (AI only; the load screen offers the six war sides): France (Leon Blum; France donor) with Toulouse as capital, Perpignan, the Pyrenean
departments, Algeria and French Morocco's northern edge (16 cities), and Portugal (Salazar; Portugal donor) with Lisbon and twelve towns. They are at locked
peace with every side and city-state from the start: nobody can declare war on them and they declare war on nobody, no event or Lua code lifts that lock,
and their capitals do not count for victory. Trade, deals and open borders with them stay open. Portugal keeps its donor's trait (gold from resource
diversity in trade routes: nothing that matters here) and France's theming bonus is switched off; their unique units are unhooked, so they build the stock ones. Toulouse is the
capital because it is the largest town of metropolitan France on the map and the seat of the south-west; Algiers is larger but was a colonial capital,
and Perpignan, the old city-state capital, sits on the border. City-states (3): British Gibraltar, the Tangier International Zone, Andorra. Fugitives in
the sierras of the Nationalist zone are raging barbarians; land more than five hexes from a city (six for the neutrals and the city-states) belongs to
nobody and breeds them.

Relations: the two Nationalist armies are at permanent war with the four Republican sides and at permanent peace with each other, with open borders and
a declared friendship. The four Republican sides start at peace with open borders, but their peace is not locked: the May Days of 1937 set Catalonia and
the CNT-FAI fighting for a week, and nothing stops the AI or the player from starting a Republican civil war of their own. France and Portugal are at
locked peace with everybody.

Victory: the stock domination victory is off (it would need Toulouse and Lisbon too). `ui/Spain1936_Events.lua` checks every turn and declares the
winner (`Game.SetWinner`, domination) as soon as one team holds the original capitals of all six war sides, its own included; a capital held by a
neutral, a city-state or the fugitives blocks it.

## Rules

- Techs through the Industrial era plus Flight, Combustion, Replaceable Parts, Railroad, Refrigeration and Ballistics; research is off, new weapons come
  only by event. Units: Great War Infantry, Riflemen, Cavalry, Artillery, Machine Guns and Anti-aircraft guns, Triplanes and WWI bombers, a WWI tank or two,
  the battleships Jaime I and Espana, destroyers, submarines and gunboats; German, Italian and Soviet aircraft and tanks arrive by event.
- Nobody builds Settlers or Archaeologists, and no Great Scientists are born (`tools/scenario_rules.py`); a tech that arrives anyway is taken back.
- No world wonders, no religion, no happiness, no leagues, raging barbarians, policy saving on. Every side's city and unit art is European.
- 156 cities with their 1930 census populations: the 246 towns of the list are thinned so that no two cities stand closer than four hexes,
  whatever their sides (three free hexes between any two); the more important town is kept and the other merges its population into the
  nearest kept city of its side (Irun into San Sebastian, with no room left between it and the French border; Algeciras beside British
  Gibraltar into Arcos). A capital, KEEP or event town that would merge moves one or two hexes instead, to the nearest hex that keeps the
  rule: Ceuta and Tetuan two hexes south, Pontevedra two north, Alcaniz two south and Fraga two west (around Caspe), La Coruna a hex
  south-west (four from El Ferrol), Gandesa a hex north-east, Oviedo a hex west, Guernica a hex east, Mora de Rubielos a hex south.
  The generator asserts the rule on the final city plots. No city is walled in by mountains: after the railways have cut
  their way, a town that does not reach the main open land of its landmass gets a pass of hills (`mountain_passes` in `tools/scenario_map.py`): one
  hex for Motril. The roads from Lerida up the Segre to Seo de Urgel and from there through Andorra and over the Envalira pass to Foix are
  kept open as hills, so Seo de Urgel and Andorra are reached from the Spanish side; Puigcerda, which only France could reach, is left out.
  The control lines of late July 1936 are drawn inside the provinces (the Cordoba front, Menorca, eastern Aragon, northern Alava, the Somosierra).
  The 1936 railway network (Norte, MZA, Andaluces and the Basque and Catalan lines) is drawn line by line; strategic resources are balanced so that every
  side can fuel the aircraft and tanks its events bring.
- Weekly events (see `ui/Spain1936_Events.lua`), 48 dated and 6 recurring: the airlift and the Convoy of Victory, the relief of the Alcazar, Franco as
  Generalisimo, the Condor Legion, the Italian Blackshirts, Guadalajara, the Decree of Unification, the counter-offensive at Teruel, the Aragon and
  Catalonia offensives; the requetes, the cruiser Canarias, the Biscay, Santander and Asturias campaigns, the death of Mola; non-intervention, the
  Largo Caballero and Negrin governments, Soviet aid, the Popular Army, the defence of Madrid, the International Brigades, the Jarama, Brunete, Belchite,
  the dissolution of the Council of Aragon, Teruel, the Ebro, the farewell of the Brigades, the Casado coup; the War Industries Commission, Bayo's
  landing on Mallorca, the May Days, La Retirada; the Basque government, Guernica, the Habana, Santona; the Council of Aragon, the anarchist ministers,
  the Durruti column in Madrid and Durruti's death; the fugitives of Asturias. Units spawn in the first named city the side itself holds, otherwise in
  its city nearest the named one, otherwise in its capital. Guernica, the Habana and La Retirada are popups without game effects.
- The top panel shows the real date and the week number; the engine calendar is parked.

## Files

- `gen_spain1936.py`: map, scenario and mod wrapper (regions from Natural Earth admin-1 mapped to the July 1936 zones with polygon overrides along the
  front, ETOPO relief, Koppen climate, rivers, cities, railways, units, strategic balance, the neutrals and the city-states, mountain passes, `.modinfo`). Hex sampling is cached in
  `data/cache/`; set `ES_NOCACHE=1` to redo it. The large water bodies of Natural Earth in Iberia are post-war reservoirs, so the map has no lakes.
- `text/build_text.py`, `text/ru.py`, `text/events_text.py`, `text/uniques.py`: EN + RU text for leaders, dialogue, the city lists of France and Portugal, city-states, events, the calendar
  and the unique units and buildings; `build_text.py` also writes `ui/Spain1936_Uniques.sql`.
- `art/build_art.py`, `art/src/`: portrait and emblem sources with credits, ImageMagick build (output DDS is not committed; the copies in `mod/` are).
- `ui/Spain1936LoadScreen.lua/.xml`: scenario entry with side and difficulty choice; `ui/Spain1936_Production.lua`: the turn-1 swap of the placed stock buildings for each side's own, production queues (each side's own unit of the queued class), unit names,
  friendships, calendar; `ui/Spain1936_Events.lua`: dated events.
- `publish/`: the Workshop cover, the page images (`make_screens.py`) and the publishing guide with the page text.

Rebuild: `python3 tools/build.py spain-1936` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).

## Art

Leader portraits (Azana, Franco, Mola, Companys, Aguirre, Durruti, Blum, Salazar) and side emblems (the arms of the Second Republic, the red-yellow-red
flag, the Cross of Burgundy of the requetes, the Senyera, the Ikurrina, the CNT-FAI flag, the flags of France and Portugal) come from Wikimedia Commons: public domain or CC0, except the Aguirre portrait,
the Republican arms and the Ikurrina (CC BY-SA, attributed); file names, authors, sources and licences are in `art/src/CREDITS.txt`. `art/build_art.py` makes the round portraits in Civ-style rings, the emblem discs,
the white glyphs, the static diplomacy scenes and the Dawn of Man images with ImageMagick. The leaders are historical figures; their dialogue is invented.

## Design notes and known simplifications

- Two Nationalist players rather than one: until 1 October 1936 Franco's Army of Africa and Mola's Army of the North were separate commands that met
  only in August; the event that makes Franco Generalisimo pays both. Mola remains the leader of the northern side after his death in June 1937.
- The CNT-FAI is a player, not a set of barbarians: the confederal columns held the Aragon front for a year and the Council of Aragon governed it.
  Its capital is Caspe, the Council's seat from December 1936 (it sat at Fraga before).
- The Basque government formed only on 7 October 1936; Biscay and Gipuzkoa are its side from the start. San Sebastian, with Irun, is Basque until taken.
- The Canary Islands, Nationalist from the first day and 1,100 km from Cadiz, are left out; so is Spanish West Africa.
- Toledo is a Nationalist city in the Republican zone, standing for the Alcazar; Oviedo is a Nationalist city in Asturias, standing for Aranda's garrison.
- France and Portugal are neutral players so that the borders are not empty and can be traded with; Portugal's real help to the Nationalists, and
  the transit of arms through France, are not modelled beyond the non-intervention event and what the AI trades.
- Event texts are neutral and state what the event changes in the game. Repression behind both lines, a central fact of the war, is not turned
  into a game mechanic.
