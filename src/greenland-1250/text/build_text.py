#!/usr/bin/env python3
"""Greenland 1250 text and database rows: the four Thule peoples on top of their donor civilizations (names, leaders, unique-ability
text, Dawn of Man, civilopedia, diplomacy dialogue, city lists), the three city-states, the renamed resources, natural wonders,
pantheon beliefs and barbarians, the unique units and building, the load screen and the Little Ice Age popups, EN + RU.
Run as a script it writes ui/Greenland1250_Text.xml, ui/Greenland1250_Rules.xml (city lists, city-states, colours, art style, start
year), ui/Greenland1250_Uniques.sql (uniques and rules, from text/uniques.py, the game speeds and the world size of the historical
scenario) and the files of the two scenarios (tools/unbound.py): the historical rules script ui/Greenland1250_Scenario.lua and the load
screens ui/Greenland1250LoadScreen.lua and ui/Greenland1250UnboundLoadScreen.lua; imported it only gives its data (publish/make_screens.py)."""
import os, html, sys
HERE = os.path.dirname(os.path.abspath(__file__)); UI = os.path.join(HERE, '..', 'ui')
sys.path.insert(0, HERE)
from ru import RU, RU_CS, RU_WONDERS, RU_RESOURCES, RU_BELIEFS, RU_EXTRA, RU_UNIQUES
import uniques
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools')); import unbound
XMLDIR = os.environ.get('HEX_XML', os.path.join(HERE, '..', '..', '..', 'data', 'xml'))   # tools/extract_game_xml.py
DIALOG_KEYS = [l.strip() for l in open(os.path.join(XMLDIR, 'LEADER_DIALOG_KEYS.txt')) if l.strip()]
KEYS = lambda prefix: [k for k in DIALOG_KEYS if k.startswith(prefix)]
NL = '[NEWLINE][NEWLINE]'
PREFIX = 'GL1250'
TURNS = 236          # one turn = two years from 1250: turn 236 is 1722, the first turn after 1721 (Hans Egede lands); the game ends there
WAVES = [1300, 1350, 1450, 1550, 1650]

DONOR = {
    'AVANERSUAQ': dict(civ='SHOSHONE', dawn_key='TXT_KEY_CIV5_DAWN_SHOSHONE_TEXT', prefix='TXT_KEY_LEADER_POCATELLO_', leader_key='TXT_KEY_LEADER_POCATELLO', trait_key='TXT_KEY_TRAIT_GREAT_EXPANSE'),
    'DISKO': dict(civ='POLYNESIA', dawn_key='TXT_KEY_CIV5_DAWN_POLYNESIA_TEXT', prefix='TXT_KEY_LEADER_KAMEHAMEHA_', leader_key='TXT_KEY_LEADER_KAMEHAMEHA', trait_key='TXT_KEY_TRAIT_WAYFINDING'),
    'WEST': dict(civ='INCA', dawn_key='TXT_KEY_CIV5_DAWN_INCA_TEXT', prefix='TXT_KEY_LEADER_PACHACUTI_', leader_key='TXT_KEY_LEADER_PACHACUTI', trait_key='TXT_KEY_TRAIT_GREAT_ANDEAN_ROAD'),
    'SOUTHEAST': dict(civ='CARTHAGE', dawn_key='TXT_KEY_CIV5_DAWN_CARTHAGE_TEXT', prefix='TXT_KEY_LEADER_DIDO_', leader_key='TXT_KEY_LEADER_DIDO', trait_key='TXT_KEY_TRAIT_PHOENICIAN_HERITAGE'),
}
COLORS = {'AVANERSUAQ': ('#F2EEE4', '#7A2E22'), 'DISKO': ('#FFFFFF', '#1F5F8B'), 'WEST': ('#F3E6C4', '#3D6B35'), 'SOUTHEAST': ('#1C1C1C', '#E0B040')}
ART_STYLE = ('ARTSTYLE_SOUTH_AMERICA', '_AMER', 'AMERICAN ')   # the Shoshone's: native cities and units for every side and city-state
CITY_STATES = [  # key, minor civ type, trait, EN name, EN city (the generator's names)
    ('INGLEFIELD', 'MINOR_CIV_GL1250_INGLEFIELD', 'MINOR_TRAIT_CULTURED', 'Tuniit of Inglefield Land', 'Inuarfissuaq'),
    ('NORTHEAST', 'MINOR_CIV_GL1250_NORTHEAST', 'MINOR_TRAIT_MILITARISTIC', 'Tuniit of the North-East', 'Tuniit'),
    ('SCORESBY', 'MINOR_CIV_GL1250_SCORESBY', 'MINOR_TRAIT_MARITIME', 'Inuit of Scoresby Sund', 'Ittoqqortoormiit'),
]
MCOL = ['PLAYERCOLOR_MINOR_LIGHT_PURPLE', 'PLAYERCOLOR_MINOR_MIDDLE_CYAN', 'PLAYERCOLOR_MINOR_GOLDENROD']


