#!/usr/bin/env python3
"""Build a Brave New World social policy screen (tabs, ideology pane, tenets) that shows either the nine stock branches or a
scenario's own branches, whichever the running scenario plays with. The island mods (Canarias 1400, Hawaii 1778) keep both
sets in the database: the historical scenario plays with the Paradise Found branches, the Unbound scenario with the stock ones
(tools/paradise_policies.py, tools/unbound.py). The stock SocialPolicyPopup expects the nine stock branches by name and walks the
branches from ID 0, so the mods carry their own copy of the screen, made here from the game's DLC/Expansion2 files.

    build(out_dir, branches, header, historical_speed)
        branches: list of (branch type key as in POLICY_BRANCH_<key>, panel name, box texture, help text key, caption text key)
        historical_speed: the game speed of the historical scenario (the mode marker, see tools/unbound.py)
        writes out_dir/SocialPolicyPopup.xml and out_dir/SocialPolicyPopup.lua

The screen keeps every stock box and adds the scenario's boxes over them (same place, other control IDs: BranchButtonS0, ...);
at start it hides the set the running scenario does not use and walks only the branches of its own set. The stock branch IDs
are untouched, the scenario branches come after the ideologies.

Generalised from src/arcanum-1885/ui/build_policy_screen.py (five Smoky Skies branches).
"""
import os, re

A = os.environ.get('CIV5_ASSETS') or os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/Sid Meier's Civilization V/Civilization V.app/Contents/Assets/Assets")
BNW = os.path.join(A, 'DLC', 'Expansion2', 'UI', 'InGame', 'Popups')
STOCK = [('TRADITION', 'Tradition'), ('LIBERTY', 'Liberty'), ('HONOR', 'Honor'), ('PIETY', 'Piety'), ('AESTHETICS', 'Aesthetics'),
         ('PATRONAGE', 'Patronage'), ('COMMERCE', 'Commerce'), ('EXPLORATION', 'Exploration'), ('RATIONALISM', 'Rationalism')]


