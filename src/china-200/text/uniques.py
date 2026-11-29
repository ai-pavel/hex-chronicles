# China 200: the unique units and buildings of the seven sides and the Imperial Court (replacing the donor civilizations' own:
# Chu-Ko-Nu and Paper Maker, Hoplite and Companion Cavalry, Longbowman and Ship of the Line, Naresuan's Elephant and Wat, Slinger,
# Keshik and Khan, Mehal Sefari and Stele), with the SQL that clones them from the stock rows at mod load, and their English text.
# Russian text is RU_UNIQUES in ru.py.
# Each unit/building keeps the stock 3D model and tech; the icons are the scenario's own (art/build_art.py). The event units stay the
# stock types the events name; only what a side builds itself is its unique.

# key, side, base unit, unit class, SQL column changes, free promotions, EN name / help / strategy / civilopedia
UNITS = [
    dict(key='HUBAO', side='CAO', base='UNIT_HORSEMAN', cls='UNITCLASS_HORSEMAN', set="Combat = 14, Cost = 85", promos=['PROMOTION_SHOCK_1'],
         name='Tiger and Leopard Cavalry', help='Replaces the Horseman for the Han Court. 14 [ICON_STRENGTH] Combat Strength instead of 12 and the Shock I promotion (+15% in open terrain); 85 [ICON_PRODUCTION] instead of 75.',
         strategy='The Tiger and Leopard Cavalry are the best horsemen of the age. Keep them with the main army on the plains of the Yellow River, where Shock I counts, and use them to finish off what the infantry has broken.',
         pedia="The Tiger and Leopard Cavalry (hubao qi) were Cao Cao's guard horse, picked men commanded by his kinsman Cao Chun. According to the Sanguozhi they rode with Cao Cao at the siege of Nanpi in 205, where Yuan Tan was killed, and at White Wolf Mountain in 207, where they took the Wuhuan chief Tadun; at Changban in 208 they pursued Liu Bei's flight from Jing."),
    dict(key='XIANDENG', side='YUAN', base='UNIT_COMPOSITE_BOWMAN', cls='UNITCLASS_COMPOSITE_BOWMAN', set="RangedCombat = 12", promos=['PROMOTION_COVER_1'],
         name='Xiandeng Crossbowmen', help='Replaces the Composite Bowman for Hebei. 12 [ICON_RANGED_STRENGTH] Ranged Strength instead of 11 and the Cover I promotion (+33% defence against ranged attacks).',
         strategy='The Xiandeng Crossbowmen stand in the front line and shoot. Put them behind a river or on a hill before the enemy horse and let them wear it down.',
         pedia="Xiandeng, 'the first to climb the walls', was the name of the vanguard role. At Jieqiao in 191 or 192 Yuan Shao's general Qu Yi led eight hundred men as the xiandeng, with a thousand strong crossbows on their flanks, against Gongsun Zan's cavalry and the White Horse Followers, and broke them (Yingxiong ji, quoted by Pei Songzhi in the Sanguozhi). Crossbows were the main missile weapon of every Han army."),
    dict(key='MENGCHONG', side='SUN', base='UNIT_TRIREME', cls='UNITCLASS_TRIREME', set="Combat = 13, Cost = 50", promos=[],
         name='Mengchong', help='Replaces the Trireme for Jiangdong. 13 [ICON_STRENGTH] Combat Strength instead of 10; 50 [ICON_PRODUCTION] instead of 45.',
         strategy='The Mengchong is a fast, armoured attack boat. With the extra moves of Jiangdong it can strike anywhere on the Yangtze and return to port in one turn.',
         pedia="Mengchong were narrow war boats covered with raw hides against arrows and fire, with oar ports and loopholes for crossbows, used to ram and break enemy lines. Before Red Cliffs, Huang Gai's fire attack was made with ten mengchong and doujian (fighting ships) filled with dry reeds and oil (Sanguozhi, biography of Zhou Yu). The Sun fleet on the Yangtze was the foundation of the state of Wu."),
    dict(key='LOUCHUAN', side='LIUBIAO', base='UNIT_TRIREME', cls='UNITCLASS_TRIREME', set="Combat = 15, Moves = 3, Cost = 55", promos=[],
         name='Louchuan', help='Replaces the Trireme for Jing. 15 [ICON_STRENGTH] Combat Strength instead of 10, but 3 [ICON_MOVES] Movement instead of 4; 55 [ICON_PRODUCTION] instead of 45.',
         strategy='The Louchuan is a floating fortress: slow, but strong enough to hold the river crossings of the Han and the Yangtze. Station it before Xiangyang and Jiangling.',
         pedia="The louchuan, 'tower ship', was the largest warship of the Han: a broad hull carrying two or three storeys of deck houses with crenellated walls, from which crossbowmen shot down on smaller craft. Han emperors had raised louchuan fleets for the southern wars since the second century BC. Liu Biao's Jing province kept a great fleet on the Han and the Yangtze; when Liu Cong surrendered in 208, it passed to Cao Cao and sailed with him to Red Cliffs."),
    dict(key='DONGZHOU', side='LIUZHANG', base='UNIT_SWORDSMAN', cls='UNITCLASS_SWORDSMAN', set="Cost = 60", promos=[],
         name='Dongzhou Soldiers', help='Replaces the Swordsman for Yi. 60 [ICON_PRODUCTION] instead of 75.',
         strategy='The Dongzhou Soldiers are cheap and numerous. Raise them in Chengdu and the basin towns to hold the passes of the north and the Yangtze gorges.',
         pedia="The Dongzhou soldiers were refugees from Nanyang and the Three Adjuncts around Chang'an who had fled into Yi province in the 190s, tens of thousands of families. Liu Yan and Liu Zhang enrolled their men as their own army. They crushed Zhao Wei's rebellion in 200-201, and the people of Yi complained of their violence; in 214 many of them went over to Liu Bei."),
    dict(key='XILIANG', side='MA', base='UNIT_HORSEMAN', cls='UNITCLASS_HORSEMAN', set="Combat = 15, Cost = 90", promos=[],
         name='Xiliang Cavalry', help='Replaces the Horseman for Xiliang. 15 [ICON_STRENGTH] Combat Strength instead of 12; 90 [ICON_PRODUCTION] instead of 75.',
         strategy='The Xiliang Cavalry is the strongest horse in China, and with the extra move of Xiliang the fastest. Strike from the Wei valley and ride away before the infantry arrives.',
         pedia="Liang province, the north-west frontier, had bred the Han's best cavalry for two centuries: Han Chinese settlers, Qiang and Di tribesmen and Xiongnu who fought on horseback with lance and bow. Dong Zhuo's army had come from there. In 211 Ma Chao, Han Sui and the generals of Guanzhong brought more than a hundred thousand men, most of them horse, against Cao Cao at Tong Pass."),
    dict(key='GUIZU', side='ZHANG', base='UNIT_SPEARMAN', cls='UNITCLASS_SPEARMAN', set="Cost = 50", promos=['PROMOTION_DRILL_1'],
         name='Ghost Soldiers', help='Replaces the Spearman for Hanzhong. The Drill I promotion (+15% in rough terrain); 50 [ICON_PRODUCTION] instead of 56.',
         strategy='The Ghost Soldiers fight best in the hills and passes of Hanzhong. Hold Yangping Pass and the valley roads with them; the bonus of Hanzhong against larger sides does the rest.',
         pedia="In Zhang Lu's Five Pecks of Rice church, newcomers who came to learn the Way were at first called guizu, 'ghost soldiers'; those who had mastered it became libationers (jijiu), who led the believers and ran the free lodges in place of officials (Sanguozhi, biography of Zhang Lu). For almost thirty years the church held Hanzhong with its own militia."),
]
# key, side, base building, building class, SQL column changes, extra rows after cloning, EN text. The Imperial Court has no side:
# a building of its own class that no side can build, placed in Xu by ui/China200_Production.lua and taken with the city.
BUILDINGS = [
    dict(key='TUNTIAN', side='CAO', base='BUILDING_GRANARY', cls='BUILDINGCLASS_GRANARY', set="Cost = 60",
         extra=["INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_C200_TUNTIAN', 'YIELD_PRODUCTION', 1)"],
         name='Tuntian Colony', help='Replaces the Granary for the Han Court. +1 [ICON_PRODUCTION] Production as well as the Granary\'s +2 [ICON_FOOD] Food.',
         strategy='The Tuntian Colony feeds and supplies the army at once. Build it everywhere on the plains.',
         pedia="In 196, when Cao Cao brought the emperor to Xu, Zao Zhi and Han Hao proposed that the empty land of the Central Plain be farmed by soldiers and settled refugees, who paid half their crop or more to the state. The first colony at Xu gathered a million hu of grain in its first year, and colonies were set up in every commandery. The tuntian system fed Cao Cao's armies through the wars with Yuan Shao."),
    dict(key='WUBAO', side='YUAN', base='BUILDING_BARRACKS', cls='BUILDINGCLASS_BARRACKS', set="GoldMaintenance = 0, Defense = 300", extra=[],
         name='Fortified Manor', help='Replaces the Barracks for Hebei. +3 [ICON_STRENGTH] City Defense Strength and no maintenance, as well as the Barracks\' +15 XP for land units.',
         strategy='The Fortified Manor turns the estates of the great families into recruiting grounds and strongholds. Build it in every town of Hebei.',
         pedia="In the disorder of the late Han, the great families of the north walled their estates into wubao, fortified manors of rammed earth with corner towers, and armed their tenants and clients as private troops (buqu). Yuan Shao, heir of four generations of the Three Excellencies, drew his officers and many of his soldiers from these families of Ji province."),
    dict(key='SHIPYARD', side='SUN', base='BUILDING_LIGHTHOUSE', cls='BUILDINGCLASS_LIGHTHOUSE', set="Cost = 70",
         extra=["INSERT INTO Building_DomainFreeExperiences (BuildingType, DomainType, Experience) VALUES ('BUILDING_C200_SHIPYARD', 'DOMAIN_SEA', 15)"],
         name='Jiangdong Shipyard', help='Replaces the Lighthouse for Jiangdong. Naval units built here start with +15 XP; 70 [ICON_PRODUCTION] instead of 75.',
         strategy='The Jiangdong Shipyard trains the crews of the river fleet. Build it in Chaisang, Moling and the other Yangtze ports.',
         pedia="The Sun family's power rested on the Yangtze. Their fleets were built and based at Chaisang, Jingkou and later Ruxu and Wuchang, and their generals Zhou Yu, Lü Meng and Lu Xun won their great victories on the river. Under Sun Quan a shipyard at Jianye built warships of several storeys, and the fleet of Wu numbered thousands of vessels when Jin conquered it in 280."),
    dict(key='ACADEMY', side='LIUBIAO', base='BUILDING_LIBRARY', cls='BUILDINGCLASS_LIBRARY', set="Cost = 70",
         extra=["INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_C200_ACADEMY', 'YIELD_CULTURE', 2)"],
         name='Xiangyang Academy', help='Replaces the Library for Jing. +2 [ICON_CULTURE] Culture; 70 [ICON_PRODUCTION] instead of 75.',
         strategy='The Xiangyang Academy draws the scholars who fled the wars of the north. Build it in Xiangyang and the large towns of Jing.',
         pedia="Liu Biao, himself a noted scholar, made Xiangyang a refuge for the learned men of the north. He founded schools, gathered books, and had Song Zhong and Qiwu Kai edit the classics and write new commentaries, the 'new learning of Jing'. Zhuge Liang, Pang Tong and Xu Shu studied in the circle around Xiangyang in the years before 208."),
    dict(key='DUJIANGYAN', side='LIUZHANG', base='BUILDING_WATERMILL', cls='BUILDINGCLASS_WATERMILL', set="Cost = 70",
         extra=["UPDATE Building_YieldChanges SET Yield = 3 WHERE BuildingType = 'BUILDING_C200_DUJIANGYAN' AND YieldType = 'YIELD_FOOD'"],
         name='Dujiangyan Channels', help='Replaces the Water Mill for Yi. +3 [ICON_FOOD] Food instead of +2, and the Water Mill\'s +1 [ICON_PRODUCTION] Production; 70 [ICON_PRODUCTION] instead of 75.',
         strategy='The Dujiangyan Channels make the river towns of the basin the granary of the south-west. Build them in Chengdu and every town on a river.',
         pedia="About 256 BC Li Bing, the Qin governor of Shu, built the Dujiangyan weir on the Min river where it leaves the mountains: a levee of bamboo baskets filled with stones split the river into an outer flood channel and an inner channel cut through a hill to water the Chengdu plain. The plain became 'the land of abundance' (tianfu zhi guo), as Zhuge Liang called it in the Longzhong plan."),
    dict(key='PASTURE', side='MA', base='BUILDING_STABLE', cls='BUILDINGCLASS_STABLE', set="Cost = 80, GoldMaintenance = 0", extra=[],
         name='Horse Pasture', help='Replaces the Stable for Xiliang. 80 [ICON_PRODUCTION] instead of 100, and no maintenance.',
         strategy='The Horse Pasture mounts the Xiliang riders at no cost. Build it in every town of the north-west.',
         pedia="The grasslands of Liang province and the Hexi corridor were the horse country of the Han. The imperial stud farms of the north-west had bred the army's remounts since the Former Han, and the Qiang and Di herdsmen traded horses to the frontier garrisons. The armies of Dong Zhuo, Ma Teng and Han Sui rode them."),
    dict(key='YISHE', side='ZHANG', base='BUILDING_MONUMENT', cls='BUILDINGCLASS_MONUMENT', set="GoldMaintenance = 0",
         extra=["INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_C200_YISHE', 'YIELD_FOOD', 1)"],
         name='Charity Lodge', help='Replaces the Monument for Hanzhong. +1 [ICON_FOOD] Food as well as the Monument\'s +2 [ICON_CULTURE] Culture, and no maintenance.',
         strategy='The Charity Lodge feeds the faithful and the travellers on the roads of Hanzhong. Build it in every town first.',
         pedia="The libationers of the Five Pecks of Rice set up charity lodges (yishe) along the roads of Hanzhong, with rice and meat hung up for travellers to take as much as they needed; those who took too much, it was said, would fall ill by the spirits' punishment. Refugees from Guanzhong, tens of thousands of families, came to Hanzhong under Zhang Lu's rule (Sanguozhi, biography of Zhang Lu)."),
    dict(key='COURT', side=None, base='BUILDING_MONUMENT', cls='BUILDINGCLASS_C200_COURT',
         set="Cost = -1, FaithCost = -1, PrereqTech = NULL, GoldMaintenance = 0, NeverCapture = 0, ConquestProb = 100, NukeImmune = 1, Defense = 500, ExtraCityHitPoints = 50, GreatGeneralRateModifier = 25, HurryCostModifier = -1",
         extra=["DELETE FROM Building_YieldChanges WHERE BuildingType = 'BUILDING_C200_COURT'",
                "INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_C200_COURT', 'YIELD_CULTURE', 4)",
                "INSERT INTO Building_YieldChanges (BuildingType, YieldType, Yield) VALUES ('BUILDING_C200_COURT', 'YIELD_GOLD', 4)"],
         name='The Imperial Court', help='The court of Emperor Xian at Xu. +4 [ICON_CULTURE] Culture, +4 [ICON_GOLD] Gold, +5 [ICON_STRENGTH] City Defense Strength, +50 Hit Points and +25% Great General points. It cannot be built: it passes to whoever takes Xu, and the events that act in the Emperor\'s name (the Chancellorship, the Duke and King of Wei, the abdication) go to its holder. It ends with the Han in 220.',
         strategy='Whoever holds Xu holds the Emperor, and with him the right to give orders in his name. Defend Xu, or take it.',
         pedia="In 196 Cao Cao brought Emperor Xian, the last emperor of the Han, from the ruins of Luoyang to Xu in Yingchuan, which became the capital of the empire. 'Holding the Son of Heaven to command the feudal lords' gave Cao Cao the authority of the throne: titles, appointments and campaigns were made in the Emperor's name. The court stayed at Xu until the emperor abdicated in favour of Cao Pi in the 10th month of 220."),
]
# the Inca Terrace Farm stays with Yi (Inca) as the terraced fields of the Sichuan hills: its names and texts are replaced (Russian in
# RU_TERRACE in ru.py); the stone terraces of its model stand for the banked fields of the basin
TERRACE = dict(name='Terraced Fields of Shu', build='Construct [LINK=IMPROVEMENT_TERRACE_FARM]Terraced Fields of Shu[\\LINK]',
    texts={'TXT_KEY_CIV5_IMPROVEMENTS_TERRACE_FARM_HELP': 'The Terraced Fields of Shu can only be built on hills and need no fresh water. +1 [ICON_FOOD] Food, and +1 [ICON_FOOD] Food for each adjacent mountain.',
           'TXT_KEY_CIV5_IMPROVEMENTS_TERRACE_FARM_TEXT': "The Sichuan basin is a floor of rich plain ringed by low red hills, and the hills were farmed as well as the plain. Their slopes were cut into level fields held up by banks of earth and stone, watered from ponds and springs and climbing in steps up the valley sides. Pottery models of fields and ponds from the Eastern Han tombs of Sichuan and Hanzhong show the care given to water and land in Shu; the word titian, ladder fields, was first written down only under the Song, a thousand years later."})
