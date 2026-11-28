----------------------------------------------------------------
-- China 200: dated events. One turn = one year from Jian'an 5 (200 AD).
-- Sides: CAO (China donor), YUAN (Greece), SUN (England), LIUBIAO (Siam), LIUZHANG (Inca), MA (Mongolia), ZHANG (Ethiopia),
-- BARB (barbarians); COURT is whoever holds the Imperial Court building (Xu at the start).
-- An event of year Y and lunar month M arrives at the start of turn Y - 200; an event of the winter months (10th to 12th) arrives
-- a turn later, at the start of the next year.
-- An event can give or take gold, spawn units in a named city (the first of a list that the side holds; else the side's city nearest
-- the first named one; ships only in a coastal city), spawn barbarians by a city, hurt or remove the units of a side near a city, give
-- experience, clear barbarians, add Walls, rename a city, start a Golden Age, grant a free policy, change city-state friendship,
-- declare a war ("war"), make an alliance ("ally": peace and friendship), remove the Imperial Court, act for further sides ("also") and require a city in given hands ("onlyif", or "unless"); it always shows a popup.
-- No event gives or takes a city.
----------------------------------------------------------------
local kSideCiv = { CAO = "CIVILIZATION_CHINA", YUAN = "CIVILIZATION_GREECE", SUN = "CIVILIZATION_ENGLAND", LIUBIAO = "CIVILIZATION_SIAM",
	LIUZHANG = "CIVILIZATION_INCA", MA = "CIVILIZATION_MONGOL", ZHANG = "CIVILIZATION_ETHIOPIA" }
local START_YEAR = 200
local function TurnOf(ev) return ev.year - START_YEAR + (((ev.month or 1) >= 10) and 1 or 0) end

