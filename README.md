# 🏛️ HEX Chronicles

<p align="center">
  <img src="assets/social_preview.png" alt="HEX Chronicles" width="800">
</p>

<p align="center">
  <a href="#mods">Mods</a> · <a href="#pipeline">Pipeline</a> · <a href="#requirements">Requirements</a> · <a href="#build">Build</a> · <a href="#install">Install</a> · <a href="#publish">Publish</a> · <a href="#debugging">Debugging</a> · <a href="#license">License</a>
</p>

Scenario mods for Civilization V (Brave New World), built by one shared Python pipeline from real geographic data ([Natural Earth](https://www.naturalearthdata.com/),
[NOAA ETOPO relief](https://www.ncei.noaa.gov/products/etopo-global-relief-model), [Koppen-Geiger climate](https://koeppen-geiger.vu-wien.ac.at/)), hand-tuned orders of battle, dated events and English + Russian text.

**Download:** [hex-chronicles.gitlab.io](https://hex-chronicles.gitlab.io/)

## Mods

Each mod's README covers its sides, map, events and build details. The coming-soon scenarios have their terrain map so far, made by
`tools/terrain_map.py`; their sides, events and text are still to come.

| # | Mod | Type | Sides | Start Date | One turn | Status |
|---|---|---|---|---|---|---|
| 1 | [China 200](src/china-200/) | Campaign | 7 | 200 AD | 1 year | ✅ Released |
| 2 | [Greenland 1250](src/greenland-1250/) | Sandbox | 4 | 1250 AD | 2 years | ✅ Released |
| 3 | [Canarias 1400](src/canarias-1400/) | Sandbox | 7 | 1400 AD | 1 year | ✅ Released |
| 4 | [Indonesia 1500](src/indonesia-1500/) | Sandbox | 8 | 1500 AD | 1 year | ✅ Released |
| 5 | [Hawaii 1778](src/hawaii-1778/) | Sandbox | 5 | 1778 AD | 1 year | ✅ Released |
| 6 | [Paraguay 1864](src/paraguay-1864/) | Campaign | 5 | 13 Dec 1864 | 2 weeks | ✅ Released |
| 7 | [Arcanum 1885](src/arcanum-1885/) | Sandbox | 5 | 1 Jan 1885 | 1 year | ✅ Released |
| 8 | [Russia 1918](src/russia-1918/) | Campaign | 5 | 1 Jun 1918 | 1 week | ✅ Released |
| 9 | [Spain 1936](src/spain-1936/) | Campaign | 6 | 25 Jul 1936 | 1 week | ✅ Released |
| 10 | [Sahara 1324](src/sahara-1324/) | Terrain map | – | 1324 AD | – | 🔜 Coming soon |
| 11 | [Venice 1378](src/venice-1378/) | Terrain map | – | 1378 AD | – | 🔜 Coming soon |
| 12 | [Inca 1438](src/inca-1438/) | Terrain map | – | 1438 AD | – | 🔜 Coming soon |
| 13 | [Mesoamerica 1502](src/mesoamerica-1502/) | Terrain map | – | 1502 AD | – | 🔜 Coming soon |
| 14 | [Siberia 1582](src/siberia-1582/) | Terrain map | – | 1582 AD | – | 🔜 Coming soon |
| 15 | [Oman 1698](src/oman-1698/) | Terrain map | – | 1698 AD | – | 🔜 Coming soon |
| 16 | [Caribbean 1716](src/caribbean-1716/) | Terrain map | – | 1716 AD | – | 🔜 Coming soon |
| 17 | [India 1739](src/india-1739/) | Terrain map | – | 1739 AD | – | 🔜 Coming soon |
| 18 | [Rhodesia 1972](src/rhodesia-1972/) | Terrain map | – | 1972 AD | – | 🔜 Coming soon |

## Pipeline

```mermaid
flowchart TD
    subgraph inputs["Inputs, once per machine"]
        NE[Natural Earth, ETOPO,<br/>Koppen-Geiger] -->|tools/fetch_data.py| DATA[(data/)]
        GAME[Installed Civ V] -->|tools/extract_game_xml.py| XML[(data/xml/)]
    end

    LIB[tools/hexgrid.py, civ5map.py,<br/>scenario_map.py: historical maps,<br/>island_map.py: island maps,<br/>terrain_map.py: terrain-only maps]

    subgraph permod["Per mod: src/MOD/"]
        ART[art/src/<br/>Wikimedia or AI-generated] -->|art/build_art.py<br/>tools/leader_portraits.py| ARTOUT[art/out/ DDS atlases]
        TXT[text/*.py] -->|text/build_text.py| UI[ui/ text, rules, uniques SQL]
        DATA --> GEN
        XML --> GEN
        ARTOUT --> GEN
        UI --> GEN
        LIB --> GEN
        GEN[gen_MOD.py] --> MOD[mod/<br/>.Civ5Map, .modinfo, art, UI]
    end

    BUILD[tools/build.py: art, text, gen,<br/>Lua check, spacing, pack, install] -.-> permod
    MOD --> CHECK[tools/city_spacing.py<br/>4 hexes between any two cities]
    CHECK -->|tools/pack_civ5mod.py| DIST[dist/*.civ5mod]
    DIST -->|"site/build_site.py --deploy"| SITE[hex-chronicles.gitlab.io]
    MOD -->|ModBuddy, Windows| STEAM[Steam Workshop]
    MOD -->|copy| INSTALL[Civ V MODS folder]
```

Everything in `src/*/mod/` is generated and committed complete, so a fresh clone installs without a build. With the versions below a full
rebuild reproduces it byte for byte, as long as NOAA serves the same ETOPO export (a fresh download moved one Russia 1918 city by a hex).

### Requirements

- Civilization V with Gods & Kings and Brave New World
- [Git LFS](https://git-lfs.com/) before cloning (`git lfs install`): the PNG, JPEG, DDS and `.Civ5Map` files are stored in LFS, and
  without it a clone holds small text pointers in their place
- Python 3.14 with the pinned numpy, Pillow and SciPy of `requirements.txt` (`pip install -r requirements.txt`)
- ImageMagick 7.1.2 and `sqlite3`

The scripts look for the game in the default macOS Steam location. Otherwise set `CIV5_ASSETS` to the game's `Assets` folder and
`CIV5_MODS` to its `MODS` folder. `HEX_DATA` and `HEX_XML` move `data/` and `data/xml/`. The hex-sampling caches in `data/cache/` are
reset with `RU_NOCACHE`, `ES_NOCACHE` or, for the terrain-only maps, `TERRAIN_NOCACHE`.

### Build

One script builds a scenario end to end and shows each step with its time:

```
python3 tools/build.py russia-1918                # art, text, map, Lua check, city spacing, package, copy into MODS
python3 tools/build.py spain-1936 russia-1918     # several in a row; `all` builds every scenario
```

Options: `--no-art` skips the slow art step, `--screens` also redraws the publishing images, `--no-install` leaves `MODS` alone.
Each step's output goes to `dist/logs/<mod>.log`.

Other commands:

```
python3 tools/fetch_data.py && python3 tools/extract_game_xml.py   # inputs (data/, data/xml/)
python3 site/build_site.py [--deploy]                              # -> site/out/public, GitLab Pages
python3 tools/steam_stats.py                                       # Steam Workshop subscribers, favourites, views
```

### Install

`tools/build.py` installs the mod it builds. By hand: copy `src/<mod>/mod/<Name> (v N)` into `MODS`:
- macOS: `~/Library/Application Support/Sid Meier's Civilization 5/MODS/`
- Windows: `Documents\My Games\Sid Meier's Civilization 5\MODS\`

Enable it in Mods, then start it from the Scenarios button. Enable one scenario at a time.

### Publish

Bump `version` in the modinfo and the `(v N)` folder suffix for each release. The mod id never changes. The per-mod steps and page texts
are in `src/<mod>/publish/PUBLISH.md`. The site's mod list, map regions and Workshop links are in `site/mods.json`.

## Debugging

- Set `LoggingEnabled`, `MessageLog` and `ValidateGameDatabase` to 1 in `config.ini`. The logs are then written to `Logs/` next to `MODS`.
- Every new unit needs a `UnitGameplay2DScripts` row, or the game crashes when the unit is selected.
- Keep maps at most 160 hexes wide. A 196 x 101 map crashed the game at start, and a 160 x 114 map (18,240 hexes) hung while loading;
  160 x 104 and 121 x 86 load.
- To remove techs, set the `Disable` column. Deleting rows breaks references.

## License

MIT (`LICENSE`) for the scripts, text, data files and generated maps. These are not covered:
- the Firaxis files in `src/arcanum-1885/steampunk_src/`
- the Wikimedia art in `art/src/` (see each `CREDITS.txt`)
- the FLUX-generated art of Canarias and Hawaii
- the downloaded inputs in `data/`