# the donors' traits and AI personalities (the audit of the dead donor effects, v3)
RULES = """
-- Jiangdong (England): no spies in the Classical era; the +2 movement for ships and embarked land units is the ability.
UPDATE Traits SET ExtraSpies = 0 WHERE Type = 'TRAIT_OCEAN_MOVEMENT';
-- AI personalities: Cao Cao, the aggressor of 200, plays for war (stock Wu Zetian: offence 5, training 4, war 4); Sun Quan campaigned
-- against Huang Zu (offence 3); Liu Zhang was a passive ruler behind his passes (offence 6, defence 5, war 5).
UPDATE Leader_Flavors SET Flavor = 8 WHERE LeaderType = 'LEADER_WU_ZETIAN' AND FlavorType = 'FLAVOR_OFFENSE';
UPDATE Leader_Flavors SET Flavor = 7 WHERE LeaderType = 'LEADER_WU_ZETIAN' AND FlavorType = 'FLAVOR_MILITARY_TRAINING';
UPDATE Leader_MajorCivApproachBiases SET Bias = 6 WHERE LeaderType = 'LEADER_WU_ZETIAN' AND MajorCivApproachType = 'MAJOR_CIV_APPROACH_WAR';
UPDATE Leader_Flavors SET Flavor = 6 WHERE LeaderType = 'LEADER_ELIZABETH' AND FlavorType = 'FLAVOR_OFFENSE';
UPDATE Leader_Flavors SET Flavor = 4 WHERE LeaderType = 'LEADER_PACHACUTI' AND FlavorType = 'FLAVOR_OFFENSE';
UPDATE Leader_Flavors SET Flavor = 7 WHERE LeaderType = 'LEADER_PACHACUTI' AND FlavorType = 'FLAVOR_DEFENSE';
UPDATE Leader_MajorCivApproachBiases SET Bias = 3 WHERE LeaderType = 'LEADER_PACHACUTI' AND MajorCivApproachType = 'MAJOR_CIV_APPROACH_WAR';
"""
# the donor civilizations, whose own uniques are unhooked
DONOR_CIVS = {'CAO': 'CIVILIZATION_CHINA', 'YUAN': 'CIVILIZATION_GREECE', 'SUN': 'CIVILIZATION_ENGLAND', 'LIUBIAO': 'CIVILIZATION_SIAM',
              'LIUZHANG': 'CIVILIZATION_INCA', 'MA': 'CIVILIZATION_MONGOL', 'ZHANG': 'CIVILIZATION_ETHIOPIA'}
