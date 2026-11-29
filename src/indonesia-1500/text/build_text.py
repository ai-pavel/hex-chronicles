#!/usr/bin/env python3
"""Indonesia 1500 text and database rows: the eight kingdoms on top of their donor civilizations (names, leaders, unique-ability
text, Dawn of Man, civilopedia, diplomacy dialogue, city lists), the eighteen city-states, natural wonder names, religions, unique
units and buildings, load-screen blurbs, EN + RU.  Writes ui/Indonesia1500_Text.xml, ui/Indonesia1500_Rules.xml (city lists,
city-states, colours, start year), ui/Indonesia1500_Uniques.sql (uniques and game speeds), and the files of the two scenarios
(tools/unbound.py): the historical rules script ui/Indonesia1500_Scenario.lua and the load screens ui/Indonesia1500LoadScreen.lua
and ui/Indonesia1500UnboundLoadScreen.lua."""
import os, html, sys
HERE = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(HERE, '..', 'ui')
sys.path.insert(0, HERE)
from ru import RU, RU_WONDERS, RU_EXTRA, RU_UNIQUES, RU_RENAMES, RU_CS, RU_RELIGIONS
import uniques
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools')); import unbound
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
DIALOG_KEYS = [l.strip() for l in open(os.path.join(XMLDIR, 'LEADER_DIALOG_KEYS.txt')) if l.strip()]
KEYS = lambda prefix: [k for k in DIALOG_KEYS if k.startswith(prefix)]
NL = '[NEWLINE][NEWLINE]'

DONOR = {
    'MAJAPAHIT': dict(civ='INDONESIA', dawn_key='TXT_KEY_CIV5_DAWN_INDONESIA_TEXT', prefix='TXT_KEY_LEADER_GAJAH_MADA_', leader_key='TXT_KEY_LEADER_GAJAH_MADA', trait_key='TXT_KEY_TRAIT_SPICE'),
    'DEMAK': dict(civ='ARABIA', dawn_key='TXT_KEY_CIV5_DAWN_ARABIA_TEXT', prefix='TXT_KEY_LEADER_HARUN_', leader_key='TXT_KEY_LEADER_HARUN', trait_key='TXT_KEY_TRAIT_LAND_TRADE_GOLD2'),   # BNW uses the ..._GOLD2 text
    'SUNDA': dict(civ='INCA', dawn_key='TXT_KEY_CIV5_DAWN_INCA_TEXT', prefix='TXT_KEY_LEADER_PACHACUTI_', leader_key='TXT_KEY_LEADER_PACHACUTI', trait_key='TXT_KEY_TRAIT_GREAT_ANDEAN_ROAD'),
    'MALACCA': dict(civ='VENICE', dawn_key='TXT_KEY_CIV5_DAWN_VENICE_TEXT', prefix='TXT_KEY_LEADER_ENRICO_DANDOLO_', leader_key='TXT_KEY_LEADER_ENRICO_DANDOLO', trait_key='TXT_KEY_TRAIT_SUPER_CITY_STATE'),
    'ACEH': dict(civ='OTTOMAN', dawn_key='TXT_KEY_CIV5_DAWN_OTTOMANS_TEXT', prefix='TXT_KEY_LEADER_SULEIMAN_', leader_key='TXT_KEY_LEADER_SULEIMAN', trait_key='TXT_KEY_TRAIT_CONVERTS_SEA_BARBARIANS'),
    'BRUNEI': dict(civ='DENMARK', dawn_key='TXT_KEY_CIV5_DAWN_DENMARK_TEXT', prefix='TXT_KEY_LEADER_HARALD_', leader_key='TXT_KEY_LEADER_HARALD', trait_key='TXT_KEY_TRAIT_VIKING_FURY'),
    'LUWU': dict(civ='RUSSIA', dawn_key='TXT_KEY_CIV5_DAWN_RUSSIA_TEXT', prefix='TXT_KEY_LEADER_CATHERINE_', leader_key='TXT_KEY_LEADER_CATHERINE', trait_key='TXT_KEY_TRAIT_STRATEGIC_RICHES'),
    'TERNATE': dict(civ='POLYNESIA', dawn_key='TXT_KEY_CIV5_DAWN_POLYNESIA_TEXT', prefix='TXT_KEY_LEADER_KAMEHAMEHA_', leader_key='TXT_KEY_LEADER_KAMEHAMEHA', trait_key='TXT_KEY_TRAIT_WAYFINDING'),
}
COLORS = {'MAJAPAHIT': ('#F2C230', '#8B1A1A'), 'DEMAK': ('#FFFFFF', '#1B6B3A'), 'SUNDA': ('#F5E6C8', '#3B5323'), 'MALACCA': ('#FFD700', '#1C2E6B'),
          'ACEH': ('#F4F4F4', '#7A0E0E'), 'BRUNEI': ('#1C1C1C', '#F2D300'), 'LUWU': ('#E8E8E8', '#4A2C6B'), 'TERNATE': ('#FFE9A8', '#0F6E7A')}