local S, W, B, H, C, T, GG, A = "UNIT_SPEARMAN", "UNIT_SWORDSMAN", "UNIT_COMPOSITE_BOWMAN", "UNIT_HORSEMAN", "UNIT_CATAPULT", "UNIT_TRIREME", "UNIT_GREAT_GENERAL", "UNIT_ARCHER"
local kEvents = {
	-- 200
	{ year = 200, month = 1, side = "CAO", id = "CAO_XIAOPEI", units = { { type = W, city = { "Pei", "Xiapi" }, n = 1, name = "Xu Province Garrison" } } },
	{ year = 200, month = 4, side = "CAO", id = "CAO_BAIMA", hurt = { { side = "YUAN", city = "Puyang", radius = 3, damage = 50, n = 3 } }, xp = { city = "Puyang", radius = 3, amount = 10 } },
	{ year = 200, month = 4, side = "SUN", id = "SUN_CE", remove = { names = { "Sun Ce" }, types = { GG }, n = 1 }, units = { { type = GG, city = "Wu", n = 1, name = "Zhou Yu" } } },
	{ year = 200, month = 5, side = "ZHANG", id = "ZHANG_BREAK", units = { { type = S, city = "Nanzheng", n = 1, name = "Ghost Soldiers" } } },
	{ year = 200, month = 6, side = "CAO", id = "CAO_HEFEI", onlyif = { city = "Hefei", held = { "CAO" } }, walls = "Hefei", units = { { type = S, city = "Hefei", n = 1, name = "Liu Fu's Militia" } } },
	{ year = 200, month = 8, side = "CAO", id = "CAO_RUNAN", barbs = { { type = S, city = "Runan", n = 2, name = "Runan Yellow Turbans" }, { type = W, city = "Runan", n = 1, name = "Runan Yellow Turbans" } },
		units = { { type = H, city = "Runan", n = 1, name = "Cao Ren's Horse" } } },
	{ year = 200, month = 10, side = "CAO", id = "CAO_WUCHAO", onlyif = { city = "Xu", held = { "CAO" } }, kill = { { side = "YUAN", city = "Chenliu", radius = 7, n = 3 } },
		units = { { type = W, city = "Chenliu", n = 1, name = "Zhang He's Men" }, { type = S, city = "Chenliu", n = 1, name = "Gao Lan's Men" } }, golden = 2 },
	{ year = 200, month = 10, side = "LIUZHANG", id = "YI_ZHAOWEI", barbs = { { type = W, city = "Jiangzhou", n = 2, name = "Zhao Wei's Rebels" } },
		units = { { type = W, city = "Chengdu", n = 2, name = "Dongzhou Soldiers" } } },
	-- 201
	{ year = 201, month = 3, side = "LIUBIAO", id = "JING_CHANGSHA", onlyif = { city = "Changsha", held = { "LIUBIAO" } }, clearbarbs = { city = "Changsha", radius = 4 },
		units = { { type = S, city = "Changsha", n = 1, name = "Changsha Garrison" } } },
	{ year = 201, month = 4, side = "CAO", id = "CAO_CANGTING", units = { { type = H, city = "Puyang", n = 1, name = "Cavalry of Cangting" } }, hurt = { { side = "YUAN", city = "Pingyuan", radius = 3, damage = 30, n = 2 } } },
	{ year = 201, month = 9, side = "LIUBIAO", id = "JING_XINYE", units = { { type = GG, city = "Xiangyang", n = 1, name = "Liu Bei" }, { type = S, city = "Xiangyang", n = 1, name = "Liu Bei's Followers" },
		{ type = W, city = "Xiangyang", n = 1, name = "Liu Bei's Followers" } }, also = { { side = "CAO", clearbarbs = { city = "Runan", radius = 5 } } } },
	-- 202
	{ year = 202, month = 5, side = "YUAN", id = "YUAN_DEATH", gold = -200, remove = { names = { "Yuan Shao" }, n = 1 }, kill = { { side = "YUAN", city = "Linzi", radius = 6, n = 2 } } },
	{ year = 202, month = 6, side = "MA", id = "MA_PINGYANG", units = { { type = H, city = "Mei", n = 1, name = "Ma Chao's Horse" } }, also = { { side = "CAO", cs = { key = "XIONGNU", amount = 40 } } } },
	{ year = 202, month = 9, side = "LIUBIAO", id = "JING_BOWANG", xp = { city = "Xiangyang", radius = 4, amount = 10 } },
	-- 203
	{ year = 203, month = 4, side = "SUN", id = "SUN_HUANGZU1", units = { { type = T, city = "Chaisang", n = 1, name = "Ling Cao's Squadron", naval = true } },
		barbs = { { type = S, city = "Wanling", n = 2, name = "Shanyue" } } },
	{ year = 203, month = 10, side = "CAO", id = "CAO_YUANTAN", units = { { type = S, city = "Puyang", n = 1, name = "Army of the Yellow River" }, { type = H, city = "Puyang", n = 1, name = "Army of the Yellow River" } },
		kill = { { side = "YUAN", city = "Linzi", radius = 6, n = 1 } } },
	-- 204
	{ year = 204, month = 8, side = "CAO", id = "CAO_YE", onlyif = { city = "Ye", held = { "CAO" } }, gold = 300, units = { { type = S, city = "Ye", n = 1, name = "Garrison of Ye" } } },
	{ year = 204, month = 8, side = "CAO", id = "CAO_YE_SIEGE", onlyif = { city = "Ye", held = { "YUAN" } }, units = { { type = S, city = "Ye", n = 2, name = "Siege Army of Ye" }, { type = C, city = "Ye", n = 1, name = "Siege Army of Ye" } } },
	-- 205
	{ year = 205, month = 1, side = "CAO", id = "CAO_NANPI", clearbarbs = { city = { "Yuanshi", "Zhangzi" }, radius = 5 }, units = { { type = S, city = { "Nanpi", "Ye", "Puyang" }, n = 2, name = "Black Mountain Men" } } },
	-- 206
	{ year = 206, month = 3, side = "CAO", id = "CAO_HUGUAN", kill = { { side = "YUAN", city = "Jinyang", radius = 5, n = 1 } }, units = { { type = W, city = { "Zhangzi", "Ye" }, n = 1, name = "Army of Bing" }, { type = C, city = { "Zhangzi", "Ye" }, n = 1, name = "Army of Bing" } } },
	{ year = 206, month = 6, side = "SUN", id = "SUN_SHANYUE", clearbarbs = { city = { "Wanling", "Jian'an" }, radius = 5 }, units = { { type = S, city = "Wanling", n = 2, name = "Shanyue Levies" } } },
	-- 207
	{ year = 207, month = 8, side = "CAO", id = "CAO_BAILANG", warcs = { "WUHUAN" }, units = { { type = H, city = { "Ji", "Feiru" }, n = 2, name = "Expedition to Liucheng" } } },
	{ year = 207, month = 9, side = "CAO", id = "CAO_LIAODONG", cs = { key = "LIAODONG", amount = 50 } },
	{ year = 207, month = 9, side = "LIUBIAO", id = "JING_ZHUGE", units = { { type = GG, city = "Xiangyang", n = 1, name = "Zhuge Liang" } } },
	-- 208
	{ year = 208, month = 1, side = "SUN", id = "SUN_HUANGZU", units = { { type = W, city = "Chaisang", n = 2, name = "Gan Ning's Men" }, { type = T, city = "Chaisang", n = 1, name = "Lü Meng's Squadron", naval = true } },
		hurt = { { side = "LIUBIAO", city = "Xiakou", radius = 3, damage = 40, n = 2 } } },
	{ year = 208, month = 3, side = "MA", id = "MA_COURT", remove = { names = { "Ma Teng" }, n = 1 }, units = { { type = GG, city = "Mei", n = 1, name = "Ma Chao" } } },
	{ year = 208, month = 6, side = "COURT", id = "COURT_CHANCELLOR", policy = 1 },
	{ year = 208, month = 8, side = "LIUBIAO", id = "JING_LIUCONG", kill = { { side = "LIUBIAO", city = "Xiangyang", radius = 3, n = 2 } },
		also = { { side = "CAO", war = { "LIUBIAO" }, units = { { type = S, city = { "Wan", "Xu" }, n = 2, name = "Southern Expedition" }, { type = H, city = { "Wan", "Xu" }, n = 1, name = "Tiger and Leopard Cavalry" } } } } },
	{ year = 208, month = 9, side = "LIUBIAO", id = "JING_CHANGBAN", units = { { type = S, city = { "Xiakou", "Jiangling" }, n = 2, name = "Liu Qi's Army" }, { type = T, city = { "Xiakou", "Jiangling" }, n = 1, name = "Guan Yu's Boats", naval = true } } },
	{ year = 208, month = 12, side = "SUN", id = "SUN_CHIBI", war = { "CAO" }, ally = { "LIUBIAO" }, hurt = { { side = "CAO", city = "Baqiu", radius = 5, damage = 50, n = 8 } }, sink = { side = "CAO", city = "Baqiu", radius = 6 },
		units = { { type = T, city = { "Chaisang", "Baqiu" }, n = 2, name = "Huang Gai's Squadron", naval = true }, { type = W, city = { "Chaisang", "Baqiu" }, n = 1, name = "Zhou Yu's Army" } } },
	{ year = 208, month = 12, side = "LIUBIAO", id = "JING_SOUTH", units = { { type = S, city = { "Lingling", "Changsha" }, n = 2, name = "Four Commanderies" }, { type = B, city = { "Lingling", "Changsha" }, n = 1, name = "Four Commanderies" },
		{ type = GG, city = { "Jiangling", "Changsha" }, n = 1, name = "Guan Yu" } } },
	-- 209-210
	{ year = 209, month = 6, side = "SUN", id = "SUN_JIANGLING", units = { { type = S, city = { "Baqiu", "Chaisang" }, n = 1, name = "Zhou Yu's Army" }, { type = C, city = { "Baqiu", "Chaisang" }, n = 1, name = "Zhou Yu's Army" } } },
	{ year = 210, month = 6, side = "SUN", id = "SUN_ZHOUYU", remove = { names = { "Zhou Yu" }, n = 1 }, units = { { type = GG, city = { "Baqiu", "Chaisang" }, n = 1, name = "Lu Su" } } },
	{ year = 210, month = 8, side = "SUN", id = "SUN_BUZHI", cs = { key = "JIAOZHOU", amount = 60 } },
	-- 211
	{ year = 211, month = 7, side = "MA", id = "MA_TONGGUAN", war = { "CAO" }, units = { { type = H, city = "Mei", n = 3, name = "Ma Chao's Horse" } }, cswar = { cs = "HANSUI", against = "CAO" },
		also = { { side = "CAO", units = { { type = S, city = { "Huayin", "Chang'an" }, n = 2, name = "Army of the Pass" }, { type = C, city = { "Huayin", "Chang'an" }, n = 1, name = "Army of the Pass" } } } } },
	{ year = 211, month = 9, side = "CAO", id = "CAO_JIAXU", kill = { { side = "MA", city = "Huayin", radius = 6, n = 2 } }, xp = { city = "Huayin", radius = 4, amount = 10 } },
	{ year = 211, month = 9, side = "LIUZHANG", id = "YI_INVITE", units = { { type = GG, city = "Jiameng", n = 1, name = "Liu Bei" }, { type = S, city = "Jiameng", n = 2, name = "Liu Bei's Army" }, { type = W, city = "Jiameng", n = 1, name = "Liu Bei's Army" } },
		also = { { side = "LIUBIAO", remove = { names = { "Liu Bei" }, n = 1 } } } },
	-- 212
	{ year = 212, month = 5, side = "MA", id = "MA_TENG", gold = -100 },
	{ year = 212, month = 6, side = "SUN", id = "SUN_JIANYE", onlyif = { city = "Moling", held = { "SUN" } }, walls = "Moling", rename = { from = "Moling", to = "Jianye" }, units = { { type = S, city = { "Jianye", "Moling" }, n = 1, name = "Garrison of Shitou" } } },
	{ year = 212, month = 12, side = "LIUZHANG", id = "YI_ZHANGSONG", gold = -200, kill = { { side = "LIUZHANG", city = "Fu", radius = 4, n = 2 } } },
	-- 213
	{ year = 213, month = 1, side = "SUN", id = "SUN_RUXU", xp = { city = { "Jianye", "Moling" }, radius = 4, amount = 10 } },
	{ year = 213, month = 5, side = "COURT", id = "COURT_DUKE", golden = 2 },
	-- 214
	{ year = 214, month = 5, side = "LIUZHANG", id = "YI_CHENGDU", golden = 2, units = { { type = GG, city = "Chengdu", n = 1, name = "Zhuge Liang" }, { type = H, city = "Chengdu", n = 1, name = "Ma Chao's Horse" } },
		also = { { side = "LIUBIAO", remove = { names = { "Zhuge Liang" }, n = 1 } }, { side = "MA", remove = { names = { "Ma Chao", "Ma Chao's Horse" }, n = 2 } } } },
	{ year = 214, month = 10, side = "CAO", id = "CAO_FUHAN", warcs = { "SONGJIAN" }, units = { { type = H, city = { "Chang'an", "Huayin" }, n = 2, name = "Xiahou Yuan's Horse" } } },
	-- 215
	{ year = 215, month = 7, side = "CAO", id = "CAO_YANGPING", war = { "ZHANG" }, units = { { type = S, city = { "Chang'an", "Mei" }, n = 2, name = "Army of Hanzhong" }, { type = B, city = { "Chang'an", "Mei" }, n = 1, name = "Army of Hanzhong" } },
		also = { { side = "ZHANG", kill = { { side = "ZHANG", city = "Nanzheng", radius = 4, n = 1 } } } } },
	{ year = 215, month = 8, side = "CAO", id = "CAO_XIAOYAO", units = { { type = GG, city = "Hefei", n = 1, name = "Zhang Liao" } }, hurt = { { side = "SUN", city = "Hefei", radius = 3, damage = 40, n = 4 } } },
	{ year = 215, month = 8, side = "SUN", id = "SUN_XIANG", ally = { "LIUBIAO" } },
	{ year = 215, month = 11, side = "ZHANG", id = "ZHANG_SURRENDER", ally = { "CAO" }, also = { { side = "CAO", gold = 200 } } },
	-- 216-218
	{ year = 216, month = 5, side = "COURT", id = "COURT_KING", policy = 1, cs = { key = "XIONGNU", amount = 60 } },
	{ year = 217, month = 3, side = "CAO", id = "CAO_PESTILENCE", damage = 20, also = { { side = "SUN", damage = 20 }, { side = "YUAN", damage = 20 } } },
	{ year = 218, month = 10, side = "CAO", id = "CAO_HOUYIN", barbs = { { type = W, city = "Wan", n = 2, name = "Hou Yin's Rebels" }, { type = H, city = "Dai", n = 2, name = "Wuhuan of Dai" } } },
	-- 219
	{ year = 219, month = 1, side = "LIUZHANG", id = "YI_DINGJUN", hurt = { { side = "CAO", city = "Nanzheng", radius = 4, damage = 50, n = 4 } }, units = { { type = GG, city = { "Jiameng", "Langzhong" }, n = 1, name = "Huang Zhong" } } },
	{ year = 219, month = 7, side = "LIUZHANG", id = "YI_HANZHONG_KING", golden = 2 },
	{ year = 219, month = 8, side = "LIUBIAO", id = "JING_FAN", hurt = { { side = "CAO", city = "Xiangyang", radius = 3, damage = 50, n = 4 } }, units = { { type = T, city = { "Jiangling", "Xiakou" }, n = 2, name = "Guan Yu's Fleet", naval = true } } },
	{ year = 219, month = 12, side = "SUN", id = "SUN_LUMENG", war = { "LIUBIAO" }, units = { { type = S, city = { "Baqiu", "Chaisang" }, n = 2, name = "Lü Meng's Army" }, { type = W, city = { "Baqiu", "Chaisang" }, n = 1, name = "Lü Meng's Army" } },
		also = { { side = "LIUBIAO", remove = { names = { "Guan Yu" }, n = 1 }, kill = { { side = "LIUBIAO", city = "Jiangling", radius = 3, n = 2 } } } } },
	-- 220-223
	{ year = 220, month = 1, side = "CAO", id = "CAO_DEATH", remove = { names = { "Cao Cao" }, n = 1 }, units = { { type = S, city = { "Luoyang", "Xu" }, n = 1, name = "Guard of Luoyang" } } },
	{ year = 220, month = 10, side = "COURT", id = "COURT_ABDICATION", golden = 3, endcourt = true },
	{ year = 221, month = 4, side = "LIUZHANG", id = "YI_EMPEROR", war = { "SUN" }, units = { { type = S, city = { "Yufu", "Jiangzhou" }, n = 2, name = "Imperial Army of Han" }, { type = B, city = { "Yufu", "Jiangzhou" }, n = 1, name = "Imperial Army of Han" } } },
	{ year = 221, month = 8, side = "SUN", id = "SUN_KING_WU", ally = { "CAO" } },
	{ year = 222, month = 6, side = "SUN", id = "SUN_YILING", hurt = { { side = "LIUZHANG", city = "Yiling", radius = 5, damage = 60, n = 8 } }, units = { { type = GG, city = { "Yiling", "Baqiu", "Chaisang" }, n = 1, name = "Lu Xun" } } },
	{ year = 222, month = 9, side = "CAO", id = "CAO_DONGKOU", war = { "SUN" }, units = { { type = S, city = { "Shouchun", "Wan" }, n = 2, name = "Army of Wei" }, { type = C, city = { "Shouchun", "Wan" }, n = 1, name = "Army of Wei" } } },
	{ year = 223, month = 4, side = "LIUZHANG", id = "YI_BAIDI", remove = { names = { "Liu Bei" }, n = 1 }, ally = { "SUN" }, cswar = { cs = "NANZHONG", against = "LIUZHANG" } },
	-- 225-234
	{ year = 225, month = 3, side = "LIUZHANG", id = "YI_NANZHONG", cspeace = { cs = "NANZHONG", amount = 60 }, units = { { type = S, city = { "Qiongdu", "Bodao" }, n = 2, name = "Army of the South" } } },
	{ year = 226, month = 6, side = "SUN", id = "SUN_SHIXIE", warcs = { "JIAOZHOU" }, units = { { type = S, city = { "Gan", "Luling" }, n = 2, name = "Lü Dai's Army" } } },
	{ year = 228, month = 1, side = "CAO", id = "CAO_XINCHENG", units = { { type = GG, city = "Wan", n = 1, name = "Sima Yi" } } },
	{ year = 228, month = 3, side = "LIUZHANG", id = "YI_JIETING", units = { { type = S, city = { "Jiameng", "Langzhong" }, n = 2, name = "Northern Expedition" }, { type = B, city = { "Jiameng", "Langzhong" }, n = 1, name = "Northern Expedition" } } },
	{ year = 228, month = 8, side = "SUN", id = "SUN_SHITING", hurt = { { side = "CAO", city = "Wancheng", radius = 4, damage = 50, n = 4 } }, xp = { city = "Wancheng", radius = 4, amount = 10 } },
	{ year = 229, month = 4, side = "SUN", id = "SUN_EMPEROR", golden = 3 },
	{ year = 230, month = 7, side = "LIUZHANG", id = "YI_RAIN", hurt = { { side = "CAO", city = { "Nanzheng", "Jiameng" }, radius = 4, damage = 30, n = 6 } } },
	{ year = 231, month = 6, side = "LIUZHANG", id = "YI_MUMEN", hurt = { { side = "CAO", city = "Xiabian", radius = 4, damage = 30, n = 4 } }, also = { { side = "CAO", remove = { types = { GG }, n = 1, keep = 1 } } } },
	{ year = 234, month = 8, side = "LIUZHANG", id = "YI_WUZHANG", remove = { names = { "Zhuge Liang" }, n = 1 } },
	-- 238-280
	{ year = 238, month = 6, side = "CAO", id = "CAO_HIMIKO", gold = 100 },
	{ year = 238, month = 8, side = "CAO", id = "CAO_XIANGPING", warcs = { "LIAODONG" }, units = { { type = S, city = { "Ji", "Feiru" }, n = 2, name = "Sima Yi's Army" }, { type = C, city = { "Ji", "Feiru" }, n = 1, name = "Sima Yi's Army" } } },
	{ year = 244, month = 3, side = "LIUZHANG", id = "YI_XINGSHI", hurt = { { side = "CAO", city = { "Nanzheng", "Jiameng" }, radius = 4, damage = 40, n = 6 } } },
	{ year = 249, month = 1, side = "CAO", id = "CAO_GAOPING", policy = 1 },
	{ year = 252, month = 4, side = "SUN", id = "SUN_QUAN_DIES", units = { { type = S, city = { "Jianye", "Moling" }, n = 2, name = "Army of Dongxing" } } },
	{ year = 253, month = 5, side = "SUN", id = "SUN_HEFEI", hurt = { { side = "SUN", city = "Hefei", radius = 4, damage = 50, n = 6 } } },
	{ year = 255, month = 8, side = "LIUZHANG", id = "YI_DIDAO", gold = 100, units = { { type = H, city = { "Jicheng", "Xiabian", "Jiameng" }, n = 1, name = "Jiang Wei's Horse" } } },
	{ year = 257, month = 5, side = "CAO", id = "CAO_SHOUCHUN", barbs = { { type = S, city = "Shouchun", n = 2, name = "Zhuge Dan's Rebels" }, { type = B, city = "Shouchun", n = 1, name = "Zhuge Dan's Rebels" } },
		also = { { side = "SUN", units = { { type = S, city = { "Wancheng", "Jianye", "Moling" }, n = 2, name = "Relief Army of Shouchun" } } } } },
	{ year = 263, month = 11, side = "CAO", id = "CAO_SHU", war = { "LIUZHANG" }, units = { { type = S, city = { "Chang'an", "Mei" }, n = 2, name = "Deng Ai's Army" }, { type = H, city = { "Chang'an", "Mei" }, n = 1, name = "Deng Ai's Army" }, { type = S, city = { "Chang'an", "Mei" }, n = 1, name = "Zhong Hui's Army" } },
		also = { { side = "LIUZHANG", kill = { { side = "LIUZHANG", city = "Chengdu", radius = 4, n = 2 } } } } },
	{ year = 264, month = 1, side = "CAO", id = "CAO_ZHONGHUI", barbs = { { type = W, city = "Chengdu", n = 2, name = "Zhong Hui's Mutineers" } } },
	{ year = 265, month = 12, side = "CAO", id = "CAO_JIN", golden = 3 },
	{ year = 272, month = 8, side = "SUN", id = "SUN_XILING", units = { { type = S, city = { "Yiling", "Baqiu" }, n = 2, name = "Lu Kang's Army" } } },
	{ year = 280, month = 3, side = "CAO", id = "CAO_WU", units = { { type = T, city = { "Jiangzhou", "Bodao", "Yufu", "Yiling" }, n = 4, name = "Wang Jun's Fleet", naval = true }, { type = S, city = { "Shouchun", "Hefei" }, n = 3, name = "Army of Jin" } } },
}
local kRecurring = {
	{ start = 201, every = 5, side = "CAO", id = "CAO_LEVY", gold = 150 },
	{ start = 202, every = 4, side = "YUAN", id = "YUAN_LEVY", units = { { type = S, city = "Ye", n = 1, name = "Hebei Levies" } } },
	{ start = 202, every = 4, side = "SUN", id = "SUN_LEVY", units = { { type = S, city = "Wanling", n = 1, name = "Shanyue Levies" } } },
	{ start = 203, every = 5, side = "LIUBIAO", id = "LIUBIAO_LEVY", units = { { type = S, city = "Xiangyang", n = 1, name = "Jing Levies" } } },
	{ start = 203, every = 6, side = "LIUZHANG", id = "LIUZHANG_LEVY", units = { { type = W, city = "Chengdu", n = 1, name = "Dongzhou Soldiers" } } },
	{ start = 201, every = 4, side = "MA", id = "MA_LEVY", units = { { type = H, city = "Jicheng", n = 1, name = "Qiang Horse" } } },
	{ start = 202, every = 5, side = "ZHANG", id = "ZHANG_LEVY", units = { { type = S, city = "Nanzheng", n = 1, name = "Ghost Soldiers" } } },
}

