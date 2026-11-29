"""The second scenario of the sandbox mods, "<Mod>: Unbound", next to the historical one in the same mod (Canarias 1400, Hawaii 1778,
Indonesia 1500, Greenland 1250).

Both scenarios load one database, so nothing in it may hold a historical limit. The limits live in a Lua script instead
(<Base>_Scenario.lua, an InGameUIAddin), which is active only in the historical scenario:
  - the tech cap: GameEvents.PlayerCanEverResearch / PlayerCanResearch / GoodyHutCanResearch refuse the techs beyond it;
  - closed policy branches: GameEvents.PlayerCanAdoptPolicyBranch (the AI and free policies go through it too);
  - no founded religion where the mod has pantheons only: GameEvents.PlayerCanFoundReligion;
  - wonders that a branch of the other policy set unlocks: GameEvents.PlayerCanConstruct (Canarias and Hawaii).
The mode marker is the game speed: each scenario has a speed of its own (GAMESPEED_<P>_HISTORICAL with the scenario's calendar,
GAMESPEED_<P>_UNBOUND with a calendar to about 2050), set by its load screen and kept in the save, read with
Game.GetGameSpeedType(). Each scenario also has its own map file, identical but for the header (victories, game options, speed,
world size), so that the map's header and the load screen always agree.

Functions:
  calendar(start, rows)                 the end year and turn count of a calendar [(months per turn, turns), ...]
  speeds_sql(prefix, hist, unbound)     SQL for the two game speeds (copies of stock speeds with their own GameSpeed_Turns rows)
  world_sql(prefix, base, **cols)       SQL for a copy of a stock world size with some columns changed (Greenland: no religion slots)
  scenario_lua(...)                     the historical rules script
  load_screens(ui_dir, ...)             <Base>LoadScreen.lua/.xml and <Base>UnboundLoadScreen.lua/.xml
  late_strategics(...)                  coal, oil, aluminium and uranium on a finished map
  entry_images(src_jpg, out_dir, prefix)  the two backgrounds of the Scenarios list (Custom_Background_<entry name>)
"""
import os, shutil, subprocess, sys
from string import Template

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hexgrid import hexdist, rnd  # noqa: E402

# terrain and feature indices of the generators' lists (island_map / scenario_map, which share them)
GRASS, PLAINS, DESERT, TUNDRA, SNOW, COAST, OCEAN = range(7)
ICE, JUNGLE, MARSH, OASIS, FLOOD, FOREST, FALLOUT = range(7)
NONE = 0xFF
STOCK_BRANCHES = ['POLICY_BRANCH_TRADITION', 'POLICY_BRANCH_LIBERTY', 'POLICY_BRANCH_HONOR', 'POLICY_BRANCH_PIETY', 'POLICY_BRANCH_PATRONAGE',
                  'POLICY_BRANCH_AESTHETICS', 'POLICY_BRANCH_COMMERCE', 'POLICY_BRANCH_EXPLORATION', 'POLICY_BRANCH_RATIONALISM']
ALL_VICTORIES = ['VICTORY_TIME', 'VICTORY_SPACE_RACE', 'VICTORY_DOMINATION', 'VICTORY_CULTURAL', 'VICTORY_DIPLOMATIC']


def calendar(start, rows):
    """(end year, turns) of a calendar that starts in `start`: rows of (months per turn, number of turns)."""
    return start + sum(m * n for m, n in rows) // 12, sum(n for _, n in rows)