CITY_STATES = [  # key, minor civ type, trait, EN name, EN city
    ('PASAI', 'MINOR_CIV_IDN1500_PASAI', 'MINOR_TRAIT_MERCANTILE', 'Samudera Pasai', 'Pasai'),
    ('KEDAH', 'MINOR_CIV_IDN1500_KEDAH', 'MINOR_TRAIT_MARITIME', 'Kedah', 'Kota Kedah'),
    ('PATANI', 'MINOR_CIV_IDN1500_PATANI', 'MINOR_TRAIT_MERCANTILE', 'Patani', 'Patani'),
    ('PAHANG', 'MINOR_CIV_IDN1500_PAHANG', 'MINOR_TRAIT_MERCANTILE', 'Pahang', 'Pekan'),
    ('MINANGKABAU', 'MINOR_CIV_IDN1500_MINANGKABAU', 'MINOR_TRAIT_CULTURED', 'Minangkabau', 'Pagaruyung'),
    ('JAMBI', 'MINOR_CIV_IDN1500_JAMBI', 'MINOR_TRAIT_MARITIME', 'Jambi', 'Jambi'),
    ('PALEMBANG', 'MINOR_CIV_IDN1500_PALEMBANG', 'MINOR_TRAIT_MARITIME', 'Palembang', 'Palembang'),
    ('BANJAR', 'MINOR_CIV_IDN1500_BANJAR', 'MINOR_TRAIT_MARITIME', 'Negara Daha', 'Negara Daha'),
    ('KUTAI', 'MINOR_CIV_IDN1500_KUTAI', 'MINOR_TRAIT_CULTURED', 'Kutai', 'Kutai Lama'),
    ('SULU', 'MINOR_CIV_IDN1500_SULU', 'MINOR_TRAIT_MARITIME', 'Sulu', 'Jolo'),
    ('GOWA', 'MINOR_CIV_IDN1500_GOWA', 'MINOR_TRAIT_MILITARISTIC', 'Gowa-Tallo', 'Somba Opu'),
    ('BONE', 'MINOR_CIV_IDN1500_BONE', 'MINOR_TRAIT_MILITARISTIC', 'Bone', 'Watampone'),
    ('BLAMBANGAN', 'MINOR_CIV_IDN1500_BLAMBANGAN', 'MINOR_TRAIT_MILITARISTIC', 'Blambangan', 'Blambangan'),
    ('GELGEL', 'MINOR_CIV_IDN1500_GELGEL', 'MINOR_TRAIT_RELIGIOUS', 'Bali', 'Gelgel'),
    ('BIMA', 'MINOR_CIV_IDN1500_BIMA', 'MINOR_TRAIT_MILITARISTIC', 'Bima', 'Bima'),
    ('WEHALI', 'MINOR_CIV_IDN1500_WEHALI', 'MINOR_TRAIT_MERCANTILE', 'Wehali', 'Laran'),
    ('BACAN', 'MINOR_CIV_IDN1500_BACAN', 'MINOR_TRAIT_MARITIME', 'Bacan', 'Bacan'),
    ('BANDA', 'MINOR_CIV_IDN1500_BANDA', 'MINOR_TRAIT_MERCANTILE', 'Banda', 'Banda Neira'),
]

def lines(name, firstgreeting, declarewar, attacked, defeated, winwar, losewar, warbluff, extra=None):
    """The dialogue set of one leader: the lines that carry the character are given, the short replies are shared."""
    d = {
        'FIRSTGREETING': firstgreeting, 'GREETING': ["Speak.", f"{name} listens.", "Yes?"], 'GOODBYE': ["Go in peace.", "Until the next monsoon.", "Farewell."],
        'DECLAREWAR': declarewar, 'ATTACKED': attacked, 'DEFEATED': defeated, 'WINWAR': winwar, 'LOSEWAR': losewar,
        'TRADE_YES': ["Agreed.", "Yes. Fair.", "Done."], 'TRADE_NO': ["No.", "That is not a fair exchange.", "Refused."],
        'TRADEREQUEST': [f"{name} offers this.", "A trade between kings.", "Consider it."],
        'DEMANDTRIBUTE': ["A gift would keep the peace.", "Pay.", "Tribute."], 'LETSHEARIT': ["Speak.", "Go on.", "Listening."],
        'AGREE_SHORT': ["Agreed.", "Yes.", "Good."], 'DISAGREE_SHORT': ["No.", "Never.", "No."], 'WARBLUFF': warbluff,
        'TRIBUTE_YES': ["Take it.", "Very well."], 'TRIBUTE_NO': [f"{name} pays nobody.", "No."], 'TRADE_NEEDMORE': ["Not enough.", "More."],
        'GREETING_POLITE_HELLO': ["Welcome back, friend. What can we do for each other?"], 'GREETING_NEUTRAL_HELLO': [f"Welcome to {name}. Speak your business."],
        'GREETING_HOSTILE_HELLO': ["You again. Be brief."], 'RESPONSE_REQUEST': [f"{name} has fallen on hard times. A friend would help."],
        'LUXURY_TRADE': ["Our goods for yours. The ships are already loaded."], 'OPEN_BORDERS_EXCHANGE': ["Let our merchants and our boats come and go freely. Both of us will profit."],
        'QUOTE': ["The winds change twice a year. A wise king is ready for both."],
    }
    d.update(extra or {}); return d