----------------------------------------------------------------
local function CivOf(p) local info = GameInfo.Civilizations[p:GetCivilizationType()]; return info and info.Type or "" end
local function FindPlayer(side)
	if side == "BARB" then return Players[GameDefines.MAX_CIV_PLAYERS] end
	local civType = kSideCiv[side]
	for i = 0, GameDefines.MAX_MAJOR_CIVS - 1 do
		local p = Players[i]
		if p and p:IsAlive() and CivOf(p) == civType then return p end
	end
	return nil
end
-- the Imperial Court and its holder
local function CourtBuilding() return GameInfo.Buildings["BUILDING_C200_COURT"] end
local function CourtCity()
	local b = CourtBuilding()
	if not b then return nil end
	for i = 0, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() then
			for city in p:Cities() do if city:GetNumRealBuilding(b.ID) > 0 then return city, p end end
		end
	end
	return nil
end
local function SideOf(p)
	if not p then return nil end
	if p:IsBarbarian() then return "BARB" end
	local civ = CivOf(p)
	for side, t in pairs(kSideCiv) do if t == civ then return side end end
	return nil
end
local function FindMinor(key)
	for i = GameDefines.MAX_MAJOR_CIVS, GameDefines.MAX_CIV_PLAYERS - 1 do
		local p = Players[i]
		if p and p:IsAlive() and p:IsMinorCiv() then
			local m = GameInfo.MinorCivilizations[p:GetMinorCivType()]
			if m and m.Type == "MINOR_CIV_C200_" .. key then return p end
		end
	end
	return nil
