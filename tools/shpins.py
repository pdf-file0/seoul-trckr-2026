# Shanghai places. Coordinates come from Google (China offset, GCJ-02) and are turned into plain GPS (WGS-84) here.
import math,json
def d(x,y):
    p=math.pi
    a=-100+2*x+3*y+.2*y*y+.1*x*y+.2*math.sqrt(abs(x));a+=(20*math.sin(6*x*p)+20*math.sin(2*x*p))*2/3+(20*math.sin(y*p)+40*math.sin(y/3*p))*2/3+(160*math.sin(y/12*p)+320*math.sin(y*p/30))*2/3
    b=300+x+2*y+.1*x*x+.1*x*y+.1*math.sqrt(abs(x));b+=(20*math.sin(6*x*p)+20*math.sin(2*x*p))*2/3+(20*math.sin(x*p)+40*math.sin(x/3*p))*2/3+(150*math.sin(x/12*p)+300*math.sin(x/30*p))*2/3
    return a,b
def wgs(la,ln):
    A,E=6378245.0,0.00669342162296594323
    x,y=la,ln
    for _ in range(4):
        a,b=d(y-105,x-35);r=x/180*math.pi;m=1-E*math.sin(r)**2;s=math.sqrt(m)
        x=la-a*180/((A*(1-E))/(m*s)*math.pi);y=ln-b*180/(A/s*math.cos(r)*math.pi)
    return round(x,5),round(y,5)
