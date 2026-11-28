# 🏛️ HEX Chronicles

Scenario mods for Civilization V (Brave New World), built by one shared Python pipeline from real geographic data ([Natural Earth](https://www.naturalearthdata.com/),
[NOAA ETOPO relief](https://www.ncei.noaa.gov/products/etopo-global-relief-model), [Koppen-Geiger climate](https://koeppen-geiger.vu-wien.ac.at/)), hand-tuned orders of battle, dated events and English + Russian text.

**Download:** [hex-chronicles.gitlab.io](https://hex-chronicles.gitlab.io/)

## Mods

Each mod's README covers its sides, map, events and build details.

| # | Mod | Type | Start Date | One turn | Status |
|---|---|---|---|---|---|
| 1 | [China 200](src/china-200/) | Campaign | 200 (the Three Kingdoms) | 1 year | ✅ Released |
| 2 | [Greenland 1250](src/greenland-1250/) | Sandbox | 1250 | 2 years | ⏳ In Progress |
| 3 | [Canarias 1400](src/canarias-1400/) | Sandbox | 1400 | 1 year | ✅ Released |
| 4 | [Aztecs 1440](src/aztecs-1440/) | Campaign | 1440 | 1 year | ⏳ In Progress |
| 5 | [Indonesia 1500](src/indonesia-1500/) | Sandbox | 1500 | 1 year | ✅ Released |
| 6 | [Hawaii 1778](src/hawaii-1778/) | Sandbox | 1778 | 1 year | ✅ Released |
| 7 | [Paraguay 1864](src/paraguay-1864/) | Campaign | 13 December 1864 | 2 weeks | ✅ Released |
| 8 | [Arcanum 1885](src/arcanum-1885/) | Sandbox | 1885 (fantasy) | 1 year | ✅ Released |
| 9 | [South Africa 1899](src/south-africa-1899/) | Campaign | 11 October 1899 | 1 week | ⏳ In Progress |
| 10 | [Russia 1918](src/russia-1918/) | Campaign | 1 June 1918 | 1 week | ✅ Released |
| 11 | [Spain 1936](src/spain-1936/) | Campaign | 25 July 1936 | 1 week | ✅ Released |
| 12 | [Yugoslavia 1991](src/yugoslavia-1991/) | Campaign | 25 June 1991 | 1 week | ⏳ In Progress |

## Pipeline

```mermaid
flowchart TD
    subgraph inputs["Inputs, once per machine"]
        NE[Natural Earth, ETOPO,<br/>Koppen-Geiger] -->|tools/fetch_data.py| DATA[(data/)]
        GAME[Installed Civ V] -->|tools/extract_game_xml.py| XML[(data/xml/)]
    end

    LIB[tools/hexgrid.py, civ5map.py,<br/>scenario_map.py: historical maps,<br/>island_map.py: island maps]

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

    MOD --> CHECK[tools/city_spacing.py]
    CHECK -->|tools/pack_civ5mod.py| DIST[dist/*.civ5mod]
    DIST -->|"site/build_site.py --deploy"| SITE[hex-chronicles.gitlab.io]
    MOD -->|ModBuddy, Windows| STEAM[Steam Workshop]
    MOD -->|copy| INSTALL[Civ V MODS folder]
```

Order per mod: art, then text, then the generator. Arcanum goes generator, text, `ui/build_policy_screen.py`, `build_mod.py`. Canarias and
Hawaii can first run `art/generate_art.py` (Together AI) and `art/build_art.py pick`.
Everything in `src/*/mod/` is generated and committed complete, so a fresh clone installs without a build. With the versions below a full
rebuild reproduces it byte for byte, as long as NOAA serves the same ETOPO export (a fresh download moved one Russia 1918 city by a hex).

### Requirements

- Civilization V with Gods & Kings and Brave New World
- Python 3.14 with the pinned numpy, Pillow and SciPy of `requirements.txt` (`pip install -r requirements.txt`)
- ImageMagick 7.1.2 and `sqlite3`

The scripts look for the game in the default macOS Steam location. Otherwise set `CIV5_ASSETS` to the game's `Assets` folder and
`CIV5_MODS` to its `MODS` folder. `HEX_DATA` and `HEX_XML` move `data/` and `data/xml/`. The hex-sampling caches in `data/cache/` are
reset with `RU_NOCACHE` or `ES_NOCACHE`.

### Build

One script builds a scenario end to end and shows each step with its time:

```
python3 tools/build.py russia-1918                # art, text, map, Lua check, city spacing, package, copy into MODS
python3 tools/build.py spain-1936 russia-1918     # several in a row; `all` builds every scenario
```

```
russia-1918: 7 steps (log: dist/logs/russia-1918.log)
  [1/7] art        12.3s  ok
  [2/7] text        0.1s  ok
  [3/7] map         3.6s  ok
  ...
russia-1918: done in 20s
```

It runs only the steps a scenario has: `art/build_art.py`, `text/build_text.py`, the map generator `gen_*.py` (which also copies `ui/`
and the art into `mod/` and writes the `.modinfo`), `luac -p` on `ui/*.lua`, `tools/city_spacing.py --check` (at least 4 hexes between
any two cities), `tools/pack_civ5mod.py` (`dist/<Mod> (v N).civ5mod`), and the copy of `mod/<Mod> (v N)` into `MODS` (older versions of
the mod there are removed). Options: `--no-art` skips the slow art step, `--screens` also redraws the publishing images
(`publish/make_screens.py`), `--no-install` leaves `MODS` alone. Each step's output goes to `dist/logs/<mod>.log`; on a failure the
build stops and shows the log's last lines.

Other commands:

```
python3 tools/fetch_data.py && python3 tools/extract_game_xml.py   # inputs (data/, data/xml/)
python3 site/build_site.py [--deploy]                              # -> site/out/public, GitLab Pages
```

### Install

`tools/build.py` installs the mod it builds. By hand: copy `src/<mod>/mod/<Name> (v N)` into `MODS`:
- macOS: `~/Library/Application Support/Sid Meier's Civilization 5/MODS/`
- Windows: `Documents\My Games\Sid Meier's Civilization 5\MODS\`

Enable it in Mods, then start it from the Scenarios button. Enable one scenario at a time.

### Publish

Bump `version` in the modinfo and the `(v N)` folder suffix for each release. The mod id never changes. The per-mod steps and page texts
are in `src/<mod>/publish/PUBLISH.md`. The site's mod list, map regions and Workshop links are in `site/mods.json`.

### Crash lessons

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