EN = {
 'MAJAPAHIT': dict(leader='Ranawijaya', civ_long='The Kingdom of Majapahit', civ_short='Majapahit', adj='Majapahit', trait_short='Nusantara',
   trait='The first 3 cities founded on landmasses other than the one where Majapahit started each provide 2 unique Luxury Resources (and can never be razed).',
   dawn="Girindrawardhana Dyah Ranawijaya, king of Majapahit, ruling from Daha on the Brantas. A century and a half ago the minister Gajah Mada swore the Palapa oath to bring the islands of Nusantara under one crown, and for a time the crown held them. Now Trowulan, the old capital, is past its glory, the ports of the north coast obey Muslim lords, and at Demak a former vassal calls himself sultan." + NL + "You still hold the richest rice land of Java, the temples of the Siwa-Buddha faith and a name that every court of the archipelago knows. Take Tuban and the coast, bring Bali and the eastern islands back to tribute, and show that Majapahit is not finished.",
   pedia="Girindrawardhana Dyah Ranawijaya is known from inscriptions of 1486 issued at Daha (Kediri), in which he calls himself king of Wilwatikta, Janggala and Kediri, that is of Majapahit. The inscriptions mention a war against the line that had ruled from Trowulan, and from about this time the court of Majapahit seems to have been at Daha." + NL + "How long he reigned is uncertain. Tomé Pires, writing in Malacca about 1513, describes a heathen king of Java at Daha whose power was held by his chief minister, the patih. Javanese tradition calls the last king Brawijaya and places the fall of Majapahit to Demak in the 1520s. The kingdom had been the greatest power of the archipelago in the fourteenth century, under Hayam Wuruk and his minister Gajah Mada.",
   cities=['Daha', 'Tuban', 'Trowulan', 'Jenggala', 'Kahuripan', 'Singhasari', 'Canggu', 'Surabaya', 'Gresik', 'Sidayu', 'Pasuruan', 'Lumajang', 'Blitar', 'Wirasaba', 'Sumenep', 'Arosbaya'],
   lines=lines('Majapahit',
    ["I am Ranawijaya, king of Majapahit, lord of Wilwatikta, Janggala and Kediri. Every island once sent tribute to my house. Where is yours?", "Welcome to Daha. Majapahit has received envoys from China and from India; it can receive you.", "A stranger at the court of Majapahit. Speak."],
    ["Then the old kingdom will remind you why it was great.", "War. Gajah Mada swore an oath to unite these islands. I will keep it.", "So be it."],
    ["You attack Majapahit? Better kings than you have tried.", "The army of the Brantas is marching. Count its banners.", "Treachery. The gods of the candi have seen it.", "Come, then."],
    ["Majapahit falls. Every island will remember what it once was.", "You hold Daha. You will never hold its name.", "The last king of Wilwatikta. So be it."],
    ["Majapahit stands. Go home.", "The old crown still has weight."],
    ["Peace. The rice must be planted.", "Agreed.", "A truce, then."],
    ["Do not threaten Majapahit.", "Careful.", "Think again."])),
 'DEMAK': dict(leader='Raden Patah', civ_long='The Sultanate of Demak', civ_short='Demak', adj='Demak', trait_short='The Nine Saints',
   trait="Caravans gain 50% extended range. Your trade routes spread the home city's religion twice as effectively. Oil Resources provide double quantity.",
   dawn="Raden Patah, lord of Demak on the north coast of Java. Javanese tradition makes you a son of the king of Majapahit and a Chinese princess, raised among the Muslim teachers of Ampel and given the swampy coast of Glagah Wangi, which you made into a port. Now the great mosque of Demak stands on its four teak pillars, and the harbour masters from Cirebon to Gresik look to you rather than to Daha." + NL + "The old kingdom in the interior is weak but not yet dead. Build the fleet, carry the faith along the trade routes, take the rice of the Brantas and the pepper of the west, and make the north coast the master of Java.",
   pedia="Raden Patah (died c. 1518) is remembered in Javanese tradition as the founder of Demak, the first Muslim kingdom of Java, and as a son of the last king of Majapahit. Tomé Pires, in Malacca about 1513, knew the lord of Demak as Pate Rodim, the most powerful of the Muslim lords of the north coast, with a large fleet and vassals as far as Palembang; the identification with Raden Patah is usual but not certain." + NL + "The Great Mosque of Demak, traditionally founded in 1479, was said to have been built by the Wali Songo, the nine saints who spread Islam in Java. In 1513 a fleet from Demak and Jepara under Pati Unus attacked the Portuguese in Malacca, and by the 1520s Demak had overthrown the court of Majapahit at Daha.",
   cities=['Demak', 'Cirebon', 'Jepara', 'Semarang', 'Pati', 'Juwana', 'Rembang', 'Lasem', 'Kendal', 'Kaliwungu', 'Pekalongan', 'Tegal', 'Pemalang', 'Jipang', 'Sela', 'Brebes'],
   lines=lines('Demak',
    ["Peace be upon you. I am Raden Patah of Demak. The ports of Java follow my lead; perhaps you will too.", "Welcome to Demak. Pray in our mosque, trade in our harbour, and we will be friends.", "A stranger from over the sea. Speak."],
    ["Then the fleet of Demak sails. You chose this.", "War. The old order is ending, and you with it.", "So be it."],
    ["You attack Demak? The coast will rise against you.", "The ships of Jepara are coming. All of them.", "Treachery. God sees it.", "Come, then."],
    ["Demak falls. The faith will outlive us both.", "You hold the coast. You do not hold its people.", "It is God's will."],
    ["Demak stands. Go home.", "The coast is ours."],
    ["Peace. The harbour must reopen.", "Agreed.", "A truce."],
    ["Do not threaten Demak.", "Careful.", "Think again."],
    {'QUOTE': ["The ports of the coast are many, but the faith is one."]})),
 'SUNDA': dict(leader='Sri Baduga Maharaja', civ_long='The Kingdom of Sunda', civ_short='Sunda', adj='Sundanese', trait_short='Tatar Parahyangan',
   trait='Units ignore terrain costs when moving into any tile with Hills. No maintenance costs for improvements in Hills; half cost elsewhere.',
   dawn="Sri Baduga Maharaja, king of Sunda at Pakuan Pajajaran, among the volcanoes of West Java. Your capital stands on a ridge between two rivers behind the moat you had dug; your pepper goes down the rivers to Banten, Kalapa and Cimanuk, where the ships of Malacca and China take it. The faith of your ancestors is kept in the sacred forests and in the hermitages of the mountains." + NL + "East of the Cimanuk the coast is turning to Islam, and Cirebon no longer sends you tribute. Take the pepper ports, keep the uplands, and make the land of the Sundanese too hard for Demak to take.",
   pedia="Sri Baduga Maharaja (reigned 1482-1521) was king of Sunda, the Hindu-Buddhist kingdom of West Java, with its capital at Pakuan Pajajaran near modern Bogor. The Batutulis inscription, set up by his son in 1533, records that he was crowned twice, at Kawali and at Pakuan, had a moat dug around the capital, and made a sacred forest and a lake. Sundanese tradition remembers him as Prabu Siliwangi." + NL + "Tomé Pires, about 1513, describes Sunda as a kingdom whose ports, from Banten to Cimanuk, exported pepper, rice and slaves, and whose king allowed few Muslims into his land. In 1522 his son made a treaty with the Portuguese against Demak, but in 1527 Banten and Kalapa fell to the Muslims.",
   cities=['Pakuan', 'Banten', 'Kalapa', 'Kawali', 'Galuh', 'Pontang', 'Cigede', 'Tangerang', 'Cimanuk', 'Karawang', 'Sumedang', 'Talaga', 'Kuningan', 'Rajagaluh', 'Sindangkasih'],
   lines=lines('Sunda',
    ["I am Sri Baduga Maharaja, king of Sunda. You have climbed a long way to reach Pakuan. Why?", "Welcome to Pakuan. The pepper is ours, and so are the mountains.", "A stranger in the uplands. Speak."],
    ["Then come up into the hills, if you can.", "War. The moat of Pakuan is deep.", "So be it."],
    ["You attack Sunda? The mountains will swallow your army.", "The warriors of the uplands are coming. Count them.", "Treachery. The ancestors have seen it.", "Come, then."],
    ["Sunda falls. The forests will keep our faith.", "You hold Pakuan. The hills still belong to us.", "The land of the Sundanese ends with me."],
    ["Sunda stands, as the mountains stand.", "Go home."],
    ["Peace. The pepper needs harvesting.", "Agreed.", "A truce."],
    ["Do not threaten Sunda.", "Careful.", "Think again."])),
 'MALACCA': dict(leader='Mahmud Shah', civ_long='The Sultanate of Malacca', civ_short='Malacca', adj='Malaccan', trait_short='Bandar of the Winds',
   trait='Cannot gain settlers nor annex cities. Double the normal number of trade routes available. A Shahbandar appears after researching Optics. May purchase in puppeted cities.',
   dawn="Sultan Mahmud Shah of Malacca, lord of the narrows between Sumatra and the Peninsula. Every ship between India and China passes your harbour and waits there for the monsoon to turn: Gujaratis and Tamils, Javanese, Chinese and Bugis, each nation with its own shahbandar to keep its accounts. Pahang, Kampar and Siak send you tribute, and the tin of the Peninsula is your coin." + NL + "Malacca is one city, and it needs no more. Keep the strait open and the trade routes full, buy what you cannot conquer, and let your galleys teach the raiders and the Javanese that the narrows belong to the sultan.",
   pedia="Mahmud Shah (reigned 1488-1511, died 1528) was the last sultan of Malacca, the port founded around 1400 that had become the greatest market of Southeast Asia. Under his bendahara, the chief minister Tun Mutahir, the city was at the height of its wealth; Tomé Pires counted four shahbandars there, each in charge of the merchants of one part of the world." + NL + "The Sejarah Melayu remembers Mahmud as a capricious ruler who had Tun Mutahir put to death in 1510. A year later the Portuguese under Afonso de Albuquerque took the city. Mahmud withdrew to Pahang and then to Bintan, and his sons founded the sultanates of Johor and Perak.",
   cities=['Malacca', 'Bintan', 'Singapura', 'Muar', 'Batu Pahat', 'Klang', 'Bernam', 'Perak', 'Kampar', 'Siak', 'Indragiri', 'Bengkalis', 'Rokan', 'Lingga'],
   lines=lines('Malacca',
    ["I am Mahmud Shah, sultan of Malacca. Every ship between India and China anchors here. Yours is welcome, if it pays its dues.", "Welcome to Malacca. The shahbandar will see to your cargo.", "A new flag in the harbour. Speak."],
    ["Then the strait is closed to you.", "War. My galleys have been idle too long.", "So be it."],
    ["You attack Malacca? Half the world trades here. You will have no friends left.", "The galleys are putting out. You will meet them in the strait.", "Treachery. The bendahara warned me.", "Come, then."],
    ["Malacca falls. You will find the trade does not stay with the walls.", "You hold the harbour. The ships will go elsewhere.", "The narrows have a new master. For now."],
    ["The strait is open again. Go.", "Malacca stands."],
    ["Peace. Trade is better than war.", "Agreed.", "A truce, then."],
    ["Do not threaten Malacca.", "Careful.", "Think again."],
    {'TRADE_YES': ["Agreed. The shahbandar will record it.", "Yes.", "Done."], 'TRADEREQUEST': ["Malacca offers this. Consider it carefully; we rarely lose on a bargain.", "A trade.", "Consider it."],
     'QUOTE': ["Every wind of the year brings some ship to Malacca."]})),
 'ACEH': dict(leader='Ali Mughayat Syah', civ_long='The Sultanate of Aceh', civ_short='Aceh', adj='Acehnese', trait_short='Lords of the Northern Gate',
   trait='All melee naval units have the Prize Ships promotion, allowing them to capture defeated ships. Pay only one-third the usual cost for naval unit maintenance.',
   dawn="Ali Mughayat Syah of Aceh, at the northern tip of Sumatra, where the Bay of Bengal meets the Strait of Malacca. Your kingdom is small, a river valley and a harbour behind the islands of Weh and Breueh, but every ship from India sights your hills first. Pedir and Pasai, the great pepper ports of the coast, are richer than you, and their kings quarrel over their thrones." + NL + "Your people are sailors and your elephants are the finest in Sumatra. Build galleys, take the ships of those who come against you, and bring the pepper coast under one sultan. The northern gate of the strait should have one keeper.",
   pedia="Ali Mughayat Syah (died 1530) was the first sultan of Aceh Darussalam. He came to power in the 1510s (the sources give 1514 or 1520), conquered the pepper ports of Daya, Pedir (1521) and Pasai (1524), drove out the Portuguese who had built a fort at Pasai, and made Aceh the leading power of northern Sumatra." + NL + "His tombstone in Banda Aceh gives the year of his death, 1530. Under his successors Aceh fought the Portuguese of Malacca for a century and sought cannon and gunners from the Ottoman sultan in the 1560s.",
   cities=['Banda Aceh', 'Pedir', 'Daya', 'Lamuri', 'Samalanga', 'Meureudu', 'Peusangan', 'Perlak', 'Tamiang', 'Barus', 'Singkil', 'Tiku', 'Pariaman', 'Pasaman'],
   lines=lines('Aceh',
    ["I am Ali Mughayat Syah of Aceh. Every ship from India sees my hills first. What does yours want?", "Welcome to Aceh. The pepper coast begins here.", "A stranger at the northern gate. Speak."],
    ["Then the galleys of Aceh will find you.", "War. Your ships will sail under my flag soon enough.", "So be it."],
    ["You attack Aceh? The elephants are already saddled.", "The fleet is putting out. Count its sails.", "Treachery. God sees it.", "Come, then."],
    ["Aceh falls. The gate will have another keeper, but not for long.", "You hold the harbour. The hills are still ours.", "It is God's will."],
    ["The gate is held. Go home.", "Aceh stands."],
    ["Peace. The pepper must be gathered.", "Agreed.", "A truce."],
    ["Do not threaten Aceh.", "Careful.", "Think again."])),
 'BRUNEI': dict(leader='Bolkiah', civ_long='The Sultanate of Brunei', civ_short='Brunei', adj='Bruneian', trait_short='The Fleets of Nakhoda Ragam',
   trait='Embarked units have +1 [ICON_MOVES] Movement and pay just 1 movement point to move from sea to land. Melee units pay no movement point cost to pillage.',
   dawn="Sultan Bolkiah of Brunei, Nakhoda Ragam, the singing captain, as your boatmen call you. Your city stands on stilts in the bay, thousands of houses on the water joined by boats, and your fleets sail north to Sulu and Luzon. Camphor, sago and gold come down the rivers of Borneo to your harbour." + NL + "The great island behind you is forest and river, open to anyone who can hold its coasts. Take your warriors wherever the boats can carry them, raid where you cannot rule, and make Brunei the master of the northern seas of Borneo.",
   pedia="Bolkiah, the fifth sultan of Brunei, reigned in the late fifteenth and early sixteenth centuries. Bruneian tradition, written down in the royal genealogy of the Batu Tarsilah in 1807, makes him a great seafarer, Nakhoda Ragam, who extended Brunei's rule over the coasts of Borneo and the Sulu islands as far as Manila; how far that rule really reached is uncertain." + NL + "Antonio Pigafetta, who came to Brunei with the survivors of Magellan's fleet in 1521, described a city built over the water with twenty-five thousand hearths, a king who received them in a palace reached on elephants, and a great trade in camphor. Bolkiah's tomb is at Kota Batu, the old capital on the bay.",
   cities=['Brunei', 'Limbang', 'Tutong', 'Belait', 'Lawas', 'Labuan', 'Papar', 'Kimanis', 'Marudu', 'Bintulu', 'Mukah', 'Igan', 'Kalaka', 'Saribas', 'Santubong'],
   lines=lines('Brunei',
    ["I am Bolkiah, sultan of Brunei. The boatmen call me the singing captain. Shall I sing for you, or against you?", "Welcome to Brunei. Mind the water; the whole city stands on it.", "A stranger in the bay. Speak."],
    ["Then the boats of Brunei will visit your coast.", "War. My warriors have not been ashore in too long.", "So be it."],
    ["You attack Brunei? Every river in Borneo is a road for my boats.", "The fleet is putting out. You will see it on your beaches.", "Treachery. I expected no better.", "Come, then."],
    ["Brunei falls. The water village will outlast you.", "You hold the bay. The sea is still ours.", "The song ends here."],
    ["The northern seas are Brunei's. Go home.", "Brunei stands."],
    ["Peace. The fleet needs mending.", "Agreed.", "A truce."],
    ["Do not threaten Brunei.", "Careful.", "Think again."])),
 'LUWU': dict(leader='Dewaraja', civ_long='The Kingdom of Luwu', civ_short='Luwu', adj='Luwu', trait_short='Land of Iron',
   trait='Strategic Resources provide +1 [ICON_PRODUCTION] Production, and Horse, Iron and Uranium Resources provide double quantity.',
   dawn="Dewaraja, Datu of Luwu, eldest of the Bugis kingdoms, whose rulers descend from the gods of the La Galigo. From your capital on the swamps of Malangke the boats of Luwu carry the iron of Lake Matano down the Gulf of Bone and out to Java, and every keris smith in the islands wants it. The rice lands of Bone, Wajo and Soppeng in the south once all answered to you." + NL + "The south is restless: Bone grows bold, and Gowa is rising on the far coast. Forge the iron into arms, keep the younger kingdoms in their place, and remind them who stands at the head of the Bugis world.",
   pedia="Dewaraja was Datu of Luwu in the late fifteenth and early sixteenth centuries, the most powerful ruler of the oldest Bugis kingdom of South Sulawesi and the earliest whose reign is confirmed outside Luwu's own tradition. The chronicles of Bone and Wajo remember his wars against the rising agricultural kingdoms of the south: he was defeated by Bone at Celluq, and the state umbrella he lost there was kept in Bone as a trophy." + NL + "Luwu's wealth came from iron. Archaeological work at Malangke and around Lake Matano (Bulbeck and Caldwell, Land of Iron, 2000) has shown a large trade in iron from the fourteenth century on, the nickel-rich ore prized for keris blades. Luwu was later overtaken by Bone and Gowa, and accepted Islam in 1605.",
   cities=['Malangke', 'Ware', 'Cenrana', 'Bua', 'Wotu', 'Matano', 'Nuha', 'Rongkong', 'Masamba', 'Baebunta', 'Sabbang', 'Larompong', 'Suli', 'Bajo', 'Ussu'],
   lines=lines('Luwu',
    ["I am Dewaraja, Datu of Luwu. My line descends from the gods. Whom do you descend from?", "Welcome to Malangke. Every blade in your land may have begun here.", "A stranger in the eldest kingdom. Speak."],
    ["Then you will learn what Luwu iron is for.", "War. The smiths have been waiting.", "So be it."],
    ["You attack Luwu? The ancestors will remember.", "The to warani are coming. Count them, while you can.", "Treachery. The gods have seen it.", "Come, then."],
    ["Luwu falls. The iron stays in the hills.", "You hold Malangke. The Bugis will never call you lord.", "Take my umbrella too, then. Bone did."],
    ["Luwu stands at the head of the Bugis. Go.", "The eldest kingdom is not done."],
    ["Peace. The furnaces must be lit.", "Agreed.", "A truce."],
    ["Do not threaten Luwu.", "Careful.", "Think again."])),
 'TERNATE': dict(leader='Bayan Sirrullah', civ_long='The Sultanate of Ternate', civ_short='Ternate', adj='Ternatan', trait_short='Lord of the Four Mountains',
   trait='Can embark and move over Oceans immediately. +1 Sight when embarked.',
   dawn="Bayan Sirrullah, sultan of Ternate, the first of the four mountains of Maluku. The clove trees grow on the slopes of your volcano and of the islands around it, and nowhere else in the world; the junks of Java and Malacca come every year to take the harvest. Your father learned the faith at Giri on Java, and your war fleets of kora-kora carry your word along the coasts of Halmahera." + NL + "Tidore lies across the strait, a mountain facing yours, and its sultan claims the same seas. The ocean is no wall for the people of Maluku. Sail where you will, take the clove islands, and make the four mountains answer to one.",
   pedia="Bayan Sirrullah, also called Abu Lais, was sultan of Ternate from about 1500 to 1521. His father Zainal Abidin, the first ruler of Ternate to take the title of sultan, had studied Islam at Giri in East Java; under the son Ternate became the leading power of the clove islands and the rival of neighbouring Tidore." + NL + "Ternate, Tidore, Bacan and Jailolo were the four kingdoms of North Maluku, the Moloku Kie Raha, the four mountains. In 1512 Bayan Sirrullah took in Francisco Serrão, a Portuguese survivor of a wreck, and in 1522 the Portuguese began a fort on the island; for the rest of the century Ternate and Tidore played the Portuguese and the Spanish against each other.",
   cities=['Ternate', 'Makian', 'Moti', 'Jailolo', 'Sahu', 'Gamkonora', 'Loloda', 'Galela', 'Tobelo', 'Kao', 'Morotai', 'Sula', 'Obi', 'Buru', 'Hitu'],
   lines=lines('Ternate',
    ["I am Bayan Sirrullah, sultan of Ternate. The cloves of the whole world grow on my mountain. You came for them, of course.", "Welcome to Ternate. Look up: that is the mountain, and those are the cloves.", "A stranger from the sea. Speak."],
    ["Then the kora-kora put out.", "War. The paddlers are already at their places.", "So be it."],
    ["You attack Ternate? Tidore tries that every year.", "The fleet is coming. Listen for the gongs.", "Treachery. The mountain has seen it.", "Come, then."],
    ["Ternate falls. The cloves will grow for whoever comes next.", "You hold the island. The sea is still ours.", "The first mountain falls. So be it."],
    ["The four mountains remember who won. Go home.", "Ternate stands."],
    ["Peace. The harvest is coming.", "Agreed.", "A truce."],
    ["Do not threaten Ternate.", "Careful.", "Think again."])),
}
WONDERS_EN = {'TXT_KEY_FEATURE_VOLCANO': 'Krakatau', 'TXT_KEY_FEATURE_CRATER': 'Bromo', 'TXT_KEY_FEATURE_LAKE_VICTORIA': 'Lake Toba', 'TXT_KEY_FEATURE_FOUNTAIN_YOUTH': 'Kelimutu',
              'TXT_KEY_FEATURE_KILIMANJARO': 'Puncak Jaya', 'TXT_KEY_FEATURE_MT_KAILASH': 'Gunung Agung', 'TXT_KEY_FEATURE_SOLOMONS_MINES': 'Gunung Ledang',
              'TXT_KEY_FEATURE_MT_FUJI': 'Kinabalu', 'TXT_KEY_FEATURE_GEYSER': 'Dieng', 'TXT_KEY_FEATURE_SRI_PADA': 'Rinjani'}   # FEATURE_FUJI's text key is TXT_KEY_FEATURE_MT_FUJI