P=[
('fudan','school','Fudan University','Handan campus, 220 Handan Rd. Next to Daxue Rd, so easy to see on Sun Jan 3 with the cafes.',31.29742,121.50362,'复旦大学邯郸校区'),
('pvg','air','Pudong Airport T2','Land 18:55 on Dec 31 (9C8560). DiDi pick-up: P2 Car Park, level B2, zone N7, about 8 min walk. Leave 15:50 on Jan 3 (CZ6524).',31.14930,121.81060,'浦东国际机场2号航站楼'),
('bund','fun','The Bund','Lights stay on until 00:15 on Dec 31, but no fireworks and no official countdown. No cars around it 20:00 to 01:00 that night.',31.24026,121.49058,'外滩'),
('skydome','club','Skyline Dome rooftop','6F, 1 Yan\'an East Rd. Countdown entry from 22:00, ¥388 with 2 drinks when checked Dec 30. Yuyuan Stn is about 7 min away.',31.23271,121.49161,'外滩 延安东路1号 Skyline Dome'),
('mmbund','club','Mr & Mrs Bund','6F, Bund 18. Countdown free-flow 22:30 to 01:30 was ¥550 when checked Dec 30.',31.23844,121.48979,'Mr & Mrs Bund 外滩18号'),
('captain','club','Captain Bar','37 Fuzhou Rd. Cheaper Bund terrace, first come first served.',31.23531,121.48945,'船长酒吧 福州路37号'),
('paulaner','food','Paulaner Riverside','German beer hall on the Pudong bank facing the Bund. Normally open to 01:00, outside the Dec 31 car ban.',31.23415,121.49859,'宝莱纳 滨江大道店'),
('yugarden','fun','Yu Garden','Not on the plan now. Go in the morning, before the crowd.',31.22724,121.49209,'豫园'),
('shtower','fun','Shanghai Tower deck','118F. Plan: Fri Jan 1, 16:00, to catch sunset.',31.23352,121.50562,'上海中心大厦 上海之巅'),
('xtd','fun','Xintiandi','Stone-gate lanes, open late. Plan: Fri Jan 1, 17:55, with gelato.',31.21916,121.47488,'上海新天地'),
('tianzifang','fun','Tianzifang','Craft lanes off Taikang Rd. Touristy, tight and busy.',31.20881,121.4689,'田子坊'),
('jingan','fun',"Jing'an Temple",'Gold temple between the malls. 07:30 to 17:00.',31.22352,121.44528,'静安寺'),
('longhua','fun','Longhua Temple','Old temple with the New Year bell. The bell needs a booking, the plaza outside does not.',31.17381,121.45191,'龙华寺'),
('westbund','fun','West Bund Dream Center','Riverside ice rink, markets and light show. Plan: open slot on Sat Jan 2, 19:40.',31.16739,121.4615,'西岸梦中心'),
('wukang','fun','Wukang Mansion','The wedge building, a short walk from Anfu Rd. Plan: Sat Jan 2, afternoon.',31.20448,121.43833,'武康大楼'),
('wjc','brand','Wujiaochang','Mall cluster by Fudan: Hopson One, Wanda, Bailian. Closest big malls to the hotel.',31.31031,121.51727,'五角场'),
('harmaysh','skin','HARMAY Anfu Rd','Warehouse-style beauty store on the Anfu Rd shopping strip.',31.21338,121.44048,'HARMAY话梅 安福路'),
('xtdstyle','brand','Xintiandi Style','Chinese designer labels, 245 Madang Rd.',31.21652,121.47511,'新天地时尚购物中心'),
('jiajia','food','Jia Jia Tang Bao','Crab roe xiaolongbao, 90 Huanghe Rd. Some find it oily.',31.23458,121.47082,'佳家汤包(黄河路店)'),
('laolai','food','Lailai Xiaolong','Crab xiaolongbao, 504 Tianjin Rd, off Nanjing Rd. A Lemon8 regular; some prefer the pork ones.',31.23619,121.47731,'莱莱小笼(天津路店)'),
('yangs','food',"Yang's Shengjian",'小杨生煎, 299 Nanjing East Rd. Soupy pan-fried buns, by the metro. Lemon8 scores 9 to 10; get the prawn ones.',31.23729,121.48461,'小杨生煎(南京东路店)'),
('dahuchun','food','Da Hu Chun','大壶春, old-school shengjian with little soup. 11 Sichuan South Rd, near the Bund.',31.23191,121.49048,'大壶春 四川南路'),
('laozx','food','Lao Zheng Xing','Classic Shanghainese, red-braised pork. Back-up for Fri dinner. Book ahead; service gets complaints.',31.23316,121.48007,'老正兴菜馆(福州路店)'),
('yuxingji','food','Yu Xing Ji','裕兴记, crab roe noodles, 151 Hubei Rd.',31.23311,121.48088,'裕兴记面馆 湖北路'),
('xiejia','food','Xie Jia Da Yuan','蟹家大院, crab noodles near the Bund, 59 Guangdong Rd.',31.23392,121.48995,'蟹家大院 广东路'),
('zhuangshi','food','Zhuangshi Longxing','Noodle shop, 441 Zhejiang Middle Rd.',31.23677,121.47748,'庄氏隆兴 浙江中路'),
('weixiang','food','Wei Xiang Zhai','味香斋, sesame noodles, 14 Yandang Rd. Addictive but heavy; pair with beef soup.',31.22072,121.46987,'味香斋 雁荡路'),
('longtang','food','Longtang Mianguan','弄堂面馆, pork liver and offal noodles, 665 Weihai Rd. Queue moves fast.',31.22644,121.45896,'弄堂面馆 威海路'),
('fuchun','food','Fu Chun Xiaolong','富春小笼, 652 Jianguo West Rd. Plan: Sat Jan 2, 18:15, crab roe dumplings, which blogger Rachel Gouk rates. Shuts 20:00. Google still lists the old 650 Yuyuan Rd shop.',31.20054,121.44471,'富春小笼 建国西路652号'),
('jianguo','food','Jian Guo 328','Home-style Shanghainese, 328 Jianguo West Rd. Small, so book.',31.20498,121.45743,'建国328小馆'),
('dishuidong','food','Di Shui Dong','Hunan food, 56 Maoming South Rd. Cumin ribs.',31.22121,121.46014,'滴水洞 茂名南路'),
('fu1039','food','Fu 1039','Shanghainese in an old villa off Yuyuan Rd. Pricey, book ahead.',31.21849,121.42957,'福一零三九 愚园路'),
('yichuan','food','Rensheng Yichuan','人生一串, skewers by the documentary team, 105 Daxue Rd near Fudan.',31.30519,121.51081,'人生一串 大学路'),
('yelixiali','food','Yershari','耶里夏丽, Xinjiang food by Wujiaochang.',31.30315,121.51344,'耶里夏丽 政通路'),
('daxue','food','Daxue Road','Student food and bar street between Fudan and Wujiaochang.',31.3039,121.50915,'大学路'),
('arabicash','cafe','% Arabica Roastery','169 Yuanmingyuan Rd, one street behind the Bund.',31.24228,121.48803,'% Arabica 圆明园路'),
('kukou','cafe','Kukou Coffee','133 Yuanmingyuan Rd, behind the Bund.',31.24179,121.48809,'圆明园路133号 咖啡'),
('resume','cafe','Resume Coffee','692 Hankou Rd, by People\'s Square.',31.23381,121.47734,'Resume Coffee 汉口路'),
('mannernb','cafe','Manner Coffee North Bund','White Magnolia Plaza, by the river, 588 Dongchangzhi Rd.',31.24946,121.49793,'Manner 白玉兰广场'),
('bcream','cafe','Butterful & Creamorous','Viral pastry shop, 841 Huaihai Middle Rd. Queues at weekends.',31.21791,121.46211,'黄油与面包 淮海中路841号'),
('apoli','cafe','Apoli Itabakery','Harry Potter style bakery by Tianzifang. The Lemon8 favourite; the one by Wukang Mansion is also on the map.',31.20787,121.4695,'Apoli 泰康路'),
('marzo','cafe','13DE MARZO','Teddy bear drinks, 164 Zhenning Rd. No seats, always busy. The Anfu Rd flagship is bigger.',31.21816,121.43742,'13DE MARZO 镇宁路'),
('rac','cafe','RAC Coffee & Bar','322 Anfu Rd. Crepes and brunch courtyard.',31.21323,121.44009,'RAC 安福路322号'),
('bakerspice','cafe','Baker & Spice','195 Anfu Rd. Bakery with street seats.',31.21394,121.44372,'Baker & Spice 安福路'),
('volcan','cafe','Cafe del Volcan','80 Yongkang Rd, the small coffee street.',31.21092,121.45785,'Cafe del Volcan 永康路'),
('ops','cafe','O.P.S. Cafe','177 Taiyuan Rd. Tiny, creative signature drinks only.',31.20561,121.45535,'O.P.S. Cafe 太原路'),
('metal','cafe','Metal Hands','Specialty coffee near Huaihai Rd.',31.21787,121.46501,'铁手咖啡 Metal Hands'),
('seesaw','cafe','Seesaw Coffee','433 Yuyuan Rd, the courtyard original.',31.22237,121.44043,'Seesaw 愚园路433号'),
('mai','cafe','Mai Coffee','551 Beijing West Rd.',31.23346,121.46333,'Mai Coffee 北京西路551号'),
('pressfd','cafe','The Press, Fudan','300 Guonian Rd, beside campus.',31.2963,121.50493,'The Press 国年路300号'),
# added Dec 31: well reviewed on Lemon8, Weibo, Reddit-type lists and food blogs, all near a stop on the plan
('gulooo','food','GULOOO Gourmet Burger','165 Daxue Rd, near your Sat lunch. Weibo locals rank it top burger around Wujiaochang. Sat and Sun 11:00 to 21:30.',31.30396,121.50984,'GULOOO GOURMET BURGER(大学路店)'),
('yujian','food','Yu Jian Mian satay noodles','屿见面, Xiamen shacha noodles, 302 Daxue Rd, 2F room 202. Easy to miss: go in the doorway and up the lift. About ¥30.',31.30319,121.50765,'屿见面(大学路店)'),
('kaojiang','food','Kaojiang grilled fish','烤匠, Hopson One mall, 2228 Huangxing Rd. Mala grilled fish, the biggest queue in Wujiaochang. Take a number online first. Ask for mild (微辣) if needed.',31.2988,121.51659,'烤匠麻辣烤鱼(五角场合生汇店)'),
('libaixie','food','Li Bai Xie crab noodles','李百蟹, 3F, 22 The Bund. Crab roe noodles with a river view, no bookings, free noodle refills. By Yu Garden.',31.230678,121.493987,'李百蟹蟹黄面 外滩22号'),
('newsuki','food','New Sukiyaki','牛new寿喜烧, Mosaic mall 3F, 353 Nanjing East Rd. All you can eat from ¥149, 2 hours. A Lemon8 favourite, long queue.',31.23683,121.48339,'牛new寿喜烧(南京东路店)'),
('shendc','food','Shen Da Cheng','沈大成, 636 Nanjing East Rd. Get the sticky rice pastries at the window, skip the sit-down food. 07:30 to 21:30.',31.23576,121.478316,'沈大成(南京东路店)'),
('jesse','food','Old Jesse','老吉士酒家, 41 Tianping Rd, 5 min from Wukang Mansion. Classic Shanghainese, red-braised pork. Praised but pricey, and reviews are mixed. Book.',31.203035,121.437998,'老吉士酒家(天平路店)'),
('haijinzi','food','Hai Jin Zi','海金滋酒家, 240 Jinxian Rd. Tiny, cheap, home-style Shanghainese. Closed between lunch and dinner. Come at opening.',31.221185,121.457505,'海金滋酒家(进贤路店)'),
('renhe','food','Ren He Guan','人和馆, 407 Zhaojiabang Rd. One Michelin star without the price. Crab roe rice. Waits run up to 2.5 hours, so book.',31.201739,121.458096,'人和馆(肇嘉浜路店)'),
('farine','cafe','Farine','Ferguson Lane, 376 Wukang Rd. Almond croissant from ¥35, small batches at 10:00 and 15:00. 08:00 to 19:00.',31.209623,121.440509,'FARINE(武康路店)'),
('sunflour','cafe','Sunflour','308 Anfu Rd. Bakery with a full menu and real seats. 08:00 to 21:30.',31.213353,121.440585,'SUNFLOUR 安福路308号'),
('apoliwk','cafe','Apoli Itabakery Wukang','380 Xingguo Rd, round the corner from Wukang Mansion. Harry Potter style, pistachio maritozzo. 10:00 to 20:00.',31.20458,121.43756,'Apoli 兴国路380号'),
('marzoaf','cafe','13DE MARZO Anfu','322 Anfu Rd, the big flagship: teddy bear drinks, clothes upstairs. Rose latte ¥36. 10:00 to 21:30.',31.21335,121.43995,'13DE MARZO(安福路店)'),
('arabicawk','cafe','% Arabica Wukang','374 Wukang Rd, tucked behind Ferguson Lane. Quiet for the area.',31.206734,121.439526,'% Arabica(武康路店)'),
('george','cafe','Captain George','236 Taiyuan Rd. Award-level pour-overs from ¥55, served with a thermometer. Opens 10:00, queue forms before that.',31.20403,121.45556,'Captain George 太原路236号'),
('goodbai','cafe','Goodbai Cafe','20 Yanqing Rd. House latte, under ¥48. 10:00 to 21:00.',31.21553,121.45249,'Goodbai 延庆路20号'),
('bluegm','cafe','Blue Bottle Gate M','Riverside, Gate M building 4, room 118A, 2266 Longteng Ave. By your Sat evening stop.',31.16813,121.46235,'Blue Bottle Coffee 西岸梦中心'),
('coral','food','CORAL Thai, Gate M','咖福·酌, inside Gate M. Pork krapao rice ¥65 and roti, rated properly spicy on Lemon8. Pin is the complex; Amap has the door.',31.16785,121.46205,'CORAL咖福酌 西岸梦中心'),
('shiheyuan','food','Shi He Yuan, Gate M','柿合缘, Gate M building 2, 3F. Michelin-listed Beijing food with a Peking opera show. Book. Pin is the complex.',31.16775,121.46245,'柿合缘新京菜(西岸梦中心店)'),
# added Jan 1: brunch, malls, dinner and cold desserts for the Lujiazui and Xintiandi day
('pearlcafe','cafe','Oriental Pearl Lifestyle Cafe','东方明珠生活美学咖啡馆, by gate 8 of the tower, opposite Ajisen Ramen. Plan: Fri Jan 1, 12:30. About ¥55 to ¥65 a head: bagels, osmanthus rice-wine latte, garden seats. Light food. From 10:00. Small door, easy to miss.',31.24015,121.50030,'东方明珠生活美学咖啡馆'),
('dahusbm','food','Da Hu Chun, Super Brand Mall','大壶春, crisp-bottomed shengjian in or by Super Brand Mall, about ¥20. Cheap add-on to a light brunch. Pin is the mall.',31.23700,121.49900,'大壶春 正大广场'),
('bakerifc','cafe','Baker & Spice IFC','IFC Mall B1. Proper brunch plates, eggs and sandwiches. Budget ¥50 to ¥80 for a plate by Anfu Rd reviews; one IFC reviewer paid ¥168 with drinks. From 09:00 or 09:30.',31.23698,121.50165,'BAKER & SPICE 国金中心'),
('coffee0566','cafe','0566 Coffee, L+Mall','0566珈琲制作所, L+Mall LG. Top of Dianping\'s well-reviewed coffee list for Lujiazui, about ¥68 a head. Hand drip, matcha, cheesecake. Not a full meal.',31.23050,121.51560,'0566珈琲制作所(陆家嘴中心店)'),
('sbm','brand','Super Brand Mall','正大广场, 168 Lujiazui West Rd. The everyday mall: high-street shops and lots of food. 10:00 to 22:00. Plan: Fri Jan 1, 13:30.',31.236859,121.499172,'正大广场'),
('ifcmall','brand','IFC Mall','8 Century Ave, by Lujiazui Stn. Luxury brands, food hall below. 10:00 to 22:00. On the way to the tower.',31.236862,121.501858,'上海国金中心商场'),
('lmall','brand','L+Mall','陆家嘴中心, 899 Pudong South Rd. Younger labels from 5F up. 10:00 to 22:00. About 20 min walk from the tower, so only if you skip IFC.',31.230674,121.515711,'上海陆家嘴中心L+MALL'),
('duoyun','fun','Duoyun Books','52F Shanghai Tower, free. Book a slot on WeChat (世纪朵云). About 10:30 to 20:00. Fits at 15:00 on Fri Jan 1.',31.23340,121.50520,'朵云书院旗舰店'),
('dexing','food','De Xing Guan','德兴馆, 471 Guangdong Rd, since 1878. Plan: Fri Jan 1, 19:20. ¥43 to ¥80 a head on most lists. Braised pork noodles on 1F, dishes on 2F. Dinner 17:00 to 20:30, one list says 19:30. Google reviews are mixed.',31.234152,121.477810,'德兴馆(广东路总店)'),
('yiguihe','food','Yi Gui He','逸桂禾, 290 Ji\'an Rd by Laoximen Stn. Noodles in rich broth, about ¥54, and old-style red bean shaved ice. Hours not confirmed, call +86 21 6333 8938.',31.217520,121.481340,'逸桂禾阳春面馆'),
('zen','spa','Zen Massage','76 Fuxing West Rd, an old villa near Anfu Rd. Plan: Sat Jan 2, 21:30. About ¥347 a head, 10:30 to 00:30. Book for a group.',31.21080,121.44318,'ZEN MASSAGE(复兴西路店)'),
('dipxtd','sweet','Dip in Gelato Xintiandi','3F, Xintiandi South Block, Lane 123 Xingye Rd. No. 1 in a 2024 Shanghai ice cream ranking. Odd flavours, plus pine nut and pistachio. ¥38 for two. Pin is the block.',31.219544,121.474622,'DIP in GELATO(新天地店)'),
('doiceful','sweet','Doiceful','202 Hubin Rd, room 102A, by Xintiandi. American-style ice cream, cookie sandwich ¥45. Blogger Sophie Steiner praises the milk quality.',31.220753,121.476407,'Doiceful 湖滨路202号'),
('venchiifc','sweet','Venchi IFC','IFC Mall, near the tower. Chocolate gelato, ¥59 for two flavours. Good but over budget.',31.23680,121.50200,'VENCHI 国金中心'),
('dalcuore','sweet','Gelato Dal Cuore','600 Shaanxi North Rd. Rachel Gouk\'s favourite in the city: dark chocolate, or scallion-noodle flavour. ¥40 for two. To 20:00.',31.232539,121.451983,'Gelato Dal Cuore 陕西北路600号'),
('dipfm','sweet','Dip in Gelato Fumin Rd','205 Fumin Rd, the first shop. ¥38 for two. 10:00 to 21:30.',31.219132,121.451728,'DIP in GELATO(富民路店)'),
('luneurs','sweet','Luneurs','Huashan Rd, near Anfu Rd. Rachel Gouk calls its salted caramel the best in Shanghai. ¥35 a scoop. Tue to Sun, to 19:00. Good for Sat.',31.212938,121.438727,'Luneurs 华山路'),
('cornercone','sweet','Corner Cone','1852 Huaihai Middle Rd, right by Wukang Mansion. Photo-famous cones, about ¥30.',31.20434,121.43827,'Corner Cone 淮海中路1852号'),
('kooriya','sweet','Kooriya Shark','185 Changshu Rd. Japanese shaved ice, the closest thing to bingsu. Big portions, pistachio is the pick. 11:00 to 21:00, but the listing is from 2024, so check it is open.',31.21448,121.44892,'Kooriya Shark 常熟路185号'),
('daq','sweet','Gelatini Da Q','170-3 Jiashan Rd. Neighbourhood gelato, the cheap one: ¥29 a scoop. Pistachio and hazelnut. 11:00 to 22:00.',31.20982,121.45922,'Gelatini Da Q 嘉善路170'),
]
out=[]
for i,c,n,t,la,ln,q in P:
    a,b=wgs(la,ln);out.append([i,c,n,t,a,b,q])
if __name__=='__main__':
    for o in out:
        if o[0] in('shtower','captain','wukang','fudan','jingan'):print(o[0],o[4],o[5])
    json.dump(out,open('/home/claude/work/sh_pl.json','w'),ensure_ascii=False)
    print(len(out))
