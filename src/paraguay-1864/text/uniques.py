# Paraguay 1864: the unique units and buildings of the five sides (replacing the donor civilizations' own: Samurai and Zero, Longbowman
# and Ship of the Line, Berber Cavalry, Keshik and Khan, Mehal Sefari and Stele), with the SQL that clones them from the stock rows at mod
# load, and their English text.  Russian text is RU_UNIQUES in ru.py.
# Each unit/building keeps the stock 3D model, icon and tech; only stats, promotions, yields and text change.
# The event units stay the stock types the events name; only what a side builds itself is its unique.

# key, side, base unit, unit class, SQL column changes, free promotions, EN name / help / strategy / civilopedia
UNITS = [
    dict(key='CHATA', side='PAR', base='UNIT_FRIGATE', cls='UNITCLASS_FRIGATE', set="Combat = 16, Cost = 110, Moves = 3", promos=[],
         name='Chata', help='Paraguayan replacement for the Frigate. A towed gun barge: 110 [ICON_PRODUCTION] instead of 185, the same 28 [ICON_RANGED_STRENGTH] Ranged Strength, but 16 [ICON_STRENGTH] Combat Strength instead of 25 and 3 [ICON_MOVES] Movement instead of 5.',
         strategy='The Chata is a flat-bottomed barge with one heavy gun, sitting almost awash. Build it cheaply in numbers, keep it under the guns of Humaita or in the side channels, and let it shell whatever comes up the river. It cannot stand up to a frigate or an ironclad at close quarters.',
         pedia="The chatas were the Paraguayan navy's answer to Brazilian steam: flat-bottomed wooden barges, towed into position by a steamer, each carrying a single 8-inch gun, with the crew sitting almost at the waterline. Hard to hit, they fought at Riachuelo in June 1865 and harried the Allied fleet on the Parana and the Paraguay for the rest of the war; in March 1868 canoes and chatas even tried to board the Brazilian ironclads at Tayi."),
    dict(key='VOLUNTARIOS', side='BRA', base='UNIT_RIFLEMAN', cls='UNITCLASS_RIFLEMAN', set="Cost = 190", promos=[],
         name='Voluntarios da Patria', help='Brazilian replacement for the Rifleman. 190 [ICON_PRODUCTION] instead of 225.',
         strategy='The Voluntarios da Patria are the mass infantry of the Empire: the same rifle battalions as the line, raised more cheaply. Build them everywhere and send them south.',
         pedia="On 7 January 1865 a decree of Pedro II created the corps of Voluntarios da Patria, volunteers who were promised land, pay and a pension. Patriotic enthusiasm filled the first battalions; later ones were made up with conscripts, National Guardsmen and freed slaves. About 55,000 Voluntarios served in the war, the backbone of the Brazilian army at Tuyuti, Curupayty and Lomas Valentinas."),
    dict(key='LINEA', side='ARG', base='UNIT_RIFLEMAN', cls='UNITCLASS_RIFLEMAN', set="Cost = 240", promos=['PROMOTION_DRILL_1'],
         name='Line Battalion', help='Argentine replacement for the Rifleman. The Drill I promotion (+15% in rough terrain); 240 [ICON_PRODUCTION] instead of 225.',
         strategy='The Line Battalions are the veteran regulars of the Argentine Republic, hardened in the civil wars and on the Indian frontier. Use them where the ground is broken: in the woods and swamps of the Paraguayan south.',
         pedia="The battalions of the line, the regular infantry of the Argentine army, had fought at Cepeda and Pavon and on the frontier against the Ranqueles and the Pampas. In 1865 Mitre led them, with the National Guard battalions of Buenos Aires and the provinces, to Corrientes and Paraguay; they stormed Curupayty with the Brazilians on 22 September 1866 and lost some 4,000 men there."),
    dict(key='LANCEROS', side='COL', base='UNIT_LANCER', cls='UNITCLASS_LANCER', set="Combat = 28, Cost = 175", promos=[],
         name='Lanceros Orientales', help='Colorado replacement for the Lancer. 28 [ICON_STRENGTH] Combat Strength instead of 25; 175 [ICON_PRODUCTION] instead of 185.',
         strategy='The Lanceros Orientales are the horsemen of the Cruzada Libertadora. With the extra movement of the Colorados they reach any town of the Banda Oriental before its defenders do. Keep them out of cities and away from rifles in cover.',
         pedia="Venancio Flores's Cruzada Libertadora of 1863 was a war of horsemen: gauchos of the interior with lance, knife and a few carbines, who lived on the country's cattle and could ride a hundred kilometres in a day. Brazilian rifles and guns did the siege work at Paysandu; Flores's lancers held the open country. In 1865 the best of them formed the Division Oriental that marched to Corrientes."),
    dict(key='GUARDIA', side='BLA', base='UNIT_RIFLEMAN', cls='UNITCLASS_RIFLEMAN', set="Cost = 200", promos=['PROMOTION_COVER_1'],
         name='Guardia Nacional', help='Blanco replacement for the Rifleman. The Cover I promotion (+33% defence against ranged attacks); 200 [ICON_PRODUCTION] instead of 225.',
         strategy='The Guardia Nacional of Montevideo is raised to hold walls, not to march. Put it behind the defences of Montevideo and Paysandu and let the Brazilian guns waste their shot.',
         pedia="Behind the walls and the forty guns of Montevideo, the Blanco government of Atanasio Aguirre armed the city's National Guard, merchants' sons and artisans, some 3,500 to 4,000 men by the end of 1864. At Paysandu Leandro Gomez's 1,274 men held out from 3 December 1864 to 2 January 1865 against Flores's army and the Brazilian squadron."),
]
# key, side, base building, building class, SQL column changes, extra rows (table, statement) after cloning, EN text
BUILDINGS = [
    dict(key='CASAMATA', side='PAR', base='BUILDING_CASTLE', cls='BUILDINGCLASS_CASTLE', set="Defense = 1000, ExtraCityHitPoints = 50, Cost = 200", extra=[],
         name='Casemate Battery', help='Paraguayan replacement for the Castle. +10 [ICON_STRENGTH] City Defense Strength instead of +7 and +50 Hit Points instead of +25; 200 [ICON_PRODUCTION] instead of 160.',
         strategy='The Casemate Battery makes a Paraguayan river town a fortress. Build it in Humaita first, then wherever the enemy fleet can come up the river.',
         pedia="Humaita, on a bend of the Paraguay above its mouth, was the strongest fortress of South America: a line of brick casemates and open batteries with some hundred guns, the London Battery the strongest of them, and a chain boom stretched across the river on pontoons. With the trench lines of Curupayty and Tuyuti in front of it, it held the Allied armies and fleet in check from 1866 until it was abandoned in July 1868."),
    dict(key='ARSENAL_MARINHA', side='BRA', base='BUILDING_HARBOR', cls='BUILDINGCLASS_HARBOR', set="GoldMaintenance = 1",
         extra=[("Building_DomainFreeExperiences", "INSERT INTO Building_DomainFreeExperiences (BuildingType, DomainType, Experience) VALUES ('BUILDING_PAR1864_ARSENAL_MARINHA', 'DOMAIN_SEA', 15)")],
         name='Naval Arsenal', help='Brazilian replacement for the Harbor. Naval units built here start with +15 XP, and 1 [ICON_GOLD] maintenance instead of 2.',
         strategy='The Naval Arsenal trains the crews of the imperial fleet. Build it in Rio Grande and Porto Alegre, and every frigate and ironclad leaves it with a head start.',
         pedia="The Arsenal de Marinha of Rio de Janeiro built and repaired the steamers of the Imperial Navy; from 1865 it built ironclads as well, the Tamandare, the Barroso and the Para-class monitors among them. With its training schools it gave Brazil the only modern navy of South America, the force that won at Riachuelo and forced the passage of Humaita."),
    dict(key='ADUANA', side='ARG', base='BUILDING_MARKET', cls='BUILDINGCLASS_MARKET', set="Cost = 100",
         extra=[("Building_YieldChanges", "UPDATE Building_YieldChanges SET Yield = 3 WHERE BuildingType = 'BUILDING_PAR1864_ADUANA' AND YieldType = 'YIELD_GOLD'")],
         name='Customs House', help='Argentine replacement for the Market. +3 [ICON_GOLD] Gold instead of +1, and the Market\'s +25% [ICON_GOLD] Gold.',
         strategy='The Customs House turns trade into money for the war. Build it in Buenos Aires and the river ports first.',
         pedia="The customs house of Buenos Aires, through which passed almost all the trade of the Plata, was the treasury of the Argentine Republic: import and export duties paid for most of the national budget. Mitre financed his share of the war with them and with loans raised in London and from the Banco de la Provincia."),
    dict(key='ESTANCIA', side='COL', base='BUILDING_STABLE', cls='BUILDINGCLASS_STABLE', set="Cost = 80, GoldMaintenance = 0", extra=[],
         name='Estancia', help='Colorado replacement for the Stable. 80 [ICON_PRODUCTION] instead of 100, and no maintenance.',
         strategy='The Estancia raises horses and riders for the Colorado army at no cost. Build it in every town of the interior.',
         pedia="The estancias, the great cattle ranches of the Banda Oriental, were the base of every Uruguayan army of the nineteenth century: the caudillos raised their followings among the gauchos and peons of the estancias, and the herds fed and mounted them on campaign."),
    dict(key='CIUDADELA', side='BLA', base='BUILDING_WALLS', cls='BUILDINGCLASS_WALLS', set="Defense = 800, ExtraCityHitPoints = 75", extra=[],
         name='Ciudadela', help='Blanco replacement for the Walls. +8 [ICON_STRENGTH] City Defense Strength instead of +5, and +75 Hit Points instead of +50.',
         strategy='The Ciudadela makes every Blanco town a place to be besieged, not stormed. Build it first in Montevideo and Paysandu.',
         pedia="The Ciudadela, the citadel of the Spanish walls of Montevideo, stood at the gate of the old city. The walls themselves had been pulled down from 1829, but the Blanco government ringed the city with new trenches and batteries in 1864, and Montevideo had already held out against a nine-year siege, the Guerra Grande of 1843-1851."),
]
# the donors' traits, improvements and AI personalities (the audit of the dead donor effects, v4)
RULES = """
-- Paraguay (Japan): no atolls on the map and no sea resource in Paraguay, so the culture from Atolls and Fishing Boats goes; the infantry
-- moves double through the forests and jungles of the Chaco, the Neembucu and the Cordillera instead.
DELETE FROM Trait_UnimprovedFeatureYieldChanges WHERE TraitType = 'TRAIT_FIGHT_WELL_DAMAGED';
DELETE FROM Trait_ImprovementYieldChanges WHERE TraitType = 'TRAIT_FIGHT_WELL_DAMAGED';
INSERT INTO Trait_FreePromotionUnitCombats (TraitType, UnitCombatType, PromotionType) VALUES ('TRAIT_FIGHT_WELL_DAMAGED', 'UNITCOMBAT_GUN', 'PROMOTION_WOODSMAN');
-- Brazil (England): no spies in this era; the +2 movement for ships and embarked land units is the ability.
UPDATE Traits SET ExtraSpies = 0 WHERE Type = 'TRAIT_OCEAN_MOVEMENT';
-- Colorados (Mongolia): there are no city-states; the gaucho lancers of the Cruzada charge in the open campo instead.
UPDATE Traits SET CityStateCombatModifier = 0 WHERE Type = 'TRAIT_TERROR';
INSERT INTO Trait_FreePromotionUnitCombats (TraitType, UnitCombatType, PromotionType) VALUES ('TRAIT_TERROR', 'UNITCOMBAT_MOUNTED', 'PROMOTION_SHOCK_1');
-- Argentina (Morocco): the Kasbah goes to the barbarians, who build nothing (it could never be built here, but its icon was on the load screen).
UPDATE Improvements SET CivilizationType = 'CIVILIZATION_BARBARIAN' WHERE Type = 'IMPROVEMENT_KASBAH';
-- AI personality: Pedro II carried the land war to Humaita (stock Elizabeth: offence 3, training 5).
UPDATE Leader_Flavors SET Flavor = 6 WHERE LeaderType = 'LEADER_ELIZABETH' AND FlavorType = 'FLAVOR_OFFENSE';
UPDATE Leader_Flavors SET Flavor = 6 WHERE LeaderType = 'LEADER_ELIZABETH' AND FlavorType = 'FLAVOR_MILITARY_TRAINING';
"""
# the donor civilizations, whose own uniques are unhooked
DONOR_CIVS = {'PAR': 'CIVILIZATION_JAPAN', 'BRA': 'CIVILIZATION_ENGLAND', 'ARG': 'CIVILIZATION_MOROCCO', 'COL': 'CIVILIZATION_MONGOL', 'BLA': 'CIVILIZATION_ETHIOPIA'}
UNIT_CHILD_TABLES = [('Unit_AITypes', 'UnitAIType'), ('Unit_Flavors', 'FlavorType, Flavor'), ('Unit_ClassUpgrades', 'UnitClassType'), ('Unit_FreePromotions', 'PromotionType'),
                     ('Unit_Builds', 'BuildType'), ('Unit_ResourceQuantityRequirements', 'ResourceType, Cost'),
                     ('UnitGameplay2DScripts', 'SelectionSound, FirstSelectionSound')]   # a unit without a 2D-scripts row crashes the game when selected