end
local function Names(x) if type(x) == "table" then return x end; return { x } end
local function FindCity(name)
	for i = 0, GameDefines.MAX_CIV_PLAYERS do
		local p = Players[i]
		if p and p:IsAlive() then
			for city in p:Cities() do if city:GetName() == name then return city, p end end
		end
	end
	return nil
end
local function FirstCity(names)
	for _, name in ipairs(Names(names)) do local city = FindCity(name); if city then return city end end
	return nil
end
local function NearestOwnCity(pPlayer, plot, naval)
	local best, bestD
	for city in pPlayer:Cities() do
		if not naval or city:Plot():IsCoastalLand() then
			local d = Map.PlotDistance(city:GetX(), city:GetY(), plot:GetX(), plot:GetY())
			if not bestD or d < bestD then best, bestD = city, d end
		end
	end
	return best
end
-- a side musters in the first named city it holds (a coastal one for ships), else in its city nearest the first named city that
-- still stands, else in its capital; barbarians gather by the first named city whoever holds it
local function FindCityPlot(pPlayer, side, names, naval)
	local firstPlot
	for _, name in ipairs(Names(names)) do
		local city, pOwner = FindCity(name)
		if city then
			if side == "BARB" then return city:Plot() end
			if pOwner == pPlayer and (not naval or city:Plot():IsCoastalLand()) then return city:Plot() end
			firstPlot = firstPlot or city:Plot()
		end
	end
	if side == "BARB" then return nil end
	local cap = pPlayer:GetCapitalCity()
	local near = NearestOwnCity(pPlayer, firstPlot or (cap and cap:Plot()) or Map.GetPlot(0, 0), naval)
	if near then return near:Plot() end
	return cap and cap:Plot() or nil