RELIGIONS_EN = {'HINDUISM': 'Siwa-Buddha', 'BUDDHISM': 'Tantrayana', 'ISLAM': 'Islam', 'CONFUCIANISM': 'Agama Tirtha', 'CHRISTIANITY': 'Sunda Wiwitan', 'JUDAISM': 'Dewata SeuwaE',
                'SHINTO': 'Aluk To Dolo', 'SIKHISM': 'Mulajadi na Bolon', 'TAOISM': 'Ranying Hatalla', 'TENGRIISM': 'Marapu', 'ZOROASTRIANISM': 'Nitu', 'ORTHODOXY': 'Koreri', 'PROTESTANTISM': 'Tengger'}
RELIGION_KEY = {r: 'TXT_KEY_RELIGION_' + ('CATHOLICISM' if r == 'CHRISTIANITY' else r) for r in RELIGIONS_EN}
EXTRA_EN = {'TXT_KEY_IDN1500_TITLE': 'Indonesia 1500',
            'TXT_KEY_IDN1500_INTRO': 'The islands between the Indian Ocean and the Pacific in 1500, a decade before the Portuguese reach Malacca. Eight kingdoms and sultanates, eighteen city-states, the spice trade and the monsoon: the old Hindu-Buddhist courts of the interior against the new Muslim ports of the coast. Win by conquest.'}