def lines(name, firstgreeting, declarewar, attacked, defeated, winwar, losewar, warbluff, extra=None):
    """The dialogue set of one leader: the lines that carry the character are given, the short replies are shared. Neutral and short."""
    d = {
        'FIRSTGREETING': firstgreeting, 'GREETING': ["Speak.", f"{name} listens.", "Yes?"], 'GOODBYE': ["Go well.", "Until the ice breaks.", "Farewell."],
        'DECLAREWAR': declarewar, 'ATTACKED': attacked, 'DEFEATED': defeated, 'WINWAR': winwar, 'LOSEWAR': losewar,
        'TRADE_YES': ["Agreed.", "Yes. Fair.", "Done."], 'TRADE_NO': ["No.", "That is not a fair exchange.", "No."],
        'TRADEREQUEST': [f"{name} offers this.", "An exchange between camps.", "Consider it."],
        'DEMANDTRIBUTE': ["A gift would keep the peace.", "Share your catch.", "Give."], 'LETSHEARIT': ["Speak.", "Go on.", "Listening."],
        'AGREE_SHORT': ["Agreed.", "Yes.", "Good."], 'DISAGREE_SHORT': ["No.", "Never.", "No."], 'WARBLUFF': warbluff,
        'TRIBUTE_YES': ["Take it.", "Very well."], 'TRIBUTE_NO': [f"{name} gives nothing.", "No."], 'TRADE_NEEDMORE': ["Not enough.", "More."],
        'GREETING_POLITE_HELLO': ["Welcome back, friend. The lamp is lit."], 'GREETING_NEUTRAL_HELLO': [f"You have come to {name}. Speak your business."],
        'GREETING_HOSTILE_HELLO': ["You again. Be brief."], 'RESPONSE_REQUEST': ["The hunting has been poor. A friend would help."],
        'LUXURY_TRADE': ["Our ivory for yours, our skins for yours."], 'OPEN_BORDERS_EXCHANGE': ["Let our hunters cross our lands freely. There is game enough for both."],
        'QUOTE': ["The ice gives and the ice takes."],
    }
    d.update(extra or {}); return d


