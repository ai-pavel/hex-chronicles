# Greenland 1250: the unique units and building of the four Thule peoples, SQL clones of stock rows, and the rules of the scenario
# (tech cap, pantheons only, Piety closed, the meteorite iron, the donors' uniques unhooked). Russian text is RU_UNIQUES in ru.py.
# Every cloned unit copies the stock unit's child rows, its UnitGameplay2DScripts row among them (without it the game crashes when
# the unit is selected).

UNITS = [
    dict(key='QIMUSSEQ', people='AVANERSUAQ', base='UNIT_SCOUT', cls='UNITCLASS_SCOUT', set="Moves = Moves + 1, Combat = Combat + 1",
         name='Qimusseq', help='Avanersuaq replacement for the Scout. 3 [ICON_MOVES] Movement instead of 2 and 6 [ICON_STRENGTH] Combat Strength instead of 5; like the Scout it ignores terrain costs.',
         strategy='The Qimusseq, the dog sledge, is the fastest thing on land in Greenland. Send it along the coast to find the camps of the other peoples, the ancient ruins and the good hunting grounds before anyone else does.',
         pedia="Qimusseq is the Greenlandic word for a dog sledge. The Thule people brought the dog sledge with them from Arctic Canada about 1200 to 1300: a low sledge of driftwood, bone and antler lashed with thong, its runners shod with bone or ivory, pulled by dogs in a fan. With it a hunter could travel the sea ice in winter to the breathing holes of the seals and the edge of the open water, and a family could move camp along the coast. The dog sledge has stayed in use in Avanersuaq, the far north-west, until today."),
    dict(key='QAJAQ', people='DISKO', base='UNIT_TRIREME', cls='UNITCLASS_TRIREME', set="Moves = Moves + 1, Cost = Cost * 4 / 5",
         name='Qajaq', help='Disko Bay replacement for the Trireme. 5 [ICON_MOVES] Movement instead of 4 and 20% cheaper.',
         strategy='The Qajaq is a fast, cheap Trireme. Build several to watch the coast, to hunt down the boats of rivals and to carry the reach of Disko Bay along the shore.',
         pedia="The qajaq, the kayak, is a slim boat for one hunter: a frame of driftwood and bone lashed with sinew, covered with sealskin over the deck as well as the hull, with one small round hole for the paddler, who laced the skirt of his jacket over it and could not be swamped. From it the hunter threw the harpoon with a throwing board at seals, walrus and even whales, an inflated sealskin float on the line to tire the animal. The Thule people brought the kayak to Greenland, and it was the boat of every hunter on the west coast for seven centuries."),
    dict(key='UMIAQ', people='SOUTHEAST', base='UNIT_WORKBOAT', cls='UNITCLASS_WORKBOAT', set="Moves = Moves + 1, Cost = Cost * 3 / 4",
         name='Umiaq', help='South-East replacement for the Work Boat. 5 [ICON_MOVES] Movement instead of 4 and 25% cheaper.',
         strategy='The Umiaq works the sea resources like the Work Boat but reaches them sooner and costs less. On the narrow south-east coast, where the land gives little, it turns seals, fish and whales into the food of every new camp.',
         pedia="The umiaq, the umiak, is the large open boat of the Inuit: a light frame of driftwood lashed with thong and covered with the split skins of bearded seals or walrus, up to ten metres long and so light that a few people could carry it. Women rowed it, a man steered, and it carried a whole household with its tents, dogs and gear along the coast in summer; men also used it to hunt the bowhead whale. The people of Ammassalik travelled by umiaq far down the east coast and round Cape Farewell to trade."),
]
BUILDINGS = [
    dict(key='QAGGIQ', people='WEST', base='BUILDING_MONUMENT', cls='BUILDINGCLASS_MONUMENT', set="GoldMaintenance = 0",
         extra=["INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_GL1250_QAGGIQ', 'YIELD_FAITH', 1)"],
         name='Qaggiq', help='West Coast replacement for the Monument. +1 [ICON_PEACE] Faith as well as the +2 [ICON_CULTURE] Culture of the Monument; no maintenance.',
         strategy='The Qaggiq is a Monument that also brings faith and costs nothing to keep. Build it first in every camp: the culture pushes the borders out over the hunting grounds, the faith brings the pantheon sooner.',
         pedia="The qaggiq was the large communal house of an Inuit winter settlement, where the people gathered for feasts, games, drum songs and the seances of the angakkuq, the shaman. In the snow-house country of Canada it was a great snow house; in Greenland, where the Thule people lived in winter houses of stone and turf, the feasts were held in the largest house or in a hall built for them. Drum-song duels, in which two men settled a quarrel by mocking each other in song before the whole settlement, were held there."),
]
DONOR_CIVS = {'AVANERSUAQ': 'CIVILIZATION_SHOSHONE', 'DISKO': 'CIVILIZATION_POLYNESIA', 'WEST': 'CIVILIZATION_INCA', 'SOUTHEAST': 'CIVILIZATION_CARTHAGE'}
# the donors' own unique units are unhooked; none of them had a unique building, and their unique improvements (the Moai of
# Polynesia, the Terrace Farm of the Inca) are given to the barbarians, who build nothing, so that nobody has them
DROP_UNITS = [('CIVILIZATION_SHOSHONE', 'UNIT_SHOSHONE_PATHFINDER'), ('CIVILIZATION_SHOSHONE', 'UNIT_SHOSHONE_COMANCHE_RIDERS'),
              ('CIVILIZATION_POLYNESIA', 'UNIT_POLYNESIAN_MAORI_WARRIOR'), ('CIVILIZATION_INCA', 'UNIT_INCAN_SLINGER'),
              ('CIVILIZATION_CARTHAGE', 'UNIT_CARTHAGINIAN_FOREST_ELEPHANT'), ('CIVILIZATION_CARTHAGE', 'UNIT_CARTHAGINIAN_QUINQUEREME')]