# the Inca Terrace Farm stays with Sunda (the donor) under the name of the Javanese rice terraces, in both scenarios
EXTRA_EN.update({'TXT_KEY_IMPROVEMENT_TERRACE_FARM': 'Sawah', 'TXT_KEY_BUILD_TERRACE_FARM': 'Sawah',
                 'TXT_KEY_CIV5_IMPROVEMENTS_TERRACE_FARM_HELP': 'Sawah can only be built on hills and need no fresh water. Next to a mountain they provide additional food. Only Sunda may build them.',
                 'TXT_KEY_CIV5_IMPROVEMENTS_TERRACE_FARM_TEXT': 'Sawah are the irrigated rice fields of Java and Bali, terraced into the volcanic slopes and watered by channels from the mountain streams. Old Javanese inscriptions name them from the ninth century on; in the Sundanese highlands of the Parahyangan they grew beside the dry hill fields (huma) that fed Pakuan, the capital of Sunda.'})
MOODS = ('_NEUTRAL', '_HAPPY', '_ANGRY')

def dialog_line(suf, f):
    """Map a dialogue key suffix (GREETING_3, TRADE_YES_ANGRY, TRADE_NEEDMORE_HAPPY_2, GREETING_POLITE_HELLO_1) to one of the leader's lines."""
    base, n = suf, None
    head, _, tail = base.rpartition('_')
    if tail.isdigit(): base, n = head, int(tail) - 1
    mood = next((m for m in MOODS if base.endswith(m)), '')
    if mood: base = base[:-len(mood)]
    m = MOODS.index(mood) if mood else 0
    if base not in f['lines']: return None
    ls = f['lines'][base]
    return ls[((n if n is not None else 0) + m) % len(ls)]