INVENTED = 'The name is invented: no ruler of the Thule people is known by name.'
EN = {
 'AVANERSUAQ': dict(leader='Aqqaluk', civ_long='The People of Avanersuaq', civ_short='Avanersuaq', adj='Avanersuaq', trait_short='The Thule Route',
   trait='Founded cities start with additional territory. Units receive a combat bonus when fighting within their own territory.',
   dawn="Aqqaluk, leader of the people who have come over the ice from the west. Your grandparents crossed Smith Sound from the land of the musk ox, with their dogs and sledges, their skin boats and their harpoons; now your winter houses of stone and turf stand along the shore of Avanersuaq, the great north, beside the North Water, where the sea stays open all winter and the walrus and the seals come up to breathe. At Cape York lie the iron stones that fell from the sky, and your people chip blades from them that no other people has." + NL + "The Tuniit, the old people of this land, still hunt in Inglefield Land to the north. To the south the coast runs on further than anyone has gone. Take the sledges along the ice foot, find the best hunting places before the others do, and keep the north, whatever the cold may bring.",
   pedia=f"Aqqaluk leads the Thule people of Avanersuaq, the far north-west of Greenland, around Smith Sound and Cape York. {INVENTED}" + NL + "The Thule people, the ancestors of the Inuit, spread from Alaska across Arctic Canada and crossed Smith Sound into Greenland in the 13th century; radiocarbon dates from the Ruin Island sites of Inglefield Land and Ellesmere Island place their arrival about 1250 to 1300. They were sea-mammal hunters with the dog sledge, the kayak, the umiak and the toggling harpoon. In the north-west they found the Cape York meteorites, whose iron they worked cold into blades and harpoon heads for centuries and traded far into Canada; the Polar Inuit who live in Avanersuaq today are their descendants.",
   cities=['Uummannaq', 'Qaanaaq', 'Siorapaluk', 'Pituffik', 'Savissivik', 'Moriusaq', 'Kiatak', 'Qeqertat', 'Natsilivik', 'Iterlak', 'Appat', 'Narsaarsuk', 'Neqi', 'Anoritooq'],
   lines=lines('Avanersuaq',
    ["I am Aqqaluk of Avanersuaq. We came over the ice from the west. Who are you?", "A stranger on our ice. You have come far.", "Strangers in the north. Speak."],
    ["Then the sledges will come to your camps.", "So be it. The north has no room for you.", "War, then."],
    ["You attack us on our own ice? You will regret it.", "The hunters of the north are coming.", "So be it."],
    ["The north is yours. It was never kind to anyone.", "We will go back over the ice.", "It is finished."],
    ["Avanersuaq stands. Go home.", "The north is ours."],
    ["Enough. The seals must be hunted.", "Agreed.", "Peace, then."],
    ["Do not threaten the people of the north.", "Careful.", "Think again."],
    {'QUOTE': ["The iron fell from the sky for us."]})),
 'DISKO': dict(leader='Malik', civ_long='The People of Disko Bay', civ_short='Disko Bay', adj='Disko', trait_short='Whalers of the Bay',
   trait='Land units can embark and move over the open sea from the start; embarked units have +1 sight.',
   dawn="Malik, leader of the whalers of Disko Bay. Every spring the bowhead whales come into the bay, and your umiaks go out to meet them; every summer the great icefjord sends out its icebergs, white mountains drifting past your camps, and the halibut and the seals follow the ice. The bay is the richest hunting ground of the coast, and the kayak hunters of Sermermiut are the best on the sea." + NL + "North of you lie the deep fjords of Uummannaq and the islands where the narwhals pass; south of you the coast opens towards the caribou lands. Put your hunters on the water, where the other peoples cannot follow, and make the bay the heart of the coast.",
   pedia=f"Malik leads the Thule people of Disko Bay, from the Uummannaq fjord to Ilulissat and Disko Island. {INVENTED}" + NL + "Disko Bay was one of the richest places in Greenland for Arctic hunters: bowhead whales, seals of several kinds, walrus, narwhal, halibut and seabirds. Sermermiut, beside the Ilulissat icefjord, was settled for some four thousand years, by the Saqqaq, the Dorset and finally the Thule people. The Thule people hunted the bowhead from the umiak with harpoons and sealskin floats, and the kayak was the boat of every hunter. In the mummies of Qilakitsoq, in the Uummannaq fjord, six women and two children of about 1475 were found in their clothes of sealskin and bird skin.",
   cities=['Sermermiut', 'Qasigiannguit', 'Qeqertarsuaq', 'Aasiaat', 'Qilakitsoq', 'Saqqaq', 'Qullissat', 'Nuussuaq', 'Ikerasak', 'Illorsuit', 'Niaqornat', 'Oqaatsut', 'Kangerluk', 'Akunnaaq', 'Upernavik', 'Ikamiut'],
   lines=lines('Disko Bay',
    ["I am Malik of Disko Bay. Did you come by sea? Few do.", "Welcome to the bay. Mind the icebergs.", "A stranger on our water. Speak."],
    ["Then our kayaks will find you.", "So be it. The bay will not share with you.", "War, then."],
    ["You attack us? The bay is full of our boats.", "The hunters are putting out.", "So be it."],
    ["The bay is yours. The ice will keep it.", "We are finished.", "It is over."],
    ["Disko Bay stands. Go home.", "The bay is ours."],
    ["Enough. The whales are coming.", "Agreed.", "Peace, then."],
    ["Do not threaten the bay.", "Careful.", "Think again."],
    {'QUOTE': ["The sea feeds those who are patient."]})),
 'WEST': dict(leader='Nukappiaq', civ_long='The People of the West Coast', civ_short='The West Coast', adj='West Coast', trait_short='Caribou Trails',
   trait='Units ignore terrain costs when moving into any tile with Hills. No maintenance costs for improvements in Hills; half cost elsewhere.',
   dawn="Nukappiaq, young leader of the people of the long west coast, from Sisimiut to the deep fjords of Nuuk and beyond. Here the land is wider than anywhere in Greenland: behind the coast lie hills and valleys where the caribou herds move in autumn, lakes full of char, and fjords that reach a hundred kilometres into the land. In the summer your families go up the fjords with the umiaks and set their tents on the rings of stones their fathers left." + NL + "The coast runs south towards the warmest corner of Greenland, the grassy inner fjords of the far south, and nobody has settled it yet. Gather the people in the feast house, follow the caribou over the hills, and fill the long coast with your camps.",
   pedia=f"Nukappiaq leads the Thule people of the west coast between Sisimiut and Nuuk. {INVENTED} The word means a young man." + NL + "The Thule people reached the central west coast in the 14th century. The coast between Sisimiut and Nuuk, with its wide ice-free land, its caribou herds and its long fjords, became one of the most densely settled parts of Greenland. Archaeology shows the yearly round of its people: winter houses of stone and turf on the outer coast for the seal hunt, summer tent camps up the fjords for caribou and char. Soapstone from the Nuuk fjords was carved into lamps and cooking pots.",
   cities=['Nuuk', 'Sisimiut', 'Maniitsoq', 'Kangaamiut', 'Paamiut', 'Qoornoq', 'Kapisillit', 'Itinnera', 'Atammik', 'Napasoq', 'Qaqortoq', 'Narsaq', 'Nanortalik', 'Alluitsoq', 'Arsuk', 'Qassimiut'],
   lines=lines('The West Coast',
    ["I am Nukappiaq of the West Coast. Our land is wide. Have you come to hunt in it?", "Welcome. The caribou are many this year.", "A stranger in the fjords. Speak."],
    ["Then the hunters of the hills will come down on you.", "So be it. You have taken enough.", "War, then."],
    ["You attack us? The hills will hide us and the fjords will feed us.", "The young men are coming.", "So be it."],
    ["The coast is yours. The caribou will not care.", "We are finished.", "It is over."],
    ["The West Coast stands. Go home.", "Our land is ours."],
    ["Enough. The herds are moving.", "Agreed.", "Peace, then."],
    ["Do not threaten the West Coast.", "Careful.", "Think again."],
    {'QUOTE': ["A long coast needs many camps."]})),
 'SOUTHEAST': dict(leader='Kunuk', civ_long='The People of the South-East', civ_short='The South-East', adj='South-East', trait_short='The Umiak Coast',
   trait='Every coastal city gets a free Harbor, which connects it to the capital over water.',
   dawn="Kunuk, elder of the people of Ammassalik, on the hard east coast of Greenland. Your side of the land looks out over a sea choked with drift ice; the mountains fall straight into the fjords, and the hunting is good only where the current keeps the water open. Your people live in a few great houses of stone and turf, many families under one roof, and travel the coast in the umiak, the women rowing, the old men steering." + NL + "Far to the north is Scoresby Sund; far to the south the coast turns round Cape Farewell to the west. Keep the umiaks on the water, settle wherever a fjord gives shelter, and hold the east coast against the cold.",
   pedia=f"Kunuk leads the Thule people of the south-east coast around Ammassalik. {INVENTED}" + NL + "The east coast of Greenland was reached by the Thule people from the north, round Peary Land and down the north-east coast, and from the south, round Cape Farewell. The people of Ammassalik remained isolated from the west coast until 1884, when Gustav Holm reached them by umiak; he counted 413 people living in communal houses that held several families each. The drift ice of the East Greenland Current made their coast one of the harshest in the Arctic, and in bad years whole settlements starved.",
   cities=['Ammassalik', 'Kulusuk', 'Kuummiut', 'Tiniteqilaaq', 'Sermiligaaq', 'Isortoq', 'Ikateq', 'Umivik', 'Timmiarmiut', 'Aappilattoq', 'Kangerlussuatsiaq', 'Tasiusaq', 'Ikerasassuaq', 'Pikiitsi', 'Imaarsivik', 'Nunakitit'],
   lines=lines('The South-East',
    ["I am Kunuk of the South-East. Few come to our coast. Why have you?", "Welcome. Sit by the lamp.", "A stranger on the east coast. Speak."],
    ["Then the umiaks will come for you.", "So be it. We have little, and we will keep it.", "War, then."],
    ["You attack us? Our coast has killed stronger people than you.", "Our men are coming.", "So be it."],
    ["The east coast is yours. May it treat you as it treated us.", "We are finished.", "It is over."],
    ["The South-East stands. Go home.", "Our coast is ours."],
    ["Enough. The ice is coming in.", "Agreed.", "Peace, then."],
    ["Do not threaten the South-East.", "Careful.", "Think again."],
    {'QUOTE': ["The old ones know where the water stays open."]})),
}
WONDERS_EN = {
    'TXT_KEY_FEATURE_REEF': 'Ilulissat Icefjord',
    'TXT_KEY_CIV5_FEATURES_GREATBARRIERREEF_TEXT': 'The Ilulissat icefjord, Kangia, carries the ice of Sermeq Kujalleq, the fastest glacier of Greenland, into Disko Bay. The fjord is packed with icebergs from shore to shore; the largest run aground on the bank at its mouth and break up there, and the sea around them is rich in halibut, seals and birds. Sermermiut, at the mouth, was settled for four thousand years.',
    'TXT_KEY_FEATURE_GEYSER': 'Uunartoq Hot Springs',
    'TXT_KEY_CIV5_FEATURES_OLDFAITHFUL_TEXT': 'Uunartoq, a small island in the fjords of the far south, has the warmest springs of Greenland: water at about 38 degrees rises into natural pools among the rocks. The name means the warm one.',
}
RESOURCES_EN = {
    'TXT_KEY_RESOURCE_CRAB': 'Seals', 'TXT_KEY_CIV5_RESOURCE_CRAB_TEXT': 'Ringed seals, bearded seals and harp seals were the staple of the Thule people: meat for people and dogs, blubber for the lamps that lit and warmed the winter houses, skins for clothing, tents, kayaks and umiaks.',
    'TXT_KEY_RESOURCE_PEARLS': 'Narwhal', 'TXT_KEY_CIV5_RESOURCE_PEARLS_TEXT': 'The narwhal, the small whale of the high Arctic, comes into the fjords of north-west Greenland in summer. Its spiral tusk of ivory was the most precious thing a hunter could bring home.',
    'TXT_KEY_RESOURCE_IVORY': 'Walrus Ivory', 'TXT_KEY_CIV5_RESOURCE_IVORY_TEXT': 'The walrus hauls out on the ice and the beaches of the north. Its tusks gave the Thule people the ivory for harpoon heads, sledge runners, amulets and carvings, and its hide covered the umiak.',
    'TXT_KEY_RESOURCE_MARBLE': 'Soapstone', 'TXT_KEY_CIV5_RESOURCE_MARBLE_TEXT': 'Soapstone is soft enough to carve with a knife. The Thule people made their oil lamps and cooking pots of it; good stone, as in the fjords of Nuuk, was quarried and carried far along the coast.',
    'TXT_KEY_RESOURCE_DEER': 'Caribou', 'TXT_KEY_CIV5_RESOURCE_DEER_TEXT': 'The caribou herds of the west coast gave meat and the warmest skins for winter clothing. In autumn the hunters drove them along lines of stone cairns towards hidden bowmen or into lakes, where kayaks waited.',
    'TXT_KEY_RESOURCE_SHEEP': 'Musk Oxen', 'TXT_KEY_CIV5_RESOURCE_SHEEP_TEXT': 'The musk ox lives on the polar desert of the north and north-east. Faced with danger the herd forms a ring with the calves inside, which made it easy prey for hunters with dogs.',
    'TXT_KEY_CIV5_RESOURCE_IRON_TEXT': 'The only iron of the Inuit came from the sky: the Cape York meteorites near Savissivik, among them the 31-tonne Ahnighito. For centuries the people of the north-west hammered flakes of it, cold, into knife blades and harpoon heads, and traded them far into Arctic Canada.',
}
BELIEFS_EN = {   # pantheon beliefs that fit the Thule world, renamed (the effects stay)
    'GOD_SEA': 'Sedna, Mother of the Sea', 'GODDESS_HUNT': 'Hunting Taboos', 'DANCE_AURORA': 'The Aurora Players', 'FAITH_HEALERS': 'The Angakkuq',
    'MESSENGER_GODS': 'Helping Spirits', 'GOD_WAR': 'Nanuq the Bear', 'ANCESTOR_WORSHIP': 'Name Souls', 'MONUMENT_GODS': 'Inuksuit',
    'ONE_WITH_NATURE': 'Sila, the Breath of the World', 'GOD_KING': 'Taqqiq, the Moon Man', 'SUN_GOD': 'Siqiniq, the Sun Woman',
    'FERTILITY_RITES': 'Amulets of the Newborn', 'GOD_FESTIVALS': 'The Winter Feast', 'ORAL_TRADITION': 'Drum-Song Duels', 'GOD_CRAFTSMEN': 'Spirit of the Carvers',
}
WAVE_EN = [
    ('The Cold Comes', 'The summers grow short and the winters long. In the north the snow lies on the hunting grounds into the summer, the pack ice of Baffin Bay reaches further south than the old people remember, and the walrus and the seals grow fewer at the edge of the ice.'),
    ('The Ice Stays', 'Another cold generation. The fast ice stays in the fjords of the north until midsummer, the drift ice of the east coast comes in thicker every spring, and some of the old hunting places of the north are empty.'),
    ('The Hungry Years', 'The cold deepens. Snow covers more of the northern and eastern tundra, the pack ice of Baffin Bay pushes south towards Disko Bay, and the game of the north moves away. The people of the north must follow it south or go hungry.'),
    ('The Great Cold', 'The coldest years anyone remembers. The drift ice reaches round Cape Farewell, the north-east coast is all but empty of game, and many camps of the north and the east are abandoned. Only the south-west, where the sea stays open, still feeds its people well.'),
    ('The Long Winter', 'The cold holds. The ice lies far out from the east coast and deep into Baffin Bay; in the north the last walrus grounds are deserted. The life of the Inuit has moved to the south-west, where it will stay.'),
]
EXTRA_EN = {f'TXT_KEY_{PREFIX}_TITLE': 'Greenland 1250',
            f'TXT_KEY_{PREFIX}_INTRO': 'Greenland about 1250. The Thule people, the ancestors of the Inuit, have crossed Smith Sound from the west and are spreading along the ice-free coasts with the dog sledge, the kayak and the umiak. Four peoples, three older neighbours and the inland ice that nobody crosses. Nobody knows anybody yet. Five waves of the Little Ice Age, from 1300 to 1650, will drive life south. One turn is two years; win by taking the capitals of the other three peoples, or hold the best score in 1722.',
            f'TXT_KEY_{PREFIX}_WAVE_COUNTS': '{1_Num} hexes of tundra turned to snow, {2_Num} hexes of sea froze over, {3_Num} hunting grounds of the north were lost.',
            f'TXT_KEY_{PREFIX}_WAVE_HEADER': 'The Little Ice Age, {1_Year}',
            'TXT_KEY_CIV_BARBARIAN_DESC': 'Wandering Hunters', 'TXT_KEY_CIV_BARBARIAN_SHORT_DESC': 'Wandering Hunters', 'TXT_KEY_CIV_BARBARIAN_ADJECTIVE': 'Wandering',
            'TXT_KEY_IMPROVEMENT_ENCAMPMENT': 'Hunters Camp'}