BUILDING_CHILD_TABLES = [('Building_Flavors', 'FlavorType, Flavor'), ('Building_YieldChanges', 'YieldType, Yield'), ('Building_ResourceYieldChanges', 'ResourceType, YieldType, Yield'),
                         ('Building_ClassesNeededInCity', 'BuildingClassType'), ('Building_LocalResourceOrs', 'ResourceType'), ('Building_DomainFreeExperiences', 'DomainType, Experience'),
                         ('Building_YieldModifiers', 'YieldType, Yield'), ('Building_RiverPlotYieldChanges', 'YieldType, Yield'), ('Building_SeaPlotYieldChanges', 'YieldType, Yield'),
                         ('Building_UnitCombatProductionModifiers', 'UnitCombatType, Modifier')]


def sql():
    out = ["-- Paraguay 1864: unique units and buildings of the five sides, cloned from the stock rows at load time (generated by text/build_text.py).",
           "-- The donor civilizations' own uniques are unhooked; stock 3D models, icons, techs and upgrade paths are kept.", ""]
    for u in UNITS:
        t = f"UNIT_PAR1864_{u['key']}"
        out += [f"-- {u['name']} ({u['side']}): {u['base']}",
                f"CREATE TEMP TABLE tmp_u AS SELECT * FROM Units WHERE Type = '{u['base']}';",
                f"UPDATE tmp_u SET ID = (SELECT MAX(ID) + 1 FROM Units), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_PAR1864_{u['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {u['set']};",
                "INSERT INTO Units SELECT * FROM tmp_u; DROP TABLE tmp_u;"]
        for table, cols in UNIT_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (UnitType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE UnitType = '{u['base']}';")
        for p in u['promos']: out.append(f"INSERT INTO Unit_FreePromotions (UnitType, PromotionType) VALUES ('{t}', '{p}');")
        out.append("")
    out.append("-- replace the donors' unique units")
    for civ in DONOR_CIVS.values(): out.append(f"DELETE FROM Civilization_UnitClassOverrides WHERE CivilizationType = '{civ}';")
    for u in UNITS: out.append(f"INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) VALUES ('{DONOR_CIVS[u['side']]}', '{u['cls']}', 'UNIT_PAR1864_{u['key']}');")
    out.append("")
    for b in BUILDINGS:
        t = f"BUILDING_PAR1864_{b['key']}"
        out += [f"-- {b['name']} ({b['side']}): {b['base']}",
                f"CREATE TEMP TABLE tmp_b AS SELECT * FROM Buildings WHERE Type = '{b['base']}';",
                f"UPDATE tmp_b SET ID = (SELECT MAX(ID) + 1 FROM Buildings), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_PAR1864_{b['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {b['set']};",
                "INSERT INTO Buildings SELECT * FROM tmp_b; DROP TABLE tmp_b;"]
        for table, cols in BUILDING_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (BuildingType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE BuildingType = '{b['base']}';")
        for table, stmt in b['extra']: out.append(stmt + ';')
        out.append("")
    out.append("-- replace the donors' unique buildings")
    for civ in DONOR_CIVS.values(): out.append(f"DELETE FROM Civilization_BuildingClassOverrides WHERE CivilizationType = '{civ}';")
    for b in BUILDINGS: out.append(f"INSERT INTO Civilization_BuildingClassOverrides (CivilizationType, BuildingClassType, BuildingType) VALUES ('{DONOR_CIVS[b['side']]}', '{b['cls']}', 'BUILDING_PAR1864_{b['key']}');")
    out.append(RULES)
    return '\n'.join(out)
