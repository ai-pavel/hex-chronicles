# Indonesia 1500: the unique units and buildings of the eight kingdoms.  Two kinds: SQL clones of stock rows (base set) and
# renames of the donor civilization's own unique (base None, rename = text keys), e.g. Indonesia's Kris Swordsman becomes the Bhayangkara.
# The start is Medieval; the historical scenario stops after the Medieval era except Astronomy and Gunpowder (ui/Indonesia1500_Scenario.lua).
# Russian text is RU_UNIQUES and RU_RENAMES in ru.py.

UNITS = [
    dict(key='BHAYANGKARA', people='MAJAPAHIT', base=None, unit_type='UNIT_KRIS_SWORDSMAN', rename=['TXT_KEY_UNIT_INDONESIAN_KRIS_SWORDSMAN'], name='Bhayangkara', help='', strategy='', pedia='',
         texts={'TXT_KEY_UNIT_HELP_INDONESIAN_KRIS_SWORDSMAN': 'Classical Era melee unit whose kris gives it a hidden ability, revealed the first time it fights. Only Majapahit may build it. Replaces the Swordsman.',
                'TXT_KEY_UNIT_INDONESIAN_KRIS_SWORDSMAN_STRATEGY': 'The Bhayangkara replaces the Swordsman. Send it into combat as soon as possible: its first fight reveals which of the secret powers of the kris it carries.',
                'TXT_KEY_CIV5_INDONESIAN_KRIS_SWORDSMAN_TEXT': "The Bhayangkara were the royal guard of Majapahit. The Pararaton tells how in 1319 the young Gajah Mada, then a commander of the guard, led King Jayanagara out of the capital during the rebellion of Ra Kuti, hid him in a village and then put the revolt down; it was the start of the career that made him chief minister. The guards carried the kris, the asymmetric, often wavy-bladed dagger of Java, and Javanese tradition credited its blades with powers of their own."}),
    dict(key='JONG', people='DEMAK', base='UNIT_CARAVEL', cls='UNITCLASS_CARAVEL', set="Combat = Combat + 4", promos=[],
         name='Jong', help='Demak replacement for the Caravel. +4 [ICON_STRENGTH] Combat Strength (24 instead of 20).',
         strategy='The Jong is a stronger Caravel: it crosses the ocean, explores and fights other ships on better terms. Once Astronomy is in, build a fleet of them and carry the trade and the faith of Demak to the far islands.',
         pedia="Jong was the Javanese name of the great trading ship of the archipelago, from which the European word junk may derive. Portuguese writers of the early sixteenth century describe jong of several hundred tons with four masts and hulls of several layers of planking that their own guns could not pierce. The fleet that Demak and Jepara sent against Portuguese Malacca in 1513 under Pati Unus was built around such ships; it was defeated."),
    dict(key='KUJANG', people='SUNDA', base='UNIT_PIKEMAN', cls='UNITCLASS_PIKEMAN', set="Combat = Combat + 1", promos=['PROMOTION_COVER_1'],
         name='Pasukan Kujang', help='Sunda replacement for the Pikeman. +1 [ICON_STRENGTH] Combat Strength (17 instead of 16) and the Cover I promotion: +33% defence against ranged attacks.',
         strategy='The Pasukan Kujang is a Pikeman that is harder to break and stands up better to archers. Hold the passes of the uplands and the pepper ports with it.',
         pedia="The kujang is the emblematic blade of the Sundanese: a curved, notched blade pierced with small holes, known from the time of the kingdom of Sunda and kept today as an heirloom and a symbol of West Java. It was above all a ritual object and an emblem of rank rather than a common weapon; the name is given here to the guards of Pakuan Pajajaran, who fought with spear, sword and shield."),
    dict(key='PENJAJAP', people='MALACCA', base=None, unit_type='UNIT_VENETIAN_GALLEASS', rename=['TXT_KEY_UNIT_VENETIAN_GALLEASS'], name='Penjajap', help='', strategy='', pedia='',
         texts={'TXT_KEY_UNIT_HELP_VENETIAN_GALLEASS': 'A powerful Medieval Era naval unit with a strong ranged attack. Better at attacking and defending than the Galleass it replaces, but more expensive. Only Malacca may build it.',
                'TXT_KEY_UNIT_VENETIAN_GALLEASS_STRATEGY': 'The Penjajap replaces the Galleass: a stronger ranged attack and more staying power at a higher price. Use it to keep the strait clear and to bombard coastal cities.',
                'TXT_KEY_CIV5_VENETIAN_GALLEASS_TEXT': "The penjajap was a Malay war galley: long, narrow and fast, with one or two masts and rows of oars or paddles, and light guns at the bow and stern. Portuguese writers of the sixteenth century met them in the fleets of Malacca and later of Johor and Aceh, and used the word themselves for the oared warships of the straits."}),
    dict(key='SHAHBANDAR', people='MALACCA', base=None, unit_type='UNIT_VENETIAN_MERCHANT', rename=['TXT_KEY_UNIT_VENETIAN_MERCHANT'], name='Shahbandar', help='', strategy='', pedia='',
         texts={'TXT_KEY_UNIT_HELP_VENETIAN_MERCHANT': "This Malaccan unique Great Person replaces the Great Merchant. Besides the ability to Conduct a Trade Mission, the Shahbandar can buy a City-State outright, bringing it under Malacca's control as a Puppet.",
                'TXT_KEY_UNIT_VENETIAN_MERCHANT_STRATEGY': "The Shahbandar is a unique Great Merchant. Besides the normal Great Merchant abilities, he can acquire a City-State outright, bringing it under Malacca's control as a puppet. He is expended when used in this way.",
                'TXT_KEY_CIV5_VENETIAN_MERCHANT_TEXT': "The shahbandar, from the Persian for 'lord of the port', was the harbour master of a Malay port. Malacca had four, according to Tomé Pires, each chosen from the merchants he served: one for the Gujaratis, one for the other traders of India, Bengal, Pegu and Pasai, one for the Javanese and the men of the eastern islands, and one for the Chinese and the Ryukyuans. They received the captains, assigned warehouses, saw the goods weighed and spoke for their merchants to the bendahara and the sultan."}),
    dict(key='GAJAH', people='ACEH', base='UNIT_SIAMESE_WARELEPHANT', cls='UNITCLASS_KNIGHT', set="Cost = Cost", promos=[],
         name='Gajah Perang', help='Aceh replacement for the Knight. Stronger than the Knight (25 [ICON_STRENGTH] instead of 20) but slower, with a bonus against mounted units. Needs no [ICON_RES_HORSE] Horses.',
         strategy='The Gajah Perang is the heavy cavalry of Sumatra: slow but powerful, able to move after attacking, and dangerous to any horseman. Keep it away from Pikemen and do not waste it on city walls.',
         pedia="Elephants were the royal war animals of the kingdoms of northern Sumatra; Ibn Battuta at Samudra in the fourteenth century and Tomé Pires in the sixteenth describe the elephants of their kings. Aceh made the most of them, and by the seventeenth century its sultans kept war elephants in their hundreds."),
    dict(key='PAHLAWAN', people='BRUNEI', base=None, unit_type='UNIT_DANISH_BERSERKER', rename=['TXT_KEY_UNIT_DANISH_BERSERKER'], name='Pahlawan', help='', strategy='', pedia='',
         texts={'TXT_KEY_CIV5_DENMARK_BERSERKER_HELP': 'Strong front-line land unit of the Medieval Era that specializes in attacks from the sea. Only Brunei may build it. Replaces the Longswordsman, but is available earlier.',
                'TXT_KEY_CIV5_DENMARK_BERSERKER_STRATEGY': 'The Pahlawan replaces the Longswordsman. It has +1 [ICON_MOVES] Movement and the Amphibious promotion, so it attacks from a Coast tile onto land with no penalty. Available after researching Metal Casting instead of Steel.',
                'TXT_KEY_CIV5_DENMARK_BERSERKER_TEXT': "Pahlawan is the Malay word for a hero or champion. The warriors of Brunei fought from their boats and went ashore with sword and shield; the raids along the coasts of Borneo and the Sulu Sea that Bruneian tradition credits to Sultan Bolkiah, Nakhoda Ragam, were their work."}),
    dict(key='TOWARANI', people='LUWU', base='UNIT_LONGSWORDSMAN', cls='UNITCLASS_LONGSWORDSMAN', set="Combat = Combat + 1", promos=['PROMOTION_SHOCK_1'],
         name='To Warani', help='Luwu replacement for the Longswordsman. +1 [ICON_STRENGTH] Combat Strength (22 instead of 21) and the Shock I promotion: +15% in open terrain.',
         strategy="The To Warani is a stronger Longswordsman, at its best in the open. With Luwu's double iron it can be fielded in numbers: use it to break the armies of the Bugis south.",
         pedia="To warani, 'the brave ones' in Bugis, were the warriors and champions of the rulers of South Sulawesi. Luwu armed its own from its iron, smelted from the ores of the hills around Lake Matano and forged into blades and spearheads that were traded across the archipelago."),
    dict(key='KORAKORA', people='TERNATE', base='UNIT_GALLEASS', cls='UNITCLASS_GALLEASS', set="Moves = Moves + 1, Cost = Cost * 3 / 4", promos=[],
         name='Kora-kora', help='Ternate replacement for the Galleass. +1 [ICON_MOVES] Movement and 25% cheaper (75 [ICON_PRODUCTION] instead of 100).',
         strategy='The Kora-kora is a fast, cheap Galleass. Build them in numbers to rule the straits between the clove islands and to strike the coasts of your rivals before they can gather a fleet.',
         pedia="The kora-kora was the war canoe of Maluku: a long, narrow hull with outriggers on both sides on which the paddlers sat in rows, a fighting deck above them, and gongs to keep the stroke. The largest carried a hundred paddlers and more. The sultans of Ternate and Tidore raised their fleets of kora-kora from their subject villages to collect tribute and to fight each other."),
]
BUILDINGS = [
    dict(key='CANDI', people='MAJAPAHIT', base=None, rename=['TXT_KEY_BUILDING_CANDI_DESC'], name='Candi', help='', strategy='', pedia='',   # kept under its own name, texts made Majapahit's
         texts={'TXT_KEY_BUILDING_CANDI_HELP': 'Unique Majapahit Garden replacement. +25% [ICON_GREAT_PEOPLE] Great People generation in this City, and +2 [ICON_PEACE] Faith for each World Religion that has at least 1 follower in the city.[NEWLINE][NEWLINE]Unlike the Garden the Candi does not have to be built next to a River or Lake.',
                'TXT_KEY_BUILDING_CANDI_STRATEGY': 'In addition to the regular abilities of the Garden, the Candi also provides +2 [ICON_PEACE] Faith for each World Religion that has at least 1 follower in the city. Only Majapahit may build it, and the city does not need to be next to a River or Lake.',
                'TXT_KEY_CIV5_BUILDINGS_CANDI_TEXT': "Candi is the Javanese word for a temple or shrine of stone or brick. Majapahit built them in red brick: the split gate of Wringin Lawang and the gateway of Bajang Ratu stand at Trowulan, the old capital, and the great temple complex of Panataran near Blitar, in use from the twelfth to the fifteenth century, served as the state temple of the kingdom."}),
    dict(key='MASJID', people='DEMAK', base='BUILDING_TEMPLE', cls='BUILDINGCLASS_TEMPLE', set="Cost = Cost",
         extra=[("Building_YieldChanges", "INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_IDN1500_MASJID', 'YIELD_CULTURE', 1)")],
         name='Masjid Agung', help='Demak replacement for the Temple. +1 [ICON_CULTURE] Culture in addition to the [ICON_PEACE] Faith of the Temple.',
         strategy='The Masjid Agung is a Temple that also brings culture. Build it in every city to spread the faith and push the borders out.',
         pedia="The Great Mosque of Demak, traditionally founded in 1479, is one of the oldest mosques of Java. Its three-tiered roof follows the Javanese pavilion rather than the domes of the Middle East, and it stands on four great pillars of teak; tradition says one of them was made by Sunan Kalijaga from chips of wood bound together, and that the Wali Songo, the nine saints of Java, met under its roof."),
    dict(key='PARIT', people='SUNDA', base='BUILDING_WALLS', cls='BUILDINGCLASS_WALLS', set="Defense = 800, ExtraCityHitPoints = 75, GoldMaintenance = 0", extra=[],
         name='Parit', help='Sunda replacement for the Walls. +8 [ICON_STRENGTH] Defense instead of +5 and +75 HP instead of +50. No maintenance.',
         strategy='The Parit makes a city much harder to take than ordinary walls. Build it in Pakuan and in the ports that face Demak.',
         pedia="Parit means a ditch or moat. The Batutulis inscription of 1533 records that Sri Baduga Maharaja had a moat dug around Pakuan Pajajaran, his capital on a ridge between the Ciliwung and Cisadane rivers near modern Bogor. The earthworks of the ruined city were still traced by Dutch travellers at the end of the seventeenth century."),
    dict(key='GUDANG', people='MALACCA', base='BUILDING_MARKET', cls='BUILDINGCLASS_MARKET', set="Cost = Cost",
         extra=[("Building_YieldChanges", "UPDATE Building_YieldChanges SET Yield = Yield + 1 WHERE BuildingType = 'BUILDING_IDN1500_GUDANG' AND YieldType = 'YIELD_GOLD'")],
         name='Gudang', help='Malacca replacement for the Market. +2 [ICON_GOLD] Gold instead of +1, as well as the +25% [ICON_GOLD] Gold of the Market.',
         strategy="The Gudang turns Malacca's trade into treasure. Build it first in every city you hold.",
         pedia="Gudang means a storehouse; the English word godown comes from it. In Malacca the merchants of every nation kept their goods in warehouses where pepper, cloth, porcelain and spices waited for the monsoon to turn. Tin from the Peninsula, cast into small ingots and coins, served as the city's money."),
    dict(key='KUTA', people='ACEH', base='BUILDING_CASTLE', cls='BUILDINGCLASS_CASTLE', set="GoldMaintenance = 0",
         extra=[("Building_YieldChanges", "INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_IDN1500_KUTA', 'YIELD_CULTURE', 1)")],
         name='Kuta', help='Aceh replacement for the Castle. +1 [ICON_CULTURE] Culture as well as the defence of the Castle. No maintenance.',
         strategy='The Kuta strengthens a city like a Castle and adds culture. Build it in the frontier cities and the pepper ports.',
         pedia="Kuta means a fort or fortified enclosure in Acehnese and Malay. The sultans of Aceh kept their palace, the dalam, behind walls and moats at Banda Aceh, and guarded the river mouths and the coast against the Portuguese with forts and cannon."),
    dict(key='KAMPONG', people='BRUNEI', base='BUILDING_LIGHTHOUSE', cls='BUILDINGCLASS_LIGHTHOUSE', set="GoldMaintenance = 0",
         extra=[("Building_SeaPlotYieldChanges", "INSERT INTO Building_SeaPlotYieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_IDN1500_KAMPONG', 'YIELD_PRODUCTION', 1)")],
         name='Kampong Ayer', help='Brunei replacement for the Lighthouse. No maintenance, and +1 [ICON_PRODUCTION] Production on sea tiles in addition to the +1 [ICON_FOOD] Food.',
         strategy='The Kampong Ayer makes every sea tile worth working: the coastal cities of Brunei grow and build from the water. Build it everywhere on the coast.',
         pedia="Kampong Ayer, the 'water village', is the town of houses on stilts in the Brunei river that was for centuries the city of Brunei itself. Antonio Pigafetta, who saw it with the survivors of Magellan's fleet in 1521, wrote that the whole city was built in the water except the houses of the king and certain chiefs, and that it had twenty-five thousand hearths."),
    dict(key='PANRE', people='LUWU', base='BUILDING_FORGE', cls='BUILDINGCLASS_FORGE', set="Cost = Cost",
         extra=[("Building_ResourceYieldChanges", "UPDATE Building_ResourceYieldChanges SET Yield = Yield + 1 WHERE BuildingType = 'BUILDING_IDN1500_PANRE' AND ResourceType = 'RESOURCE_IRON' AND YieldType = 'YIELD_PRODUCTION'")],
         name='Panre Bessi', help='Luwu replacement for the Forge. +2 [ICON_PRODUCTION] Production from Iron instead of +1, as well as the +15% [ICON_PRODUCTION] Production of land units.',
         strategy='The Panre Bessi makes the iron of Luwu work twice: more production from every iron tile, on top of the doubled iron of the kingdom. Build it in every city with iron near it.',
         pedia="Panre bessi, 'iron-smith' in Bugis, was the craftsman at the heart of Luwu's power. The smiths of Luwu worked the nickel-rich iron of the Lake Matano hills into blades whose pale pattern was prized for keris across the archipelago; Javanese keris makers knew the pattern metal as pamor Luwu."),
    dict(key='DUSUN', people='TERNATE', base='BUILDING_MARKET', cls='BUILDINGCLASS_MARKET', set="Cost = Cost",
         extra=[("Building_ResourceYieldChanges", "INSERT INTO Building_ResourceYieldChanges (BuildingType, ResourceType, YieldType, Yield) VALUES ('BUILDING_IDN1500_DUSUN', 'RESOURCE_SPICES', 'YIELD_GOLD', 1)"),
                ("Building_ResourceYieldChanges", "INSERT INTO Building_ResourceYieldChanges (BuildingType, ResourceType, YieldType, Yield) VALUES ('BUILDING_IDN1500_DUSUN', 'RESOURCE_CITRUS', 'YIELD_GOLD', 1)")],
         name='Dusun Cengkeh', help='Ternate replacement for the Market. +1 [ICON_GOLD] Gold from Spices and Citrus, as well as the yields of the Market.',
         strategy='The Dusun Cengkeh pays for itself wherever the spice trees grow. Build it in every city with Spices or Citrus near it.',
         pedia="Dusun cengkeh means a clove grove. Until the seventeenth century the clove tree grew only on Ternate, Tidore, Moti, Makian and Bacan, on the slopes of their volcanoes. The people of Maluku picked the buds, dried them in the sun and sold them to the junks from Java and Malacca, which carried them west as far as Venice."),
]
DONOR_CIVS = {'MAJAPAHIT': 'CIVILIZATION_INDONESIA', 'DEMAK': 'CIVILIZATION_ARABIA', 'SUNDA': 'CIVILIZATION_INCA', 'MALACCA': 'CIVILIZATION_VENICE',
              'ACEH': 'CIVILIZATION_OTTOMAN', 'BRUNEI': 'CIVILIZATION_DENMARK', 'LUWU': 'CIVILIZATION_RUSSIA', 'TERNATE': 'CIVILIZATION_POLYNESIA'}