def speeds_sql(prefix, hist, unbound):
    """hist / unbound: (stock speed to copy, [(months per turn, turns), ...]). Returns the SQL of the two speeds."""
    out = [f"-- Two game speeds of the mod's own (tools/unbound.py): GAMESPEED_{prefix}_HISTORICAL with the calendar of the historical scenario and",
           f"-- GAMESPEED_{prefix}_UNBOUND with the calendar of the Unbound one; each load screen picks its speed, and the scenario script reads it",
           "-- to tell the two scenarios apart. The stock speeds stay as they are."]
    for kind, (base, rows) in (('HISTORICAL', hist), ('UNBOUND', unbound)):
        t = f'GAMESPEED_{prefix}_{kind}'
        out += [f"CREATE TEMP TABLE tmp_gs AS SELECT * FROM GameSpeeds WHERE Type = '{base}';",
                f"UPDATE tmp_gs SET ID = (SELECT MAX(ID) + 1 FROM GameSpeeds), Type = '{t}', Description = 'TXT_KEY_{t}', Help = 'TXT_KEY_{t}_HELP';",
                "INSERT INTO GameSpeeds SELECT * FROM tmp_gs; DROP TABLE tmp_gs;"]
        out += [f"INSERT INTO GameSpeed_Turns (GameSpeedType, MonthIncrement, TurnsPerIncrement) VALUES ('{t}', {m}, {n});" for m, n in rows]
    return '\n'.join(out) + '\n'


def world_sql(prefix, base, **cols):
    """A copy of the stock world size `base` as WORLDSIZE_<prefix>_HISTORICAL with some columns changed."""
    t = f'WORLDSIZE_{prefix}_HISTORICAL'
    sets = ', '.join(f'{k} = {v}' for k, v in cols.items())
    return '\n'.join([f"CREATE TEMP TABLE tmp_w AS SELECT * FROM Worlds WHERE Type = '{base}';",
                      f"UPDATE tmp_w SET ID = (SELECT MAX(ID) + 1 FROM Worlds), Type = '{t}', Description = 'TXT_KEY_{t}', Help = 'TXT_KEY_{t}_HELP', {sets};",
                      "INSERT INTO Worlds SELECT * FROM tmp_w; DROP TABLE tmp_w;"]) + '\n'


def _lua_set(items):
    return '{ ' + ', '.join(f'["{s}"] = true' for s in items) + ' }' if items else '{}'


