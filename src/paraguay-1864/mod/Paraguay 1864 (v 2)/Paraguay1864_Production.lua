----------------------------------------------------------------
-- Paraguay 1864 turn-1 setup.
--  * buildings: the stock buildings the map places become each side's own of the same class
--  * production: every city gets an 1864-era unit in its queue
--  * unit names: the stock type stays, the unit carries its historical designation
--  * diplomacy: Brazil and the Colorados are friends, so are Paraguay and the Blancos
--  * stance: the human player's units start fortified
--  * calendar: one turn = two weeks from 13 December 1864, drawn over the top panel
--  * research stays off: a tech that arrives anyway is taken back
----------------------------------------------------------------
local kQueues = {
	CIVILIZATION_JAPAN    = { "UNIT_RIFLEMAN", "UNIT_CANNON", "UNIT_RIFLEMAN", "UNIT_FRIGATE", "UNIT_LANCER", "UNIT_RIFLEMAN", "UNIT_WORKER" },
	CIVILIZATION_ENGLAND  = { "UNIT_RIFLEMAN", "UNIT_CANNON", "UNIT_RIFLEMAN", "UNIT_FRIGATE", "UNIT_CAVALRY", "UNIT_RIFLEMAN", "UNIT_WORKER" },
	CIVILIZATION_MOROCCO  = { "UNIT_RIFLEMAN", "UNIT_LANCER", "UNIT_RIFLEMAN", "UNIT_CANNON", "UNIT_WORKER" },
	CIVILIZATION_MONGOL   = { "UNIT_LANCER", "UNIT_RIFLEMAN", "UNIT_LANCER", "UNIT_CAVALRY" },
	CIVILIZATION_ETHIOPIA = { "UNIT_RIFLEMAN", "UNIT_CANNON", "UNIT_RIFLEMAN", "UNIT_LANCER" },
}
local kFallback = { "UNIT_RIFLEMAN", "UNIT_CANNON", "UNIT_LANCER", "UNIT_WORKER" }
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
	print("Paraguay 1864: initial production queued")
end

