# Dishonored 1837

A single-player Civilization V campaign for Gods & Kings, Brave New World and Conquest of the New World Deluxe. Version 3 includes English and Russian text. Enable only Dishonored 1837 and start it from **Mods → Single Player → Scenarios**. The button at the top of the map opens the briefing and score breakdown.

Each playable side has its own English and Russian Dawn of Man narrative on the leader loading screen. The selection menu keeps a short briefing.

![The Isles and Pandyssia](Dishonored1837_preview.png)

## The campaign

Play Gristol (Dunwall), Serkonos (Karnaca), Tyvia (Dabokva) or Morley (Wynnedown). Each has a population-10 capital, 500 gold, a garrison, a worker, a settler, a caravel, a frigate and a Great Admiral. The four capitals know each other. The Isles and home waters are charted before the first move. A mountain ridge on Gristol blocks a second settlement. Send the caravel east, follow it with settlers and escort returning cargoes.

The highest total score after 200 quarters wins. The campaign begins in 1837 and ends in 1887. Ordinary score includes 2 points per land tile and 100 per world wonder. Two bonuses contribute to the same score.

- The first three Great Admirals to come within three hexes of East Cape, a city-state on the southeast coast, retire for 400, 200 and 100 points respectively.
- Gross income earns one point per 12 gold. Bringing a treasure cart to your capital pays 300 gold, or 600 with Mercantilism. Capture a rival cart to claim its reward yourself.

The first capture of each mainland town yields treasure. Controlling land by the Sunken City or Silver Peak can also yield treasure every 5–24 turns. Research Expedition to declare war on another island power. There are no disease, religious or weather systems.

## Map and rules

The 152 × 102 chart has 41 land tiles on the four islands and 3,149 on Pandyssia. The coastline and river paths were traced from the supplied Dishonored_world_map.webp. The detailed inset was scaled to the silhouette on the world chart. Biomes, independent ports and landmark names are scenario interpretations.

The campaign reuses the BNW-compatible Smoky Skies files in the committed Arcanum v2 build. Arcanum is not needed at runtime. The four island states use the corresponding steampunk leader art and traits. Eight independent settlements stand on the mainland. AI opening orders guide the first caravel and settler towards separate coastal sites. The game handles movement, combat and subsequent expansion.

## Build and verify

From the repository root with the installed game and project dependencies:

```sh
python3.14 tools/extract_game_xml.py
python3.14 tools/build.py dishonored-1837 --screens --no-install
python3.14 src/dishonored-1837/tests/check_campaign.py
(cd src/dishonored-1837 && lua tests/expeditions.lua)
```

The Python checks inspect the map, assets and SQL columns. The Lua checks use simulated game callbacks. In Civ V, check all four starts, save and reload, confirm the AI lands across the ocean, then verify the time victory and final score after turn 200.