def scenario_lua(title, prefix, cap_eras=(), cap_allow=(), cap_block=(), hist_closed_branches=(), unbound_closed_prefix=None,
                 wonders=None, no_religion=False):
    """The rules of the historical scenario as a Lua script.
    cap_eras: eras whose techs nobody may research, except cap_allow; cap_block: further techs nobody may research.
    hist_closed_branches: policy branches closed in the historical scenario; unbound_closed_prefix: branches whose Type starts
    with it are closed in Unbound (the scenario's own policy set). wonders: {building: (branch in the historical scenario, branch in
    Unbound)} for the wonders the database leaves without a branch. no_religion: no founded religion in the historical scenario."""
    wl = ''.join(f'\t["{b}"] = {{ "{h}", "{u}" }},\n' for b, (h, u) in (wonders or {}).items())
    return Template(r'''----------------------------------------------------------------
-- $title: the rules of the historical scenario (generated by tools/unbound.py; do not edit by hand).
-- The two scenarios of the mod, "$title" and "$title: Unbound", load one database, which holds no historical limit.
-- The limits live here and apply only in the historical scenario, told apart by its game speed: each load screen sets a speed
-- of its own (GAMESPEED_${prefix}_HISTORICAL or GAMESPEED_${prefix}_UNBOUND), and the speed is kept in the save, so a loaded game
-- keeps its rules. The AI goes through the same game events as the player.
----------------------------------------------------------------
local kHistoricalSpeed = GameInfoTypes["GAMESPEED_${prefix}_HISTORICAL"];
local bHistorical = (kHistoricalSpeed ~= nil) and (Game.GetGameSpeedType() == kHistoricalSpeed);

-- the tech cap (historical only): the techs of these eras, except the allowed ones, and the blocked ones
local kCapEras = $cap_eras;
local kCapAllow = $cap_allow;
local kCapBlock = $cap_block;
-- policy branches closed in the historical scenario, and the prefix of the branches closed in Unbound (the scenario's own set)
local kHistoricalClosed = $hist_closed;
local ksUnboundClosedPrefix = $unbound_prefix;
-- wonders whose policy branch depends on the scenario: building = { historical branch, Unbound branch }
local kWonderBranch = {
$wonders};
local kbNoReligion = $no_religion;

local tBlockedTech = {};
local tClosedBranch = {};
local tWonderBranch = {};
if bHistorical then
	for tech in GameInfo.Technologies() do
		if (kCapEras[tech.Era] and not kCapAllow[tech.Type]) or kCapBlock[tech.Type] then
			tBlockedTech[tech.ID] = true;
		end
	end
end
for branch in GameInfo.PolicyBranchTypes() do
	if bHistorical then
		if kHistoricalClosed[branch.Type] then tClosedBranch[branch.ID] = true; end
	elseif ksUnboundClosedPrefix ~= nil and string.sub(branch.Type, 1, string.len(ksUnboundClosedPrefix)) == ksUnboundClosedPrefix then
		tClosedBranch[branch.ID] = true;
	end
end
for building, pair in pairs(kWonderBranch) do
	local b = GameInfo.Buildings[building];
	local br = GameInfo.PolicyBranchTypes[bHistorical and pair[1] or pair[2]];
	if b ~= nil and br ~= nil then tWonderBranch[b.ID] = br.ID; end
end

local function CanResearch(iPlayer, iTech)
	return not tBlockedTech[iTech];
end
local function CanResearchGoody(iPlayer, iTech)
	return not tBlockedTech[iTech];
end
local function CanAdoptPolicyBranch(iPlayer, iBranch)
	return not tClosedBranch[iBranch];
end
local function CanConstruct(iPlayer, iBuilding)
	local iBranch = tWonderBranch[iBuilding];
	if iBranch == nil then return true; end
	local pPlayer = Players[iPlayer];
	return pPlayer ~= nil and pPlayer:IsPolicyBranchUnlocked(iBranch);
end
local function CanFoundReligion(iPlayer, iCity)
	return false;
end

if next(tBlockedTech) ~= nil then
	if GameEvents.PlayerCanEverResearch then GameEvents.PlayerCanEverResearch.Add(CanResearch); end
	GameEvents.PlayerCanResearch.Add(CanResearch);
	if GameEvents.GoodyHutCanResearch then GameEvents.GoodyHutCanResearch.Add(CanResearchGoody); end
end
if next(tClosedBranch) ~= nil then
	GameEvents.PlayerCanAdoptPolicyBranch.Add(CanAdoptPolicyBranch);
end
if next(tWonderBranch) ~= nil then
	GameEvents.PlayerCanConstruct.Add(CanConstruct);
end
if bHistorical and kbNoReligion then
	GameEvents.PlayerCanFoundReligion.Add(CanFoundReligion);
end
local function Count(t) local n = 0; for _ in pairs(t) do n = n + 1; end return n; end
print(string.format("$title: %s scenario; %d techs beyond the cap, %d policy branches closed, %d wonders tied to a branch%s",
	bHistorical and "historical" or "Unbound", Count(tBlockedTech), Count(tClosedBranch), Count(tWonderBranch),
	(bHistorical and kbNoReligion) and ", pantheons only" or ""));
''').substitute(title=title, prefix=prefix, cap_eras=_lua_set(cap_eras), cap_allow=_lua_set(cap_allow), cap_block=_lua_set(cap_block),
                hist_closed=_lua_set(hist_closed_branches), unbound_prefix=f'"{unbound_closed_prefix}"' if unbound_closed_prefix else 'nil',
                wonders=wl, no_religion='true' if no_religion else 'false')


EMPTY_CONTEXT = '<?xml version="1.0" encoding="utf-8"?>\n<!-- Empty context: the matching .lua file carries the logic. -->\n<Context />\n'


def write_scenario_lua(ui_dir, base, text):
    open(os.path.join(ui_dir, f'{base}_Scenario.lua'), 'w', encoding='utf-8').write(text)
    open(os.path.join(ui_dir, f'{base}_Scenario.xml'), 'w', encoding='utf-8').write(EMPTY_CONTEXT)