----------------------------------------------------------------
local kUnitNames = {
	CIVILIZATION_JAPAN = { UNIT_MUSKETMAN = "Paraguayan Infantry", UNIT_RIFLEMAN = "Rifle Battalion", UNIT_LANCER = "Paraguayan Cavalry", UNIT_CAVALRY = "Aca Caraya Regiment",
		UNIT_CANNON = "Field Battery", UNIT_FRIGATE = "River Steamer", UNIT_IRONCLAD = "Ironclad", UNIT_WORKER = "Labour Battalion", UNIT_CARAVAN = "Ox-cart Train" },
	CIVILIZATION_ENGLAND = { UNIT_MUSKETMAN = "National Guard", UNIT_RIFLEMAN = "Line Battalion", UNIT_LANCER = "Rio Grande Cavalry", UNIT_CAVALRY = "Cavalry Regiment",
		UNIT_CANNON = "Field Battery", UNIT_FRIGATE = "Steam Corvette", UNIT_IRONCLAD = "Ironclad", UNIT_WORKER = "Engineers", UNIT_CARAVAN = "Supply Train" },
	CIVILIZATION_MOROCCO = { UNIT_MUSKETMAN = "Correntino Militia", UNIT_RIFLEMAN = "National Guard", UNIT_LANCER = "Provincial Cavalry", UNIT_CAVALRY = "Cavalry Regiment",
		UNIT_CANNON = "Field Battery", UNIT_FRIGATE = "River Steamer", UNIT_IRONCLAD = "Ironclad", UNIT_WORKER = "Engineers", UNIT_CARAVAN = "Ox-cart Train" },
	CIVILIZATION_MONGOL = { UNIT_MUSKETMAN = "Colorado Infantry", UNIT_RIFLEMAN = "Colorado Infantry", UNIT_LANCER = "Colorado Lancers", UNIT_CAVALRY = "Colorado Cavalry",
		UNIT_CANNON = "Field Battery", UNIT_WORKER = "Peons", UNIT_CARAVAN = "Ox-cart Train" },
	CIVILIZATION_ETHIOPIA = { UNIT_MUSKETMAN = "Guardia Nacional", UNIT_RIFLEMAN = "Guardia Nacional", UNIT_LANCER = "Blanco Cavalry", UNIT_CAVALRY = "Blanco Cavalry",
		UNIT_CANNON = "Field Battery", UNIT_FRIGATE = "Gunboat", UNIT_WORKER = "Peons", UNIT_CARAVAN = "Ox-cart Train" },
}
-- special cases picked by promotion: the fortress garrisons (Drill I + Cover I), the battalions trained at Cerro Leon and the regulars of
-- Brazil's Army of the South (Shock I), the gaucho horse (Mobility)
local function Has(unit, promo) local p = GameInfo.UnitPromotions[promo]; return p and unit:IsHasPromotion(p.ID) end
local function SpecialName(civType, unit, ut)
	local drill, shock, cover, mobility = Has(unit, "PROMOTION_DRILL_1"), Has(unit, "PROMOTION_SHOCK_1"), Has(unit, "PROMOTION_COVER_1"), Has(unit, "PROMOTION_MOBILITY")
	if civType == "CIVILIZATION_JAPAN" then
		if ut.Type == "UNIT_MUSKETMAN" and drill and cover then return "Humaita Garrison" end
		if ut.Type == "UNIT_MUSKETMAN" and shock then return "Cerro Leon Battalion" end
	elseif civType == "CIVILIZATION_ENGLAND" then
		if ut.Type == "UNIT_MUSKETMAN" and drill and cover then return "Coimbra Garrison" end
		if ut.Type == "UNIT_RIFLEMAN" and shock then return "Army of the South" end
		if ut.Type == "UNIT_LANCER" and mobility then return "Netto's Gauchos" end
	elseif civType == "CIVILIZATION_MONGOL" then
		if ut.Type == "UNIT_LANCER" and mobility then return "Cruzada Libertadora" end
	elseif civType == "CIVILIZATION_ETHIOPIA" then
		if ut.Type == "UNIT_MUSKETMAN" and drill and cover then return "Defenders of the Laws" end
		if ut.Type == "UNIT_LANCER" and mobility then return "Saa's Column" end
	end
	return nil
end
local function NameUnit(pPlayer, unit)
	if not unit or unit:IsDead() or unit:HasName() then return end
	local civ = GameInfo.Civilizations[pPlayer:GetCivilizationType()]
	local map = civ and kUnitNames[civ.Type]
	if not map then return end
	local ut = BaseUnit(GameInfo.Units[unit:GetUnitType()])
	if not ut then return end
	local name = SpecialName(civ.Type, unit, ut) or map[ut.Type]
	if name then unit:SetName(name) end
end
local function NameAllUnits()
	for iPlayer = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local pPlayer = Players[iPlayer]
		if pPlayer and pPlayer:IsAlive() then
			for unit in pPlayer:Units() do pcall(NameUnit, pPlayer, unit) end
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
local function SetupStance()
	for iPlayer = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local pPlayer = Players[iPlayer]
		if pPlayer and pPlayer:IsAlive() and pPlayer:IsHuman() then
			for unit in pPlayer:Units() do
				if not unit:IsTrade() then
					local plot = unit:GetPlot()
					if unit:IsCombatUnit() and unit:CanFortify(plot) then
						unit:PushMission(MissionTypes.MISSION_FORTIFY)
					else
						unit:PushMission(MissionTypes.MISSION_SLEEP)
					end
				end
			end
		end
	end
	print("Paraguay 1864: units set to defensive stance")