end
local function InitAt(pPlayer, unitInfo, plot, spec)
	local unit = pPlayer:InitUnit(unitInfo.ID, plot:GetX(), plot:GetY())
	if unit then
		pcall(function() unit:JumpToNearestValidPlot() end)
		if spec.name then pcall(function() unit:SetName(spec.name) end) end
	end
end
local function Spawn(pPlayer, side, spec)
	local unitInfo = GameInfo.Units[spec.type]; local plot = FindCityPlot(pPlayer, side, spec.city, spec.naval)
	if not (unitInfo and plot) then return end
	for i = 1, spec.n or 1 do InitAt(pPlayer, unitInfo, plot, spec) end
end
-- the land units of a side within a radius of a city, nearest first
local function UnitsNear(pPlayer, names, radius, landOnly)
	local city = FirstCity(names)
	if not (pPlayer and city) then return {} end
	local list = {}
	for unit in pPlayer:Units() do
		if unit:IsCombatUnit() and (not landOnly or unit:GetDomainType() == DomainTypes.DOMAIN_LAND) then
			local d = Map.PlotDistance(unit:GetX(), unit:GetY(), city:GetX(), city:GetY())
			if d <= radius then table.insert(list, { unit = unit, d = d }) end
		end
	end
	table.sort(list, function(a, b) return a.d < b.d end)
	return list