LOAD_SCREEN = Template(r'''----------------------------------------------------------------
-- $title scenario load screen$which (generated by tools/unbound.py from text/build_text.py; do not edit by hand)
-- Modelled on Firaxis' scenario load screens: picks the scenario map,
-- locks the civ list to $sides, lets the player
-- choose $choose and a difficulty, and starts the game.
-- The mod has two entries, "$title" and "$title: Unbound"; their load screens are the same
-- file but for kbUnbound. Each sets its own map (the same map with its own header), game speed
-- (the calendar, and the marker the scenario script reads), victories, turn limit and options.
----------------------------------------------------------------
include( "IconSupport" );
include( "UniqueBonuses" );

local kbUnbound = $unbound;

ksModID = "$mod_id";
ksMapFile = kbUnbound and "${base}_Unbound.Civ5Map" or "${base}.Civ5Map";
ksSpeed = kbUnbound and "GAMESPEED_${prefix}_UNBOUND" or "GAMESPEED_${prefix}_HISTORICAL";
ksText = kbUnbound and "TXT_KEY_${prefix}_UNBOUND" or "TXT_KEY_${prefix}";   -- _TITLE and _INTRO
kiMaxTurns = kbUnbound and $unb_turns or $hist_turns; -- $turns_note
ktVictories = kbUnbound and $unb_victories or $hist_victories;

-- index = player slot in the scenario map; names and blurbs come from the mod's text file (EN + RU)
ktScenario = {
$civs}

g_CurrentPlayerIndex = nil; -- nil = random

----------------------------------------------------------------
function OnBack()
	if(not Controls.SelectCivScrollPanel:IsHidden()) then
		ToggleCivSelection();
	else
		UIManager:DequeuePopup( ContextPtr );
	end
end
Controls.BackButton:RegisterCallback(Mouse.eLClick, OnBack);

ContextPtr:SetInputHandler( function(uiMsg, wParam, lParam)
	if uiMsg == KeyEvents.KeyDown then
		if wParam == Keys.VK_ESCAPE or wParam == Keys.VK_RETURN then
			OnBack();
		end
	end
	return true;
end);

----------------------------------------------------------------
Controls.StartButton:RegisterCallback(Mouse.eLClick, function()
	PreGame.Reset();

	local iModVersion = Modding.GetActivatedModVersion(ksModID);
	local scenarioMap = Modding.GetEvaluatedFilePath(ksModID, iModVersion, ksMapFile);

	PreGame.SetMapScript(scenarioMap.EvaluatedPath);
	PreGame.SetLoadWBScenario(true);
	UI.ResetScenarioPlayerSlots(true);
	PreGame.SetOverrideScenarioHandicap(true);
	PreGame.SetHandicap(0, g_CurrentDifficulty);
	PreGame.SetGameSpeed(GameInfo.GameSpeeds[ksSpeed].ID);
	PreGame.SetEra(GameInfo.Eras["$era"].ID);
	-- the victories, the turn limit and the options of this scenario (the map's header lists the same)
	for row in GameInfo.Victories() do
		PreGame.SetVictory(row.ID, ktVictories[row.Type] == true);
	end
	PreGame.SetMaxTurns(kiMaxTurns);
	PreGame.SetGameOption("GAMEOPTION_NO_TUTORIAL", true);
	PreGame.SetGameOption("GAMEOPTION_NO_LEAGUES", not kbUnbound);

	local playerIndex = g_CurrentPlayerIndex;
	if(playerIndex == nil) then
		playerIndex = math.random(0, table.count(ktScenario) - 1);
	end
	UI.MoveScenarioPlayerToSlot( playerIndex, 0 );

	Events.SerialEventStartGame();
	UIManager:SetUICursor( 1 );
end);

----------------------------------------------------------------
function DifficultySelected(button, difficulty)
	g_CurrentDifficulty = difficulty;
	g_CurrentDifficultyButton.SelectionAnim:SetHide(true);
	button.SelectionAnim:SetHide(false);
	g_CurrentDifficultyButton = button;
end

function LeaderOf(civ)
	return GameInfo.Leaders[GameInfo.Civilization_Leaders( "CivilizationType = '" .. civ.Type .. "'" )().LeaderheadType];
end
function TraitOf(leader)
	return GameInfo.Traits[GameInfo.Leader_Traits("LeaderType ='" .. leader.Type .. "'")().TraitType];
end
function TitleOf(civ, leader, trait)
	return string.format("%s - %s (%s)", Locale.ConvertTextKey(leader.Description), Locale.ConvertTextKey(civ.ShortDescription), Locale.ConvertTextKey(trait.ShortDescription));
end

function Initialize()
	Controls.ScreenTitle:LocalizeAndSetText(ksText .. "_TITLE");

	local defaultDifficulty = GameInfo.HandicapInfos["HANDICAP_PRINCE"] or GameInfo.HandicapInfos()();
	g_CurrentDifficulty = defaultDifficulty.ID;

	for info in GameInfo.HandicapInfos("Type <> 'HANDICAP_AI_DEFAULT'") do
		local controlTable = {};
		ContextPtr:BuildInstanceForControl( "ItemInstance", controlTable, Controls.DifficultyStack );
		if(info.ID == g_CurrentDifficulty) then
			g_CurrentDifficultyButton = controlTable;
			controlTable.SelectionAnim:SetHide(false);
		end
		IconHookup( info.PortraitIndex, 64, info.IconAtlas, controlTable.Icon );
		controlTable.Help:LocalizeAndSetText(info.Help);
		controlTable.Name:LocalizeAndSetText(info.Description);
		controlTable.Button:SetToolTipString(Locale.ConvertTextKey( info.Help ) );
		controlTable.Button:RegisterCallback(Mouse.eLClick, function() DifficultySelected(controlTable, info.ID); end);
	end

	Controls.CivilizationButton:RegisterCallback(Mouse.eLClick, function() ToggleCivSelection() end);
	Controls.DifficultyStack:CalculateSize();
	Controls.DifficultyStack:ReprocessAnchoring();
	Controls.DifficultyScrollPanel:CalculateInternalSize();

	BuildCivSelectList();
	SetPlayerIndex(g_CurrentPlayerIndex);
end

function ToggleCivSelection()
	if(not Controls.SelectCivScrollPanel:IsHidden()) then
		Controls.SelectCivScrollPanel:SetHide(true);
		Controls.DifficultySelectionBox:SetHide(false);
		Controls.DoMBox:SetHide(false);
		Controls.StartButton:SetHide(false);
	else
		BuildCivSelectList();
		Controls.SelectCivScrollPanel:SetHide(false);
		Controls.DifficultySelectionBox:SetHide(true);
		Controls.DoMBox:SetHide(true);
		Controls.StartButton:SetHide(true);
	end
end

function BuildCivSelectList()
	Controls.SelectCivStack:DestroyAllChildren();

	if(g_CurrentPlayerIndex ~= nil) then
		local controlTable = {};
		ContextPtr:BuildInstanceForControl( "SelectCivInstance", controlTable, Controls.SelectCivStack );
		controlTable.Button:SetVoid1( -1 );
		controlTable.Button:RegisterCallback( Mouse.eLClick, function() SetPlayerIndex(nil); ToggleCivSelection(); end );
		controlTable.Title:LocalizeAndSetText("TXT_KEY_RANDOM_LEADER");
		controlTable.Description:LocalizeAndSetText("TXT_KEY_RANDOM_LEADER_HELP");
		IconHookup( 22, 128, "LEADER_ATLAS", controlTable.Portrait );
		if(questionOffset ~= nil) then
			controlTable.Icon:SetTexture( questionTextureSheet );
			controlTable.Icon:SetTextureOffset( questionOffset );
			controlTable.IconShadow:SetTexture( questionTextureSheet );
			controlTable.IconShadow:SetTextureOffset( questionOffset );
		end
		controlTable.BonusDescription:SetText( "" );
		for buttonNum = 1, 2 do
			controlTable["B"..buttonNum]:SetTexture( questionTextureSheet );
			controlTable["B"..buttonNum]:SetTextureOffset( questionOffset );
			controlTable["B"..buttonNum]:SetToolTipString( unknownString );
			controlTable["B"..buttonNum]:SetHide(false);
			controlTable["BF"..buttonNum]:SetHide(false);
		end
	end

	for playerIndex, entry in pairs(ktScenario) do
		if(playerIndex ~= g_CurrentPlayerIndex) then
			local civ = GameInfo.Civilizations[entry.Civ];
			if(civ ~= nil) then
				local leader = LeaderOf(civ);
				local trait = TraitOf(leader);
				local colorSet = GameInfo.PlayerColors[civ.DefaultPlayerColor];
				local primaryColor = GameInfo.Colors[colorSet.PrimaryColor];
				local secondaryColor = GameInfo.Colors[colorSet.SecondaryColor];

				local controlTable = {};
				ContextPtr:BuildInstanceForControl( "SelectCivInstance", controlTable, Controls.SelectCivStack );
				controlTable.Button:SetVoid1( civ.ID );
				controlTable.Button:RegisterCallback( Mouse.eLClick, function() SetPlayerIndex(playerIndex); ToggleCivSelection(); end);
				controlTable.Description:LocalizeAndSetText( civ.ShortDescription );

				IconHookup( leader.PortraitIndex, 128, leader.IconAtlas, controlTable.Portrait );
				local textureOffset, textureAtlas = IconLookup( civ.PortraitIndex, 64, civ.IconAtlas );
				if textureOffset ~= nil then
					controlTable.Icon:SetTexture( textureAtlas );
					controlTable.Icon:SetTextureOffset( textureOffset );
					controlTable.IconShadow:SetTexture( textureAtlas );
					controlTable.IconShadow:SetTextureOffset( textureOffset );
				end
				controlTable.Icon:SetColor( Vector4( primaryColor.Red, primaryColor.Green, primaryColor.Blue, primaryColor.Alpha ) );
				controlTable.TeamColor:SetColor( Vector4( secondaryColor.Red, secondaryColor.Green, secondaryColor.Blue, secondaryColor.Alpha ) );
				controlTable.BonusDescription:SetText( Locale.ConvertTextKey( trait.Description ) );
				controlTable.Title:SetText( TitleOf(civ, leader, trait) );
				PopulateUniqueBonuses( controlTable, civ, leader );
			end
		end
	end

	Controls.SelectCivStack:CalculateSize();
	Controls.SelectCivStack:ReprocessAnchoring();
	Controls.SelectCivScrollPanel:CalculateInternalSize();
end

function SetPlayerIndex(playerIndex)
	g_CurrentPlayerIndex = playerIndex;
	if(playerIndex ~= nil) then
		local entry = ktScenario[playerIndex];
		local civ = GameInfo.Civilizations[entry.Civ];
		local leader = LeaderOf(civ);
		local trait = TraitOf(leader);
		IconHookup( leader.PortraitIndex, 128, leader.IconAtlas, Controls.Portrait );
		IconHookup( civ.PortraitIndex, 64, civ.IconAtlas, Controls.IconShadow );
		Controls.BonusDescription:LocalizeAndSetText(trait.Description);
		Controls.Title:SetText( TitleOf(civ, leader, trait) );
		PopulateUniqueBonuses( Controls, civ, leader );
		Controls.Quote:LocalizeAndSetText( "TXT_KEY_${prefix}_BLURB_" .. entry.Key );
	else
		Controls.Title:LocalizeAndSetText("TXT_KEY_RANDOM_LEADER");
		IconHookup( 22, 128, "LEADER_ATLAS", Controls.Portrait );
		if(questionOffset ~= nil) then
			Controls.IconShadow:SetTexture( questionTextureSheet );
			Controls.IconShadow:SetTextureOffset( questionOffset );
		end
		Controls.BonusDescription:SetText( "" );
		for buttonNum = 1, 2 do
			Controls["B"..buttonNum]:SetTexture( questionTextureSheet );
			Controls["B"..buttonNum]:SetTextureOffset( questionOffset );
			Controls["B"..buttonNum]:SetToolTipString( unknownString );
			Controls["B"..buttonNum]:SetHide(false);
			Controls["BF"..buttonNum]:SetHide(false);
		end
		Controls.Quote:LocalizeAndSetText( ksText .. "_INTRO" );
	end
	Controls.MainStack:CalculateSize();
	Controls.MainStack:ReprocessAnchoring();
	Controls.DoMScrollPanel:CalculateInternalSize();
end

Initialize();
''')


