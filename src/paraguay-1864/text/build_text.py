#!/usr/bin/env python3
"""Generate Paraguay1864_Text.xml: Language_en_US + Language_RU_RU overrides for the five sides, the events and the calendar, and
Paraguay1864_Uniques.sql (the unique units and buildings and the shared scenario rules)."""
import os, html, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ru import RU, RU_EXTRA, RU_UNIQUES
import uniques
from events_text import EVENTS
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools')); import scenario_rules  # noqa: E402
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
DIALOG_KEYS = [l.strip() for l in open(os.path.join(XMLDIR, 'LEADER_DIALOG_KEYS.txt')) if l.strip()]
KEYS = lambda prefix: [k for k in DIALOG_KEYS if k.startswith(prefix)]
OUT = os.path.join(HERE, '..', 'ui', 'Paraguay1864_Text.xml')
NL = '[NEWLINE][NEWLINE]'
# the short replies every side shares; each side adds its own greetings, war cries and endings
COMMON = {
    'GREETING': ["Yes?", "What is it?", "Speak."], 'GOODBYE': ["Good day.", "Until the next time.", "Farewell."],
    'TRADE_YES': ["Agreed.", "Yes.", "Done."], 'TRADE_NO': ["No.", "Unacceptable.", "Impossible."],
    'TRADEREQUEST': ["A proposal.", "Consider this.", "An offer."], 'DEMANDTRIBUTE': ["The war must be paid for. You will contribute.", "Pay, and stay out of this.", "A contribution, if you please."],
    'LETSHEARIT': ["Go on.", "I am listening.", "Speak."], 'AGREE_SHORT': ["Agreed.", "Yes.", "Very well."], 'DISAGREE_SHORT': ["No.", "Never.", "Refused."],
    'TRIBUTE_YES': ["Take it.", "Very well."], 'TRIBUTE_NO': ["No.", "We pay nobody."], 'TRADE_NEEDMORE': ["Not enough.", "Add something.", "More."],
}
F = {}
F['PAR'] = dict(prefix='TXT_KEY_LEADER_ODA_', leader_key='TXT_KEY_LEADER_ODA_NOBUNAGA', civ='JAPAN', trait_key='TXT_KEY_TRAIT_FIGHT_WELL_DAMAGED',
    leader='Francisco Solano Lopez', civ_long='Republic of Paraguay', civ_short='Paraguay', adj='Paraguayan', trait_short='The Nation in Arms',
    trait='Units fight as though they were at full strength even when damaged. +1 [ICON_CULTURE] Culture from each Fishing Boat and +2 [ICON_CULTURE] Culture from each Atoll.',
    dawn="Marshal Lopez, today, 13 December 1864, Paraguay declares war on the Empire of Brazil. The Brazilian army has entered the Banda Oriental to overthrow the Blanco government, Paraguay's only friend on the Plata, and you warned Rio in August that you would not stand by. Your army is the largest in South America: thirty thousand men trained at Cerro Leon since March, the fortress of Humaita closing the river, a railway, an arsenal and a shipyard at Asuncion, steamers on the Paraguay." + NL + "Strike first. Colonel Barrios sails tomorrow for Mato Grosso, and Resquin's horse rides for Dourados and Miranda. Then march south to the aid of Montevideo, across Corrientes if Mitre allows it and if he does not. Brazil has ten times your people and a fleet you cannot match; your soldiers will never surrender.",
    pedia="Francisco Solano Lopez (1827-1870), eldest son of President Carlos Antonio Lopez, was made a brigadier general at eighteen and sent to Europe in 1853-1854 to buy arms and ships and to hire engineers; he came back with Elisa Lynch. He succeeded his father as President of Paraguay in October 1862." + NL + "His war against Brazil, Argentina and Uruguay lasted more than five years and cost Paraguay most of its men. Driven from Humaita, Asuncion and the Cordillera, he fought on in the north-east until he was killed by Brazilian soldiers at Cerro Cora on 1 March 1870.",
    lines={
        'FIRSTGREETING': ["Francisco Solano Lopez, President of the Republic of Paraguay and Marshal of its armies.", "Welcome to Asuncion. You find a small nation that does not ask permission of its neighbours.", "Paraguay receives you. Speak plainly; we are at war."],
        'DECLAREWAR': ["Then Paraguay will fight you as it fights Brazil: to the end.", "So be it. You will find our rivers and our swamps unkind.", "War. Every Paraguayan will answer."],
        'ATTACKED': ["You attack Paraguay? Ask the Brazilians what that costs.", "Another enemy. We have room for one more.", "Humaita has guns enough for you too.", "We will remember this."],
        'DEFEATED': ["I die with my country.", "Take Asuncion. You will have to take every hill and every swamp after it.", "Paraguay is beaten. It never surrendered."],
        'WINWAR': ["The river is ours. Now the Plata will listen to Asuncion.", "Victory. Paraguay counts in the world now."],
        'LOSEWAR': ["A pause. Not a peace.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["Paraguay does not bluff.", "Careful.", "You would regret it."],
    })
F['BRA'] = dict(prefix='TXT_KEY_LEADER_ELIZABETH_', leader_key='TXT_KEY_LEADER_ELIZABETH', civ='ENGLAND', trait_key='TXT_KEY_TRAIT_OCEAN_MOVEMENT',
    leader='Pedro II', civ_long='Empire of Brazil', civ_short='Brazil', adj='Brazilian', trait_short='Imperial Navy',
    trait='+2 [ICON_MOVES] Movement for all naval units. Receives 1 extra Spy.',
    dawn="Your Majesty, the Empire has sent its army into the Banda Oriental to protect the Brazilians of the Uruguayan frontier, and Admiral Tamandare's squadron holds the Uruguay river and the Plata. Flores's Colorados are our allies; Paysandu is under siege. And now the dictator of Paraguay has seized one of our steamers with the new governor of Mato Grosso aboard and declared war on the Empire." + NL + "Mato Grosso is all but undefended, and a month's journey from Rio. Win the war in Uruguay quickly, raise the volunteers of the nation, bring the navy up the rivers to Humaita and Asuncion, and make allies of the Argentines. Brazil is large and slow to move; once it moves, it does not stop.",
    pedia="Pedro II (1825-1891), Emperor of Brazil from 1831 and crowned in 1841, ruled for almost half a century as a constitutional monarch: patron of science and the arts, correspondent of Pasteur and Victor Hugo, a traveller who learned a dozen languages." + NL + "He went in person to the siege of Uruguaiana in September 1865 and refused every compromise with Lopez until the war ended with the Paraguayan leader's death. The abolition of slavery in 1888 cost him the support of the planters, and a military coup proclaimed the republic in November 1889. He died in exile in Paris.",
    lines={
        'FIRSTGREETING': ["Pedro II, Constitutional Emperor and Perpetual Defender of Brazil.", "Welcome. The Empire receives you; please, sit.", "Brazil greets you. I hope you bring news of peace, though I fear you do not."],
        'DECLAREWAR': ["Then the Empire will defend itself, however long it takes.", "So be it. Brazil does not start wars; it finishes them.", "War. I regret it, and I will not waver."],
        'ATTACKED': ["You attack the Empire? Brazil has more men than you have bullets.", "Another enemy. The Voluntarios will answer.", "The fleet will be on your rivers within the month.", "We shall remember this."],
        'DEFEATED': ["The Empire falls. Brazil remains.", "Take the south. You will not take Brazil.", "I have lost. Let history judge."],
        'WINWAR': ["The war is over. Now we must heal.", "Victory, and at what cost."],
        'LOSEWAR': ["A truce. The Empire is patient.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["The Empire does not bluff.", "Careful.", "You would regret it."],
    })
F['ARG'] = dict(prefix='TXT_KEY_LEADER_AHMAD_ALMANSUR_', leader_key='TXT_KEY_LEADER_AHMAD_ALMANSUR', civ='MOROCCO', trait_key='TXT_KEY_TRAIT_GATEWAY_AFRICA',
    leader='Bartolome Mitre', civ_long='Argentine Republic', civ_short='Argentina', adj='Argentine', trait_short='The Port of Buenos Aires',
    trait='Receives +3 [ICON_GOLD] Gold and +1 [ICON_CULTURE] Culture for each Trade Route with a different civ. The Trade Route owners receive +2 [ICON_GOLD] Gold for each Trade Route sent to Argentina.',
    dawn="President Mitre, two years after Pavon the Republic is one again, with Buenos Aires at its head, and you mean to keep it that way. The Banda Oriental is at war, Brazil's army is in it, and Lopez of Paraguay is arming and talking of the balance of the Plata. Argentina is neutral, and should stay so as long as it can." + NL + "Watch Corrientes, which Lopez's armies must cross to reach Brazil or Uruguay, and Entre Rios, where Urquiza still commands the loyalty of his horsemen. If Paraguay forces your hand, you will need Brazil's money and fleet; Brazil will need your army and your ports.",
    pedia="Bartolome Mitre (1821-1906), soldier, poet, translator of Dante and historian of San Martin and Belgrano, led Buenos Aires against the Confederation of Urquiza, won at Pavon in 1861 and was elected the first president of the reunited Argentine Republic in 1862." + NL + "Commander-in-chief of the Allied armies from May 1865, he directed the campaign in Corrientes and the advance into Paraguay until the failure at Curupayty, and left the front for good in January 1868. He founded the newspaper La Nacion in 1870.",
    lines={
        'FIRSTGREETING': ["Bartolome Mitre, President of the Argentine Republic.", "Welcome to Buenos Aires. The Republic is at peace, and means to stay so.", "Argentina receives you. Shall we talk of trade, or of war?"],
        'DECLAREWAR': ["In twenty-four hours to the barracks, in a fortnight in the field, in three months in Asuncion.", "So be it. The Republic will answer.", "War, then. You chose it."],
        'ATTACKED': ["You attack the Argentine Republic? The whole Republic will rise.", "Another enemy. We have had worse at home.", "Very well. The line battalions will answer.", "We will remember this."],
        'DEFEATED': ["The Republic is beaten. The Argentines are not.", "Take Buenos Aires. You will not hold the pampa.", "So it ends."],
        'WINWAR': ["The war is over. Let the Republic return to its work.", "Victory."],
        'LOSEWAR': ["A truce. The Republic needs it.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["The Republic does not bluff.", "Careful.", "You would regret it."],
    })
F['COL'] = dict(prefix='TXT_KEY_LEADER_GENGHIS_', leader_key='TXT_KEY_LEADER_GENGHIS_KHAN', civ='MONGOL', trait_key='TXT_KEY_TRAIT_TERROR', dawn_key='TXT_KEY_CIV5_DAWN_MONGOLIA_TEXT',
    leader='Venancio Flores', civ_long='Colorado Party (Flores)', civ_short='Colorados', adj='Colorado', trait_short='The Cruzada Libertadora',
    trait='Combat bonus (+30%) when fighting City-State units or attacking a City-State itself. All mounted units have +1 [ICON_MOVES] Movement.',
    dawn="General Flores, twenty months after you landed at Rincon de las Gallinas with a handful of men, the Cruzada Libertadora holds the north and the interior of the Banda Oriental. Salto has surrendered, Melo is yours, and with the Brazilian army and squadron at your side you are besieging Paysandu, where Leandro Gomez's garrison refuses to yield." + NL + "Take Paysandu, then march on Montevideo and drive the Blanco government out. Brazil is your ally, Argentina your friend; Paraguay has declared itself the Blancos' protector. Win the Banda Oriental, and you may have to repay your allies in Paraguay.",
    pedia="Venancio Flores (1808-1868), a Colorado caudillo who had fought in the Guerra Grande, was President of Uruguay in 1854-1855. Exiled to Buenos Aires, he served Mitre at Pavon, and in April 1863 he invaded Uruguay with Mitre's tacit support: the Cruzada Libertadora." + NL + "With Brazilian help he took Paysandu and, in February 1865, Montevideo, where he ruled as provisional governor. He signed the Treaty of the Triple Alliance, led the Uruguayan division at Yatay and Tuyuti, and went home in 1866. He was assassinated in a street of Montevideo on 19 February 1868, the same day his rival Bernardo Berro was killed.",
    lines={
        'FIRSTGREETING': ["Venancio Flores, general of the Cruzada Libertadora.", "Welcome to the camp. You find us on horseback, as always.", "The Colorados receive you. Be quick; we ride at dawn."],
        'DECLAREWAR': ["Then the lances will answer.", "So be it. The country belongs to whoever rides it.", "War, then."],
        'ATTACKED': ["You attack the Colorados? We have been at war for two years; one more enemy changes little.", "Another enemy. Mount up.", "Very well. You will see us before you hear us.", "We will remember this."],
        'DEFEATED': ["The Cruzada is beaten. The Colorados are not.", "Take the towns. The country stays ours.", "So it ends, for now."],
        'WINWAR': ["The Banda Oriental is free. Now we govern it.", "Victory, compadres."],
        'LOSEWAR': ["A truce. The horses need rest.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["We do not bluff.", "Careful.", "You would regret it."],
    })
F['BLA'] = dict(prefix='TXT_KEY_LEADER_SELASSIE_', leader_key='TXT_KEY_LEADER_SELASSIE', civ='ETHIOPIA', trait_key='TXT_KEY_TRAIT_BONUS_AGAINST_TECH',
    leader='Atanasio Aguirre', civ_long='Government of Montevideo (Blancos)', civ_short='Blancos', adj='Blanco', trait_short='Defenders of the Laws',
    trait='Combat bonus (+20%) when fighting units from a Civilization with more Cities than you.',
    dawn="President Aguirre, the lawful government of the Republic is besieged on every side. Flores and his Colorados hold the interior; the Empire of Brazil has invaded the north to help them, and its fleet blockades the Uruguay river. Salto has fallen, and Paysandu, under Leandro Gomez, holds out against the Brazilian guns. Paraguay, alone in South America, has taken up your cause." + NL + "Hold Montevideo and Paysandu, keep Saa's and Munoz's columns in the field, and wait for Lopez's armies to arrive. The Blancos have defended Montevideo through a nine-year siege before; they can do it again.",
    pedia="Atanasio Aguirre (1801-1875), a Blanco politician and president of the Senate, became President of Uruguay on 1 March 1864, as Flores's rebellion spread and relations with Brazil broke down. He rejected the Brazilian ultimatum of August 1864 and sought Paraguay's alliance." + NL + "His term ended on 15 February 1865, with Paysandu fallen and Montevideo besieged; his successor Tomas Villalba negotiated the city's surrender to Flores on 20 February. Aguirre went into exile and later returned to Montevideo, where he died in 1875.",
    lines={
        'FIRSTGREETING': ["Atanasio Aguirre, President of the Oriental Republic of Uruguay.", "Welcome to Montevideo. The government of the Republic still sits here, whatever Rio says.", "The lawful government receives you."],
        'DECLAREWAR': ["Then Montevideo will be besieged once more. It has held before.", "So be it.", "War. The Defenders of the Laws will answer."],
        'ATTACKED': ["You attack the lawful government? You join the Empire's invasion.", "Another enemy. We are used to being outnumbered.", "Very well. The walls are manned.", "We will remember this."],
        'DEFEATED': ["Montevideo falls. The Blancos will return.", "Take the city. You will not take the cause.", "So it ends."],
        'WINWAR': ["The Republic is free of invaders. Now, the laws.", "Victory."],
        'LOSEWAR': ["A truce. The city needs it.", "Agreed, for now.", "Very well."],
        'WARBLUFF': ["We do not bluff.", "Careful.", "You would regret it."],
    })
for f in F.values(): f['lines'] = dict(COMMON, **f['lines'])
MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
EXTRA_EN = {'TXT_KEY_PAR1864_SIDE_PAR': 'Paraguay', 'TXT_KEY_PAR1864_SIDE_BRA': 'Empire of Brazil', 'TXT_KEY_PAR1864_SIDE_ARG': 'Argentina', 'TXT_KEY_PAR1864_SIDE_COL': 'Colorados',
            'TXT_KEY_PAR1864_SIDE_BLA': 'Blancos', 'TXT_KEY_PAR1864_SIDE_BARB': 'Peoples of the Chaco',
            'TXT_KEY_PAR1864_TURN': 'Turn {1_Num}', 'TXT_KEY_PAR1864_TURN_TT': 'Turn {1_Num} of the war: two weeks a turn, counted from 13 December 1864'}
EXTRA_EN.update({f'TXT_KEY_PAR1864_MONTH_{i + 1}': m for i, m in enumerate(MONTHS_EN)})
MOODS = ('_NEUTRAL', '_HAPPY', '_ANGRY')
def emit(lang, FF, EXTRA):
    rows = []
    # the game font draws an apostrophe as a double mark, so the texts go into the game without apostrophes
    def rep(tag, text): rows.append(f'    <Replace Tag="{tag}" Text="{html.escape(text.replace(chr(39), "").replace(chr(8217), ""), quote=False).replace(chr(34), "&quot;")}" />')
    for k, f in FF.items():
        c = F[k]['civ']; prefix = F[k]['prefix']; leader_key = F[k]['leader_key']; trait_key = F[k]['trait_key']
        rep(leader_key, f['leader']); rep(leader_key + '_PEDIA', f['pedia'])
        rep(f'TXT_KEY_CIV_{c}_DESC', f['civ_long']); rep(f'TXT_KEY_CIV_{c}_SHORT_DESC', f['civ_short']); rep(f'TXT_KEY_CIV_{c}_ADJECTIVE', f['adj'])
        rep(F[k].get('dawn_key', f'TXT_KEY_CIV5_DAWN_{c}_TEXT'), f['dawn']); rep(trait_key + '_SHORT', f['trait_short']); rep(trait_key, f['trait'])
        for key in KEYS(prefix):
            suf = key[len(prefix):]; base = suf; mood = ''
            for m in MOODS:
                if suf.endswith(m): base, mood = suf[:-len(m)], m
            parts = base.rsplit('_', 1)
            if parts[-1].isdigit(): base, n = parts[0], int(parts[1]) - 1
            else: n = {'_NEUTRAL': 0, '_HAPPY': 1, '_ANGRY': 2}.get(mood, 0)
            if base in f['lines']: lines = f['lines'][base]; rep(key, lines[n % len(lines)])
    for eid, (t_en, x_en, t_ru, x_ru) in EVENTS.items():
        rep(f'TXT_KEY_PAR1864_EVT_{eid}_TITLE', t_en if lang == 'en' else t_ru); rep(f'TXT_KEY_PAR1864_EVT_{eid}_TEXT', x_en if lang == 'en' else x_ru)
    for k2, v in EXTRA.items(): rep(k2, v)
    # unique units and buildings (text/uniques.py; Russian in ru.py)
    for u in uniques.UNITS + uniques.BUILDINGS:
        t = ('UNIT' if u in uniques.UNITS else 'BUILDING') + '_PAR1864_' + u['key']
        name, help_, strategy, pedia = (u['name'], u['help'], u['strategy'], u['pedia']) if lang == 'en' else RU_UNIQUES[u['key']]
        rep(f'TXT_KEY_{t}', name); rep(f'TXT_KEY_{t}_HELP', help_); rep(f'TXT_KEY_{t}_STRATEGY', strategy); rep(f'TXT_KEY_CIV5_PAR1864_{u["key"]}_TEXT', pedia)
    return rows
if __name__ == '__main__':
    rows_en = emit('en', F, EXTRA_EN); rows_ru = emit('ru', RU, RU_EXTRA)
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<!-- Paraguay 1864: leader, civilization, event and unique text (EN + RU). -->\n<GameData>\n  <Language_en_US>\n' + '\n'.join(rows_en) +
           '\n  </Language_en_US>\n  <Language_RU_RU>\n' + '\n'.join(rows_ru) + '\n  </Language_RU_RU>\n</GameData>\n')
    open(OUT, 'w', encoding='utf-8').write(xml)
    print('wrote', OUT, len(rows_en), 'EN +', len(rows_ru), 'RU rows')
    sql_out = os.path.join(HERE, '..', 'ui', 'Paraguay1864_Uniques.sql')
    open(sql_out, 'w', encoding='utf-8').write(uniques.sql() + scenario_rules.sql())
    print('wrote', sql_out, len(uniques.UNITS), 'units +', len(uniques.BUILDINGS), 'buildings')