def emit(lang, FF, WONDERS, EXTRA, CS):
    rows = []
    # the game font draws an apostrophe as a double mark, so the texts go into the game without apostrophes
    def rep(tag, text): rows.append(f'    <Replace Tag="{tag}" Text="{html.escape(text.replace(chr(39), "").replace(chr(8217), ""), quote=False).replace(chr(34), "&quot;")}" />')
    for k, f in FF.items():
        c = DONOR[k]['civ']; prefix = DONOR[k]['prefix']; leader_key = DONOR[k]['leader_key']; trait_key = DONOR[k]['trait_key']
        rep(leader_key, f['leader']); rep(leader_key + '_PEDIA', f['pedia'])
        rep(f'TXT_KEY_CIV_{c}_DESC', f['civ_long']); rep(f'TXT_KEY_CIV_{c}_SHORT_DESC', f['civ_short']); rep(f'TXT_KEY_CIV_{c}_ADJECTIVE', f['adj'])
        rep(DONOR[k]['dawn_key'], f['dawn']); rep(trait_key + '_SHORT', f['trait_short']); rep(trait_key, f['trait'])
        rep(f'TXT_KEY_IDN1500_BLURB_{k}', f['dawn'])
        for i, city in enumerate(f['cities']): rep(f'TXT_KEY_CITY_NAME_IDN1500_{k}_{i}', city)
        for key in KEYS(prefix):
            line = dialog_line(key[len(prefix):], f)
            if line: rep(key, line)
    for key, name in WONDERS.items(): rep(key, name)
    for k2, v in EXTRA.items(): rep(k2, v)
    REL = RELIGIONS_EN if lang == 'en' else RU_RELIGIONS
    for r, name in REL.items(): rep(RELIGION_KEY[r], name)   # the stock religion slots become the faiths of the archipelago
    rep('TXT_KEY_RELIGION_CHRISTIANITY', REL['CHRISTIANITY'])
    for key, mtype, trait, name, city in CS:
        rep(f'TXT_KEY_CITYSTATE_IDN1500_{key}', name); rep(f'TXT_KEY_CITY_IDN1500_{key}', city)
    for u in uniques.UNITS + uniques.BUILDINGS:
        kind = 'UNIT' if u in uniques.UNITS else 'BUILDING'; t = f'{kind}_IDN1500_{u["key"]}'
        name, help_, strategy, pedia = (u['name'], u['help'], u['strategy'], u['pedia']) if lang == 'en' else RU_UNIQUES[u['key']]
        if u['base']:
            rep(f'TXT_KEY_{t}', name); rep(f'TXT_KEY_{t}_HELP', help_); rep(f'TXT_KEY_{t}_STRATEGY', strategy); rep(f'TXT_KEY_CIV5_IDN1500_{u["key"]}_TEXT', pedia)
        else:
            for key in u['rename']: rep(key, name)
            for key, text in (u.get('texts', {}) if lang == 'en' else RU_RENAMES.get(u['key'], {})).items(): rep(key, text)   # help, strategy, civilopedia of the donor's unique
    return rows
