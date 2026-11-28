"""Rules every war scenario (Spain 1936, Russia 1918, Paraguay 1864, China 200) adds to the game database, appended by text/build_text.py
to the scenario's *_Uniques.sql.

The fronts are drawn and research is off, so nothing should pull production away from the armies:
  - nobody builds Settlers or Archaeologists (a NULL class override, as the game does for Venice's Settlers);
  - Scientist specialists and buildings earn no Great Scientist points, and no building grants a free tech, so no side
    can bulb its way past the scenario's tech list. The scenario's Lua takes back any tech that still arrives;
  - religion is off (GAMEOPTION_NO_RELIGION), so the Piety branch is closed (an era the scenario never reaches).
"""

SQL = """
-- scenario rules (tools/scenario_rules.py): no Settlers or Archaeologists, no Great Scientists or free techs
DELETE FROM Civilization_UnitClassOverrides WHERE UnitClassType IN ('UNITCLASS_SETTLER', 'UNITCLASS_ARCHAEOLOGIST');
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) SELECT Type, 'UNITCLASS_SETTLER', NULL FROM Civilizations;
INSERT INTO Civilization_UnitClassOverrides (CivilizationType, UnitClassType, UnitType) SELECT Type, 'UNITCLASS_ARCHAEOLOGIST', NULL FROM Civilizations;
UPDATE Specialists SET GreatPeopleRateChange = 0 WHERE Type = 'SPECIALIST_SCIENTIST';
UPDATE Buildings SET GreatPeopleRateChange = 0 WHERE SpecialistType = 'SPECIALIST_SCIENTIST';
UPDATE Buildings SET FreeTechs = 0;
-- no religion in the scenario, so no Piety
UPDATE PolicyBranchTypes SET EraPrereq = 'ERA_FUTURE' WHERE Type = 'POLICY_BRANCH_PIETY';
"""


def sql():
    return SQL
