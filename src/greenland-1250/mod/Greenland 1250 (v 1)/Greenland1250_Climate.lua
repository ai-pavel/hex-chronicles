----------------------------------------------------------------
-- Greenland 1250: the Little Ice Age. One turn = two years from 1250.
-- Five waves, at the start of the turns of 1300, 1350, 1450, 1550 and 1650. Each wave
--   turns a share of the northern and eastern tundra into snow (the northernmost first),
--   lays sea ice on a band of the sea: the pack of Baffin Bay moves south, the drift ice of the
--   east coast grows out from the shore (from 1450 also round Cape Farewell),
--   takes away a share of the seals, walrus and whales of the north,
-- and shows a short popup. The hexes are chosen by the map generator (gen_greenland1250.py),
-- which writes them into the data block below; they never include a hex next to land for the
-- ice (every coastal city keeps the water along its shore), a city, a wonder or a resource.
-- Here a hex is also skipped if it holds a unit, a city or an improvement at the time.
-- A wave fires once: it is marked in the save data before it is applied, and a wave missed
-- (a game loaded later) is applied at the next turn start. Applying a wave twice changes
-- nothing (snow on snow, ice on ice). Nothing here touches diplomacy or contact.
----------------------------------------------------------------
-- @@DATA BEGIN (written by gen_greenland1250.py; do not edit by hand)
local kWaves = {
	{ year = 1300,
		snow = { 30,111, 27,109, 33,110, 36,108, 13,113, 19,106, 16,108, 33,112, 12,109, 35,109, 24,105, 17,106, 14,111, 25,109, 35,104, 15,109, 10,106, 17,105, 6,110, 19,105, 40,104, 18,105, 40,105, 6,109, 38,104, 16,110, 32,110, 42,103, 43,102, 36,103, 34,106, 21,104, 33,106, 40,99, 36,102, 15,111, 9,106 },
		ice = { 24,1, 25,3, 26,5, 26,6, 26,7, 27,9, 28,10, 27,13, 30,18, 30,19, 30,21, 31,23, 31,24, 32,24, 35,24, 38,27, 39,28, 39,29, 40,31, 42,34, 43,36, 45,37, 46,37, 50,41, 52,44, 52,45, 54,49, 56,52, 55,53, 5,61, 56,61, 1,62, 2,62, 3,62, 4,62, 5,62, 6,62, 0,63, 1,63, 2,63, 3,63, 4,63, 6,63, 0,64, 1,64, 2,64, 3,64, 4,64, 5,64, 0,65, 1,65, 2,65, 5,65, 0,66, 5,66, 55,66, 1,67, 55,67, 0,68, 56,69, 56,70, 55,71, 56,72, 56,73, 56,75, 6,77, 56,79, 55,81, 55,82, 54,86, 53,87, 53,88, 52,89, 52,90, 50,94, 49,97, 50,100, 50,102, 51,104, 51,105, 51,107, 51,108, 50,110 },
		loss = { 31,113, 17,107, 17,108, 41,106 } },
	{ year = 1350,
		snow = { 12,108, 9,105, 12,101, 12,97, 4,107, 8,102, 8,103, 41,95, 43,95, 2,101, 11,113, 38,102, 37,103, 3,112, 12,102, 2,107, 30,105, 29,109, 23,105, 23,106, 13,110, 38,103, 16,104, 27,108, 11,95, 35,103, 21,103, 41,100, 1,113, 31,105, 4,102, 27,106, 14,103, 42,92, 0,112, 1,98, 2,103 },
		ice = { 25,0, 25,1, 26,2, 26,3, 27,4, 27,5, 27,6, 27,7, 28,8, 28,9, 29,10, 28,11, 28,12, 28,13, 29,14, 29,15, 30,16, 30,17, 31,18, 31,19, 32,20, 31,21, 32,22, 32,23, 33,23, 34,23, 35,23, 36,24, 36,25, 37,25, 39,26, 39,27, 40,28, 40,29, 41,30, 41,31, 42,32, 42,33, 43,34, 43,35, 44,35, 45,35, 46,36, 47,36, 47,37, 48,37, 49,38, 50,38, 50,39, 51,40, 51,41, 52,42, 52,43, 53,44, 53,45, 54,46, 54,47, 55,48, 55,49, 56,50, 56,51, 56,53, 5,58, 0,59, 2,59, 3,59, 4,59, 5,59, 0,60, 2,60, 3,60, 4,60, 5,60, 0,61, 1,61, 2,61, 3,61, 4,61, 0,62, 56,63, 56,65, 56,66, 56,67, 56,71, 56,81, 56,82, 55,83, 55,84, 55,85, 55,86, 54,87, 54,88, 53,89, 53,90, 52,91, 52,92, 51,93, 51,94, 51,95, 51,96, 50,97, 51,98, 50,99, 51,100, 51,101, 51,102, 51,103, 52,104, 52,105, 52,106, 52,107, 52,108, 51,109, 51,110, 50,111 },
		loss = { 24,109, 13,104, 0,110, 15,105, 7,97 } },
	{ year = 1450,
		snow = { 11,105, 31,106, 3,101, 42,93, 25,105, 0,108, 28,108, 2,102, 41,94, 42,88, 41,90, 42,91, 1,102, 19,104, 44,87, 43,106, 0,96, 20,106, 13,100, 2,100, 0,97, 41,96, 1,105, 40,97, 5,90, 43,87, 13,98, 43,93, 11,102, 41,93, 9,95, 40,103, 17,104, 1,89, 2,88, 8,96, 6,108, 6,90, 2,110, 13,108, 36,110, 2,106, 1,99, 20,107, 7,103, 10,105, 4,87, 43,107 },
		ice = { 26,0, 26,1, 27,2, 27,3, 28,4, 28,5, 28,6, 28,7, 29,8, 29,9, 30,10, 29,11, 29,12, 29,13, 30,14, 30,15, 31,16, 31,17, 32,18, 32,19, 33,20, 32,21, 33,22, 34,22, 35,22, 36,22, 36,23, 37,24, 38,24, 38,25, 40,26, 40,27, 41,28, 41,29, 42,30, 42,31, 43,32, 43,33, 44,34, 45,34, 46,34, 46,35, 47,35, 48,36, 49,36, 49,37, 50,37, 51,38, 51,39, 52,40, 52,41, 53,42, 53,43, 54,44, 54,45, 55,46, 55,47, 56,48, 56,49, 7,54, 6,55, 4,56, 5,56, 6,56, 7,56, 1,57, 2,57, 3,57, 4,57, 5,57, 6,57, 0,58, 1,58, 2,58, 3,58, 4,58, 6,58, 1,59, 6,59, 1,60, 6,60, 6,61, 7,62, 7,63, 7,64, 7,65, 8,66, 8,67, 8,68, 8,70, 7,71, 8,72, 7,73, 7,75, 7,77, 7,78, 3,80, 0,81, 1,81, 0,82, 56,83, 56,84, 56,85, 56,86, 55,87, 55,88, 54,89, 54,90, 53,91, 53,92, 52,93, 52,94, 52,95, 52,96, 51,97, 52,98, 51,99, 52,100, 52,101, 52,102, 52,103, 53,104, 53,105, 53,106, 53,107, 53,108, 52,109, 52,110, 51,111 },
		loss = { 14,113, 11,103, 24,106, 44,103, 5,100 } },
	{ year = 1550,
		snow = { 6,102, 2,89, 2,90, 10,107, 3,87, 6,95, 1,111, 11,100, 28,109, 5,108, 1,112, 47,85, 2,109, 11,101, 36,109, 44,88, 2,98, 10,95, 6,85, 26,107, 5,86, 10,101, 12,112, 34,109, 0,111, 7,102, 39,106, 10,97, 35,108, 43,81, 27,110, 0,99, 44,107, 13,99, 10,79, 37,108, 41,98, 6,88, 3,85, 8,94, 0,101, 11,99, 43,98, 35,102, 47,83, 7,90, 44,104, 12,96 },
		ice = { 17,0, 27,0, 27,1, 28,2, 28,3, 29,4, 29,5, 29,6, 29,7, 30,8, 30,9, 31,10, 30,11, 30,12, 30,13, 31,14, 31,15, 32,16, 32,17, 33,18, 33,19, 34,20, 33,21, 34,21, 35,21, 36,21, 37,22, 37,23, 38,23, 39,24, 39,25, 41,26, 41,27, 42,28, 42,29, 43,30, 43,31, 44,32, 44,33, 45,33, 46,33, 47,34, 48,34, 48,35, 49,35, 50,36, 51,36, 51,37, 52,38, 52,39, 53,40, 53,41, 54,42, 54,43, 55,44, 55,45, 56,46, 56,47, 6,52, 4,53, 2,54, 4,54, 5,54, 6,54, 0,55, 1,55, 2,55, 3,55, 4,55, 5,55, 0,56, 1,56, 2,56, 3,56, 0,57, 56,87, 56,88, 55,89, 55,90, 54,91, 54,92, 53,93, 53,94, 53,95, 53,96, 52,97, 53,98, 52,99, 53,100, 53,101, 53,102, 53,103, 54,104, 54,105, 54,106, 54,107, 54,108, 53,109, 53,110, 52,111, 52,112 },
		loss = { 2,91, 1,90, 45,89, 3,98 } },
	{ year = 1650,
		snow = { 2,87, 39,104, 41,99, 3,93, 4,101, 31,111, 7,95, 10,96, 15,108, 43,92, 26,106, 38,105, 1,100, 15,112, 5,84, 5,83, 3,86, 5,87, 41,97, 47,80, 3,103, 44,82, 47,72, 41,89, 41,92, 10,76, 5,93, 45,86, 7,94, 16,102, 44,86, 32,106, 42,90, 42,89, 17,102, 49,74, 13,102, 5,95, 49,73, 26,105, 5,92, 3,95, 42,96 },
		ice = { 15,0, 16,0, 28,0, 15,1, 28,1, 29,2, 29,3, 30,4, 30,5, 30,6, 30,7, 31,8, 31,9, 32,10, 31,11, 31,12, 31,13, 32,14, 32,15, 33,16, 33,17, 34,18, 34,19, 35,20, 36,20, 37,20, 37,21, 38,22, 39,22, 39,23, 40,24, 40,25, 42,26, 42,27, 43,28, 43,29, 44,30, 44,31, 45,32, 46,32, 47,32, 47,33, 48,33, 49,34, 50,34, 50,35, 51,35, 52,36, 52,37, 53,38, 53,39, 54,40, 54,41, 55,42, 55,43, 56,44, 56,45, 5,50, 3,51, 4,51, 5,51, 1,52, 2,52, 3,52, 4,52, 5,52, 0,53, 1,53, 2,53, 3,53, 5,53, 6,53, 0,54, 1,54, 3,54, 56,89, 56,90, 55,91, 55,92, 54,93, 54,94, 54,95, 54,96, 53,97, 54,98, 53,99, 54,100, 54,101, 54,102, 54,103, 55,104, 55,105, 55,106, 55,107, 55,108, 54,109, 54,110, 53,111, 53,112 },
		loss = { 3,90, 10,102, 48,84, 48,86 } },
}
-- @@DATA END

