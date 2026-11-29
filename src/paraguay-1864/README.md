# Paraguay 1864

![Map preview](Paraguay1864_preview.png)

*Generator preview: Paraguay blue, Brazil yellow, Argentina light blue, Colorados red, Blancos white; bright blue the navigable rivers;
black triangles are the peoples of the Chaco (barbarians), white dots cities, magenta dots capitals, dark dots railways, brown lines roads.*

The War of the Triple Alliance from **13 December 1864**, the day Paraguay declared war on Brazil, **one turn = two weeks**, Quick speed,
on a 64 x 113 hex map (about 20 km per hex) from Corumba and the south of Mato Grosso to Buenos Aires and Montevideo, and from the edge
of Santa Fe and the Chaco to the Atlantic coast of Rio Grande do Sul. Domination victory only, no turn limit, and no event makes peace:
the war ends by conquest.

## Sides

| Side | Donor civ | Why | Capital | At start |
|---|---|---|---|---|
| Paraguay (Francisco Solano Lopez) | Japan | units fight at full strength when damaged, infantry moves double in forest and jungle: an army that never surrendered | Asuncion | the republic between the Paraguay and the Parana, Humaita, Fuerte Olimpo and Villa Occidental on the Chaco bank, the Trinchera de San Jose; the army trained at Cerro Leon, Barrios's river column before Coimbra, Resquin's horse at Concepcion, the river steamers |
| Empire of Brazil (Pedro II) | England | +2 movement for ships and embarked armies: the only real navy of the Plata | Porto Alegre | Rio Grande do Sul, Parana, Santa Catarina and the posts of southern Mato Grosso; the Army of the South and Tamandare's squadron in Uruguay and on the Plata |
| Argentina (Bartolome Mitre) | Morocco | gold from trade routes: the customs of Buenos Aires | Buenos Aires | Buenos Aires, Santa Fe, Entre Rios and Corrientes; a small army and two steamers; neutral |
| Colorados (Venancio Flores) | Mongolia | +1 movement and Shock I for mounted units: the horsemen of the Cruzada Libertadora | Salto | the north and the interior of the Banda Oriental; Flores's army besieging Paysandu |
| Blancos (Atanasio Aguirre) | Ethiopia | +20% against sides with more cities: a small government against an empire | Montevideo | Montevideo, the south and the towns of the Uruguay river; Leandro Gomez's garrison in Paysandu, Saa's and Munoz's horsemen |

Brazil could have used the Brazil civilization, but its Carnival trait (tourism and Great Artists in Golden Ages) does nothing in a war
scenario; England's naval movement is what decided the war on the rivers. Entre Rios and Urquiza are part of Argentina; their unreliability
comes only through the Basualdo and Toledo events. There is no Bolivia and no city-state.