for k, (title, text) in enumerate(WAVE_EN, 1): EXTRA_EN[f'TXT_KEY_{PREFIX}_WAVE_{k}_TITLE'] = title; EXTRA_EN[f'TXT_KEY_{PREFIX}_WAVE_{k}_TEXT'] = text
# ---- the two scenarios of the mod (tools/unbound.py): the calendars, the entries in Mods > Scenarios, the load screens, the speeds
CAL_HISTORICAL = ('GAMESPEED_STANDARD', [(24, TURNS)])   # as before the Unbound scenario: Standard costs, one turn = two years from 1250
CAL_UNBOUND = ('GAMESPEED_STANDARD', [(60, 40), (36, 60), (24, 85), (12, 150), (6, 200)])   # 1250-1450 five years a turn, to 1630 three, to 1800 two, to 1950 one, to 2050 half a year
UNBOUND_END, UNBOUND_TURNS = unbound.calendar(1250, CAL_UNBOUND[1]); assert UNBOUND_END == 2050
UNBOUND_TEXT = {
    f'TXT_KEY_{PREFIX}_DESC': ('Four Thule peoples on the coasts of Greenland, 1250 to 1721, as history allows: the Ancient era without bronze, pantheons only, the Little Ice Age, domination or the best score in 1722. Choose your people and difficulty.',
                               'Четыре народа туле на берегах Гренландии, 1250-1721 годы, как позволяет история: древность без бронзы, только пантеоны, малый ледниковый период, победа завоеванием или по очкам в 1722 году. Выберите народ и сложность.'),
    f'TXT_KEY_{PREFIX}_UNBOUND_TITLE': ('Greenland 1250: Unbound', 'Гренландия 1250: без границ'),
    f'TXT_KEY_{PREFIX}_UNBOUND_DESC': ('The same coasts and peoples with no historical limits: every era to the end of the tech tree, founded religions, the World Congress, domination, science, culture and diplomatic victory and no turn limit. The Little Ice Age still comes. Choose your people and difficulty.',
                                       'Те же берега и народы без исторических ограничений: все эпохи до конца дерева технологий, основанные религии, Всемирный конгресс, победы завоеванием, наукой, культурой и дипломатией и никакого предела ходов. Малый ледниковый период всё равно придёт. Выберите народ и сложность.'),
    f'TXT_KEY_{PREFIX}_UNBOUND_INTRO': ('Greenland about 1250, and nothing to stop you. Four Thule peoples, three older or smaller peoples, the inland ice between them and the Little Ice Age ahead: outlast the cold, found your faith, master the sea and carry your people through every era to the space age. Every victory but time counts; there is no turn limit.',
                                       'Гренландия около 1250 года, и ничто вас не остановит. Четыре народа туле, три древних или малых народа, материковый лёд между ними и малый ледниковый период впереди: переживите холод, обретите веру, покорите море и проведите свой народ через все эпохи до космической. Годится любая победа, кроме победы по времени; предела ходов нет.'),
    f'TXT_KEY_GAMESPEED_{PREFIX}_HISTORICAL': ('Greenland 1250', 'Гренландия 1250'),
    f'TXT_KEY_GAMESPEED_{PREFIX}_HISTORICAL_HELP': ('The calendar of Greenland 1250: one turn is two years from 1250.', 'Календарь сценария «Гренландия 1250»: один ход равен двум годам с 1250 года.'),
    f'TXT_KEY_GAMESPEED_{PREFIX}_UNBOUND': ('Greenland 1250: Unbound', 'Гренландия 1250: без границ'),
    f'TXT_KEY_GAMESPEED_{PREFIX}_UNBOUND_HELP': ('The calendar of Greenland 1250: Unbound, from 1250 to 2050 and on: five years a turn at first, then three, two, one and half a year.',
                                                 'Календарь сценария «Гренландия 1250: без границ», с 1250 по 2050 год и дальше: сначала пять лет за ход, потом три, два, один и полгода.'),
    f'TXT_KEY_WORLDSIZE_{PREFIX}_HISTORICAL': ('Greenland 1250', 'Гренландия 1250'),
    f'TXT_KEY_WORLDSIZE_{PREFIX}_HISTORICAL_HELP': ('The Small world of Greenland 1250 without religion slots: pantheons only.', 'Малый мир сценария «Гренландия 1250» без мест для религий: только пантеоны.'),
}
for k, (en, ru) in UNBOUND_TEXT.items(): EXTRA_EN[k] = en; RU_EXTRA[k] = ru
assert set(RU_EXTRA) == set(EXTRA_EN), set(RU_EXTRA) ^ set(EXTRA_EN)
assert set(RU_BELIEFS) == set(BELIEFS_EN) and set(RU_RESOURCES) == set(RESOURCES_EN) and set(RU_WONDERS) == set(WONDERS_EN)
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