UNIT_CHILD_TABLES = [('Unit_AITypes', 'UnitAIType'), ('Unit_Flavors', 'FlavorType, Flavor'), ('Unit_ClassUpgrades', 'UnitClassType'), ('Unit_FreePromotions', 'PromotionType'),
                     ('Unit_Builds', 'BuildType'), ('Unit_ResourceQuantityRequirements', 'ResourceType, Cost'),
                     ('UnitGameplay2DScripts', 'SelectionSound, FirstSelectionSound')]   # a unit without a 2D-scripts row crashes the game when selected
BUILDING_CHILD_TABLES = [('Building_Flavors', 'FlavorType, Flavor'), ('Building_YieldChanges', 'YieldType, Yield'), ('Building_ResourceYieldChanges', 'ResourceType, YieldType, Yield'),
                         ('Building_ClassesNeededInCity', 'BuildingClassType'), ('Building_LocalResourceOrs', 'ResourceType'), ('Building_DomainFreeExperiences', 'DomainType, Experience'),
                         ('Building_YieldModifiers', 'YieldType, Yield'), ('Building_RiverPlotYieldChanges', 'YieldType, Yield'), ('Building_SeaPlotYieldChanges', 'YieldType, Yield'),
                         ('Building_UnitCombatProductionModifiers', 'UnitCombatType, Modifier')]