The abilities are the donors' own, with the parts that would do nothing here replaced (`RULES` in `text/uniques.py`): Japan's culture
from atolls and fishing boats (no atolls on the map, no sea resource in Paraguay) gives way to the Woodsman promotion for gun units, double
movement in the forests and jungles of the Chaco, the Neembucu and the Cordillera; the Mongol bonus against city-states (there are none)
gives way to Shock I for the Colorado horsemen, who held the open campo; England loses its extra spy, and Brazil's text names the +2
movement for embarked land units, which matters on rivers crossed by embarking. Morocco's Kasbah belongs to the barbarians, who build
nothing (it could never be built here, but its icon was on Argentina's load screen). Pedro II (Elizabeth) gets offence 6 (stock 3) and
military training 6 (5): Brazil carried the land war to Humaita.

Unique units and buildings (`text/uniques.py`, cloned from the stock rows by `ui/Paraguay1864_Uniques.sql`; the donors' own uniques are
unhooked, and the event units stay the stock types the events name):

| Side | Unit | Building |
|---|---|---|
| Paraguay | Chata (Frigate, 110 production, 16 strength, 3 moves, the same ranged strength) | Casemate Battery (Castle, +10 defence, +50 HP, 200 production) |
| Empire of Brazil | Voluntarios da Patria (Rifleman, 190 production) | Naval Arsenal (Harbor, +15 XP for ships, upkeep 1) |
| Argentina | Line Battalion (Rifleman, Drill I, 240 production) | Customs House (Market, +3 gold) |
| Colorados | Lanceros Orientales (Lancer, 28 strength, 175 production) | Estancia (Stable, 80 production, no upkeep) |
| Blancos | Guardia Nacional (Rifleman, Cover I, 200 production) | Ciudadela (Walls, +8 defence, +75 HP) |

Relations on 13 December 1864, all set in the map: Paraguay is at war with Brazil; Brazil and the Colorados are at war with the Blancos.
Brazil and the Colorados are allies (open borders, friendship); Paraguay and the Blancos are friends with open borders; Argentina is at
peace with every side. Nothing is locked: every side may declare war on any other or make peace at any time, and no event declares a war
(the Treaty of the Triple Alliance of 1 May 1865 makes Brazil, Argentina and the Colorados friends). Victory: the team that holds
Asuncion, Montevideo and Buenos Aires, the original capitals of Paraguay, the Blancos and Argentina, and Cerro Cora as well wins (Porto
Alegre and the Colorados' Salto do not count); the stock domination victory is off. Cerro Cora, on the Aquidaban in the far north-east,
was Lopez's last camp: once Paraguay has lost Asuncion and still holds it, Paraguay's capital moves there.

## Rules

- The techs of 1864: the Renaissance and early Industrial eras with Rifling, Military Science, Steam Power and Railroad; no Dynamite,
  Industrialization, Electricity, Biology, Fertilizer or Archaeology. Research is off. Units: Musketmen (the placed Paraguayan and militia
  infantry), Riflemen, Lancers, Cavalry, Cannon, Frigates as the river steamers and corvettes, Ironclads; Brazil's ironclads arrive by
  event (Brasil, Tamandare, Barroso, Rio de Janeiro, Lima Barros, Silvado and the monitors Para, Alagoas and Rio Grande). Coal is found
  only in Rio Grande do Sul.
- Nobody builds Settlers or Archaeologists, and no Great Scientists are born (`tools/scenario_rules.py`); a tech that arrives anyway is taken back.
- No world wonders, no religion, no happiness, no leagues, no city-states, policy saving on; ordinary (not raging) barbarians. Every side's
  city and unit art is European.
- The Parana and the Paraguay from the Plata to Corumba, the upper Parana to Encarnacion and the Uruguay to Sao Borja are burnt into the
  map as water one hex wide (177 hexes), joined to the Rio de la Plata; the bar of Rio Grande and the Guaiba join the Lagoa dos Patos to the
  sea and to Porto Alegre. Each channel follows the hexes its Natural Earth river line crosses (the cheapest path through them between
  waypoints). Ships reach Humaita, Asuncion, Concepcion, Corumba, Corrientes, Uruguaiana and Salto; an army crosses a river by embarking.
  River towns stand on their own bank (a bank tag in the city list keeps Asuncion east of the Paraguay and Corumba west of it).
- 86 cities from a list of 175 towns: no two cities closer than four hexes (80 km), whatever their sides (three free hexes between any
  two). The more important town is kept and the other merges its population into the nearest kept city of its side (Luque, Villeta and
  Villa Occidental into Asuncion, the Cordillera towns into Paraguari and Piribebuy, Pilar into Villa Franca, Concepcion del Uruguay,
  between Paysandu and Gualeguaychu, into Gualeguaychu). A capital, KEEP or event town that would merge moves one or two hexes instead,
  to the nearest hex that keeps the rule, Humaita first, which keeps its own hex: Corrientes two hexes south, Paraguari two south and
  Piribebuy three north-east (Asuncion stands a hex east of its own hex), Pelotas two north and Rio Grande one south, Parana two east and
  Santa Fe one south, Mercedes two south-west and Gualeguaychu one north, Albuquerque three south of its own hex (Corumba stands a hex
  south of its own), Colonia a hex east, Minas a hex west, Dourados a hex north; a town the events name is never merged away. The
  generator asserts the rule on the final city plots. Populations are estimates (Paraguay's of 1864 is disputed: from about 300,000 to
  450,000).
- The railways of December 1864: the Ferrocarril Central of Paraguay from Asuncion to Paraguari, and the Ferrocarril Oeste of Buenos Aires
  towards Lujan. The cart roads of the 1860s join the towns on each bank (the rivers are crossed by boat): the camino real of Paraguay
  from Asuncion by Paraguari, Villa Rica and Yuty to Encarnacion and the river road to Humaita, the postas of Corrientes, Entre Rios,
  Santa Fe and Buenos Aires, the estradas of Rio Grande and the tropeiro roads north to Lages and Ponta Grossa, and the post roads of the
  Banda Oriental; none in the Chaco or Mato Grosso. Strategic resources are balanced so that every side can keep its horses and its steamers, and Brazil its event ironclads.
- Land more than four hexes from a town belongs to nobody: the Chaco, the Misiones forests and the wilds of Mato Grosso.
- Fortnightly events (see `ui/Paraguay1864_Events.lua`), 45 dated and 5 recurring levies. Paraguay: the declaration of war and the
  Marques de Olinda, Coimbra, Dourados, the south of Mato Grosso, the invasion of Corrientes, Estigarribia's crossing
  of the Uruguay, the evacuation of Corrientes, Tuyuti, Curupayty, the nation in arms, San Fernando. Brazil: the brigade from
  Rio, the Voluntarios da Patria, the siege of Montevideo, Riachuelo, the Emperor at Uruguaiana and its surrender (a Golden Age), the Mato
  Grosso expedition and the retreat from Laguna, the ironclads, Paso de la Patria, Curuzu, Caxias, cholera, the passages of Curupayty and
  Humaita, Tayi, the fall of Humaita, the Dezembrada, Asuncion, the Count of Eu, the Cordillera. Argentina: the mobilisation, the Treaty of
  the Triple Alliance, Paunero at Corrientes, Basualdo, Toledo, the montoneras, Mitre's departure. The Colorados: Paysandu, Yatay, the
  murder of Flores. The Blancos: the raid on Jaguarao, Montevideo fights on. Units spawn in the first named city the side holds (Brazil
  may also use an Argentine or Colorado city), otherwise in its city nearest the named one, otherwise in its capital. A few events need a
  city in given hands (the Mato Grosso spoils, Curupayty, Uruguaiana, Paysandu, Humaita, Asuncion) and lapse otherwise.
- The top panel shows the real date and the turn number; the engine calendar is parked.

## Files

- `gen_paraguay1864.py`: map, scenario and mod wrapper (regions from Natural Earth admin-1 mapped to the December 1864 holders, ETOPO
  relief, Koppen climate, the river channels, rivers, cities, railways, units, strategic balance, `.modinfo`). Hex sampling is cached in
  `data/cache/`; set `PY_NOCACHE=1` to redo it.
- `text/build_text.py`, `text/ru.py`, `text/events_text.py`, `text/uniques.py`: EN + RU text for leaders, dialogue, events, the calendar and
  the unique units and buildings; `build_text.py` also writes `ui/Paraguay1864_Uniques.sql`.
- `art/build_art.py`, `art/src/`: portrait and flag sources with credits, ImageMagick build (output DDS is not committed; the copies in `mod/` are).
- `ui/Paraguay1864LoadScreen.lua/.xml`: scenario entry with side and difficulty choice; `ui/Paraguay1864_Production.lua`: the turn-1 swap of
  the placed stock buildings for each side's own, production queues, unit names, friendships, calendar; `ui/Paraguay1864_Events.lua`: dated events.
- `publish/`: the Workshop cover, the page images (`make_screens.py`) and the publishing guide with the page text.

Rebuild: `python3 tools/build.py paraguay-1864` from the repo root (art, text, map, checks, package and the copy into `MODS`; `--no-art` skips the art, `--screens` also redraws the page images).

## Art

Leader portraits (Lopez in 1869, Pedro II in 1865 by Insley Pacheco, Mitre, Flores, Aguirre) and side flags (Paraguay's of 1842, the imperial
flag of Brazil, Argentina's, the flag of the Colorado party, the white and blue flag of the Blancos) come from Wikimedia Commons: public
domain, except the Colorado flag (CC BY-SA 3.0, attributed); file names, authors, sources and licences are in `art/src/CREDITS.txt`.
`art/build_art.py` makes the round portraits in Civ-style rings, the emblem discs, the white glyphs, the static diplomacy scenes and the
Dawn of Man images with ImageMagick. The leaders are historical figures; their dialogue is invented.

## Design notes and known simplifications

- The Blancos do not fall by event. Historically Aguirre's successor Tomas Villalba handed Montevideo to Flores on 20 February 1865; here the
  Blanco government fights on until it is conquered, and the event of that date says so.
- Argentina's capital is Buenos Aires, Brazil's on-map capital Porto Alegre, the Colorados' Salto (taken by Flores on 28 November 1864).
- The Apa-Branco strip and Misiones, both disputed, belong to nobody beyond the reach of the nearest towns; Paraguay holds the Trinchera de
  San Jose (Posadas), merged into Encarnacion.
- Events that the game may have overtaken (Paysandu, Uruguaiana, Humaita, Asuncion) fire only when the city is in the hands the history
  gives it. Others spawn their troops regardless of where the front is, as in the other mods.
- The peoples of the Chaco, the Qom, Mocovi, Pilaga and Abipon, are barbarians; the Kadiweu, Brazil's allies, arrive with the Mato
  Grosso expedition.
- Event texts are neutral and state what the event changes in the game. The demographic catastrophe of Paraguay is told, not turned into a
  game mechanic.