def emit(lang, FF, CS, WONDERS, RESOURCES, BELIEFS, EXTRA, UNIQ):
    rows = []
    # the game font draws an apostrophe as a double mark, so the texts go into the game without apostrophes
    def rep(tag, text): rows.append(f'    <Replace Tag="{tag}" Text="{html.escape(text.replace(chr(39), "").replace(chr(8217), ""), quote=False).replace(chr(34), "&quot;")}" />')
    for k, f in FF.items():
        c = DONOR[k]['civ']; prefix = DONOR[k]['prefix']; leader_key = DONOR[k]['leader_key']; trait_key = DONOR[k]['trait_key']
        rep(leader_key, f['leader']); rep(leader_key + '_PEDIA', f['pedia'])
        rep(f'TXT_KEY_CIV_{c}_DESC', f['civ_long']); rep(f'TXT_KEY_CIV_{c}_SHORT_DESC', f['civ_short']); rep(f'TXT_KEY_CIV_{c}_ADJECTIVE', f['adj'])
        rep(DONOR[k]['dawn_key'], f['dawn']); rep(trait_key + '_SHORT', f['trait_short']); rep(trait_key, f['trait'])
        rep(f'TXT_KEY_{PREFIX}_BLURB_{k}', f['dawn'])
        for i, city in enumerate(f['cities']): rep(f'TXT_KEY_CITY_NAME_{PREFIX}_{k}_{i}', city)
        for key in KEYS(prefix):
            line = dialog_line(key[len(prefix):], f)
            if line: rep(key, line)
    for key, name, city in CS:
        rep(f'TXT_KEY_CITYSTATE_{PREFIX}_{key}', name); rep(f'TXT_KEY_CITY_{PREFIX}_{key}', city)
    for d in (WONDERS, RESOURCES, EXTRA):
        for key, text in d.items(): rep(key, text)
    for b, name in BELIEFS.items(): rep(f'TXT_KEY_BELIEF_{b}_SHORT', name)
    for u in uniques.UNITS + uniques.BUILDINGS:
        kind = 'UNIT' if u in uniques.UNITS else 'BUILDING'; t = f'{kind}_{PREFIX}_{u["key"]}'
        name, help_, strategy, pedia = UNIQ(u)
        rep(f'TXT_KEY_{t}', name); rep(f'TXT_KEY_{t}_HELP', help_); rep(f'TXT_KEY_{t}_STRATEGY', strategy); rep(f'TXT_KEY_CIV5_{PREFIX}_{u["key"]}_TEXT', pedia)
    return rows


