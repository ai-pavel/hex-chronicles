----------------------------------------------------------------
-- Paraguay 1864: dated events. One turn = two weeks from 13 December 1864.
-- Sides: PAR (Japan donor), BRA (England), ARG (Morocco), COL (Mongolia), BLA (Ethiopia), BARB (barbarians).
-- An event can give or take gold, spawn units in a named city (the first of a list that the side itself holds, or that one of its
-- "allies" holds; else the side's city nearest the first named one, else its capital), spawn a unit in each of its cities ("everycity"),
-- remove units by name or by type, damage every land unit (cholera), start a Golden Age, declare a war ("war"), seal an alliance
-- ("ally": friendship), act for further sides ("also"), require one of some cities to be held by given sides ("onlyif"), and always shows
-- a popup. Nothing is locked: every side may make war or peace with any other at any time, and no event declares a war. The team that
-- holds Asuncion, Montevideo and Buenos Aires (the original capitals of Paraguay, the Blancos and Argentina) and Cerro Cora wins
-- (CheckVictory); Paraguay's capital moves to Cerro Cora once Asuncion is lost (ParaguayanCapital).
----------------------------------------------------------------
local kSideCiv = { PAR = "CIVILIZATION_JAPAN", BRA = "CIVILIZATION_ENGLAND", ARG = "CIVILIZATION_MOROCCO", COL = "CIVILIZATION_MONGOL", BLA = "CIVILIZATION_ETHIOPIA" }
local DAYS_PER_TURN = 14

local function DaysFromCivil(y, m, d)
	if m <= 2 then y = y - 1 end
	local era = math.floor(y / 400); local yoe = y - era * 400; local mp = (m + 9) % 12
	local doy = math.floor((153 * mp + 2) / 5) + d - 1
	local doe = yoe * 365 + math.floor(yoe / 4) - math.floor(yoe / 100) + doy
	return era * 146097 + doe - 719468
end
local kStart = DaysFromCivil(1864, 12, 13)
local function Turn(date)
	local y, m, d = date:match("(%d+)-(%d+)-(%d+)")
	return math.floor((DaysFromCivil(tonumber(y), tonumber(m), tonumber(d)) - kStart) / DAYS_PER_TURN)
end

local ALLIED = { "ARG", "COL" }                  -- Brazilian troops may muster in an Argentine or Colorado city
local kEvents = {
	-- Paraguay
	{ date = "1864-12-13", side = "PAR", id = "PAR_WAR", units = { { type = "UNIT_FRIGATE", city = "Concepcion", n = 1, name = "Marques de Olinda" } } },
	{ date = "1864-12-27", side = "PAR", id = "PAR_COIMBRA", units = { { type = "UNIT_CANNON", city = { "Fuerte Olimpo", "Concepcion" }, n = 1, name = "Barrioss Column" } } },
	{ date = "1864-12-29", side = "PAR", id = "PAR_DOURADOS", units = { { type = "UNIT_LANCER", city = { "Fuerte Bella Vista", "Concepcion" }, n = 2, name = "Resquins Column" } } },
	{ date = "1865-01-12", side = "PAR", id = "PAR_CORUMBA", onlyif = { city = { "Corumba", "Forte de Coimbra", "Albuquerque", "Miranda", "Dourados", "Nioaque" }, held = { "PAR" } }, gold = 300 },
	{ date = "1865-04-13", side = "PAR", id = "PAR_CORRIENTES", units = { { type = "UNIT_MUSKETMAN", city = "Humaita", n = 4, name = "Robless Army" }, { type = "UNIT_LANCER", city = "Humaita", n = 2, name = "Robless Army" }, { type = "UNIT_CANNON", city = "Humaita", n = 1, name = "Robless Army" }, { type = "UNIT_FRIGATE", city = "Humaita", n = 1, name = "25 de Mayo" } } },
	{ date = "1865-06-10", side = "PAR", id = "PAR_ESTIGARRIBIA", units = { { type = "UNIT_MUSKETMAN", city = "Encarnacion", n = 3, name = "Estigarribias Column" }, { type = "UNIT_LANCER", city = "Encarnacion", n = 2, name = "Estigarribias Column" }, { type = "UNIT_CANNON", city = "Encarnacion", n = 1, name = "Estigarribias Column" } } },
	{ date = "1865-10-03", side = "PAR", id = "PAR_EVACUATION", units = { { type = "UNIT_MUSKETMAN", city = { "Humaita", "Asuncion" }, n = 2, name = "Veterans of Corrientes" } } },
	{ date = "1866-05-24", side = "PAR", id = "PAR_TUYUTI", gold = -300 },
	{ date = "1866-09-22", side = "PAR", id = "PAR_CURUPAYTY", onlyif = { city = "Humaita", held = { "PAR" } }, units = { { type = "UNIT_CANNON", city = "Humaita", n = 2, name = "Curupayty Battery" } }, also = { { side = "ARG", gold = -300 } } },
	{ date = "1867-02-24", side = "PAR", id = "PAR_NATION", gold = 400, everycity = { type = "UNIT_MUSKETMAN", max = 6, name = "Levy of 1867" } },
	{ date = "1868-07-15", side = "PAR", id = "PAR_SAN_FERNANDO", gold = -200, remove = { types = { "UNIT_GREAT_GENERAL" }, n = 1 } },
	-- the Empire of Brazil
	{ date = "1865-01-01", side = "BRA", id = "BRA_BRIGADE", units = { { type = "UNIT_RIFLEMAN", city = { "Paysandu", "Mercedes", "Salto" }, allies = ALLIED, n = 2, name = "Brigade from Rio" } } },
	{ date = "1865-01-07", side = "BRA", id = "BRA_VOLUNTARIOS", units = { { type = "UNIT_RIFLEMAN", city = "Porto Alegre", n = 3, name = "Voluntarios da Patria" }, { type = "UNIT_RIFLEMAN", city = "Rio Grande", n = 1, name = "Voluntarios da Patria" } } },
	{ date = "1865-02-02", side = "BRA", id = "BRA_MONTEVIDEO", units = { { type = "UNIT_RIFLEMAN", city = { "Florida", "Durazno", "Salto" }, allies = ALLIED, n = 2, name = "Army of the South" }, { type = "UNIT_CANNON", city = { "Florida", "Durazno", "Salto" }, allies = ALLIED, n = 1, name = "Army of the South" } } },
	{ date = "1865-06-11", side = "BRA", id = "BRA_RIACHUELO", units = { { type = "UNIT_FRIGATE", city = { "Corrientes", "Goya", "Esquina", "Santa Fe", "Buenos Aires" }, allies = ALLIED, n = 2, name = "Amazonas Division" } }, also = { { side = "PAR", remove = { types = { "UNIT_FRIGATE" }, n = 2 } } } },
	{ date = "1865-09-11", side = "BRA", id = "BRA_EMPEROR", gold = 500, units = { { type = "UNIT_GREAT_GENERAL", city = { "Uruguaiana", "Alegrete", "Porto Alegre" }, n = 1, name = "Imperial Headquarters" } } },
	{ date = "1865-09-18", side = "BRA", id = "BRA_URUGUAIANA", onlyif = { city = "Uruguaiana", held = { "BRA" } }, golden = 4 },
	{ date = "1865-12-20", side = "BRA", id = "BRA_EXPEDITION", units = { { type = "UNIT_RIFLEMAN", city = { "Coxim", "Miranda", "Nioaque" }, n = 2, name = "Mato Grosso Column" }, { type = "UNIT_CANNON", city = { "Coxim", "Miranda", "Nioaque" }, n = 1, name = "Mato Grosso Column" }, { type = "UNIT_LANCER", city = { "Miranda", "Nioaque", "Coxim" }, n = 1, name = "Kadiweu Horsemen" } } },
	{ date = "1865-12-30", side = "BRA", id = "BRA_IRONCLAD", units = { { type = "UNIT_IRONCLAD", city = { "Corrientes", "Buenos Aires", "Rio Grande" }, allies = ALLIED, n = 1, name = "Brasil" } } },
	{ date = "1866-04-16", side = "BRA", id = "BRA_PASO_PATRIA", units = { { type = "UNIT_RIFLEMAN", city = { "Corrientes", "Goya", "Esquina" }, allies = ALLIED, n = 4, name = "1st Army Corps" }, { type = "UNIT_CANNON", city = { "Corrientes", "Goya", "Esquina" }, allies = ALLIED, n = 2, name = "1st Army Corps" }, { type = "UNIT_CAVALRY", city = { "Corrientes", "Goya", "Esquina" }, allies = ALLIED, n = 1, name = "1st Army Corps" } },
		also = { { side = "ARG", units = { { type = "UNIT_RIFLEMAN", city = { "Corrientes", "Goya", "Santa Fe" }, n = 2, name = "Argentine Army Corps" }, { type = "UNIT_CANNON", city = { "Corrientes", "Goya", "Santa Fe" }, n = 1, name = "Argentine Army Corps" } } },
		         { side = "COL", units = { { type = "UNIT_MUSKETMAN", city = { "Salto", "Florida" }, n = 1, name = "Division Oriental" } } } } },
	{ date = "1866-07-01", side = "BRA", id = "BRA_IRONCLADS", units = { { type = "UNIT_IRONCLAD", city = { "Corrientes", "Buenos Aires", "Rio Grande" }, allies = ALLIED, n = 1, name = "Tamandare" }, { type = "UNIT_IRONCLAD", city = { "Corrientes", "Buenos Aires", "Rio Grande" }, allies = ALLIED, n = 1, name = "Barroso" }, { type = "UNIT_IRONCLAD", city = { "Corrientes", "Buenos Aires", "Rio Grande" }, allies = ALLIED, n = 1, name = "Rio de Janeiro" } } },
	{ date = "1866-09-03", side = "BRA", id = "BRA_CURUZU", remove = { names = { "Rio de Janeiro" }, n = 1 }, units = { { type = "UNIT_RIFLEMAN", city = { "Corrientes", "Goya", "Uruguaiana" }, allies = ALLIED, n = 2, name = "2nd Army Corps" } } },
	{ date = "1866-11-18", side = "BRA", id = "BRA_CAXIAS", gold = 500, units = { { type = "UNIT_GREAT_GENERAL", city = { "Corrientes", "Uruguaiana", "Porto Alegre" }, allies = ALLIED, n = 1, name = "Caxias" } } },
	{ date = "1867-04-01", side = "BRA", id = "BRA_CHOLERA", damage = 30, also = { { side = "ARG", damage = 30 }, { side = "COL", damage = 30 }, { side = "PAR", damage = 20 } } },
	{ date = "1867-05-08", side = "BRA", id = "BRA_LAGUNA", remove = { names = { "Mato Grosso Column" }, n = 2 } },
	{ date = "1867-08-15", side = "BRA", id = "BRA_CURUPAYTY_PASSED", units = { { type = "UNIT_IRONCLAD", city = { "Humaita", "Corrientes", "Buenos Aires" }, allies = ALLIED, n = 1, name = "Lima Barros" }, { type = "UNIT_IRONCLAD", city = { "Humaita", "Corrientes", "Buenos Aires" }, allies = ALLIED, n = 1, name = "Silvado" } } },
	{ date = "1867-11-02", side = "BRA", id = "BRA_TAYI", units = { { type = "UNIT_RIFLEMAN", city = { "Humaita", "Corrientes" }, allies = ALLIED, n = 2, name = "3rd Army Corps" }, { type = "UNIT_CANNON", city = { "Humaita", "Corrientes" }, allies = ALLIED, n = 1, name = "3rd Army Corps" } } },
	{ date = "1868-02-19", side = "BRA", id = "BRA_HUMAITA_PASSED", units = { { type = "UNIT_IRONCLAD", city = { "Humaita", "Corrientes", "Buenos Aires" }, allies = ALLIED, n = 1, name = "Para" }, { type = "UNIT_IRONCLAD", city = { "Humaita", "Corrientes", "Buenos Aires" }, allies = ALLIED, n = 1, name = "Alagoas" }, { type = "UNIT_IRONCLAD", city = { "Humaita", "Corrientes", "Buenos Aires" }, allies = ALLIED, n = 1, name = "Rio Grande" } } },
	{ date = "1868-07-25", side = "BRA", id = "BRA_HUMAITA_FALLS", onlyif = { city = "Humaita", held = { "BRA", "ARG", "COL" } }, gold = 500 },
	{ date = "1868-12-06", side = "BRA", id = "BRA_DEZEMBRADA", units = { { type = "UNIT_RIFLEMAN", city = { "Asuncion", "Villa Franca", "Humaita", "Corrientes" }, allies = ALLIED, n = 4, name = "Caxiass Army" }, { type = "UNIT_CAVALRY", city = { "Asuncion", "Villa Franca", "Humaita", "Corrientes" }, allies = ALLIED, n = 2, name = "Caxiass Army" }, { type = "UNIT_CANNON", city = { "Asuncion", "Villa Franca", "Humaita", "Corrientes" }, allies = ALLIED, n = 1, name = "Caxiass Army" } } },
	{ date = "1869-01-05", side = "BRA", id = "BRA_ASUNCION", onlyif = { city = "Asuncion", held = { "BRA", "ARG", "COL" } }, gold = 500 },
	{ date = "1869-04-16", side = "BRA", id = "BRA_COUNT_EU", units = { { type = "UNIT_GREAT_GENERAL", city = { "Asuncion", "Humaita", "Corrientes" }, allies = ALLIED, n = 1, name = "Count of Eu" } } },
	{ date = "1869-08-12", side = "BRA", id = "BRA_CORDILLERA", units = { { type = "UNIT_RIFLEMAN", city = { "Paraguari", "Asuncion", "Humaita" }, allies = ALLIED, n = 3, name = "Count of Eus Army" }, { type = "UNIT_CAVALRY", city = { "Paraguari", "Asuncion", "Humaita" }, allies = ALLIED, n = 1, name = "Count of Eus Army" } } },
	-- Argentina
	{ date = "1865-04-16", side = "ARG", id = "ARG_MOBILIZATION", gold = 500, units = { { type = "UNIT_RIFLEMAN", city = "Buenos Aires", n = 3, name = "National Guard" }, { type = "UNIT_RIFLEMAN", city = "Rosario", n = 1, name = "National Guard" } } },
	{ date = "1865-05-01", side = "ARG", id = "ARG_ALLIANCE", gold = 500, ally = { "BRA", "COL" } },
	{ date = "1865-05-25", side = "ARG", id = "ARG_PAUNERO", units = { { type = "UNIT_RIFLEMAN", city = { "Corrientes", "Goya", "Esquina", "Santa Fe" }, n = 2, name = "Pauneros Division" }, { type = "UNIT_LANCER", city = { "Corrientes", "Goya", "Esquina", "Santa Fe" }, n = 1, name = "Pauneros Division" } } },
	{ date = "1865-07-03", side = "ARG", id = "ARG_BASUALDO", remove = { types = { "UNIT_LANCER" }, n = 2 } },
	{ date = "1865-11-08", side = "ARG", id = "ARG_TOLEDO", gold = -200, remove = { types = { "UNIT_LANCER" }, n = 1 } },
	{ date = "1866-11-09", side = "ARG", id = "ARG_MONTONERAS", gold = -300, remove = { types = { "UNIT_RIFLEMAN" }, n = 2 } },
	{ date = "1868-01-02", side = "ARG", id = "ARG_MITRE_LEAVES", remove = { types = { "UNIT_RIFLEMAN" }, n = 2 }, also = { { side = "BRA", gold = 500 } } },
	-- the Colorados
	{ date = "1865-01-02", side = "COL", id = "COL_PAYSANDU", onlyif = { city = "Paysandu", held = { "COL", "BRA" } }, gold = 200, also = { { side = "BLA", gold = -200 } } },
	{ date = "1865-08-17", side = "COL", id = "COL_YATAY", units = { { type = "UNIT_LANCER", city = { "Salto", "Florida" }, n = 2, name = "Division Oriental" }, { type = "UNIT_MUSKETMAN", city = { "Salto", "Florida" }, n = 1, name = "Division Oriental" } },
		also = { { side = "ARG", units = { { type = "UNIT_RIFLEMAN", city = { "Monte Caseros", "Paiubre", "Gualeguaychu" }, n = 1, name = "Pauneros Division" } } } } },
	{ date = "1868-02-19", side = "COL", id = "COL_FLORES", gold = -300, remove = { types = { "UNIT_GREAT_GENERAL" }, n = 1 } },
	-- the Blancos
	{ date = "1865-01-27", side = "BLA", id = "BLA_JAGUARAO", units = { { type = "UNIT_LANCER", city = { "Minas", "Rocha", "Maldonado" }, n = 2, name = "Munozs Vanguard" } } },
	{ date = "1865-02-20", side = "BLA", id = "BLA_DEFIANCE", gold = 300, units = { { type = "UNIT_MUSKETMAN", city = "Montevideo", n = 2, name = "Guardia Nacional" } } },
}
local kRecurring = {
	{ start = "1865-01-10", every = 4, side = "PAR", id = "PAR_LEVY", units = { { type = "UNIT_MUSKETMAN", city = "Asuncion", n = 1, name = "Paraguayan Infantry" } } },
	{ start = "1865-02-07", every = 4, side = "BRA", id = "BRA_LEVY", units = { { type = "UNIT_RIFLEMAN", city = "Porto Alegre", n = 1, name = "Voluntarios da Patria" } } },
	{ start = "1865-05-15", every = 6, side = "ARG", id = "ARG_LEVY", units = { { type = "UNIT_RIFLEMAN", city = "Buenos Aires", n = 1, name = "National Guard" } } },
	{ start = "1865-03-01", every = 8, side = "COL", id = "COL_LEVY", units = { { type = "UNIT_LANCER", city = { "Salto", "Florida" }, n = 1, name = "Lanceros Orientales" } } },
	{ start = "1865-01-20", every = 6, side = "BLA", id = "BLA_LEVY", units = { { type = "UNIT_MUSKETMAN", city = "Montevideo", n = 1, name = "Guardia Nacional" } } },
}

----------------------------------------------------------------
local function FindPlayer(side)
	if side == "BARB" then return Players[GameDefines.MAX_CIV_PLAYERS] end
	local civType = kSideCiv[side]
	for i = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local p = Players[i]
		if p and p:IsAlive() then
			local info = GameInfo.Civilizations[p:GetCivilizationType()]
			if info and info.Type == civType then return p end
		end
	end
	return nil
end
local function FindCity(name)
	for i = 0, GameDefines.MAX_CIV_PLAYERS do
		local p = Players[i]
		if p and p:IsAlive() then
			for city in p:Cities() do
				if city:GetName() == name then return city, p end
			end
		end
	end
	return nil
end
-- a side musters in its own cities, or in a city of one of the allies the spec names: the first named city it may use, else its
-- city nearest the first named city that still stands, else its capital (barbarians take any named city)
local function NearestOwnCity(pPlayer, plot)
	local best, bestD
	for city in pPlayer:Cities() do
		local d = Map.PlotDistance(city:GetX(), city:GetY(), plot:GetX(), plot:GetY())
		if not bestD or d < bestD then best, bestD = city, d end
	end
	return best
end
local function FindCityPlot(pPlayer, side, names, allies)
	if type(names) ~= "table" then names = { names } end
	local friends = {}
	for _, a in ipairs(allies or {}) do local p = FindPlayer(a); if p and p ~= pPlayer then friends[p:GetID()] = true end end
	local firstPlot
	for _, name in ipairs(names) do
		local city, pOwner = FindCity(name)
		if city then
			if side == "BARB" or pOwner == pPlayer then return city:Plot() end
			if friends[pOwner:GetID()] and not Teams[pPlayer:GetTeam()]:IsAtWar(pOwner:GetTeam()) then return city:Plot() end
			firstPlot = firstPlot or city:Plot()
		end
	end
	local near = pPlayer and firstPlot and NearestOwnCity(pPlayer, firstPlot)
	if near then return near:Plot() end
	local cap = pPlayer and pPlayer:GetCapitalCity()
	return cap and cap:Plot() or nil
end
local function InitAt(pPlayer, unitInfo, plot, spec)
	local unit = pPlayer:InitUnit(unitInfo.ID, plot:GetX(), plot:GetY())
	if unit then
		pcall(function() unit:JumpToNearestValidPlot() end)
		for _, promo in ipairs(spec.promos or {}) do local p = GameInfo.UnitPromotions[promo]; if p then unit:SetHasPromotion(p.ID, true) end end
		-- no starting experience: promotions come from the spec, a pending promotion would stop the unit every turn
		if spec.name then pcall(function() unit:SetName(spec.name) end) end
	end
end
local function Spawn(pPlayer, side, spec)
	local unitInfo = GameInfo.Units[spec.type]; local plot = FindCityPlot(pPlayer, side, spec.city, spec.allies)
	if not (unitInfo and plot) then return end
	for i = 1, spec.n or 1 do InitAt(pPlayer, unitInfo, plot, spec) end
end
local function SpawnEveryCity(pPlayer, spec)
	local unitInfo = GameInfo.Units[spec.type]
	if not unitInfo then return end
	local n = 0
	for city in pPlayer:Cities() do
		if n >= (spec.max or 99) then break end
		InitAt(pPlayer, unitInfo, city:Plot(), spec); n = n + 1
	end
end
local function Remove(pPlayer, spec)
	local left = spec.n or 1; local doomed = {}; local types = {}
	for _, t in ipairs(spec.types or {}) do local info = GameInfo.Units[t]; if info then types[info.ID] = true end end
	for unit in pPlayer:Units() do
		if left <= 0 then break end
		local hit = types[unit:GetUnitType()]
		if not hit then
			local nm = unit:GetNameNoDesc()
			for _, want in ipairs(spec.names or {}) do if nm == want then hit = true; break end end
		end
		if hit then table.insert(doomed, unit); left = left - 1 end
	end
	for _, unit in ipairs(doomed) do unit:Kill(true, -1) end
end
-- cholera: every land combat unit of the side loses hit points, but none dies of it
local function Sicken(pPlayer, damage)
	for unit in pPlayer:Units() do
		if unit:IsCombatUnit() and unit:GetDomainType() == DomainTypes.DOMAIN_LAND then
			unit:SetDamage(math.min(unit:GetDamage() + damage, 90))
		end
	end
end
local function DeclareWar(a, b)
	if not (a and b) then return end
	local ta = Teams[a:GetTeam()]; local tb = b:GetTeam()
	if not ta:IsAtWar(tb) then ta:DeclareWar(tb) end
end
-- an alliance: friendship (no lock)
local function Ally(a, b)
	if not (a and b) then return end
	if Teams[a:GetTeam()]:IsAtWar(b:GetTeam()) then return end
	if not a:IsDoF(b:GetID()) then a:DoForceDoF(b:GetID()) end
end
-- the condition holds when one of the named cities belongs to one of the named sides
local function Holds(cond)
	local names = type(cond.city) == "table" and cond.city or { cond.city }
	for _, name in ipairs(names) do
		local city, pOwner = FindCity(name)
		if city then
			for _, side in ipairs(cond.held) do
				if pOwner == FindPlayer(side) then return true end
			end
		end
	end
	return false
end
local function ApplyTo(side, ev)
	local pPlayer = FindPlayer(side)
	if not pPlayer then return end
	if ev.gold and side ~= "BARB" then pPlayer:ChangeGold(math.max(ev.gold, -pPlayer:GetGold())) end
	for _, spec in ipairs(ev.units or {}) do Spawn(pPlayer, side, spec) end
	if ev.everycity then SpawnEveryCity(pPlayer, ev.everycity) end
	if ev.remove then Remove(pPlayer, ev.remove) end
	if ev.damage then Sicken(pPlayer, ev.damage) end
	if ev.golden then pPlayer:ChangeGoldenAgeTurns(ev.golden) end
	for _, other in ipairs(ev.war or {}) do pcall(DeclareWar, pPlayer, FindPlayer(other)) end
	for _, other in ipairs(ev.ally or {}) do pcall(Ally, pPlayer, FindPlayer(other)) end
end
local function Apply(ev)
	local pSide = FindPlayer(ev.side)
	if ev.side ~= "BARB" and not pSide then return end   -- the side is gone: its events lapse
	if ev.onlyif and not Holds(ev.onlyif) then return end
	ApplyTo(ev.side, ev)
	for _, other in ipairs(ev.also or {}) do ApplyTo(other.side, other) end
	if ev.quiet and pSide ~= Players[Game.GetActivePlayer()] then return end   -- recurring levies: only their own side is told
	local who = Locale.ConvertTextKey("TXT_KEY_PAR1864_SIDE_" .. ev.side)
	local title = Locale.ConvertTextKey("TXT_KEY_PAR1864_EVT_" .. ev.id .. "_TITLE")
	local text = Locale.ConvertTextKey("TXT_KEY_PAR1864_EVT_" .. ev.id .. "_TEXT")
	local header = string.format("[COLOR_YELLOW]%s[ENDCOLOR][NEWLINE]%s%s[NEWLINE][NEWLINE]", title, who, (ev.date and ev.date ~= "" and (", " .. ev.date) or ""))
	Events.SerialEventGameMessagePopup({ Type = ButtonPopupTypes.BUTTONPOPUP_TEXT, Data1 = 520, Text = header .. text })
end

----------------------------------------------------------------
-- Brazil, Argentina and the Colorados are allies at locked peace, so a domination victory, which needs every original capital, was
-- out of their reach. Once the allies hold every original capital of Paraguay and the Blancos, the locked peace among them is
-- lifted: any of them may then declare war on another, and the war for the last capitals decides the game.
local function FindPlayerEver(side)   -- as FindPlayer, but also a side that is already gone
	for i = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local p = Players[i]
		local info = p and p:IsEverAlive() and GameInfo.Civilizations[p:GetCivilizationType()]
		if info and info.Type == kSideCiv[side] then return p end
	end
	return nil
end

-- Lopez's government left Asuncion and fought on from the hills; it ended at Cerro Cora in March 1870. When Paraguay has lost Asuncion
-- and holds Cerro Cora, the palace moves there (the game would otherwise put it in a city of its own choosing).
local function ParaguayanCapital()
	local pPar = FindPlayer("PAR")
	if not pPar then return end
	local asu, pAsu = FindCity("Asuncion")
	if asu and pAsu == pPar then return end
	local cc, pCc = FindCity("Cerro Cora")
	if not cc or pCc ~= pPar or cc:IsCapital() then return end
	local palace = GameInfo.Buildings["BUILDING_PALACE"]
	if not palace then return end
	local cap = pPar:GetCapitalCity()
	if cap then cap:SetNumRealBuilding(palace.ID, 0) end
	cc:SetNumRealBuilding(palace.ID, 1)
end
-- Victory: the stock domination victory is off (the map lists none). The team that holds the original capitals of Paraguay, the Blancos
-- and Argentina (Asuncion, Montevideo, Buenos Aires) and Cerro Cora as well wins; Porto Alegre and the Colorados' Salto do not count.
local kWinSides = { "PAR", "BLA", "ARG" }
local function CheckVictory()
	local caps = {}; local n = 0
	for _, side in ipairs(kWinSides) do
		local p = FindPlayerEver(side)
		if not p then return end
		caps[p:GetID()] = true; n = n + 1
	end
	local team, held = nil, 0
	for i = 0, GameDefines.MAX_CIV_PLAYERS do
		local p = Players[i]
		if p and p:IsAlive() then
			for city in p:Cities() do
				if city:IsOriginalCapital() and caps[city:GetOriginalOwner()] then
					if i >= GameDefines.MAX_MAJOR_CIVS then return end   -- a capital held by a city-state or the barbarians
					if team and team ~= p:GetTeam() then return end
					team = p:GetTeam(); held = held + 1
				end
			end
		end
	end
	local cc, pCc = FindCity("Cerro Cora")   -- Lopez's last stand must fall too
	if cc and (not team or pCc:GetTeam() ~= team) then return end
	local okW, winner = pcall(function() return Game.GetWinner() end)
	if team and held == n and not (okW and winner and winner ~= -1) then
		Game.SetWinner(team, GameInfo.Victories["VICTORY_DOMINATION"].ID)
	end
end

----------------------------------------------------------------
local function Key(id, turn) return string.format("PAR1864_EVT_%s_%d", id, turn) end
local function AlreadyFired(key) local ok, v = pcall(function() return Modding.OpenSaveData().GetValue(key) end); return ok and v ~= nil end
local function MarkFired(key) pcall(function() Modding.OpenSaveData().SetValue(key, 1) end) end
local function ProcessTurn()
	local turn = Game.GetGameTurn()
	if turn > 0 then pcall(ParaguayanCapital) end
	if turn > 0 then local okWin, err = pcall(CheckVictory); if not okWin then print("Paraguay 1864 victory check failed: " .. tostring(err)) end end
	for i, ev in ipairs(kEvents) do
		if Turn(ev.date) == turn and not AlreadyFired(Key(i, turn)) then
			MarkFired(Key(i, turn)); local ok, err = pcall(Apply, ev)
			if not ok then print("Paraguay 1864 event failed: " .. tostring(err)) end
		end
	end
	for i, rec in ipairs(kRecurring) do
		local t0 = Turn(rec.start)
		if turn >= t0 and (turn - t0) % rec.every == 0 and not AlreadyFired(Key("R" .. i, turn)) then
			MarkFired(Key("R" .. i, turn)); local ok, err = pcall(Apply, { side = rec.side, id = rec.id, gold = rec.gold, units = rec.units, date = "", quiet = true })
			if not ok then print("Paraguay 1864 recurring event failed: " .. tostring(err)) end
		end
	end
end
Events.ActivePlayerTurnStart.Add(function() pcall(ProcessTurn) end)