end
local function Hurt(spec)
	local pVictim = FindPlayer(spec.side)
	for k, e in ipairs(UnitsNear(pVictim, spec.city, spec.radius or 3, true)) do
		if k > (spec.n or 99) then break end
		e.unit:SetDamage(math.min(e.unit:GetDamage() + spec.damage, 90))
	end
end
local function Kill(spec)
	local pVictim = FindPlayer(spec.side)
	local doomed = {}
	for k, e in ipairs(UnitsNear(pVictim, spec.city, spec.radius or 4, true)) do
		if k > (spec.n or 1) then break end
		table.insert(doomed, e.unit)
	end
	for _, unit in ipairs(doomed) do unit:Kill(true, -1) end
end
local function Sink(spec)
	local pVictim = FindPlayer(spec.side); local city = FirstCity(spec.city)
	if not (pVictim and city) then return end
	local doomed = {}
	for unit in pVictim:Units() do
		if unit:GetDomainType() == DomainTypes.DOMAIN_SEA and Map.PlotDistance(unit:GetX(), unit:GetY(), city:GetX(), city:GetY()) <= (spec.radius or 6) then table.insert(doomed, unit) end
	end
	for _, unit in ipairs(doomed) do unit:Kill(true, -1) end
end
local function GiveXP(pPlayer, spec)
	for _, e in ipairs(UnitsNear(pPlayer, spec.city, spec.radius or 3, false)) do e.unit:ChangeExperience(spec.amount or 10) end