local START_YEAR = 1250
local YEARS_PER_TURN = 2
local function TurnOf(year) return (year - START_YEAR) / YEARS_PER_TURN end

local function Key(k) return "GL1250_LIA_WAVE_" .. k end
local function AlreadyFired(k)
	local ok, v = pcall(function() return Modding.OpenSaveData().GetValue(Key(k)) end)
	return ok and v ~= nil
end
local function MarkFired(k) pcall(function() Modding.OpenSaveData().SetValue(Key(k), 1) end) end

local function Snow(list)
	local n = 0
	local snow = GameInfoTypes["TERRAIN_SNOW"]; local tundra = GameInfoTypes["TERRAIN_TUNDRA"]
	for i = 1, #list - 1, 2 do
		local plot = Map.GetPlot(list[i], list[i + 1])
		if plot and not plot:IsWater() and not plot:IsCity() and plot:GetTerrainType() == tundra and plot:GetImprovementType() == -1
			and plot:GetResourceType(-1) == -1 and plot:GetNumUnits() == 0 then
			plot:SetTerrainType(snow, false, true)
			n = n + 1
		end
	end
	return n
end

local function Ice(list)
	local n = 0
	local ice = GameInfoTypes["FEATURE_ICE"]
	for i = 1, #list - 1, 2 do
		local plot = Map.GetPlot(list[i], list[i + 1])
		if plot and plot:IsWater() and not plot:IsLake() and not plot:IsCity() and plot:GetFeatureType() == -1 and plot:GetNumUnits() == 0
			and plot:GetResourceType(-1) == -1 and plot:GetImprovementType() == -1 then
			plot:SetFeatureType(ice, -1)
			n = n + 1
		end
	end
	return n
