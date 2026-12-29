-- Slot zero follows the human. Use team IDs for diplomacy and player IDs for the ledger.
local data = Modding.OpenSaveData()
local function get(key) return data.GetValue("DIS1837_" .. key) or 0 end
local function put(key, value) data.SetValue("DIS1837_" .. key, value) end
local function tr(key, ...) return Locale.ConvertTextKey("TXT_KEY_DIS_" .. key, ...) end
local function major(p)
    return p and p:IsAlive() and not p:IsMinorCiv() and not p:IsBarbarian()
end
local function notify(p, message, x, y)
    if p:IsHuman() then
        p:AddNotification(NotificationTypes.NOTIFICATION_GENERIC, message, tr("TITLE"), x, y)
    end
end

-- Initialise once, after the WB scenario has created and reordered the player slots.
local branches = {"CULTURE","MILITARY","INDUSTRY","LABOR","COMMERCE"}
local function setup()
    if get("ready") == 1 then return end
    for id = 0, GameDefines.MAX_MAJOR_CIVS-1 do
        local p = Players[id]
        if major(p) then
            for _,name in ipairs(branches) do
                local branch = GameInfoTypes["POLICY_BRANCH_" .. name]
                if not p:IsPolicyBranchUnlocked(branch) then p:SetPolicyBranchUnlocked(branch,true) end
            end
            for x=14,27 do
                for y=81,100 do Map.GetPlot(x,y):SetRevealed(p:GetTeam(),true) end
            end
        end
    end
    put("ready",1)
end

-- Each complete twelve gold of gross income, including cargoes, earns one point.
local function credit(id,p,gold)
    local balance = get("gold"..id) + gold
    put("gold"..id,balance)
    local delta = math.floor(balance/12) - p:GetScoreFromScenario3()
    if delta ~= 0 then p:ChangeScoreFromScenario3(delta) end
end

local function islandTeam(team)
    for id=0,GameDefines.MAX_MAJOR_CIVS-1 do
        local p = Players[id]
        if major(p) and p:GetTeam()==team then return true end
    end
    return false
end
GameEvents.CanDeclareWar.Add(function(attacker,defender)
    if not islandTeam(attacker) or not islandTeam(defender) then return true end
    return Teams[attacker]:GetTeamTechs():HasTech(GameInfoTypes.TECH_EXPEDITIONARY_SCIENCE)
end)

local prizes = {400,200,100}
local function atCape(x,y)
    return Map.PlotDistance(x,y,139,23) <= 3 and Map.GetPlot(x,y):IsWater()
end

GameEvents.UnitSetXY.Add(function(id,uid,x,y)
    local p = Players[id]
    if not major(p) or x < 0 or y < 0 then return end
    local unit = p:GetUnitByID(uid)
    if not unit or unit:IsDelayedDeath() then return end
    local kind = unit:GetUnitType()
    if kind == GameInfoTypes.UNIT_GREAT_ADMIRAL and atCape(x,y) then
        local rank = get("arrivals")+1
        if not prizes[rank] then return end
        put("arrivals",rank)
        unit:Kill(true,-1)
        p:ChangeScoreFromScenario1(prizes[rank])
        notify(p,tr("ARRIVAL",prizes[rank]),x,y)
    elseif kind == GameInfoTypes.UNIT_TREASURE then
        local city = p:GetCapitalCity()
        if not city or city:GetX()~=x or city:GetY()~=y then return end
        local gold = p:HasPolicy(GameInfoTypes.POLICY_MERCANTILISM) and 600 or 300
        unit:Kill(true,-1)
        p:ChangeGold(gold)
        credit(id,p,gold)
        notify(p,tr("DELIVERED",gold),x,y)
    end
end)

-- The Deluxe special-exploration hook only targets water the AI has already revealed.
GameEvents.UnitGetSpecialExploreTarget.Add(function(id,uid)
    local p = Players[id]
    if not major(p) or p:IsHuman() or get("arrivals")>=3 then return false end
    local u = p:GetUnitByID(uid)
    if not u or u:GetUnitType()~=GameInfoTypes.UNIT_GREAT_ADMIRAL then return false end
    local best, distance = nil, math.huge
    for x=136,142 do
        for y=20,26 do
            local plot=Map.GetPlot(x,y)
            if atCape(x,y) and plot:IsRevealed(p:GetTeam()) and plot:GetOwner()<0 then
                local d=Map.PlotDistance(x,y,u:GetX(),u:GetY())
                if d < distance then best,distance=plot,d end
            end
        end
    end
    if not best then return false end
    u:ExecuteSpecialExploreMove(best)
    return true
end)