def load_screens(ui_dir, *, title, base, prefix, mod_id, sides, choose, civs, era, hist_victories, hist_turns, unb_victories, unb_turns, turns_note):
    """Write ui/<base>LoadScreen.lua (historical) and ui/<base>UnboundLoadScreen.lua (Unbound), and the Unbound copy of the XML
    (ui/<base>LoadScreen.xml is the hand-made layout both use). civs: [(civilization type, key)] in slot order."""
    civ_lua = ''.join(f'\t[{i}] = {{ Civ = "{c}", Key = "{k}" }},\n' for i, (c, k) in enumerate(civs))
    vic = lambda vs: '{ ' + ', '.join(f'{v} = true' for v in vs) + ' }'
    for unbound, fn in ((False, f'{base}LoadScreen.lua'), (True, f'{base}UnboundLoadScreen.lua')):
        text = LOAD_SCREEN.substitute(title=title, which=' (Unbound)' if unbound else '', sides=sides, choose=choose, unbound='true' if unbound else 'false',
                                      mod_id=mod_id, base=base, prefix=prefix, civs=civ_lua, era=era, hist_victories=vic(hist_victories), hist_turns=hist_turns,
                                      unb_victories=vic(unb_victories), unb_turns=unb_turns, turns_note=turns_note)
        open(os.path.join(ui_dir, fn), 'w', encoding='utf-8').write(text)
    shutil.copy(os.path.join(ui_dir, f'{base}LoadScreen.xml'), os.path.join(ui_dir, f'{base}UnboundLoadScreen.xml'))