# donor uniques that are unhooked (the others keep their rows: the Kris Swordsman, the Venetian Galleass and Merchant, the Berserker,
# the Candi; the Inca Terrace Farm stays with Sunda as the Sawah, renamed in build_text.py)
DROP_UNITS = [('CIVILIZATION_DENMARK', 'UNIT_DANISH_SKI_INFANTRY'), ('CIVILIZATION_ARABIA', 'UNIT_ARABIAN_CAMELARCHER'), ('CIVILIZATION_INCA', 'UNIT_INCAN_SLINGER'), ('CIVILIZATION_OTTOMAN', 'UNIT_OTTOMAN_JANISSARY'),
              ('CIVILIZATION_OTTOMAN', 'UNIT_OTTOMAN_SIPAHI'), ('CIVILIZATION_RUSSIA', 'UNIT_RUSSIAN_COSSACK'), ('CIVILIZATION_POLYNESIA', 'UNIT_POLYNESIAN_MAORI_WARRIOR')]
DROP_BUILDINGS = [('CIVILIZATION_ARABIA', 'BUILDING_BAZAAR'), ('CIVILIZATION_RUSSIA', 'BUILDING_KREPOST')]
UNIT_CHILD_TABLES = [('Unit_AITypes', 'UnitAIType'), ('Unit_Flavors', 'FlavorType, Flavor'), ('Unit_ClassUpgrades', 'UnitClassType'), ('Unit_FreePromotions', 'PromotionType'),
                     ('Unit_Builds', 'BuildType'), ('Unit_ResourceQuantityRequirements', 'ResourceType, Cost'), ('UnitGameplay2DScripts', 'SelectionSound, FirstSelectionSound')]