local function treasure(id,x,y)
    local p=Players[id]
    local u=p:InitUnit(GameInfoTypes.UNIT_TREASURE,x,y)
    if u then
        u:JumpToNearestValidPlot()
        notify(p,tr("CARGO_HELP"),x,y)
    end
end
-- Capturing the same town back and forth must not print unlimited cargoes.
GameEvents.CityCaptureComplete.Add(function(old,capital,x,y,id)
    if x < 60 or not major(Players[id]) then return end
    local key="taken"..x.."_"..y
    if get(key)==0 then
        put(key,1)
        treasure(id,x,y)
    end
end)

local function harvest(x,y)
    local owner = Map.GetPlot(x,y):GetOwner()
    for dir=0,5 do
        local plot=Map.PlotDirection(x,y,dir)
        local id=plot:GetOwner()
        if id>=0 and major(Players[id]) and (owner<0 or owner==id)
            and not plot:IsWater() and not plot:IsMountain() then
            treasure(id,plot:GetX(),plot:GetY())
            return
        end
    end
end

-- The ordinary settler AI rarely considers a site beyond sixty unseen ocean tiles.
-- Give the first expedition a heading, never free tiles, units or movement. Bind to
-- civilization rather than slot so picking another faction preserves the routes.
local lanes = {
    [GameInfoTypes.CIVILIZATION_RUSSIA]={86,76},
    [GameInfoTypes.CIVILIZATION_GERMANY]={81,69},
    [GameInfoTypes.CIVILIZATION_ENGLAND]={78,56},
    [GameInfoTypes.CIVILIZATION_FRANCE]={77,45}
}
local function sail(id,p)
    if p:IsHuman() or get("landed"..id)==1 then return end
    local lane=lanes[p:GetCivilizationType()]
    if not lane then return end
    for city in p:Cities() do
        if city:GetX()>=60 then put("landed"..id,1); return end
    end
    local x,y=lane[1],lane[2]
    local target=Map.GetPlot(x,y)
    local seen=target:IsRevealed(p:GetTeam())
    for unit in p:Units() do
        local kind=unit:GetUnitType()
        if unit:GetMoves()>0 and not unit:IsDelayedDeath() then
            if kind==GameInfoTypes.UNIT_CARAVEL and not seen and unit:GetX()<x then
                unit:PushMission(MissionTypes.MISSION_MOVE_TO,x-1,y)
            elseif kind==GameInfoTypes.UNIT_SETTLER then
                if seen and p:CanFound(x,y) then
                    if unit:GetX()==x and unit:GetY()==y then
                        unit:PushMission(MissionTypes.MISSION_FOUND)
                        return
                    end
                    unit:PushMission(MissionTypes.MISSION_MOVE_TO,x,y)
                elseif not seen and unit:GetX()<x-3 then
                    unit:PushMission(MissionTypes.MISSION_MOVE_TO,x-3,y)
                end
                -- If a rival has claimed the landing site, leave resettlement to normal AI.
            end
        end
    end
end

GameEvents.PlayerDoTurn.Add(function(id)
    local p = Players[id]
    if not major(p) then return end
    local turn = Game.GetElapsedGameTurns()
    local key="turn"..id
    if get(key)==turn+1 then return end
    put(key,turn+1)
    if p:GetNumCities()>0 then credit(id,p,p:CalculateGrossGold()) end
    if turn>=get("next") then
        put("next",turn+5+Game.Rand(20,"Pandyssia treasure"))
        if turn>0 then
            harvest(86,53)
            harvest(104,28)
        end
    end
    sail(id,p)
end)

-- Standard time victory uses the game's total, including the two scenario score fields.
local function update()
    local p=Players[Game.GetActivePlayer()]
    if not major(p) then return end
    local turn=Game.GetElapsedGameTurns()
    Controls.Journal:SetText(tr("QUARTER",math.min(200,turn+1),p:GetScore(),turn%4+1,1837+math.floor(turn/4)))
end
Controls.Journal:RegisterCallback(Mouse.eLClick,function()
    local p=Players[Game.GetActivePlayer()]
    UI.AddPopup({Type=ButtonPopupTypes.BUTTONPOPUP_TEXT,Data1=800,Option1=true,
        Text=tr("BRIEF").."[NEWLINE][NEWLINE]"..tr("LEDGER",p:GetScoreFromScenario1(),p:GetScoreFromScenario3())})
end)
Events.SerialEventEnterCityScreen.Add(function() Controls.Journal:SetHide(true) end)
Events.SerialEventExitCityScreen.Add(function() Controls.Journal:SetHide(false) end)
Events.SerialEventGameDataDirty.Add(update)
ContextPtr:SetUpdate(function()
    if IsGameCoreBusy() or not major(Players[Game.GetActivePlayer()]) then return end
    ContextPtr:ClearUpdate()
    setup()
    update()
end)
