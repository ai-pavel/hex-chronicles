-- Host-side smoke tests for the real scenario callbacks. No Civ V runtime required.
local mem,turn,tech,mercantile,units,generated,score,gold,bonus={},0,false,false,{},0,0,0,0
local function signals()
    return setmetatable({}, {__index=function(t,k)
        local e={}
        e.Add=function(fn) e.run=fn end
        t[k]=e
        return e
    end})
end
GameEvents=signals()
Events=signals()
ContextPtr={SetUpdate=function(_,f) ContextPtr.setup=f end,ClearUpdate=function()end}
Modding={OpenSaveData=function()
    return {GetValue=function(k)return mem[k]end,SetValue=function(k,v)mem[k]=v end}
end}
Locale={ConvertTextKey=function(key)return key end}
Game={GetElapsedGameTurns=function()return turn end, Rand=function()return 0 end,GetActivePlayer=function()return 0 end}
GameDefines={MAX_MAJOR_CIVS=4}
GameInfoTypes=setmetatable({}, {__index=function(_,k)return k end})
Controls={Journal={RegisterCallback=function()end,SetText=function()end}}
Mouse={eLClick=1}
NotificationTypes={NOTIFICATION_GENERIC=1}
IsGameCoreBusy=function()return false end
MissionTypes={MISSION_MOVE_TO=1,MISSION_FOUND=2}
local human=true
local revealed=false
local home={GetX=function()return 22 end,GetY=function()return 88 end}
local function player(team)
    return {GetTeam=function()return team end,IsAlive=function()return true end,
        IsMinorCiv=function()return false end,IsBarbarian=function()return false end,
        IsPolicyBranchUnlocked=function()return true end,GetScore=function()return score+bonus end,
        IsHuman=function()return human end,AddNotification=function()end,GetNumCities=function()return 1 end,
        CalculateGrossGold=function()return 6 end,GetCapitalCity=function()return home end,
        HasPolicy=function()return mercantile end,GetUnitByID=function(_,uid)return units[uid]end,
        ChangeScoreFromScenario1=function(_,n)bonus=bonus+n end,GetScoreFromScenario1=function()return bonus end,
        ChangeScoreFromScenario3=function(_,n)score=score+n end,GetScoreFromScenario3=function()return score end,
        ChangeGold=function(_,n) gold=gold+n end,GetCivilizationType=function()return 'CIVILIZATION_ENGLAND' end,
        InitUnit=function()generated=generated+1;return {JumpToNearestValidPlot=function()end}end,
        Cities=function()return ipairs({})end,
        Units=function()local i=0;return function()i=i+1;return units[i]end end,
        CanFound=function()return true end}
end
Players={[0]=player(0),[1]=player(1)}
Teams={[0]={GetTeamTechs=function()return {HasTech=function()return tech end}end}}
local plot={GetOwner=function()return 0 end,GetX=function()return 86 end,GetY=function()return 53 end,
    IsRevealed=function()return revealed end,SetRevealed=function()error("Starting visibility belongs in the map")end,IsWater=function()return false end,
    IsMountain=function()return false end}
Map={GetPlot=function(x,y) if x==139 then return {IsWater=function()return true end} end;return plot end,
     PlotDistance=function()return 1 end,PlotDirection=function()return plot end}
local function unit(kind,x,y)
    return {GetUnitType=function()return kind end,Kill=function(u)u.dead=true end,
        IsDelayedDeath=function(u)return u.dead end,GetX=function()return x end,GetY=function()return y end,
        GetMoves=function()return 2 end,PushMission=function(u,m,a,b)u.order={m,a,b}end}
end
local function load()
    dofile("ui/Expeditions.lua")
    ContextPtr.setup()
end
load()
assert(not GameEvents.CanDeclareWar.run(0,1))
assert(GameEvents.CanDeclareWar.run(0,12))
tech=true
assert(GameEvents.CanDeclareWar.run(0,1))
GameEvents.PlayerDoTurn.run(0)
load()
GameEvents.PlayerDoTurn.run(0)
assert(score==0)
turn=1
GameEvents.PlayerDoTurn.run(0)
assert(score==1)
for i=1,2 do
    mercantile=i==2
    units[1]=unit('UNIT_TREASURE')
    GameEvents.UnitSetXY.run(0,1,80,21)
    assert(not units[1].dead)
    GameEvents.UnitSetXY.run(0,1,22,88)
    GameEvents.UnitSetXY.run(0,1,22,88)
end
assert(score==76 and gold==900)
for i,v in ipairs({400,600,700,700}) do
    units[1]=unit('UNIT_GREAT_ADMIRAL')
    GameEvents.UnitSetXY.run(0,1,139,24)
    assert(bonus==v)
    load()
end
GameEvents.CityCaptureComplete.run(1,false,70,20,0)
GameEvents.CityCaptureComplete.run(1,false,70,20,0)
assert(generated==1)
turn=5
GameEvents.PlayerDoTurn.run(0)
assert(generated==3)
human=false
units={unit('UNIT_CARAVEL',20,90),unit('UNIT_SETTLER',20,90)}
turn=6
GameEvents.PlayerDoTurn.run(0)
assert(units[1].order[2]==77 and units[2].order[2]==75)
turn=7
revealed=true
GameEvents.PlayerDoTurn.run(0)
assert(units[2].order[2]==78)
turn=8
units[2]=unit('UNIT_SETTLER',78,56)
GameEvents.PlayerDoTurn.run(0)
assert(units[2].order[1]==MissionTypes.MISSION_FOUND)
-- A captured cart belongs to its new owner. Only the new owner's capital pays.
local captured=unit("UNIT_TREASURE")
local oldBalance=gold
Players[1].GetUnitByID=function()return captured end
Players[1].GetCapitalCity=function()return {GetX=function()return 23 end,GetY=function()return 84 end}end
GameEvents.UnitSetXY.run(1,7,22,88)
assert(not captured.dead and gold==oldBalance)
GameEvents.UnitSetXY.run(1,7,23,84)
assert(captured.dead and gold==oldBalance+600)
print('OK: income, reload guards, war, capture, treasure, admiral prizes and AI orders')