# ---- the two scenarios of the mod (tools/unbound.py): the calendars, the entries in Mods > Scenarios, the load screens, the speeds
CAL_HISTORICAL = ('GAMESPEED_QUICK', [(12, 300)])   # as before the Unbound scenario: Quick costs, one turn = one year from 1500
CAL_UNBOUND = ('GAMESPEED_STANDARD', [(36, 50), (24, 100), (12, 120), (6, 160)])   # 1500-1650 three years a turn, to 1850 two, to 1970 one, to 2050 half a year
UNBOUND_END, UNBOUND_TURNS = unbound.calendar(1500, CAL_UNBOUND[1]); assert UNBOUND_END == 2050
UNBOUND_TEXT = {
    'TXT_KEY_IDN1500_DESC': ('The archipelago before the Europeans, as history allows: development capped at the end of the Medieval era plus Astronomy and Gunpowder, domination victory only. Choose your kingdom and difficulty.',
                             'Архипелаг до прихода европейцев, как позволяет история: развитие до конца Средневековья, плюс астрономия и порох, победа только завоеванием. Выберите королевство и сложность.'),
    'TXT_KEY_IDN1500_UNBOUND_TITLE': ('Indonesia 1500: Unbound', 'Индонезия 1500: без границ'),
    'TXT_KEY_IDN1500_UNBOUND_DESC': (f'The same kingdoms and city-states with no historical limits: every era to the end of the tech tree, the World Congress and every victory but time, with no turn limit: the calendar reaches 2050 after {UNBOUND_TURNS} turns and goes on. Choose your kingdom and difficulty.',
                                     f'Те же королевства и города-государства без исторических ограничений: все эпохи до конца дерева технологий, Всемирный конгресс и все победы, кроме победы по времени, без предела ходов: календарь доходит до 2050 года за {UNBOUND_TURNS} ходов и идёт дальше. Выберите королевство и сложность.'),
    'TXT_KEY_IDN1500_UNBOUND_INTRO': ('The archipelago in 1500, and no Europeans to cut its history short. Eight kingdoms and sultanates, eighteen city-states, the spice trade and the monsoon: take the straits, unite the islands and carry your people through every era to the space age. Every victory but time counts, and there is no turn limit.',
                                      'Архипелаг в 1500 году, и никаких европейцев, чтобы оборвать его историю. Восемь королевств и султанатов, восемнадцать городов-государств, торговля пряностями и муссон: возьмите проливы, объедините острова и проведите свой народ через все эпохи до космической. Годится любая победа, кроме победы по времени, и предела ходов нет.'),
    'TXT_KEY_GAMESPEED_IDN1500_HISTORICAL': ('Indonesia 1500', 'Индонезия 1500'),
    'TXT_KEY_GAMESPEED_IDN1500_HISTORICAL_HELP': ('The calendar of Indonesia 1500: one turn is one year from 1500.', 'Календарь сценария «Индонезия 1500»: один ход равен одному году с 1500 года.'),
    'TXT_KEY_GAMESPEED_IDN1500_UNBOUND': ('Indonesia 1500: Unbound', 'Индонезия 1500: без границ'),
    'TXT_KEY_GAMESPEED_IDN1500_UNBOUND_HELP': ('The calendar of Indonesia 1500: Unbound, from 1500 to 2050 and on: three years a turn at first, then two, one and half a year.',
                                               'Календарь сценария «Индонезия 1500: без границ», с 1500 по 2050 год и дальше: сначала три года за ход, потом два, один и полгода.'),
}
for k, (en, ru) in UNBOUND_TEXT.items(): EXTRA_EN[k] = en; RU_EXTRA[k] = ru
rows_en = emit('en', EN, WONDERS_EN, EXTRA_EN, CITY_STATES)
rows_ru = emit('ru', RU, RU_WONDERS, RU_EXTRA, [(k, m, t, RU_CS[k][0], RU_CS[k][1]) for k, m, t, n, c in CITY_STATES])
xml = ('<?xml version="1.0" encoding="utf-8"?>\n<!-- Indonesia 1500: the eight kingdoms on their donor civilizations, city-states, natural wonders, religions, uniques, load screen (EN + RU). -->\n<GameData>\n  <Language_en_US>\n'
       + '\n'.join(rows_en) + '\n  </Language_en_US>\n  <Language_RU_RU>\n' + '\n'.join(rows_ru) + '\n  </Language_RU_RU>\n</GameData>\n')
open(os.path.join(UI, 'Indonesia1500_Text.xml'), 'w', encoding='utf-8').write(xml)

# ---- database rows: city lists, city-states, colours, start year
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
lx = ['<?xml version="1.0" encoding="utf-8"?>', '<!-- Indonesia 1500 database rows: city lists of the archipelago for the eight donor civilizations, eighteen city-states, colours, tech cap, one turn = one year from 1500. -->', '<GameData>', '  <Civilization_CityNames>']
for k, f in EN.items():
    c = DONOR[k]['civ']; lx.append(f'    <Delete CivilizationType="CIVILIZATION_{c}" />')
    for i in range(len(f['cities'])): lx.append(f'    <Row><CivilizationType>CIVILIZATION_{c}</CivilizationType><CityName>TXT_KEY_CITY_NAME_IDN1500_{k}_{i}</CityName></Row>')
lx += ['  </Civilization_CityNames>', '  <Colors>']
for k, (icon, bg) in COLORS.items():
    for suf, hx in (('ICON', icon), ('BG', bg)):
        r, g, b = rgb(hx); lx.append(f'    <Row><Type>COLOR_PLAYER_IDN1500_{k}_{suf}</Type><Red>{r:.3f}</Red><Green>{g:.3f}</Green><Blue>{b:.3f}</Blue><Alpha>1</Alpha></Row>')