UNIT_CHILD_TABLES = [('Unit_AITypes', 'UnitAIType'), ('Unit_Flavors', 'FlavorType, Flavor'), ('Unit_ClassUpgrades', 'UnitClassType'), ('Unit_FreePromotions', 'PromotionType'),
                     ('Unit_Builds', 'BuildType'), ('Unit_ResourceQuantityRequirements', 'ResourceType, Cost'), ('UnitGameplay2DScripts', 'SelectionSound, FirstSelectionSound')]
BUILDING_CHILD_TABLES = [('Building_Flavors', 'FlavorType, Flavor'), ('Building_YieldChanges', 'YieldType, Yield'), ('Building_ResourceYieldChanges', 'ResourceType, YieldType, Yield'),
                         ('Building_ClassesNeededInCity', 'BuildingClassType'), ('Building_LocalResourceOrs', 'ResourceType'), ('Building_LocalResourceAnds', 'ResourceType'),
                         ('Building_DomainFreeExperiences', 'DomainType, Experience'), ('Building_DomainProductionModifiers', 'DomainType, Modifier'),
                         ('Building_YieldModifiers', 'YieldType, Yield'), ('Building_RiverPlotYieldChanges', 'YieldType, Yield'), ('Building_SeaPlotYieldChanges', 'YieldType, Yield'),
                         ('Building_SeaResourceYieldChanges', 'YieldType, Yield')]

