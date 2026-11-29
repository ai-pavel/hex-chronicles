#!/usr/bin/env python3
"""Generate China200_Text.xml: Language_en_US + Language_RU_RU overrides for the seven sides, the city-states, the events, the calendar
and the unique units and buildings, and China200_Uniques.sql (the unique units and buildings, the Imperial Court and the shared scenario
rules)."""
import os, html, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ru import RU, RU_EXTRA, RU_UNIQUES, RU_CS, RU_TERRACE
import uniques
from events_text import EVENTS
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools')); import scenario_rules  # noqa: E402
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
OUT = os.path.join(HERE, '..', 'ui', 'China200_Text.xml')
NL = '[NEWLINE][NEWLINE]'
# the short replies every side shares; each side adds its own greetings, war cries and endings
COMMON = {
    'GREETING': ["Yes?", "Speak.", "What brings you?"], 'GOODBYE': ["Go in peace.", "Until we meet again.", "Farewell."],
    'TRADE_YES': ["Agreed.", "It is settled.", "Done."], 'TRADE_NO': ["No.", "That cannot be.", "Out of the question."],
    'TRADEREQUEST': ["A proposal.", "Consider this.", "An offer."], 'DEMANDTRIBUTE': ["Your granaries are full and my soldiers are hungry. Send grain.", "Pay, and keep your lands.", "A gift of silk and grain would be wise."],
    'LETSHEARIT': ["Go on.", "I am listening.", "Speak."], 'AGREE_SHORT': ["Agreed.", "Yes.", "Very well."], 'DISAGREE_SHORT': ["No.", "Never.", "Refused."],
    'TRIBUTE_YES': ["Take it.", "Very well."], 'TRIBUTE_NO': ["No.", "Not a single cash."], 'TRADE_NEEDMORE': ["Not enough.", "Add something.", "More."],
}
F = {}
F['CAO'] = dict(prefix='TXT_KEY_LEADER_WUZETIAN_', leader_key='TXT_KEY_LEADER_WU_ZETIAN', civ='CHINA', trait_key='TXT_KEY_TRAIT_ART_OF_WAR',
    leader='Cao Cao', civ_long='The Han Court (Cao Cao)', civ_short='Han Court', adj='Han', trait_short='The Commentary on Sunzi',
    trait='Great Generals are earned 50% faster, and their combat bonus is increased by 15%.',
    dawn="Minister of Works Cao Cao, four years ago you brought the Son of Heaven out of the ruins of Luoyang to Xu, and since then the edicts of the Han have gone out under your seal. Your colonies of soldier-farmers have filled the granaries; Lü Bu is dead, Yuan Shu is dead, Zhang Xiu has come over to you, and this spring you drove Liu Bei out of Xu province. But Yuan Shao, master of the four provinces of the north, has crossed the Yellow River with a hundred thousand men, and your army at Guandu is a fraction of his." + NL + "Hold the line of the river, and look for his weakness: an army that size eats a mountain of grain. Behind you Runan is restless, and in the south Liu Biao and the young Sun Quan are watching. Keep the Emperor at Xu: whoever holds him speaks for the Han.",
    pedia="Cao Cao (155-220), the son of an adopted son of a palace eunuch, raised troops against Dong Zhuo in 189 and made himself master of Yan province. In 196 he brought Emperor Xian to Xu and ruled the court in his name. He destroyed Lü Bu in 198, defeated Yuan Shao at Guandu in 200 and conquered the north by 207, but was turned back at Red Cliffs in 208." + NL + "Chancellor from 208, Duke of Wei in 213 and King of Wei in 216, he died at Luoyang in 220; his son Cao Pi made himself emperor that year. A general who wrote the oldest surviving commentary on the Art of War, he was also one of the finest poets of his age. Later tradition, and the Romance of the Three Kingdoms above all, made him the great villain of the period.",
    lines={
        'FIRSTGREETING': ["Cao Cao, Minister of Works, who serves the Son of Heaven at Xu.", "You come to the court of the Han. Speak plainly; I have little time and a war to win.", "Welcome. The Emperor's business is done here; what is yours?"],
        'DECLAREWAR': ["You defy the edicts of the Son of Heaven. The army of the Han will answer.", "Then we settle it on the field.", "War, then. I have beaten larger men than you."],
        'ATTACKED': ["You attack the court of the Han? You are a rebel, then.", "Another enemy. The empire has seen many.", "Very well. My generals are restless.", "This will be remembered."],
        'DEFEATED': ["Heaven has turned away from me.", "Take Xu. You will find the Emperor a heavier burden than you think.", "So it ends. Write it plainly."],
        'WINWAR': ["The empire is one step closer to peace.", "It is over. Now the farms."],
        'LOSEWAR': ["A truce. For now.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["I do not make idle threats.", "Careful.", "You would regret it."],
    })
F['YUAN'] = dict(prefix='TXT_KEY_LEADER_ALEXANDER_', leader_key='TXT_KEY_LEADER_ALEXANDER', civ='GREECE', trait_key='TXT_KEY_TRAIT_CITY_STATE_FRIENDSHIP',
    leader='Yuan Shao', civ_long='Hebei (Yuan Shao)', civ_short='Hebei', adj='Hebei', trait_short='Four Generations of Excellencies',
    trait='City-State [ICON_INFLUENCE] Influence degrades at half and recovers at twice the normal rate.',
    dawn="General-in-Chief Yuan Shao, the four provinces of the north are yours: Ji, Qing, You and Bing. Gongsun Zan burned himself in his tower at Yijing last year, the Wuhuan chiefs hold their titles from you, and the great families of the north look to the heir of four generations of the Three Excellencies. Now you have marched south with a hundred thousand foot and ten thousand horse, to free the Emperor from the upstart at Xu." + NL + "Your army stands at Liyang on the Yellow River; Cao Cao waits at Guandu with far fewer men. Cross the river, take Baima and Yanjin, and march on Xu. Guard your grain depots well, and settle the question of your heir before your sons settle it for you.",
    pedia="Yuan Shao (died 202) came from a family that had held the highest offices of the Han for four generations. In 189 he led the massacre of the eunuchs in the palace; when Dong Zhuo seized the court he fled east and was chosen leader of the coalition against him. He took Ji province from Han Fu in 191, destroyed Gongsun Zan in 199 and ruled the four northern provinces from Ye." + NL + "Defeated by Cao Cao at Guandu in 200 and again at Cangting in 201, he died of illness in 202. His sons Yuan Tan and Yuan Shang fought each other over the succession, and by 207 Cao Cao had taken everything they held.",
    lines={
        'FIRSTGREETING': ["Yuan Shao, General-in-Chief, of the house that has given the Han four generations of Excellencies.", "You stand before the master of Hebei. Speak.", "Welcome to Ye. The north receives you."],
        'DECLAREWAR': ["My armies cover the plain. You chose this.", "Then Hebei marches.", "War. Let the river decide."],
        'ATTACKED': ["You dare attack the house of Yuan?", "A hundred thousand men will answer you.", "Very well. My generals ask for nothing better.", "This will not be forgotten."],
        'DEFEATED': ["The house of Yuan falls.", "Take Ye. The north will not forget its masters.", "So it ends."],
        'WINWAR': ["The north stands as it should.", "Victory, as was fitting."],
        'LOSEWAR': ["A truce. It suits us both.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["The house of Yuan does not bluff.", "Careful.", "You would regret it."],
    })
F['SUN'] = dict(prefix='TXT_KEY_LEADER_ELIZABETH_', leader_key='TXT_KEY_LEADER_ELIZABETH', civ='ENGLAND', trait_key='TXT_KEY_TRAIT_OCEAN_MOVEMENT',
    leader='Sun Quan', civ_long='Jiangdong (Sun Quan)', civ_short='Jiangdong', adj='Jiangdong', trait_short='The Yangtze Fleets',
    trait='+2 [ICON_MOVES] Movement for all naval units and for embarked land units.',
    dawn="Sun Quan, in five years your brother Sun Ce has conquered everything south of the Yangtze from Kuaiji to Yuzhang, with a few thousand of your father's old soldiers and the friendship of Zhou Yu. This spring he will be killed, and Jiangdong will pass to you at eighteen. The old officers doubt you; the great families of Wu wait to see what you are worth; the Shanyue hold the hills; and upriver at Xiakou sits Huang Zu, whose men killed your father." + NL + "Keep Zhang Zhao at your side for the government and Zhou Yu for the army. Hold the river: it is your wall against the north and your road to the west. Avenge Sun Jian, and in time, the whole Yangtze may be yours.",
    pedia="Sun Quan (182-252) was the second son of Sun Jian, who was killed fighting Liu Biao's general Huang Zu in 191. He inherited Jiangdong from his brother Sun Ce in 200. With Liu Bei he defeated Cao Cao at Red Cliffs in 208; in 219 he took Jing from Liu Bei's general Guan Yu, and in 222 his general Lu Xun destroyed Liu Bei's army at Yiling." + NL + "He was King of Wu under Wei from 221 and proclaimed himself emperor in 229, the third of the three. He reigned for more than fifty years, the longest of any ruler of the period, but his last years were darkened by a bitter quarrel over the succession.",
    lines={
        'FIRSTGREETING': ["Sun Quan, of Wu, master of Jiangdong.", "Welcome to the river. Speak your business.", "Jiangdong receives you. Sit, and tell me what you want."],
        'DECLAREWAR': ["Then you will learn what the river does to armies.", "So be it. The fleet is ready.", "War. My brother would not have hesitated, and neither do I."],
        'ATTACKED': ["You attack Jiangdong? Your ships will burn.", "Another enemy. The Yangtze is wide.", "Very well. Call out the fleet.", "This will be remembered."],
        'DEFEATED': ["The river could not save us.", "Take Wu. The south will never be quiet for you.", "So it ends."],
        'WINWAR': ["The river is ours.", "Victory. My father is avenged."],
        'LOSEWAR': ["A truce. The river can wait.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["I do not bluff.", "Careful.", "You would regret it."],
    })
F['LIUBIAO'] = dict(prefix='TXT_KEY_LEADER_RAMKHAMHAENG_', leader_key='TXT_KEY_LEADER_RAMKHAMHAENG', civ='SIAM', trait_key='TXT_KEY_TRAIT_CITY_STATE_BONUSES',
    leader='Liu Biao', civ_long='Jing (Liu Biao)', civ_short='Jing', adj='Jing', trait_short='Refuge of the Scholars',
    trait='[ICON_CULTURE] Culture from friendly City-States increased by 50%.',
    dawn="Governor Liu Biao, for ten years you have ruled Jing province from Xiangyang, and while the north tore itself apart your province has been at peace. Scholars and refugees by the tens of thousands have come down the Han river to you; your schools edit the classics; you have a hundred thousand armoured men and a great fleet on the Han and the Yangtze. Yuan Shao calls you his ally; you have sent him nothing." + NL + "But Changsha and the south are in revolt under Zhang Xian, the Sun of Jiangdong are at war with your general Huang Zu at Xiakou, and when the war in the north is decided, the winner will look south. Keep Jing whole, and choose your moment, if it comes.",
    pedia="Liu Biao (142-208), a member of the imperial clan and one of the 'Eight Gentlemen' of the scholarly opposition to the eunuchs, was appointed Inspector of Jing province in 190. He made Xiangyang his capital, defeated Sun Jian in 191, and for eighteen years kept Jing out of the wars of the north." + NL + "His court drew the scholars of the empire, among them Song Zhong, Wang Can and the young Zhuge Liang. He gave refuge to Liu Bei in 201 but never moved against Cao Cao. He died in 208 as Cao Cao marched south; his son Liu Cong surrendered Jing without a fight.",
    lines={
        'FIRSTGREETING': ["Liu Biao, Governor of Jing, of the imperial house of Liu.", "Welcome to Xiangyang. You find a province at peace.", "Jing receives its guests with courtesy. Speak."],
        'DECLAREWAR': ["I wanted peace. You did not.", "Then Jing will defend itself.", "War, then. Our walls are high."],
        'ATTACKED': ["You attack Jing? We have done you no harm.", "The fleet will answer.", "Very well. The walls of Xiangyang have held before.", "This will be remembered."],
        'DEFEATED': ["Jing falls. Let the scholars at least be spared.", "Take Xiangyang. Rule it better than the north has ruled itself.", "So it ends."],
        'WINWAR': ["Peace returns to Jing.", "It is over. Now let us return to the books."],
        'LOSEWAR': ["A truce, gladly.", "Agreed.", "Very well."],
        'WARBLUFF': ["I do not threaten lightly.", "Careful.", "You would regret it."],
    })
F['LIUZHANG'] = dict(prefix='TXT_KEY_LEADER_PACHACUTI_', leader_key='TXT_KEY_LEADER_PACHACUTI', civ='INCA', trait_key='TXT_KEY_TRAIT_GREAT_ANDEAN_ROAD',
    leader='Liu Zhang', civ_long='Yi (Liu Zhang)', civ_short='Yi', adj='Yi', trait_short='The Plank Roads',
    trait='Units ignore terrain costs when moving into any tile with Hills. No maintenance costs for improvements in Hills; half cost elsewhere.',
    dawn="Governor Liu Zhang, your father Liu Yan made Yi province a kingdom in all but name: the rich basin of Shu, walled by mountains, which no army from the north has crossed in your lifetime. You have held it for six years. Now Zhang Lu, who held Hanzhong in your name, has turned against you, and you have put his mother and brother to death; and Zhao Wei, your own general, is gathering the great families of Shu against you." + NL + "Your Dongzhou soldiers, the northern refugees your father armed, are loyal but hated. Put down the rebellion, take Hanzhong back from the Five Pecks of Rice, and hold the passes: the land of abundance needs only to be kept shut.",
    pedia="Liu Zhang (died about 219), a member of the imperial clan, succeeded his father Liu Yan as Governor of Yi province in 194. A mild ruler, he could neither control the Dongzhou soldiers nor recover Hanzhong from Zhang Lu." + NL + "In 211, fearing Cao Cao, he invited Liu Bei into Yi to fight Zhang Lu. Liu Bei turned on him in 212, and in 214 Liu Zhang surrendered Chengdu, though it still had thirty thousand soldiers and grain for a year, saying he would not have the people suffer for him. He was sent to Gong'an in Jing, and later served Sun Quan.",
    lines={
        'FIRSTGREETING': ["Liu Zhang, Governor of Yi.", "Welcome to Chengdu. You have come a long way; few do.", "Yi receives you. What news from beyond the mountains?"],
        'DECLAREWAR': ["Then come through the passes, if you can.", "So be it. The mountains are on our side.", "War, then."],
        'ATTACKED': ["You attack Yi? The plank roads burn easily.", "Another enemy at the passes.", "Very well. Call out the Dongzhou soldiers.", "This will be remembered."],
        'DEFEATED': ["I will not have the people suffer for me any longer.", "Take Chengdu. Treat the people well.", "So it ends."],
        'WINWAR': ["The passes are closed again.", "It is over."],
        'LOSEWAR': ["A truce. We want nothing from you.", "Agreed.", "Very well."],
        'WARBLUFF': ["I do not threaten idly.", "Careful.", "You would regret it."],
    })
F['MA'] = dict(prefix='TXT_KEY_LEADER_GENGHIS_', leader_key='TXT_KEY_LEADER_GENGHIS_KHAN', civ='MONGOL', trait_key='TXT_KEY_TRAIT_TERROR', dawn_key='TXT_KEY_CIV5_DAWN_MONGOLIA_TEXT',
    leader='Ma Teng', civ_long='Xiliang (Ma Teng)', civ_short='Xiliang', adj='Xiliang', trait_short='The Horsemen of Liang',
    trait='Combat bonus (+30%) when fighting City-State units or attacking a City-State itself. All mounted units have +1 [ICON_MOVES] Movement.',
    dawn="General of the Van Ma Teng, for twenty years Liang province has been yours and Han Sui's: you joined the rebels of Liang in the 180s, fought beside him and against him, until Zhong Yao made peace between you in the name of the court at Xu. Now you hold western Guanzhong with your horsemen and your Qiang allies, and the court has made you Marquis of Huaili." + NL + "You have the best cavalry in China and the friendship, for now, of Cao Cao. Watch Chang'an and the Wei valley, keep Han Sui close, and be ready: the court will not leave the frontier armies alone forever.",
    pedia="Ma Teng (died 212), from Maoling in Youfufeng, claimed descent from the great Han general Ma Yuan; his mother was a Qiang. He joined Han Sui and the rebels of Liang in the 180s and for twenty years shared the north-west with Han Sui, now as ally, now as enemy." + NL + "In 208 he accepted a post at court and moved to Ye with his family, leaving his army to his son Ma Chao. When Ma Chao and Han Sui rebelled against Cao Cao in 211, Ma Teng and his family were put to death in 212. Ma Chao later joined Liu Bei.",
    lines={
        'FIRSTGREETING': ["Ma Teng, General of the Van, Marquis of Huaili.", "You find us in the saddle, as always.", "Xiliang receives you. Be quick; the horses are restless."],
        'DECLAREWAR': ["Then the horsemen of Liang will answer.", "So be it. You will see us before you hear us.", "War, then."],
        'ATTACKED': ["You attack Xiliang? Mount up!", "Another enemy. The plains are wide.", "Very well. Call the Qiang.", "This will be remembered."],
        'DEFEATED': ["The frontier is beaten. The frontier will rise again.", "Take the towns. The plains stay ours.", "So it ends."],
        'WINWAR': ["The west is ours.", "Victory, brothers."],
        'LOSEWAR': ["A truce. The horses need rest.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["We do not bluff.", "Careful.", "You would regret it."],
    })
F['ZHANG'] = dict(prefix='TXT_KEY_LEADER_SELASSIE_', leader_key='TXT_KEY_LEADER_SELASSIE', civ='ETHIOPIA', trait_key='TXT_KEY_TRAIT_BONUS_AGAINST_TECH',
    leader='Zhang Lu', civ_long='Hanzhong (Zhang Lu)', civ_short='Hanzhong', adj='Hanzhong', trait_short='The Way of the Five Pecks of Rice',
    trait='Combat bonus (+20%) when fighting units from a Civilization with more Cities than you.',
    dawn="Master Zhang Lu, your grandfather Zhang Ling founded the Way of the Five Pecks of Rice, and you have made Hanzhong its land. Libationers govern in place of officials; the sick confess their faults and are healed; charity lodges on the roads feed the traveller; and the refugees of Guanzhong come over the mountains by the tens of thousands. You held Hanzhong in the name of the governors of Yi; this year you have broken with Liu Zhang, and he has killed your mother and your brother." + NL + "Your valley is small, but the mountains wall it on every side, and the roads to Shu and to Guanzhong pass through your hands. Hold Yangping Pass and the plank roads, and let your enemies come to you.",
    pedia="Zhang Lu (died about 216), grandson of Zhang Ling, founder of the Five Pecks of Rice church, was sent by Liu Yan to take Hanzhong about 191 and made it a theocratic state. His libationers governed the faithful, offenders were pardoned three times before they were punished, and free lodges fed travellers. He broke with Liu Zhang in 200 and held Hanzhong for almost thirty years." + NL + "In 215 Cao Cao took the Yangping Pass. Zhang Lu fled to Bazhong, sealing his treasuries as belonging to the state, and surrendered in the eleventh month; Cao Cao made him a marquis and his sons nobles. His church lived on as the Way of the Celestial Masters.",
    lines={
        'FIRSTGREETING': ["Zhang Lu, Master of the Five Pecks of Rice.", "Welcome to Hanzhong. Have you eaten? The lodges feed every traveller.", "The Way receives you. Speak."],
        'DECLAREWAR': ["Then the Ghost Soldiers will meet you in the passes.", "So be it. The mountains will judge you.", "War, then."],
        'ATTACKED': ["You attack the people of the Way?", "Another enemy at the gates of the valley.", "Very well. The libationers will call the faithful.", "This will be remembered."],
        'DEFEATED': ["The storehouses belong to the state. Take them, and spare the people.", "Take Nanzheng. The Way remains.", "So it ends."],
        'WINWAR': ["The valley is at peace.", "It is over."],
        'LOSEWAR': ["A truce, gladly.", "Agreed.", "Very well."],
        'WARBLUFF': ["We do not threaten idly.", "Careful.", "You would regret it."],
    })
for f in F.values(): f['lines'] = dict(COMMON, **f['lines'])
# the city-states: (state, capital) EN; RU_CS in ru.py
CS = {'XIONGNU': ('Southern Xiongnu (Huchuquan)', 'Pingyang'), 'HANSUI': ('Han Sui', 'Jincheng'), 'SONGJIAN': ('Song Jian', 'Fuhan')}
EXTRA_EN = {'TXT_KEY_C200_SIDE_CAO': 'Han Court', 'TXT_KEY_C200_SIDE_YUAN': 'Hebei', 'TXT_KEY_C200_SIDE_SUN': 'Jiangdong', 'TXT_KEY_C200_SIDE_LIUBIAO': 'Jing',
            'TXT_KEY_C200_SIDE_LIUZHANG': 'Yi', 'TXT_KEY_C200_SIDE_MA': 'Xiliang', 'TXT_KEY_C200_SIDE_ZHANG': 'Hanzhong', 'TXT_KEY_C200_SIDE_BARB': 'Barbarians',
            'TXT_KEY_C200_DATE_JIANAN': "Jian'an {1_Num} ({2_Num})", 'TXT_KEY_C200_DATE': '{1_Num} AD',
            'TXT_KEY_C200_SEASON_SPRING': 'spring', 'TXT_KEY_C200_SEASON_SUMMER': 'summer', 'TXT_KEY_C200_SEASON_AUTUMN': 'autumn', 'TXT_KEY_C200_SEASON_WINTER': 'winter',
            'TXT_KEY_C200_TURN': 'Turn {1_Num}', 'TXT_KEY_C200_TURN_TT': 'Turn {1_Num}: one year a turn, counted from Jian\'an 5 (200 AD)'}
MOODS = ('_NEUTRAL', '_HAPPY', '_ANGRY')
def emit(lang, FF, EXTRA, CSN):
    DIALOG_KEYS = [l.strip() for l in open(os.path.join(XMLDIR, 'LEADER_DIALOG_KEYS.txt')) if l.strip()]
    rows = []
    def rep(tag, text): rows.append(f'    <Replace Tag="{tag}" Text="{html.escape(text, quote=False).replace(chr(34), "&quot;")}" />')
    for k, f in FF.items():
        c = F[k]['civ']; prefix = F[k]['prefix']; leader_key = F[k]['leader_key']; trait_key = F[k]['trait_key']
        rep(leader_key, f['leader']); rep(leader_key + '_PEDIA', f['pedia'])
        rep(f'TXT_KEY_CIV_{c}_DESC', f['civ_long']); rep(f'TXT_KEY_CIV_{c}_SHORT_DESC', f['civ_short']); rep(f'TXT_KEY_CIV_{c}_ADJECTIVE', f['adj'])
        rep(F[k].get('dawn_key', f'TXT_KEY_CIV5_DAWN_{c}_TEXT'), f['dawn']); rep(trait_key + '_SHORT', f['trait_short']); rep(trait_key, f['trait'])
        for key in [k2 for k2 in DIALOG_KEYS if k2.startswith(prefix)]:
            suf = key[len(prefix):]; base = suf; mood = ''
            for m in MOODS:
                if suf.endswith(m): base, mood = suf[:-len(m)], m
            parts = base.rsplit('_', 1)
            if parts[-1].isdigit(): base, n = parts[0], int(parts[1]) - 1
            else: n = {'_NEUTRAL': 0, '_HAPPY': 1, '_ANGRY': 2}.get(mood, 0)
            if base in f['lines']: lines = f['lines'][base]; rep(key, lines[n % len(lines)])
    for key, (state, city) in CSN.items():
        rep(f'TXT_KEY_CITYSTATE_C200_{key}', state); rep(f'TXT_KEY_CITY_C200_{key}', city)
    for eid, (t_en, x_en, t_ru, x_ru) in EVENTS.items():
        rep(f'TXT_KEY_C200_EVT_{eid}_TITLE', t_en if lang == 'en' else t_ru); rep(f'TXT_KEY_C200_EVT_{eid}_TEXT', x_en if lang == 'en' else x_ru)
    for k2, v in EXTRA.items(): rep(k2, v)
    # unique units and buildings (text/uniques.py; Russian in ru.py)
    for u in uniques.UNITS + uniques.BUILDINGS:
        t = ('UNIT' if u in uniques.UNITS else 'BUILDING') + '_C200_' + u['key']
        name, help_, strategy, pedia = (u['name'], u['help'], u['strategy'], u['pedia']) if lang == 'en' else RU_UNIQUES[u['key']]
        rep(f'TXT_KEY_{t}', name); rep(f'TXT_KEY_{t}_HELP', help_); rep(f'TXT_KEY_{t}_STRATEGY', strategy); rep(f'TXT_KEY_CIV5_C200_{u["key"]}_TEXT', pedia)
    # the Inca Terrace Farm stays with Yi as the Terraced Fields of Shu
    terrace = uniques.TERRACE if lang == 'en' else RU_TERRACE
    rep('TXT_KEY_IMPROVEMENT_TERRACE_FARM', terrace['name']); rep('TXT_KEY_BUILD_TERRACE_FARM', terrace['build'])
    for key, text in terrace['texts'].items(): rep(key, text)
    return rows
if __name__ == '__main__':
    rows_en = emit('en', F, EXTRA_EN, CS); rows_ru = emit('ru', RU, RU_EXTRA, RU_CS)
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<!-- China 200: leader, civilization, city-state, event and unique text (EN + RU). -->\n<GameData>\n  <Language_en_US>\n' + '\n'.join(rows_en) +
           '\n  </Language_en_US>\n  <Language_RU_RU>\n' + '\n'.join(rows_ru) + '\n  </Language_RU_RU>\n</GameData>\n')
    open(OUT, 'w', encoding='utf-8').write(xml)
    print('wrote', OUT, len(rows_en), 'EN +', len(rows_ru), 'RU rows')
    sql_out = os.path.join(HERE, '..', 'ui', 'China200_Uniques.sql')
    # social policies: no Piety (tools/scenario_rules.py); Tradition, Liberty, Honor, Patronage and Aesthetics stay open
    # (Commerce, Exploration and Rationalism need eras the scenario never reaches)
    open(sql_out, 'w', encoding='utf-8').write(uniques.sql() + scenario_rules.sql())
    print('wrote', sql_out, len(uniques.UNITS), 'units +', len(uniques.BUILDINGS), 'buildings')