# ============================================================== the late strategic resources
def _ok_coal(t, e, f, tundra): return e == 1 and f == NONE and (t in (GRASS, PLAINS) or (tundra and t == TUNDRA))
def _ok_oil(t, e, f): return e == 0 and ((f == NONE and t in (DESERT, TUNDRA, SNOW)) or (f in (JUNGLE, MARSH) and t in (GRASS, PLAINS)))
def _ok_alu(t, e, f): return e == 1 and f == NONE and t in (PLAINS, DESERT, TUNDRA)
def _ok_uranium(t, e, f): return e < 2 and t in (GRASS, PLAINS, DESERT, TUNDRA, SNOW) and f in (NONE, JUNGLE, FOREST, MARSH)
def _ok_iron(t, e, f): return e < 2 and f == NONE and t in (GRASS, PLAINS, DESERT, TUNDRA, SNOW)
def _ok_horse(t, e, f): return e == 0 and f == NONE and t in (GRASS, PLAINS, TUNDRA)


def late_strategics(W, H, neighbors, is_land, terrain, elev, feature, wonder, resource, resamt, improvement, RID, keep_clear, quotas,
                    region=None, avoid=frozenset(), salt='late', coal_on_tundra=False, mind=3, clear=2):
    """Coal, oil (land and sea), aluminium and uranium, placed on a finished map in a stable pseudo-random order (rnd of the hex
    and a salt, so a rebuild gives the same map), on the terrain the game allows each of them (Resource_TerrainBooleans,
    Hills / Flatlands), never on a wonder, a resource, an improvement (the ruins), a hex in `avoid` or within `clear` hexes of a
    tile in keep_clear (cities and starts), and `mind` hexes from each other.
    quotas: {region: {'COAL' | 'OIL' | 'OIL_SEA' | 'ALUMINUM' | 'URANIUM' | 'IRON' | 'HORSE': (count, amount)}} (iron and horses for a
    map that lacks them, e.g. the Unbound map of Hawaii); region: an array of region labels
    for the land (None: the whole map is region 0); a sea hex belongs to the region of the land within two hexes of it.
    Returns ({resource: placed count}, {region: {resource: placed count}})."""
    ok = {'COAL': lambda t, e, f: _ok_coal(t, e, f, coal_on_tundra), 'OIL': _ok_oil, 'ALUMINUM': _ok_alu, 'URANIUM': _ok_uranium, 'IRON': _ok_iron, 'HORSE': _ok_horse}
    keep = list(keep_clear)
    def free(x, y):
        return resource[y, x] == NONE and wonder[y, x] == NONE and improvement[y, x] == NONE and (x, y) not in avoid and feature[y, x] not in (ICE, OASIS, FLOOD) \
            and all(hexdist((x, y), s) > clear for s in keep if abs(s[1] - y) <= clear + 1)
    def reg(x, y):
        if region is None: return 0
        if is_land[y, x]: return int(region[y, x])
        for a, b in neighbors(x, y):
            if 0 <= a < W and 0 <= b < H and is_land[b, a]: return int(region[b, a])
        for a, b in neighbors(x, y):
            if 0 <= a < W and 0 <= b < H:
                for a2, b2 in neighbors(a, b):
                    if 0 <= a2 < W and 0 <= b2 < H and is_land[b2, a2]: return int(region[b2, a2])
        return None
    cands = {}   # (region, kind) -> [(order, x, y)]
    for y in range(H):
        for x in range(W):
            if not free(x, y): continue
            t, e, f = int(terrain[y, x]), int(elev[y, x]), int(feature[y, x])
            if is_land[y, x]:
                if e == 2: continue
                for kind, test in ok.items():
                    if test(t, e, f): cands.setdefault((reg(x, y), kind), []).append((rnd(x, y, salt + kind), x, y))
            elif t == COAST and f == NONE:
                r = reg(x, y)
                if r is not None: cands.setdefault((r, 'OIL_SEA'), []).append((rnd(x, y, salt + 'OIL_SEA'), x, y))
    placed = []; counts = {}; per_region = {}
    for r in sorted(quotas):
        for kind in ('ALUMINUM', 'URANIUM', 'COAL', 'OIL', 'OIL_SEA', 'IRON', 'HORSE'):   # the scarcest terrain first
            n, amt = quotas[r].get(kind, (0, 0)); got = 0
            for _, x, y in sorted(cands.get((r, kind), [])):
                if got >= n: break
                if resource[y, x] != NONE or not all(hexdist((x, y), p) >= mind for p in placed if abs(p[1] - y) <= mind): continue
                name = 'OIL' if kind == 'OIL_SEA' else kind
                resource[y, x] = RID[name]; resamt[y, x] = amt; placed.append((x, y)); got += 1
                counts[name] = counts.get(name, 0) + 1
                pr = per_region.setdefault(r, {}); pr[name] = pr.get(name, 0) + 1
    return counts, per_region


# ============================================================== the backgrounds of the two entries in Mods > Scenarios
def entry_images(src_jpg, out_dir, prefix, keep=75):
    """Two 360x412 DXT1 textures from the mod's cover (the size of the picture on the Scenarios screen): its upper `keep` percent
    (the portraits and the map, without the title and the caption, which the screen gives itself) for the historical scenario, a
    blue-toned copy for Unbound. Returns the two file names."""
    magick = shutil.which('magick') or 'magick'
    names = (f'{prefix}_Scenario.dds', f'{prefix}_Unbound.dds')
    base = [src_jpg, '-gravity', 'north', '-crop', f'100%x{keep}%+0+0', '+repage', '-resize', '412x412^', '-gravity', 'center', '-extent', '360x412']
    for fn, tone in zip(names, ([], ['-colorspace', 'gray', '-fill', '#2f7fb0', '-tint', '85', '-colorspace', 'sRGB'])):
        subprocess.run([magick] + base + tone + ['-define', 'dds:compression=dxt1', '-define', 'dds:mipmaps=0', os.path.join(out_dir, fn)], check=True)
    return list(names)