RULES = """
-- ---- the rules of Greenland 1250
-- Research stays on, but only the Ancient era can be researched, without Bronze Working (no bronze, no iron working: the iron of
-- the Inuit was the meteorite iron of Cape York). The other techs stay in the tree but cannot be researched (the Disable column;
-- deleting rows breaks references).
UPDATE Technologies SET Disable = 1 WHERE Era <> 'ERA_ANCIENT' OR Type = 'TECH_BRONZE_WORKING';
-- The Thule were boat people: Sailing (not the disabled Optics) lets land units embark onto the coast. Ocean needs Astronomy, which
-- nobody reaches; Disko Bay (the Polynesian trait) goes on the open sea from the start.
UPDATE Technologies SET AllowsEmbarking = 1 WHERE Type = 'TECH_SAILING';
-- The Lighthouse (+1 food on sea tiles) comes with Sailing instead of the disabled Optics: on this coast the sea feeds the camps.
UPDATE Buildings SET PrereqTech = 'TECH_SAILING' WHERE Type = 'BUILDING_LIGHTHOUSE';
-- The meteorite iron is seen and mined with Mining instead of the disabled Bronze Working.
UPDATE Resources SET TechReveal = 'TECH_MINING', TechCityTrade = 'TECH_MINING' WHERE Type = 'RESOURCE_IRON';
-- Pantheons only: faith accumulates and pantheons are founded as usual, but no religion can be founded (no religion slots on any map
-- size) and no Great Prophet is born from faith (the first one would need a million faith); the ancient ruin that grants the faith of
-- a Great Prophet is taken out.
UPDATE Worlds SET MaxActiveReligions = 0;
UPDATE Defines SET Value = 1000000 WHERE Name = 'RELIGION_MIN_FAITH_FIRST_PROPHET';
DELETE FROM HandicapInfo_Goodies WHERE GoodyType = 'GOODY_PROPHET_FAITH';
-- Tradition, Liberty and Honor open; Piety closed (an era nobody reaches); the later branches need eras beyond the tech cap.
UPDATE PolicyBranchTypes SET EraPrereq = 'ERA_FUTURE' WHERE Type = 'POLICY_BRANCH_PIETY';
-- Carthage's trait lets units cross mountains after a Great General: the inland ice (snow mountains) must stay impassable.
UPDATE Traits SET CrossesMountainsAfterGreatGeneral = 0 WHERE Type = 'TRAIT_PHOENICIAN_HERITAGE';
-- No donor trait gives a free unit (FreeUnit / FreeUnitPrereqTech are empty for all four), so nothing fires while the scenario loads.
"""


def sql():
    out = ["-- Greenland 1250: unique units and building of the four Thule peoples, cloned from the stock rows at load time, and the rules of",
           "-- the scenario (generated by text/build_text.py from text/uniques.py).", ""]
    for u in UNITS:
        t = f"UNIT_GL1250_{u['key']}"
        out += [f"-- {u['name']} ({u['people']}): {u['base']}",
                f"CREATE TEMP TABLE tmp_u AS SELECT * FROM Units WHERE Type = '{u['base']}';",
                f"UPDATE tmp_u SET ID = (SELECT MAX(ID) + 1 FROM Units), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_GL1250_{u['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {u['set']};",
                "INSERT INTO Units SELECT * FROM tmp_u; DROP TABLE tmp_u;"]
        for table, cols in UNIT_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (UnitType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE UnitType = '{u['base']}';")
        out.append("")
    out.append("-- replace the donors' unique units")
    for civ, unit in DROP_UNITS: out.append(f"DELETE FROM Civilization_UnitClassOverrides WHERE CivilizationType = '{civ}' AND UnitType = '{unit}';")
    for u in UNITS: out.append(f"INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) VALUES ('{DONOR_CIVS[u['people']]}', '{u['cls']}', 'UNIT_GL1250_{u['key']}');")
    out.append("")
    for b in BUILDINGS:
        t = f"BUILDING_GL1250_{b['key']}"
        out += [f"-- {b['name']} ({b['people']}): {b['base']}",
                f"CREATE TEMP TABLE tmp_b AS SELECT * FROM Buildings WHERE Type = '{b['base']}';",
                f"UPDATE tmp_b SET ID = (SELECT MAX(ID) + 1 FROM Buildings), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_GL1250_{b['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {b['set']};",
                "INSERT INTO Buildings SELECT * FROM tmp_b; DROP TABLE tmp_b;"]
        for table, cols in BUILDING_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (BuildingType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE BuildingType = '{b['base']}';")
        for stmt in b['extra']: out.append(stmt + ';')
        out.append(f"INSERT INTO Civilization_BuildingClassOverrides (CivilizationType, BuildingClassType, BuildingType) VALUES ('{DONOR_CIVS[b['people']]}', '{b['cls']}', '{t}');")
        out.append("")
    out += ["-- the donors' unique improvements to nobody (the barbarians build nothing); both also need Construction, beyond the cap",
            "UPDATE Improvements SET CivilizationType = 'CIVILIZATION_BARBARIAN' WHERE Type IN ('IMPROVEMENT_MOAI', 'IMPROVEMENT_TERRACE_FARM');"]
    out.append(RULES)
    return '\n'.join(out)
