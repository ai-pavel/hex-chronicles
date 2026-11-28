----------------------------------------------------------------
-- China 200 turn-1 setup.
--  * the Imperial Court: placed in Xu, the seat of Emperor Xian
--  * buildings: the stock buildings the map places become each side's own of the same class
--  * production: every city gets a Classical unit in its queue
--  * unit names: the stock type stays, the unit carries a name of the period; the four leaders who led armies in 200 are their sides'
--    Great Generals
--  * diplomacy: Yuan Shao and Liu Biao are friends; Han Sui is Ma Teng's ally, the Wuhuan and the Southern Xiongnu lean to Yuan Shao
--  * stance: the human player's units start fortified
--  * calendar: one turn = one year from Jian'an 5 (200), drawn over the top panel
--  * research stays off: a tech that arrives anyway is taken back
----------------------------------------------------------------
local kQueues = {
	CIVILIZATION_CHINA    = { "UNIT_SPEARMAN", "UNIT_HORSEMAN", "UNIT_SWORDSMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_CATAPULT", "UNIT_SPEARMAN", "UNIT_WORKER" },
	CIVILIZATION_GREECE   = { "UNIT_SPEARMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_SWORDSMAN", "UNIT_HORSEMAN", "UNIT_CATAPULT", "UNIT_WORKER" },
	CIVILIZATION_ENGLAND  = { "UNIT_TRIREME", "UNIT_SPEARMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_SWORDSMAN", "UNIT_TRIREME", "UNIT_WORKER" },
	CIVILIZATION_SIAM     = { "UNIT_SPEARMAN", "UNIT_TRIREME", "UNIT_COMPOSITE_BOWMAN", "UNIT_SWORDSMAN", "UNIT_WORKER" },
	CIVILIZATION_INCA     = { "UNIT_SWORDSMAN", "UNIT_SPEARMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_SWORDSMAN", "UNIT_WORKER" },
	CIVILIZATION_MONGOL   = { "UNIT_HORSEMAN", "UNIT_SPEARMAN", "UNIT_HORSEMAN", "UNIT_COMPOSITE_BOWMAN" },
	CIVILIZATION_ETHIOPIA = { "UNIT_SPEARMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_SPEARMAN", "UNIT_WORKER" },
}
local kFallback = { "UNIT_SPEARMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_WORKER" }
local function CivOf(pPlayer)
	local civ = GameInfo.Civilizations[pPlayer:GetCivilizationType()]
	return civ and civ.Type or ""
end
local function FindPlayer(civType)
	for i = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local p = Players[i]
		if p and p:IsEverAlive() and CivOf(p) == civType then return p end
	end
	return nil
end
local function FindMinor(key)
	for i = GameDefines.MAX_MAJOR_CIVS, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() and p:IsMinorCiv() then
			local m = GameInfo.MinorCivilizations[p:GetMinorCivType()]
			if m and m.Type == "MINOR_CIV_C200_" .. key then return p end
		end
	end
	return nil
end

----------------------------------------------------------------
-- the queues name stock types; a side builds its own unique unit of the same class instead (text/uniques.py)
local function CivUnit(civType, unitType)
	local unit = GameInfo.Units[unitType]
	if not unit then return nil end
	for row in GameInfo.Civilization_UnitClassOverrides{ CivilizationType = civType, UnitClassType = unit.Class } do
		if row.UnitType then return GameInfo.Units[row.UnitType] end
		return nil
	end
	return unit
end
-- a unique unit is named like the stock unit of its class
local function BaseUnit(unit)
	local class = unit and GameInfo.UnitClasses[unit.Class]
	return class and GameInfo.Units[class.DefaultUnit] or unit