end

local function Loss(list)
	local n = 0
	local game = { [GameInfoTypes["RESOURCE_CRAB"]] = true, [GameInfoTypes["RESOURCE_IVORY"]] = true, [GameInfoTypes["RESOURCE_WHALE"]] = true }
	for i = 1, #list - 1, 2 do
		local plot = Map.GetPlot(list[i], list[i + 1])
		if plot and not plot:IsCity() and game[plot:GetResourceType(-1)] then
			if plot:GetImprovementType() ~= -1 then plot:SetImprovementType(-1) end   -- the fishing boats or the camp go with the game
			plot:SetResourceType(-1, 0)
			n = n + 1
		end
	end
	return n
end

local function Apply(k, wave)
	local nSnow = Snow(wave.snow)
	local nIce = Ice(wave.ice)
	local nLoss = Loss(wave.loss)
	print(string.format("Greenland 1250: Little Ice Age wave %d (%d): snow %d, sea ice %d, game lost %d", k, wave.year, nSnow, nIce, nLoss))
	local header = Locale.ConvertTextKey("TXT_KEY_GL1250_WAVE_HEADER", tostring(wave.year))
	local title = Locale.ConvertTextKey("TXT_KEY_GL1250_WAVE_" .. k .. "_TITLE")
	local text = Locale.ConvertTextKey("TXT_KEY_GL1250_WAVE_" .. k .. "_TEXT")
	local counts = Locale.ConvertTextKey("TXT_KEY_GL1250_WAVE_COUNTS", nSnow, nIce, nLoss)
	Events.SerialEventGameMessagePopup({ Type = ButtonPopupTypes.BUTTONPOPUP_TEXT, Data1 = 520,
		Text = string.format("[COLOR_YELLOW]%s[ENDCOLOR][NEWLINE]%s[NEWLINE][NEWLINE]%s[NEWLINE][NEWLINE]%s", title, header, text, counts) })
end

local function ProcessTurn()
	local turn = Game.GetGameTurn()
	for k, wave in ipairs(kWaves) do
		if turn >= TurnOf(wave.year) and not AlreadyFired(k) then
			MarkFired(k)
			local ok, err = pcall(Apply, k, wave)
			if not ok then print("Greenland 1250: climate wave failed: " .. tostring(err)) end
		end
	end
end
Events.ActivePlayerTurnStart.Add(function() pcall(ProcessTurn) end)