end
local function ClearBarbs(spec)
	local barb = Players[GameDefines.MAX_CIV_PLAYERS]
	local doomed = {}
	for _, name in ipairs(Names(spec.city)) do
		for _, e in ipairs(UnitsNear(barb, name, spec.radius or 4, false)) do table.insert(doomed, e.unit) end
	end
	for _, unit in ipairs(doomed) do if not unit:IsDead() then unit:Kill(true, -1) end end
end
local function Remove(pPlayer, spec)
	local left = spec.n or 1; local doomed = {}; local types = {}; local have = 0
	for _, t in ipairs(spec.types or {}) do local info = GameInfo.Units[t]; if info then types[info.ID] = true end end
	if spec.keep then for unit in pPlayer:Units() do if types[unit:GetUnitType()] then have = have + 1 end end end
	if spec.keep and have <= spec.keep then return end   -- "keep": take one only from a side that has more than that many
	for unit in pPlayer:Units() do
		if left <= 0 then break end
		local hit = types[unit:GetUnitType()]
		if not hit then
			local nm = unit:GetNameNoDesc()
			for _, want in ipairs(spec.names or {}) do if nm == want then hit = true; break end end
		end
		if hit then table.insert(doomed, unit); left = left - 1 end
	end
	for _, unit in ipairs(doomed) do unit:Kill(true, -1) end
end
local function Sicken(pPlayer, damage)
	for unit in pPlayer:Units() do
		if unit:IsCombatUnit() and unit:GetDomainType() == DomainTypes.DOMAIN_LAND then unit:SetDamage(math.min(unit:GetDamage() + damage, 90)) end
	end
end
local function OwnBuilding(pPlayer, class)
	local civ = CivOf(pPlayer)
	for row in GameInfo.Civilization_BuildingClassOverrides{ CivilizationType = civ, BuildingClassType = class } do
		if row.BuildingType then return GameInfo.Buildings[row.BuildingType] end
		return nil
	end
	local bc = GameInfo.BuildingClasses[class]
	return bc and GameInfo.Buildings[bc.DefaultBuilding]
end
local function Walls(pPlayer, name)
	local city, pOwner = FindCity(name)
	local b = OwnBuilding(pPlayer, "BUILDINGCLASS_WALLS")
	if city and pOwner == pPlayer and b then city:SetNumRealBuilding(b.ID, 1) end
end
-- Nothing is locked: every side may make war or peace with any other at any time.
local function DeclareWar(a, b)
	if not (a and b) or a == b then return end
	local ta = Teams[a:GetTeam()]; local tb = b:GetTeam()
	if not ta:IsAtWar(tb) then ta:DeclareWar(tb) end
end
-- an alliance: peace (made if needed) and friendship
local function Ally(a, b)
	if not (a and b) or a == b then return end
	local ta = Teams[a:GetTeam()]
	if ta:IsAtWar(b:GetTeam()) then ta:MakePeace(b:GetTeam()) end
	if not a:IsDoF(b:GetID()) then pcall(function() a:DoForceDoF(b:GetID()) end) end
end
local function CsFriendship(pMajor, key, amount)
	local pMinor = FindMinor(key)
	if pMinor and pMajor then pMinor:ChangeMinorCivFriendshipWithMajor(pMajor:GetID(), amount) end
end
local function CsWar(pMajor, key)
	local pMinor = FindMinor(key)
	if pMinor and pMajor and not Teams[pMajor:GetTeam()]:IsAtWar(pMinor:GetTeam()) then Teams[pMajor:GetTeam()]:DeclareWar(pMinor:GetTeam()) end
end
local function CsPeace(pMajor, key, amount)
	local pMinor = FindMinor(key)
	if not (pMinor and pMajor) then return end
	if Teams[pMajor:GetTeam()]:IsAtWar(pMinor:GetTeam()) then Teams[pMajor:GetTeam()]:MakePeace(pMinor:GetTeam()) end
	pMinor:ChangeMinorCivFriendshipWithMajor(pMajor:GetID(), amount or 0)
end
-- the condition holds when one of the named cities belongs to one of the named sides
local function Holds(cond)
	for _, name in ipairs(Names(cond.city)) do
		local city, pOwner = FindCity(name)
		if city then
			for _, side in ipairs(cond.held) do if pOwner == FindPlayer(side) then return true end end
		end
	end
	return false