def main():
    rows_en = emit('en', EN, [(k, n, c) for k, m, t, n, c in CITY_STATES], WONDERS_EN, RESOURCES_EN, BELIEFS_EN, EXTRA_EN,
                   lambda u: (u['name'], u['help'], u['strategy'], u['pedia']))
    rows_ru = emit('ru', RU, [(k, RU_CS[k][0], RU_CS[k][1]) for k, m, t, n, c in CITY_STATES], RU_WONDERS, RU_RESOURCES, RU_BELIEFS, RU_EXTRA,
                   lambda u: RU_UNIQUES[u['key']])
    for k in EN: assert len(RU[k]['cities']) == len(EN[k]['cities']), k
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<!-- Greenland 1250: the four Thule peoples on their donor civilizations, city-states, resources, natural wonders, pantheons, uniques, load screen, the Little Ice Age (EN + RU). -->\n<GameData>\n  <Language_en_US>\n'
           + '\n'.join(rows_en) + '\n  </Language_en_US>\n  <Language_RU_RU>\n' + '\n'.join(rows_ru) + '\n  </Language_RU_RU>\n</GameData>\n')
    open(os.path.join(UI, 'Greenland1250_Text.xml'), 'w', encoding='utf-8').write(xml)

    # ---- database rows: city lists, colours and art style, city-states, start year
    def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    st, suffix, pre = ART_STYLE
    lx = ['<?xml version="1.0" encoding="utf-8"?>', '<!-- Greenland 1250 database rows: city lists for the four donor civilizations, colours and art style, three city-states, one turn = two years from 1250 to 1722. -->', '<GameData>', '  <Civilization_CityNames>']
    for k, f in EN.items():
        c = DONOR[k]['civ']; lx.append(f'    <Delete CivilizationType="CIVILIZATION_{c}" />')
        for i in range(len(f['cities'])): lx.append(f'    <Row><CivilizationType>CIVILIZATION_{c}</CivilizationType><CityName>TXT_KEY_CITY_NAME_{PREFIX}_{k}_{i}</CityName></Row>')
    lx += ['  </Civilization_CityNames>', '  <Colors>']
    for k, (icon, bg) in COLORS.items():
        for suf, hx in (('ICON', icon), ('BG', bg)):
            r, g, b = rgb(hx); lx.append(f'    <Row><Type>COLOR_PLAYER_{PREFIX}_{k}_{suf}</Type><Red>{r:.3f}</Red><Green>{g:.3f}</Green><Blue>{b:.3f}</Blue><Alpha>1</Alpha></Row>')
    lx += ['  </Colors>', '  <PlayerColors>']
    for k in COLORS: lx.append(f'    <Row><Type>PLAYERCOLOR_{PREFIX}_{k}</Type><PrimaryColor>COLOR_PLAYER_{PREFIX}_{k}_ICON</PrimaryColor><SecondaryColor>COLOR_PLAYER_{PREFIX}_{k}_BG</SecondaryColor><TextColor>COLOR_PLAYER_WHITE_TEXT</TextColor></Row>')
    lx += ['  </PlayerColors>', '  <Civilizations>']
    for k in COLORS: lx.append(f'    <Update><Where Type="CIVILIZATION_{DONOR[k]["civ"]}" /><Set DefaultPlayerColor="PLAYERCOLOR_{PREFIX}_{k}" ArtStyleType="{st}" ArtStyleSuffix="{suffix}" ArtStylePrefix="{pre}" /></Update>')
    lx += ['  </Civilizations>', '  <MinorCivilizations>']
    for i, (key, mtype, trait, name, city) in enumerate(CITY_STATES):
        tk = f'TXT_KEY_CITYSTATE_{PREFIX}_{key}'
        lx.append(f'    <Row><Type>{mtype}</Type><Description>{tk}</Description><Civilopedia>{tk}</Civilopedia><ShortDescription>{tk}</ShortDescription><Adjective>{tk}</Adjective><ArtDefineTag>ART_DEF_CIVILIZATION_MINOR</ArtDefineTag><DefaultPlayerColor>{MCOL[i]}</DefaultPlayerColor><ArtStyleType>{st}</ArtStyleType><ArtStyleSuffix>{suffix}</ArtStyleSuffix><ArtStylePrefix>{pre}</ArtStylePrefix><MinorCivTrait>{trait}</MinorCivTrait></Row>')
    lx += ['  </MinorCivilizations>', '  <MinorCivilization_CityNames>']
    for key, mtype, trait, name, city in CITY_STATES: lx.append(f'    <Row><MinorCivType>{mtype}</MinorCivType><CityName>TXT_KEY_CITY_{PREFIX}_{key}</CityName></Row>')
    lx += ['  </MinorCivilization_CityNames>', '  <MinorCivilization_Flavors>']
    for key, mtype, trait, name, city in CITY_STATES:
        for fl, v in (('FLAVOR_CITY_DEFENSE', 8), ('FLAVOR_DEFENSE', 8), ('FLAVOR_GROWTH', 5), ('FLAVOR_GOLD', 5), ('FLAVOR_PRODUCTION', 5)):
            lx.append(f'    <Row><MinorCivType>{mtype}</MinorCivType><FlavorType>{fl}</FlavorType><Flavor>{v}</Flavor></Row>')
    lx += ['  </MinorCivilization_Flavors>',
           f'  <!-- Both scenarios start in 1250. The calendars are the two game speeds of the mod (Greenland1250_Uniques.sql): the historical one is two years a turn, turn {TURNS} is {1250 + 2 * TURNS}, the first after 1721, and the game ends there by time; the tech cap of the historical scenario is in Greenland1250_Scenario.lua. -->',
           '  <Defines>', '    <Update><Where Name="START_YEAR" /><Set Value="1250" /></Update>', '  </Defines>', '</GameData>', '']
    open(os.path.join(UI, 'Greenland1250_Rules.xml'), 'w', encoding='utf-8').write('\n'.join(lx))
    open(os.path.join(UI, 'Greenland1250_Uniques.sql'), 'w', encoding='utf-8').write(
        uniques.sql() + '\n' + unbound.speeds_sql(PREFIX, CAL_HISTORICAL, CAL_UNBOUND) +
        f'-- The world size of the historical map: the Small world without religion slots, so that faith founds pantheons only and no Great\n'
        f'-- Prophet is born (the game spawns none while no religion can be founded). The Unbound map is the stock Small world.\n' +
        unbound.world_sql(PREFIX, 'WORLDSIZE_SMALL', MaxActiveReligions=0))
    # the historical scenario: research stops at the end of the Ancient era, without Bronze Working (no bronze, no iron working: the iron
    # of the Inuit was the meteorite iron of Cape York); pantheons only; Piety closed. Unbound: everything.
    unbound.write_scenario_lua(UI, 'Greenland1250', unbound.scenario_lua(
        'Greenland 1250', PREFIX, cap_eras=['ERA_CLASSICAL', 'ERA_MEDIEVAL', 'ERA_RENAISSANCE', 'ERA_INDUSTRIAL', 'ERA_MODERN', 'ERA_POSTMODERN', 'ERA_FUTURE'],
        cap_block=['TECH_BRONZE_WORKING'], hist_closed_branches=['POLICY_BRANCH_PIETY'], no_religion=True))
    unbound.load_screens(UI, title='Greenland 1250', base='Greenland1250', prefix=PREFIX, mod_id='3f8a2d61-1250-4e7b-b5c9-6d0e1a4c9f27',
                         sides='the four Thule peoples', choose='a people', civs=[(f'CIVILIZATION_{DONOR[k]["civ"]}', k) for k in EN], era='ERA_ANCIENT',
                         hist_victories=['VICTORY_DOMINATION', 'VICTORY_TIME'], hist_turns=TURNS,
                         unb_victories=[v for v in unbound.ALL_VICTORIES if v != 'VICTORY_TIME'], unb_turns=0,
                         turns_note=f'historical: one turn = two years from 1250, turn {TURNS} is 1722, the first turn after 1721; Unbound: no turn limit (no time victory)')
    print(f'wrote Greenland1250_Text.xml ({len(rows_en)} EN + {len(rows_ru)} RU rows), Greenland1250_Rules.xml and Greenland1250_Uniques.sql')


if __name__ == '__main__':
    main()