end
local function QueueFor(city, list, n)
	local civType = CivOf(Players[city:GetOwner()])
	for k = 0, #list - 1 do
		local unit = CivUnit(civType, list[(n + k) % #list + 1])
		if unit and city:CanTrain(unit.ID) then
			city:PushOrder(OrderTypes.ORDER_TRAIN, unit.ID, -1, false, false, false)
			return true
		end
	end
	return false
end
local function SetupProduction()
	for iPlayer = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local pPlayer = Players[iPlayer]
		if pPlayer and pPlayer:IsAlive() and not pPlayer:IsMinorCiv() then
			local list = kQueues[CivOf(pPlayer)] or kFallback
			local n = 0
			for city in pPlayer:Cities() do
				if city:GetOrderQueueLength() == 0 then
					if not QueueFor(city, list, n) then QueueFor(city, kFallback, n) end
					n = n + 1
				end
			end
		end
	end
	print("China 200: initial production queued")
end

----------------------------------------------------------------
local kUnitNames = {
	CIVILIZATION_CHINA = { UNIT_SPEARMAN = "Qingzhou Soldiers", UNIT_SWORDSMAN = "Central Army", UNIT_COMPOSITE_BOWMAN = "Crossbowmen", UNIT_ARCHER = "Archers",
		UNIT_HORSEMAN = "Cavalry", UNIT_CATAPULT = "Thunderbolt Carts", UNIT_TRIREME = "War Boats", UNIT_WORKER = "Tuntian Farmers" },
	CIVILIZATION_GREECE = { UNIT_SPEARMAN = "Hebei Halberdiers", UNIT_SWORDSMAN = "Hebei Swordsmen", UNIT_COMPOSITE_BOWMAN = "Strong Crossbows", UNIT_ARCHER = "Archers",
		UNIT_HORSEMAN = "Hebei Cavalry", UNIT_CATAPULT = "Siege Towers", UNIT_TRIREME = "War Boats", UNIT_WORKER = "Tenant Farmers" },
	CIVILIZATION_ENGLAND = { UNIT_SPEARMAN = "Jiangdong Spearmen", UNIT_SWORDSMAN = "Jiangdong Swordsmen", UNIT_COMPOSITE_BOWMAN = "Crossbowmen", UNIT_ARCHER = "Archers",
		UNIT_HORSEMAN = "Cavalry", UNIT_CATAPULT = "Traction Trebuchets", UNIT_TRIREME = "Fighting Ships", UNIT_WORKER = "Labourers" },
	CIVILIZATION_SIAM = { UNIT_SPEARMAN = "Jing Halberdiers", UNIT_SWORDSMAN = "Jing Swordsmen", UNIT_COMPOSITE_BOWMAN = "Crossbowmen", UNIT_ARCHER = "Archers",
		UNIT_HORSEMAN = "Cavalry", UNIT_CATAPULT = "Traction Trebuchets", UNIT_TRIREME = "River Fleet", UNIT_WORKER = "Labourers" },
	CIVILIZATION_INCA = { UNIT_SPEARMAN = "Shu Spearmen", UNIT_SWORDSMAN = "Shu Swordsmen", UNIT_COMPOSITE_BOWMAN = "Crossbowmen", UNIT_ARCHER = "Archers",
		UNIT_HORSEMAN = "Cavalry", UNIT_CATAPULT = "Traction Trebuchets", UNIT_TRIREME = "River Boats", UNIT_WORKER = "Labourers" },
	CIVILIZATION_MONGOL = { UNIT_SPEARMAN = "Liang Spearmen", UNIT_SWORDSMAN = "Liang Swordsmen", UNIT_COMPOSITE_BOWMAN = "Horse Archers", UNIT_ARCHER = "Qiang Archers",
		UNIT_HORSEMAN = "Liang Cavalry", UNIT_CATAPULT = "Traction Trebuchets", UNIT_WORKER = "Herders" },
	CIVILIZATION_ETHIOPIA = { UNIT_SPEARMAN = "Five Pecks Militia", UNIT_SWORDSMAN = "Five Pecks Swordsmen", UNIT_COMPOSITE_BOWMAN = "Crossbowmen", UNIT_ARCHER = "Ba Archers",
		UNIT_HORSEMAN = "Cavalry", UNIT_CATAPULT = "Traction Trebuchets", UNIT_TRIREME = "River Boats", UNIT_WORKER = "Believers" },
}
-- the leaders who commanded in the field in 200: their sides' Great Generals at the start
local kGenerals = { CIVILIZATION_CHINA = "Cao Cao", CIVILIZATION_GREECE = "Yuan Shao", CIVILIZATION_ENGLAND = "Sun Ce", CIVILIZATION_MONGOL = "Ma Teng" }
local function NameUnit(pPlayer, unit)
	if not unit or unit:IsDead() or unit:HasName() then return end
	local map = kUnitNames[CivOf(pPlayer)]
	if not map then return end
	local ut = BaseUnit(GameInfo.Units[unit:GetUnitType()])
	local name = ut and map[ut.Type]
	if name then unit:SetName(name) end
end
local function NameAllUnits()
	for iPlayer = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local pPlayer = Players[iPlayer]
		if pPlayer and pPlayer:IsAlive() then
			local gg = kGenerals[CivOf(pPlayer)]
			for unit in pPlayer:Units() do
				if gg and unit:GetUnitType() == GameInfoTypes.UNIT_GREAT_GENERAL then pcall(function() unit:SetName(gg) end); gg = nil
				else pcall(NameUnit, pPlayer, unit) end
			end
		end
	end
end
Events.SerialEventUnitCreated.Add(function(playerID, unitID)
	local pPlayer = Players[playerID]
	if pPlayer then pcall(NameUnit, pPlayer, pPlayer:GetUnitByID(unitID)) end
end)

----------------------------------------------------------------
local function Friends(a, b)
	if a and b and not a:IsDoF(b:GetID()) then a:DoForceDoF(b:GetID()) end
end
local function CsFriend(key, pMajor, amount)
	local pMinor = FindMinor(key)
	if pMinor and pMajor then pMinor:ChangeMinorCivFriendshipWithMajor(pMajor:GetID(), amount) end
end
local function SetupDiplomacy()
	local yuan = FindPlayer("CIVILIZATION_GREECE"); local biao = FindPlayer("CIVILIZATION_SIAM"); local ma = FindPlayer("CIVILIZATION_MONGOL")
	Friends(yuan, biao)                 -- nominal allies against Cao Cao
	CsFriend("HANSUI", ma, 60)          -- Han Sui and Ma Teng, reconciled by Zhong Yao
	CsFriend("WUHUAN", yuan, 40)        -- Tadun, named shanyu by Yuan Shao
	CsFriend("XIONGNU", yuan, 30)       -- Huchuquan, who will serve Gao Gan in 202
	print("China 200: diplomacy applied")
end
local function SetupStance()
	for iPlayer = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local pPlayer = Players[iPlayer]
		if pPlayer and pPlayer:IsAlive() and pPlayer:IsHuman() then
			for unit in pPlayer:Units() do
				local plot = unit:GetPlot()
				if unit:IsCombatUnit() and unit:CanFortify(plot) then unit:PushMission(MissionTypes.MISSION_FORTIFY)
				else unit:PushMission(MissionTypes.MISSION_SLEEP) end
			end
		end
	end
	print("China 200: units set to defensive stance")
end

----------------------------------------------------------------
-- The Imperial Court stands in Xu, where Cao Cao brought Emperor Xian in 196 (text/uniques.py; ui/China200_Events.lua acts for its holder).
local function SetupCourt()
	local b = GameInfo.Buildings["BUILDING_C200_COURT"]
	if not b then return end
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() then
			for city in p:Cities() do
				if city:GetName() == "Xu" then city:SetNumRealBuilding(b.ID, 1); print("China 200: the Imperial Court at Xu"); return end
			end
		end
	end
end

----------------------------------------------------------------
-- one turn = one year: "Jian'an 5 (200)" until 219, then the year alone (Wei, Shu-Han and Wu each kept their own reign names)
local function DateForTurn(turn)
	local year = 200 + turn
	if year < 220 then return Locale.ConvertTextKey("TXT_KEY_C200_DATE_JIANAN", year - 195, year) end
	return Locale.ConvertTextKey("TXT_KEY_C200_DATE", year)
end
local function ApplyCalendar(force)
	local turn = Game.GetGameTurn()
	local dateLabel = ContextPtr:LookUpControl("/InGame/TopPanel/CurrentDate")
	local turnLabel = ContextPtr:LookUpControl("/InGame/TopPanel/CurrentTurn")
	local dateText = DateForTurn(turn)
	local turnText = Locale.ConvertTextKey("TXT_KEY_C200_TURN", turn + 1)
	if dateLabel and (force or dateLabel:GetText() ~= dateText) then dateLabel:SetText(dateText); dateLabel:SetToolTipString(Locale.ConvertTextKey("TXT_KEY_C200_TURN_TT", turn + 1)) end
	if turnLabel and (force or turnLabel:GetText() ~= turnText) then turnLabel:SetText(turnText) end
end
Events.ActivePlayerTurnStart.Add(function() pcall(ApplyCalendar, true) end)
Events.SerialEventGameDataDirty.Add(function() pcall(ApplyCalendar, false) end)

----------------------------------------------------------------
-- Research is off, and the scenario's rules leave no Great Scientists and no free techs (tools/scenario_rules.py). A tech that still
-- arrives is taken back, so every side keeps the Classical techs the map gives it.
GameEvents.TeamTechResearched.Add(function(iTeam, iTech, iChange)
	if Game.GetElapsedGameTurns() == 0 then return end
	local pTeam = Teams[iTeam]
	if pTeam and pTeam:IsHasTech(iTech) then pcall(function() pTeam:SetHasTech(iTech, false) end) end
end)

----------------------------------------------------------------
-- The map places stock Barracks, Granaries, Libraries, Lighthouses, Monuments, Stables and Water Mills, classes the sides now replace
-- with their own (text/uniques.py). Swap each for the owner's building of the class, as the game does when a city changes hands.
local function CivBuilding(civType, class)
	for row in GameInfo.Civilization_BuildingClassOverrides{ CivilizationType = civType, BuildingClassType = class } do
		if row.BuildingType then return GameInfo.Buildings[row.BuildingType] end
		return nil
	end
	local bc = GameInfo.BuildingClasses[class]
	return bc and GameInfo.Buildings[bc.DefaultBuilding]
end
local function SetupBuildings()
	local n = 0
	for iPlayer = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local pPlayer = Players[iPlayer]
		if pPlayer and pPlayer:IsAlive() and not pPlayer:IsMinorCiv() then
			local civType = CivOf(pPlayer)
			for city in pPlayer:Cities() do
				for b in GameInfo.Buildings() do
					if city:GetNumRealBuilding(b.ID) > 0 then
						local want = CivBuilding(civType, b.BuildingClass)
						if want and want.ID ~= b.ID then
							city:SetNumRealBuilding(b.ID, 0)
							city:SetNumRealBuilding(want.ID, 1)
							n = n + 1
						end
					end
				end
			end
		end
	end
	print("China 200: " .. n .. " buildings swapped for their owners' own")
end

----------------------------------------------------------------
local function SetupDone()
	local ok, v = pcall(function() return Modding.OpenSaveData().GetValue("C200_SETUP_DONE") end)
	return ok and v ~= nil
end
local function MarkSetupDone() pcall(function() Modding.OpenSaveData().SetValue("C200_SETUP_DONE", 1) end) end
local function RunSetup()
	print("China 200: running turn-1 setup")
	for _, step in ipairs({ { "buildings", SetupBuildings }, { "court", SetupCourt }, { "production", SetupProduction }, { "names", NameAllUnits },
		{ "diplomacy", SetupDiplomacy }, { "stance", SetupStance } }) do
		local ok, err = pcall(step[2])
		if not ok then print("China 200 " .. step[1] .. " setup failed: " .. tostring(err)) end
	end
	MarkSetupDone()
end
local g_elapsed = 0
local g_setupPending = true
local g_calTick = 0
ContextPtr:SetUpdate(function(dt)
	g_calTick = g_calTick + (dt or 0)
	if g_calTick > 0.5 then g_calTick = 0; pcall(ApplyCalendar, false) end
	if not g_setupPending then return end
	g_elapsed = g_elapsed + (dt or 0)
	if g_elapsed < 2.0 then return end
	g_setupPending = false
	if Game.GetElapsedGameTurns() > 0 or SetupDone() then return end
	RunSetup()
end)
