----------------------------------------------------------------
-- China 200 scenario load screen
-- Modelled on Firaxis' scenario load screens (Korea / Civil War):
-- picks the scenario map, locks the civ list to the seven sides,
-- lets the player choose a side and a difficulty, and starts the game.
----------------------------------------------------------------
include( "IconSupport" );
include( "UniqueBonuses" );

ksModID = "7c1f4e92-0200-4b6d-9a35-2e8d61c0f4a7";
ksMapFile = "China200.Civ5Map";

-- index = player slot in the scenario map
ktScenario = {
	[0] = { Civ = "CIVILIZATION_CHINA", Name = "Han Court", Leader = "Cao Cao",
		Blurb = "Jian'an 5 (200). Cao Cao holds Emperor Xian at Xu and commands in his name, but Yuan Shao has crossed the Yellow River with the largest army of the age. Your army at Guandu is outnumbered, Liu Bei is stirring up Runan behind you, and the grain is running short.[NEWLINE][NEWLINE]Hold the line of the Yellow River, strike at Yuan Shao's supplies, then take Hebei. Hold Xu: whoever holds the Emperor speaks for the Han." },
	[1] = { Civ = "CIVILIZATION_GREECE", Name = "Hebei", Leader = "Yuan Shao",
		Blurb = "Yuan Shao holds the four provinces of the north, Ji, Qing, You and Bing, the richest and most populous of the empire, and has marched south against Cao Cao with a hundred thousand foot and ten thousand horse. Your army stands at Liyang on the Yellow River; Cao Cao waits at Guandu, before Xu and the Emperor.[NEWLINE][NEWLINE]Cross the river, break Cao Cao and take the Emperor. Guard your depots, and your sons." },
	[2] = { Civ = "CIVILIZATION_ENGLAND", Name = "Jiangdong", Leader = "Sun Quan",
		Blurb = "Sun Ce has conquered the lands south of the Yangtze in five years. This spring he will be killed, and his eighteen-year-old brother Sun Quan inherits Jiangdong, with Zhou Yu and Zhang Zhao to guide him, the Shanyue in the hills and Huang Zu, the killer of their father, upriver at Xiakou.[NEWLINE][NEWLINE]Hold the river, avenge Sun Jian, and build the fleet: the Yangtze is your wall and your road." },
	[3] = { Civ = "CIVILIZATION_SIAM", Name = "Jing", Leader = "Liu Biao",
		Blurb = "Liu Biao has governed Jing province from Xiangyang for ten years, a refuge for scholars and refugees from the wars of the north, with a hundred thousand armoured men and a great fleet on the Han and the Yangtze. Changsha is in revolt, and the Sun of Jiangdong are at war with your general Huang Zu at Xiakou.[NEWLINE][NEWLINE]Keep the peace of Jing while the north fights, and choose your moment, if it comes." },
	[4] = { Civ = "CIVILIZATION_INCA", Name = "Yi", Leader = "Liu Zhang",
		Blurb = "Liu Zhang rules Yi province, the rich basin of Shu behind its ring of mountains, from Chengdu. This year Zhang Lu of Hanzhong has broken with you, and the Dongzhou soldiers, the refugees your father armed, are restless under Zhao Wei.[NEWLINE][NEWLINE]Hold the passes of the north and the gorges of the east, take Hanzhong back from the Five Pecks of Rice, and keep the outsiders out of Shu." },
	[5] = { Civ = "CIVILIZATION_MONGOL", Name = "Xiliang", Leader = "Ma Teng",
		Blurb = "Ma Teng, General of the Van, holds western Guanzhong and the frontier of Liang with his horsemen and his Qiang allies; his rival and partner Han Sui holds Jincheng. Both have made their peace with the court at Xu through Zhong Yao.[NEWLINE][NEWLINE]Your cavalry is the best in China. Watch Chang'an and the Wei valley, and wait for the day the peace with Cao Cao ends." },
	[6] = { Civ = "CIVILIZATION_ETHIOPIA", Name = "Hanzhong", Leader = "Zhang Lu",
		Blurb = "Zhang Lu, master of the Five Pecks of Rice, rules Hanzhong as a church: libationers in place of officials, charity lodges on the roads. This year he has broken with Liu Zhang, who has killed his mother and his brother.[NEWLINE][NEWLINE]Your valley is small but walled by mountains, with the roads to Shu and to Guanzhong in your hands. Hold Yangping Pass and let your enemies come to you." },
}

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
	PreGame.SetGameSpeed(GameInfo.GameSpeeds["GAMESPEED_QUICK"].ID);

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

function Initialize()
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
				controlTable.Description:SetText( entry.Name );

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
				controlTable.Title:SetText( string.format("%s - %s (%s)", entry.Leader, entry.Name, Locale.ConvertTextKey(trait.ShortDescription)) );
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
		Controls.Title:SetText( string.format("%s - %s (%s)", entry.Leader, entry.Name, Locale.ConvertTextKey(trait.ShortDescription)) );
		PopulateUniqueBonuses( Controls, civ, leader );
		Controls.Quote:SetText( entry.Blurb );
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
		Controls.Quote:SetText( "China in Jian'an 5 (200), on the eve of Guandu. Cao Cao holds the Han emperor at Xu and faces Yuan Shao across the Yellow River; Sun Quan, Liu Biao, Liu Zhang, Ma Teng and Zhang Lu hold the south and west. The Yangtze, the Han, the Xiang and the Gan are navigable. One turn is one year; the events run to the fall of Wu in 280. Only conquest ends the war." );
	end
	Controls.MainStack:CalculateSize();
	Controls.MainStack:ReprocessAnchoring();
	Controls.DoMScrollPanel:CalculateInternalSize();
end

Initialize();
