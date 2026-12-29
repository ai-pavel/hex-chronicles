-- Keep the industrial tree. Adapt the Deluxe sea travel, settlement and score weights.
UPDATE Defines SET Value=4 WHERE Name='EMBARKED_UNIT_MOVEMENT';
UPDATE Defines SET Value=150 WHERE Name='SETTLER_PRODUCTION_SPEED';
UPDATE Defines SET Value=2 WHERE Name='SCORE_LAND_MULTIPLIER';
UPDATE Defines SET Value=100 WHERE Name='SCORE_WONDER_MULTIPLIER';
UPDATE Technology_TradeRouteDomainExtraRange SET Range=95
 WHERE TechType='TECH_COMPASS' AND DomainType='DOMAIN_SEA';
UPDATE Units SET Moves=6 WHERE Type IN ('UNIT_CARAVEL','UNIT_GREAT_ADMIRAL');
UPDATE Units SET DefaultUnitAI='UNITAI_EXPLORE_SEA' WHERE Type='UNIT_GREAT_ADMIRAL';
UPDATE Units SET ObsoleteTech=NULL WHERE Type='UNIT_CARAVEL';
-- With only five land tiles on two of the islands the sea must feed the starting cities.
INSERT INTO Building_SeaPlotYieldChanges (BuildingType,YieldType,Yield)
 VALUES ('BUILDING_PALACE','YIELD_PRODUCTION',1);
-- Preserve BNW buildings which were parked before Smoky Skies pruned the modern tree.
UPDATE Buildings SET PrereqTech='TECH_ECONOMIC_IMPERIALISM' WHERE Type='BUILDING_HOTEL';
UPDATE Buildings SET PrereqTech='TECH_AIRSHIPS' WHERE Type='BUILDING_AIRPORT';
UPDATE Buildings SET PrereqTech='TECH_GOSPEL_OF_WEALTH' WHERE Type='BUILDING_TOURIST_CENTER';
UPDATE Buildings SET PrereqTech='TECH_CIVIL_DEFENSE' WHERE Type='BUILDING_STADIUM';

-- The Deluxe package supplies the cart model and atlas textures. Only this unit is needed.
INSERT INTO IconTextureAtlases (Atlas,IconSize,Filename,IconsPerRow,IconsPerColumn)
 SELECT 'DIS_TREASURE_ATLAS',size,'UnitPortraits'||size||'_DLC_07.dds',3,2
 FROM (SELECT 256 AS size UNION ALL SELECT 128 UNION ALL SELECT 80 UNION ALL SELECT 64 UNION ALL SELECT 45);
INSERT INTO IconTextureAtlases (Atlas,IconSize,Filename,IconsPerRow,IconsPerColumn)
 VALUES ('DIS_TREASURE_FLAGS',32,'UnitFlagAtlasWhite32_DLC_07.dds',3,2);
INSERT OR REPLACE INTO ArtDefine_StrategicView (StrategicViewType,TileType,Asset)
 VALUES ('ART_DEF_UNIT_U_SPANISH_TREASURE_CART','Unit','SV_Treasure.dds');
INSERT INTO UnitClasses (Type,Description,DefaultUnit)
 VALUES ('UNITCLASS_TREASURE','TXT_KEY_DIS_TREASURE','UNIT_TREASURE');
INSERT INTO Units (Type,Class,Description,Civilopedia,Strategy,Cost,Moves,Capture,CivilianAttackPriority,
 Domain,DefaultUnitAI,AdvancedStartCost,CombatLimit,CaptureWhileEmbarked,UnitArtInfo,IconAtlas,UnitFlagAtlas,
 UnitFlagIconOffset,PortraitIndex,MoveRate)
 VALUES ('UNIT_TREASURE','UNITCLASS_TREASURE','TXT_KEY_DIS_TREASURE','TXT_KEY_DIS_CARGO_HELP','TXT_KEY_DIS_CARGO_HELP',
 -1,2,'UNITCLASS_TREASURE','CIVILIAN_ATTACK_PRIORITY_HIGH','DOMAIN_LAND','UNITAI_TREASURE',-1,0,1,
 'ART_DEF_UNIT_U_SPANISH_TREASURE_CART','DIS_TREASURE_ATLAS','DIS_TREASURE_FLAGS',4,4,'GREAT_PERSON');
INSERT INTO UnitGameplay2DScripts (UnitType,SelectionSound,FirstSelectionSound)
 VALUES ('UNIT_TREASURE','AS2D_SELECT_CANNON','AS2D_BIRTH_CANNON');