lx += ['  </Colors>', '  <PlayerColors>']
for k in COLORS: lx.append(f'    <Row><Type>PLAYERCOLOR_IDN1500_{k}</Type><PrimaryColor>COLOR_PLAYER_IDN1500_{k}_ICON</PrimaryColor><SecondaryColor>COLOR_PLAYER_IDN1500_{k}_BG</SecondaryColor><TextColor>COLOR_PLAYER_WHITE_TEXT</TextColor></Row>')
lx += ['  </PlayerColors>', '  <Civilizations>']
for k in COLORS: lx.append(f'    <Update><Where Type="CIVILIZATION_{DONOR[k]["civ"]}" /><Set DefaultPlayerColor="PLAYERCOLOR_IDN1500_{k}" /></Update>')
lx += ['  </Civilizations>', '  <MinorCivilizations>']
MCOL = ['PLAYERCOLOR_MINOR_LIGHT_PURPLE', 'PLAYERCOLOR_MINOR_LIGHT_BLUE', 'PLAYERCOLOR_MINOR_MIDDLE_CYAN', 'PLAYERCOLOR_MINOR_GOLDENROD', 'PLAYERCOLOR_MINOR_LIGHT_GREEN',
        'PLAYERCOLOR_MINOR_PEACH', 'PLAYERCOLOR_MINOR_BLUE', 'PLAYERCOLOR_MINOR_LIGHT_ORANGE', 'PLAYERCOLOR_MINOR_PURPLE', 'PLAYERCOLOR_MINOR_CYAN', 'PLAYERCOLOR_MINOR_GREEN',
        'PLAYERCOLOR_MINOR_YELLOW', 'PLAYERCOLOR_MINOR_MIDDLE_PURPLE', 'PLAYERCOLOR_MINOR_WHITE', 'PLAYERCOLOR_MINOR_DARK_LEMON', 'PLAYERCOLOR_MINOR_MIDDLE_BLUE',
        'PLAYERCOLOR_MINOR_LIGHT_YELLOW', 'PLAYERCOLOR_MINOR_GRAY']   # the 18 minor colours of CIV5PlayerColors.xml, one per city-state
assert len(set(MCOL)) == len(CITY_STATES)
for i, (key, mtype, trait, name, city) in enumerate(CITY_STATES):
    tk = f'TXT_KEY_CITYSTATE_IDN1500_{key}'
    lx.append(f'    <Row><Type>{mtype}</Type><Description>{tk}</Description><Civilopedia>{tk}</Civilopedia><ShortDescription>{tk}</ShortDescription><Adjective>{tk}</Adjective><ArtDefineTag>ART_DEF_CIVILIZATION_MINOR</ArtDefineTag><DefaultPlayerColor>{MCOL[i]}</DefaultPlayerColor><ArtStyleType>ARTSTYLE_ASIAN</ArtStyleType><ArtStyleSuffix>_ASIA</ArtStyleSuffix><ArtStylePrefix>ASIAN </ArtStylePrefix><MinorCivTrait>{trait}</MinorCivTrait></Row>')
lx += ['  </MinorCivilizations>', '  <MinorCivilization_CityNames>']
for key, mtype, trait, name, city in CITY_STATES: lx.append(f'    <Row><MinorCivType>{mtype}</MinorCivType><CityName>TXT_KEY_CITY_IDN1500_{key}</CityName></Row>')
lx += ['  </MinorCivilization_CityNames>', '  <MinorCivilization_Flavors>']
for key, mtype, trait, name, city in CITY_STATES:
    for fl, v in (('FLAVOR_CITY_DEFENSE', 8), ('FLAVOR_DEFENSE', 8), ('FLAVOR_GROWTH', 5), ('FLAVOR_GOLD', 5), ('FLAVOR_PRODUCTION', 5)):
        lx.append(f'    <Row><MinorCivType>{mtype}</MinorCivType><FlavorType>{fl}</FlavorType><Flavor>{v}</Flavor></Row>')
lx += ['  </MinorCivilization_Flavors>',
       '  <!-- Both scenarios start in 1500. The calendars are the two game speeds of the mod (Indonesia1500_Uniques.sql); the tech cap of the historical scenario is in Indonesia1500_Scenario.lua. -->',
       '  <Defines>', '    <Update><Where Name="START_YEAR" /><Set Value="1500" /></Update>', '  </Defines>', '</GameData>', '']
open(os.path.join(UI, 'Indonesia1500_Rules.xml'), 'w', encoding='utf-8').write('\n'.join(lx))
open(os.path.join(UI, 'Indonesia1500_Uniques.sql'), 'w', encoding='utf-8').write(uniques.sql() + '\n' + unbound.speeds_sql('IDN1500', CAL_HISTORICAL, CAL_UNBOUND))
# the historical scenario: development stops at the end of the Medieval era, with two exceptions: Astronomy (caravels, jong and ocean
# crossing) and Gunpowder (musketmen); no Printing Press, no World Congress, no Navigation. Unbound: everything.
unbound.write_scenario_lua(UI, 'Indonesia1500', unbound.scenario_lua(
    'Indonesia 1500', 'IDN1500', cap_eras=['ERA_RENAISSANCE', 'ERA_INDUSTRIAL', 'ERA_MODERN', 'ERA_POSTMODERN', 'ERA_FUTURE'], cap_allow=['TECH_ASTRONOMY', 'TECH_GUNPOWDER']))
unbound.load_screens(UI, title='Indonesia 1500', base='Indonesia1500', prefix='IDN1500', mod_id='5b1e7c3a-1500-4d2f-9a86-0c4e2b7f1d53',
                     sides='the eight majors', choose='a kingdom', civs=[(f'CIVILIZATION_{DONOR[k]["civ"]}', k) for k in EN], era='ERA_ANCIENT',
                     hist_victories=['VICTORY_DOMINATION'], hist_turns=0, unb_victories=[v for v in unbound.ALL_VICTORIES if v != 'VICTORY_TIME'], unb_turns=0,
                     turns_note='no turn limit in either (no time victory); the Unbound calendar reaches 2050 and goes on with its last step')
print(f'wrote Indonesia1500_Text.xml ({len(rows_en)} EN + {len(rows_ru)} RU rows), Indonesia1500_Rules.xml and Indonesia1500_Uniques.sql')