def sql():
    out = ["-- China 200: unique units and buildings of the seven sides and the Imperial Court, cloned from the stock rows at load time (generated by text/build_text.py).",
           "-- The donor civilizations' own uniques are unhooked; stock 3D models, techs and upgrade paths are kept.", ""]
    for u in UNITS:
        t = f"UNIT_C200_{u['key']}"
        out += [f"-- {u['name']} ({u['side']}): {u['base']}",
                f"CREATE TEMP TABLE tmp_u AS SELECT * FROM Units WHERE Type = '{u['base']}';",
                f"UPDATE tmp_u SET ID = (SELECT MAX(ID) + 1 FROM Units), Type = '{t}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_C200_{u['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {u['set']};",
                "INSERT INTO Units SELECT * FROM tmp_u; DROP TABLE tmp_u;"]
        for table, cols in UNIT_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (UnitType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE UnitType = '{u['base']}';")
        for p in u['promos']: out.append(f"INSERT INTO Unit_FreePromotions (UnitType, PromotionType) VALUES ('{t}', '{p}');")
        out.append("")
    out.append("-- replace the donors' unique units (the Mongol Khan goes too: Xiliang has ordinary Great Generals)")
    for civ in DONOR_CIVS.values(): out.append(f"DELETE FROM Civilization_UnitClassOverrides WHERE CivilizationType = '{civ}';")
    for u in UNITS: out.append(f"INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) VALUES ('{DONOR_CIVS[u['side']]}', '{u['cls']}', 'UNIT_C200_{u['key']}');")
    out.append("")
    out += ["-- the Imperial Court: a class of its own, one in the world, never built",
            "INSERT INTO BuildingClasses (Type, DefaultBuilding, Description, MaxGlobalInstances) VALUES ('BUILDINGCLASS_C200_COURT', 'BUILDING_C200_COURT', 'TXT_KEY_BUILDING_C200_COURT', 1);", ""]
    for b in BUILDINGS:
        t = f"BUILDING_C200_{b['key']}"
        out += [f"-- {b['name']} ({b['side'] or 'whoever holds Xu'}): {b['base']}",
                f"CREATE TEMP TABLE tmp_b AS SELECT * FROM Buildings WHERE Type = '{b['base']}';",
                f"UPDATE tmp_b SET ID = (SELECT MAX(ID) + 1 FROM Buildings), Type = '{t}', BuildingClass = '{b['cls']}', Description = 'TXT_KEY_{t}', Civilopedia = 'TXT_KEY_CIV5_C200_{b['key']}_TEXT', Strategy = 'TXT_KEY_{t}_STRATEGY', Help = 'TXT_KEY_{t}_HELP', {b['set']};",
                "INSERT INTO Buildings SELECT * FROM tmp_b; DROP TABLE tmp_b;"]
        for table, cols in BUILDING_CHILD_TABLES:
            out.append(f"INSERT INTO {table} (BuildingType, {cols}) SELECT '{t}', {cols} FROM {table} WHERE BuildingType = '{b['base']}';")
        for stmt in b['extra']: out.append(stmt + ';')
        out.append("")
    out.append("-- replace the donors' unique buildings")
    for civ in DONOR_CIVS.values(): out.append(f"DELETE FROM Civilization_BuildingClassOverrides WHERE CivilizationType = '{civ}';")
    for b in BUILDINGS:
        if b['side']: out.append(f"INSERT INTO Civilization_BuildingClassOverrides (CivilizationType, BuildingClassType, BuildingType) VALUES ('{DONOR_CIVS[b['side']]}', '{b['cls']}', 'BUILDING_C200_{b['key']}');")
    out.append(RULES)
    return '\n'.join(out)