end
local function SetupDiplomacy()
	local par = FindPlayer("CIVILIZATION_JAPAN"); local bra = FindPlayer("CIVILIZATION_ENGLAND")
	local col = FindPlayer("CIVILIZATION_MONGOL"); local bla = FindPlayer("CIVILIZATION_ETHIOPIA")
	-- Brazil and Flores, allies since the agreement of October 1864; Lopez and the Blanco government, who asked for his help
	Friends(bra, col); Friends(par, bla)
	print("Paraguay 1864: diplomacy applied")
end

----------------------------------------------------------------
local function DaysInMonth(y, m)
	if m == 2 then
		if (y % 4 == 0 and y % 100 ~= 0) or y % 400 == 0 then return 29 else return 28 end
	end
	if m == 4 or m == 6 or m == 9 or m == 11 then return 30 end
	return 31
end
local function DateForTurn(turn)
	local y, m, d = 1864, 12, 13
	local n = turn * 14
	while n > 0 do
		local left = DaysInMonth(y, m) - d
		if n <= left then d = d + n; n = 0
		else n = n - left - 1; d = 1; m = m + 1; if m > 12 then m = 1; y = y + 1 end end
	end
	return string.format("%d %s %d", d, Locale.ConvertTextKey("TXT_KEY_PAR1864_MONTH_" .. m), y)
end
local function ApplyCalendar(force)
	local turn = Game.GetGameTurn()
	local dateLabel = ContextPtr:LookUpControl("/InGame/TopPanel/CurrentDate")
	local turnLabel = ContextPtr:LookUpControl("/InGame/TopPanel/CurrentTurn")
	local dateText = DateForTurn(turn)
	local turnText = Locale.ConvertTextKey("TXT_KEY_PAR1864_TURN", turn + 1)
	if dateLabel and (force or dateLabel:GetText() ~= dateText) then dateLabel:SetText(dateText); dateLabel:SetToolTipString(Locale.ConvertTextKey("TXT_KEY_PAR1864_TURN_TT", turn + 1)) end
	if turnLabel and (force or turnLabel:GetText() ~= turnText) then turnLabel:SetText(turnText) end
end
Events.ActivePlayerTurnStart.Add(function() pcall(ApplyCalendar, true) end)
Events.SerialEventGameDataDirty.Add(function() pcall(ApplyCalendar, false) end)

----------------------------------------------------------------
-- Research is off, and the scenario's rules leave no Great Scientists and no free techs (tools/scenario_rules.py). A tech
-- that still arrives (a free Great Person, a spy) is taken back, so every side keeps the techs the map gives it.
GameEvents.TeamTechResearched.Add(function(iTeam, iTech, iChange)
	if Game.GetElapsedGameTurns() == 0 then return end
	local pTeam = Teams[iTeam]
	if pTeam and pTeam:IsHasTech(iTech) then pcall(function() pTeam:SetHasTech(iTech, false) end) end
end)

----------------------------------------------------------------
-- The map places stock Castles, Harbors, Markets, Stables and Walls, classes the sides now replace with their own (text/uniques.py).
-- Swap each for the owner's building of the class, as the game does when a city changes hands, so that no city can add its side's
-- unique on top of the stock building.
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
	print("Paraguay 1864: " .. n .. " buildings swapped for their owners' own")
end

----------------------------------------------------------------
local function SetupDone()
	local ok, v = pcall(function() return Modding.OpenSaveData().GetValue("PAR1864_SETUP_DONE") end)
	return ok and v ~= nil
end
local function MarkSetupDone() pcall(function() Modding.OpenSaveData().SetValue("PAR1864_SETUP_DONE", 1) end) end
local function RunSetup()
	print("Paraguay 1864: running turn-1 setup")
	for _, step in ipairs({ { "buildings", SetupBuildings }, { "production", SetupProduction }, { "names", NameAllUnits }, { "diplomacy", SetupDiplomacy }, { "stance", SetupStance } }) do
		local ok, err = pcall(step[2])
		if not ok then print("Paraguay 1864 " .. step[1] .. " setup failed: " .. tostring(err)) end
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