BUILDING_CHILD_TABLES = [('Building_Flavors', 'FlavorType, Flavor'), ('Building_YieldChanges', 'YieldType, Yield'), ('Building_ResourceYieldChanges', 'ResourceType, YieldType, Yield'),
                         ('Building_ClassesNeededInCity', 'BuildingClassType'), ('Building_LocalResourceOrs', 'ResourceType'), ('Building_LocalResourceAnds', 'ResourceType'),
                         ('Building_DomainFreeExperiences', 'DomainType, Experience'), ('Building_DomainProductionModifiers', 'DomainType, Modifier'),
                         ('Building_YieldModifiers', 'YieldType, Yield'), ('Building_RiverPlotYieldChanges', 'YieldType, Yield'), ('Building_SeaPlotYieldChanges', 'YieldType, Yield'),
                         ('Building_SeaResourceYieldChanges', 'YieldType, Yield')]


def sql():
    out = ["-- Indonesia 1500: unique units and buildings of the eight kingdoms, cloned from the stock rows at load time (generated by text/build_text.py).",
           "-- Indonesia, Venice and Denmark keep their units (and Indonesia the Candi) under local names (text only); the other donor uniques are unhooked.", ""]
    for u in UNITS:
        if not u['base']: continue
        t = f"UNIT_IDN1500_{u['key']}"
        out += [f"-- {u['name']} ({u['people']}): {u['base']}",
                f"CREATE TEMP TABLE tmp_u AS SELECT * FROM Units WHERE Type = '{u['base']}';",
                f"UPDATE tmp_u SET ID = (SELECT MAX(ID) + 1 FROM Units), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_IDN1500_{u['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {u['set']};",
                "INSERT INTO Units SELECT * FROM tmp_u; DROP TABLE tmp_u;"]
        for table, cols in UNIT_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (UnitType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE UnitType = '{u['base']}';")
        for p in u['promos']: out.append(f"INSERT INTO Unit_FreePromotions (UnitType, PromotionType) VALUES ('{t}', '{p}');")
        out.append("")
    out.append("-- replace the donors' unique units")
    for civ, unit in DROP_UNITS: out.append(f"DELETE FROM Civilization_UnitClassOverrides WHERE CivilizationType = '{civ}' AND UnitType = '{unit}';")
    for u in UNITS:
        if u['base']: out.append(f"INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) VALUES ('{DONOR_CIVS[u['people']]}', '{u['cls']}', 'UNIT_IDN1500_{u['key']}');")
    out.append("")
    for b in BUILDINGS:
        if not b['base']: continue
        t = f"BUILDING_IDN1500_{b['key']}"
        out += [f"-- {b['name']} ({b['people']}): {b['base']}",
                f"CREATE TEMP TABLE tmp_b AS SELECT * FROM Buildings WHERE Type = '{b['base']}';",
                f"UPDATE tmp_b SET ID = (SELECT MAX(ID) + 1 FROM Buildings), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_IDN1500_{b['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {b['set']};",
                "INSERT INTO Buildings SELECT * FROM tmp_b; DROP TABLE tmp_b;"]
        for table, cols in BUILDING_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (BuildingType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE BuildingType = '{b['base']}';")
        for table, stmt in b['extra']: out.append(stmt + ';')
        out.append("")
    out.append("-- replace the donors' unique buildings")
    for civ, bld in DROP_BUILDINGS: out.append(f"DELETE FROM Civilization_BuildingClassOverrides WHERE CivilizationType = '{civ}' AND BuildingType = '{bld}';")
    for b in BUILDINGS:
        if b['base']: out.append(f"INSERT INTO Civilization_BuildingClassOverrides (CivilizationType, BuildingClassType, BuildingType) VALUES ('{DONOR_CIVS[b['people']]}', '{b['cls']}', 'BUILDING_IDN1500_{b['key']}');")
    out += ["", "-- Polynesia's Moai goes to the barbarians, who build nothing: Ternate builds the Dusun Cengkeh instead, in both scenarios (the",
            "-- Navigation it needed before is within reach of the Unbound scenario).",
            "UPDATE Improvements SET CivilizationType = 'CIVILIZATION_BARBARIAN' WHERE Type = 'IMPROVEMENT_MOAI';", ""]
    out += ["", "-- Venice gives its Merchant on Optics; Optics is known at the start, and the trait would fire while the scenario loads, before",
            "-- Malacca has a capital, and crash the game. The Shahbandar comes with Guilds instead.",
            "UPDATE Traits SET FreeUnitPrereqTech = 'TECH_GUILDS' WHERE Type = 'TRAIT_SUPER_CITY_STATE';", "",
            "-- Ternate (Polynesia): the combat bonus near Moai can never fire (the Moai is the barbarians'); it is taken out with it.",
            "UPDATE Traits SET NearbyImprovementCombatBonus = 0, NearbyImprovementBonusRange = 0, CombatBonusImprovement = NULL WHERE Type = 'TRAIT_WAYFINDING';", "",
            "-- AI personality: the Bugis of Luwu (Catherine) were seafarers more than scholars.",
            "UPDATE Leader_Flavors SET Flavor = 6 WHERE LeaderType = 'LEADER_CATHERINE' AND FlavorType = 'FLAVOR_NAVAL';",
            "UPDATE Leader_Flavors SET Flavor = 6 WHERE LeaderType = 'LEADER_CATHERINE' AND FlavorType = 'FLAVOR_SCIENCE';", ""]
    return '\n'.join(out)