end
local function ApplyTo(side, ev)
	local pPlayer
	if side == "COURT" then local _, p = CourtCity(); pPlayer = p else pPlayer = FindPlayer(side) end
	if not pPlayer then return end
	local barb = pPlayer:IsBarbarian()
	if ev.gold and not barb then pPlayer:ChangeGold(math.max(ev.gold, -pPlayer:GetGold())) end
	for _, other in ipairs(ev.war or {}) do pcall(DeclareWar, pPlayer, FindPlayer(other)) end
	for _, other in ipairs(ev.ally or {}) do pcall(Ally, pPlayer, FindPlayer(other)) end
	for _, spec in ipairs(ev.hurt or {}) do pcall(Hurt, spec) end
	if ev.sink then pcall(Sink, ev.sink) end
	for _, spec in ipairs(ev.kill or {}) do pcall(Kill, spec) end
	if ev.clearbarbs then pcall(ClearBarbs, ev.clearbarbs) end
	if ev.remove then Remove(pPlayer, ev.remove) end
	for _, spec in ipairs(ev.units or {}) do Spawn(pPlayer, side, spec) end
	for _, spec in ipairs(ev.barbs or {}) do Spawn(Players[GameDefines.MAX_CIV_PLAYERS], "BARB", spec) end
	if ev.xp then GiveXP(pPlayer, ev.xp) end
	if ev.damage then Sicken(pPlayer, ev.damage) end
	if ev.walls then Walls(pPlayer, ev.walls) end
	if ev.rename then local city = FindCity(ev.rename.from); if city then city:SetName(ev.rename.to) end end
	if ev.golden and not barb then pPlayer:ChangeGoldenAgeTurns(ev.golden) end
	if ev.policy and not barb then pcall(function() pPlayer:ChangeNumFreePolicies(ev.policy) end) end
	if ev.cs then pcall(CsFriendship, pPlayer, ev.cs.key, ev.cs.amount) end
	for _, key in ipairs(ev.warcs or {}) do pcall(CsWar, pPlayer, key) end
	if ev.cswar then pcall(CsWar, FindPlayer(ev.cswar.against), ev.cswar.cs) end   -- a city-state takes a side's enemy for its own
	if ev.cspeace then pcall(CsPeace, pPlayer, ev.cspeace.cs, ev.cspeace.amount) end
	if ev.endcourt then local city = CourtCity(); local b = CourtBuilding(); if city and b then city:SetNumRealBuilding(b.ID, 0) end end
end
local kSeason = { "SPRING", "SPRING", "SPRING", "SUMMER", "SUMMER", "SUMMER", "AUTUMN", "AUTUMN", "AUTUMN", "WINTER", "WINTER", "WINTER" }
local function YearText(year)
	if year < 220 then return Locale.ConvertTextKey("TXT_KEY_C200_DATE_JIANAN", year - 195, year) end
	return Locale.ConvertTextKey("TXT_KEY_C200_DATE", year)
end
local function Apply(ev)
	local pSide
	if ev.side == "COURT" then local _, p = CourtCity(); pSide = p else pSide = FindPlayer(ev.side) end
	if ev.side ~= "BARB" and not pSide then return end   -- the side is gone (or nobody holds the court): its events lapse
	if ev.onlyif and not Holds(ev.onlyif) then return end
	ApplyTo(ev.side, ev)
	for _, other in ipairs(ev.also or {}) do ApplyTo(other.side, other) end
	if ev.quiet and pSide ~= Players[Game.GetActivePlayer()] then return end   -- recurring levies: only their own side is told
	local who = Locale.ConvertTextKey("TXT_KEY_C200_SIDE_" .. (ev.side == "COURT" and (SideOf(pSide) or "CAO") or ev.side))
	local when = ""
	if ev.year then when = ", " .. YearText(ev.year) .. (ev.month and (", " .. Locale.ConvertTextKey("TXT_KEY_C200_SEASON_" .. kSeason[ev.month])) or "") end
	local title = Locale.ConvertTextKey("TXT_KEY_C200_EVT_" .. ev.id .. "_TITLE")
	local text = Locale.ConvertTextKey("TXT_KEY_C200_EVT_" .. ev.id .. "_TEXT")
	local header = string.format("[COLOR_YELLOW]%s[ENDCOLOR][NEWLINE]%s%s[NEWLINE][NEWLINE]", title, who, when)
	Events.SerialEventGameMessagePopup({ Type = ButtonPopupTypes.BUTTONPOPUP_TEXT, Data1 = 520, Text = header .. text })
end

----------------------------------------------------------------
local function Key(id, turn) return string.format("C200_EVT_%s_%d", id, turn) end
local function AlreadyFired(key) local ok, v = pcall(function() return Modding.OpenSaveData().GetValue(key) end); return ok and v ~= nil end
local function MarkFired(key) pcall(function() Modding.OpenSaveData().SetValue(key, 1) end) end
local function ProcessTurn()
	local turn = Game.GetGameTurn()
	for i, ev in ipairs(kEvents) do
		if TurnOf(ev) == turn and not AlreadyFired(Key(i, turn)) then
			MarkFired(Key(i, turn)); local ok, err = pcall(Apply, ev)
			if not ok then print("China 200 event failed: " .. tostring(err)) end
		end
	end
	for i, rec in ipairs(kRecurring) do
		local t0 = rec.start - START_YEAR
		if turn >= t0 and (turn - t0) % rec.every == 0 and not AlreadyFired(Key("R" .. i, turn)) then
			MarkFired(Key("R" .. i, turn)); local ok, err = pcall(Apply, { side = rec.side, id = rec.id, gold = rec.gold, units = rec.units, quiet = true })
			if not ok then print("China 200 recurring event failed: " .. tostring(err)) end
		end
	end
end
Events.ActivePlayerTurnStart.Add(function() pcall(ProcessTurn) end)