def build(out_dir, branches, header, historical_speed):
    xml = open(os.path.join(BNW, 'SocialPolicyPopup.xml'), encoding='utf-8').read()
    lua = open(os.path.join(BNW, 'SocialPolicyPopup.lua'), encoding='utf-8').read()
    assert len(branches) == 5 and not any(n in dict(STOCK).values() for _, n, *_ in branches)
    def cut(s, start, end):
        i = s.index(start); j = s.index(end, i); return i, j
    # ---- XML: the stock rows stay; the scenario's boxes go into the same rows, in stacks of their own that the Lua shows or hides
    i0, i1 = cut(xml, '<!-- TRADITION BOX  -->', '<!-- LIBERTY BOX  -->')
    template = xml[i0:i1]
    assert template.count('BranchButton0') == 1 and 'TraditionPanel' in template
    vtrim = '<Image Anchor="R,T" Offset="0,0" Texture="VerticalTrim.dds" Size="5,290"/>'
    template = template[:template.rindex(vtrim)]
    boxes = []
    for i, (key, name, tex, help_key, cap_key) in enumerate(branches):
        b = template.replace('TRADITION BOX', f'{key} BOX')
        b = b.replace('Assets/UI/Art/Icons/SocialPoliciesTradition.dds', tex).replace('SocialPoliciesTradition.dds', tex)
        b = b.replace('TXT_KEY_POLICY_BRANCH_TRADITION_HELP', help_key).replace('TXT_KEY_POLICY_BRANCH_TRADITION_CAP', cap_key)
        b = b.replace('TraditionPanel', f'{name}Panel')
        b = re.sub(r'(ID="(?:BranchBack|ImageMask|DisabledMask|LockedBox|BranchButton|DisabledBox|Lock|EraLabel))0"', lambda m: m.group(1) + f'S{i}"', b)
        assert f'BranchButtonS{i}' in b and f'LockS{i}"' in b and f'{name}Panel' in b and 'Tradition' not in b
        boxes.append(b)
    stack = '<Stack ID="{}" Anchor="L,T" Offset="0,0" Padding="0" Size="0,0" StackGrowth="Right"{}>\n'
    # top row: the five stock boxes, and the scenario's five over them
    t0, t1 = cut(xml, '<!-- TRADITION BOX  -->', '<!-- BOTTOM ROW')
    t2 = xml.rindex('</Stack>', t0, t1)
    top = ('<Box Anchor="L,T" Offset="0,0" Size="970,290" Color="0,0,0,0">\n' + stack.format('StockTopRow', '') + xml[t0:t2] + '</Stack>\n'
           + stack.format('ScenarioTopRow', ' Hidden="1"') + ('\n' + vtrim + '\n').join(boxes) + '\n</Stack>\n</Box>\n')
    xml2 = xml[:t0] + top + xml[t2:]
    # bottom row: the ideology box stays, the four stock boxes after it get four empty slots over them
    b0 = xml2.index('<!-- RATIONALISM BOX  -->'); b1 = xml2.index('<!-- End bottom row -->'); b2 = xml2.rindex('</Stack>', b0, b1)
    placeholder = '<Box Size="190,290 " Anchor="C,T" Color="0,0,0,0">\n\t\t\t\t\t\t\t<Image Anchor="C,T" Offset="0,0" Size="190,290" Color="255,255,255,50" Texture="SocialPoliciesLiberty.dds"/>\n\t\t\t\t\t\t</Box>'
    bottom = ('<Box Anchor="L,T" Offset="0,0" Size="775,290" Color="0,0,0,0">\n' + stack.format('StockBottomRow', '') + xml2[b0:b2] + '</Stack>\n'
              + stack.format('ScenarioBottomRow', ' Hidden="1"') + '<!-- empty slots -->\n' + ('\n' + vtrim + '\n').join([placeholder] * 4) + '\n</Stack>\n</Box>\n')
    xml2 = xml2[:b0] + bottom + xml2[b2:]
    for i in range(5):
        assert xml2.count(f'ID="BranchButtonS{i}"') == 1
    for i in range(9):
        assert xml2.count(f'ID="BranchButton{i}"') == 1, i
    for _, n in STOCK: assert xml2.count(f'ID="{n}Panel"') == 1, n
    xml2 = xml2.replace('<Context ', f'<!-- {header} Generated by tools/build_policy_screen.py. -->\n<Context ', 1)
    open(os.path.join(out_dir, 'SocialPolicyPopup.xml'), 'w', encoding='utf-8').write(xml2)

    # ---- Lua: the stock instance managers stay, the scenario's are added; the branch loops walk the branches of the running scenario
    def rep(s, old, new, count=1):
        assert s.count(old) == count, (old[:60], s.count(old)); return s.replace(old, new)
    m1 = lua.index('local g_TenetInstanceManager')
    stock_keys = ', '.join(f'"POLICY_BRANCH_{k}"' for k, _ in STOCK)
    scen_keys = ', '.join(f'"POLICY_BRANCH_{k}"' for k, *_ in branches)
    added = (''.join(f'local g_{n}PipeManager = InstanceManager:new( "ConnectorPipe", "ConnectorImage", Controls.{n}Panel );\n' for _, n, *_ in branches) + '\n' +
             ''.join(f'local g_{n}InstanceManager = InstanceManager:new( "PolicyButton", "PolicyIcon", Controls.{n}Panel );\n' for _, n, *_ in branches) + '\n' +
             '-- The two policy sets of the mod: the scenario\'s own branches in the historical scenario (told apart by its game speed, see\n'
             '-- tools/unbound.py), the nine stock branches and the ideologies in Unbound. g_BranchIDs: the branches of the running scenario;\n'
             '-- g_BranchSuffix: branch ID -> the suffix of its box controls (the stock ID for a stock box, S0..S4 for the scenario\'s).\n'
             f'local g_HistoricalSpeed = GameInfoTypes["{historical_speed}"];\n'
             'local g_bHistorical = (g_HistoricalSpeed ~= nil) and (Game.GetGameSpeedType() == g_HistoricalSpeed);\n'
             f'local g_StockBranches = {{ {stock_keys} }};\n'
             f'local g_ScenarioBranches = {{ {scen_keys} }};\n'
             'local g_BranchIDs = {};\n'
             'local g_BranchSuffix = {};\n'
             'for k, sType in ipairs(g_StockBranches) do\n'
             '\tlocal row = GameInfo.PolicyBranchTypes[sType];\n'
             '\tif row ~= nil then\n\t\tg_BranchSuffix[row.ID] = tostring(row.ID);\n\t\tif not g_bHistorical then table.insert(g_BranchIDs, row.ID); end\n\tend\n'
             'end\n'
             'for k, sType in ipairs(g_ScenarioBranches) do\n'
             '\tlocal row = GameInfo.PolicyBranchTypes[sType];\n'
             '\tif row ~= nil then\n\t\tg_BranchSuffix[row.ID] = "S" .. tostring(k - 1);\n\t\tif g_bHistorical then table.insert(g_BranchIDs, row.ID); end\n\tend\n'
             'end\n\n')
    lua2 = lua[:m1] + added + lua[m1:]
    def chain(var, indent, test):
        names = [(f'POLICY_BRANCH_{k}', n) for k, n in STOCK] + [(f'POLICY_BRANCH_{k}', n) for k, n, *_ in branches]
        return ''.join(f'{indent}{"if" if j == 0 else "elseif"} {test} == "{t}" then\n{indent}\tcontrolTable = g_{n}{var}:GetInstance();\n' for j, (t, n) in enumerate(names)) + f'{indent}end\n'
    p0 = lua2.index('function GetPipe(branchType)'); p1 = lua2.index('\treturn controlTable;', p0)
    lua2 = lua2[:p0] + 'function GetPipe(branchType)\n\tlocal controlTable = nil;\n' + chain('PipeManager', '\t', 'branchType') + lua2[p1:]
    q0 = lua2.index('-- decide which panel it goes on', lua2.index('-- Add Policy buttons')); q1 = lua2.index('if (controlTable ~= nil) then', q0)
    lua2 = lua2[:q0] + '-- decide which panel it goes on\n' + chain('InstanceManager', '\t\t\t', 'iBranch') + '\t\t\t' + lua2[q1:]
    # UpdateDisplay: the branches of the running scenario, each with the controls of its box
    lua2 = rep(lua2, '\t-- Adjust Policy Branches\n\tlocal i = 0;\n\tlocal numUnlockedBranches = player:GetNumPolicyBranchesUnlocked();\n--\tif numUnlockedBranches > 0 then\n'
                     '\t\tlocal policyBranchInfo = GameInfo.PolicyBranchTypes[i];\n\t\twhile policyBranchInfo ~= nil and not policyBranchInfo.PurchaseByLevel do\n\t\t\tlocal numString = tostring( i );\n',
               '\t-- Adjust Policy Branches (the branches of the running scenario)\n\tlocal i = 0;\n\tlocal numUnlockedBranches = player:GetNumPolicyBranchesUnlocked();\n'
               '\t\tfor _, i in ipairs(g_BranchIDs) do\n\t\t\tlocal policyBranchInfo = GameInfo.PolicyBranchTypes[i];\n\t\t\tlocal numString = g_BranchSuffix[i];\n')
    lua2 = rep(lua2, '\t\t\tif (bShowAll) then\n\t\t\t\tthisDisabledBox:SetHide(true);\n\t\t\t\tthisLockedBox:SetHide(true);\n\t\t\tend\n\t\t\t\n\t\t\ti = i + 1;\n\t\t\tpolicyBranchInfo = GameInfo.PolicyBranchTypes[i];\n\t\tend\n',
               '\t\t\tif (bShowAll) then\n\t\t\t\tthisDisabledBox:SetHide(true);\n\t\t\t\tthisLockedBox:SetHide(true);\n\t\t\tend\n\t\tend\n')
    # Init: a callback on every branch button of both sets, then the set of the running scenario shown
    lua2 = rep(lua2, '\t-- Activate the Branch buttons\n\tlocal i = 0;\n\tlocal policyBranchInfo = GameInfo.PolicyBranchTypes[i];\n\twhile policyBranchInfo ~= nil and not policyBranchInfo.PurchaseByLevel do\n'
                     '\t\tlocal buttonName = "BranchButton"..tostring( i );\n\t\tlocal thisButton = Controls[buttonName];\n\t\tthisButton:SetVoid1( i ); -- indicates type\n'
                     '\t\tthisButton:RegisterCallback( Mouse.eLClick, PolicyBranchSelected );\n\t\ti = i + 1;\n\t\tpolicyBranchInfo = GameInfo.PolicyBranchTypes[i];\n\tend\n',
               '\t-- Activate the Branch buttons of both sets, and show the set of the running scenario\n\tlocal i = 0;\n\tlocal policyBranchInfo = nil;\n'
               '\tfor iBranch, suffix in pairs(g_BranchSuffix) do\n\t\tlocal thisButton = Controls["BranchButton" .. suffix];\n'
               '\t\tthisButton:SetVoid1( iBranch ); -- indicates type\n\t\tthisButton:RegisterCallback( Mouse.eLClick, PolicyBranchSelected );\n\tend\n'
               '\tControls.StockTopRow:SetHide(g_bHistorical);\n\tControls.StockBottomRow:SetHide(g_bHistorical);\n'
               '\tControls.ScenarioTopRow:SetHide(not g_bHistorical);\n\tControls.ScenarioBottomRow:SetHide(not g_bHistorical);\n')
    lua2 = rep(lua2, '\tprint ("In UpdateDisplay()");\n', '')
    lua2 = rep(lua2, 'local strTextKey = GameInfo.PolicyBranchTypes[iDominantBranch].Title;', 'local strTextKey = GameInfo.PolicyBranchTypes[iDominantBranch].Title or "TXT_KEY_LEADER_OF_CIV";')
    assert 'g_LibertyInstanceManager' in lua2 and 'g_TenetInstanceManager' in lua2 and 'function TenetSelect' in lua2
    assert 'while policyBranchInfo ~= nil and not policyBranchInfo.PurchaseByLevel' not in lua2
    lua2 = (f'-- {header} Brave New World social policy screen (tabs, ideologies, tenets) with two sets of branches: the scenario\'s own in the\n'
            '-- historical scenario, the nine stock ones in Unbound.\n-- Generated from the game\'s DLC/Expansion2 file by tools/build_policy_screen.py.\n' + lua2)
    open(os.path.join(out_dir, 'SocialPolicyPopup.lua'), 'w', encoding='utf-8').write(lua2)
    return len(xml2), len(lua2)
