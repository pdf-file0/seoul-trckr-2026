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
('fudan','school','Fudan University','Handan campus, 220 Handan Rd. On your plan for Sat Jan 2, 10:00.',31.29742,121.50362,'复旦大学邯郸校区'),
('pvg','air','Pudong Airport T2','Land 18:55 on Dec 31 (9C8560). DiDi pick-up: P2 Car Park, level B2, zone N7, about 8 min walk. Leave 15:50 on Jan 3 (CZ6524).',31.14930,121.81060,'浦东国际机场2号航站楼'),
('bund','fun','The Bund','Lights stay on until 00:15 on Dec 31, but no fireworks and no official countdown. No cars around it 20:00 to 01:00 that night.',31.24026,121.49058,'外滩'),
('skydome','club','Skyline Dome rooftop','6F, 1 Yan\'an East Rd. Countdown entry from 22:00, ¥388 with 2 drinks when checked Dec 30. Yuyuan Stn is about 7 min away.',31.23271,121.49161,'外滩 延安东路1号 Skyline Dome'),
('mmbund','club','Mr & Mrs Bund','6F, Bund 18. Countdown free-flow 22:30 to 01:30 was ¥550 when checked Dec 30.',31.23844,121.48979,'Mr & Mrs Bund 外滩18号'),
('captain','club','Captain Bar','37 Fuzhou Rd. Cheaper Bund terrace, first come first served.',31.23531,121.48945,'船长酒吧 福州路37号'),
('paulaner','food','Paulaner Riverside','German beer hall on the Pudong bank facing the Bund. Normally open to 01:00, outside the Dec 31 car ban.',31.23415,121.49859,'宝莱纳 滨江大道店'),
('yugarden','fun','Yu Garden','Plan: Fri Jan 1, 12:00. Go before the afternoon crowd.',31.22724,121.49209,'豫园'),
('shtower','fun','Shanghai Tower deck','118F. Plan: Fri Jan 1, 16:00, to catch sunset.',31.23352,121.50562,'上海中心大厦 上海之巅'),
('xtd','fun','Xintiandi','Stone-gate lanes, open late.',31.21916,121.47488,'上海新天地'),
('tianzifang','fun','Tianzifang','Craft lanes off Taikang Rd. Touristy, tight and busy.',31.20881,121.4689,'田子坊'),
('jingan','fun',"Jing'an Temple",'Gold temple between the malls. 07:30 to 17:00.',31.22352,121.44528,'静安寺'),
('longhua','fun','Longhua Temple','Old temple with the New Year bell. The bell needs a booking, the plaza outside does not.',31.17381,121.45191,'龙华寺'),
('westbund','fun','West Bund Dream Center','Riverside ice rink, markets and light show. Plan: Sat Jan 2, 18:30.',31.16739,121.4615,'西岸梦中心'),
('wukang','fun','Wukang Mansion','The wedge building. Plan: Sat Jan 2, 15:00, then walk Wukang and Anfu Rd.',31.20448,121.43833,'武康大楼'),
('wjc','brand','Wujiaochang','Mall cluster by Fudan: Hopson One, Wanda, Bailian. Closest big malls to the hotel. Plan: Sun Jan 3, 10:00.',31.31031,121.51727,'五角场'),
('harmaysh','skin','HARMAY Anfu Rd','Warehouse-style beauty store on the Anfu Rd shopping strip.',31.21338,121.44048,'HARMAY话梅 安福路'),
('xtdstyle','brand','Xintiandi Style','Chinese designer labels, 245 Madang Rd.',31.21652,121.47511,'新天地时尚购物中心'),
('jiajia','food','Jia Jia Tang Bao','Crab roe xiaolongbao, 90 Huanghe Rd. Plan: Fri Jan 1, 10:30. Some find it oily.',31.23458,121.47082,'佳家汤包 黄河路'),
('laolai','food','Lailai Xiaolong','Crab xiaolongbao, 504 Tianjin Rd, off Nanjing Rd.',31.23619,121.47731,'莱莱小笼 天津路'),
('yangs','food',"Yang's Shengjian",'小杨生煎, 299 Nanjing East Rd. Soupy pan-fried buns, by the metro.',31.23729,121.48461,'小杨生煎 南京东路'),
('dahuchun','food','Da Hu Chun','大壶春, old-school shengjian with little soup. 11 Sichuan South Rd, near the Bund.',31.23191,121.49048,'大壶春 四川南路'),
('laozx','food','Lao Zheng Xing','Classic Shanghainese, red-braised pork. Plan: Fri Jan 1, 19:00. Book ahead; service gets complaints.',31.23316,121.48007,'老正兴菜馆 福州路'),
('yuxingji','food','Yu Xing Ji','裕兴记, crab roe noodles, 151 Hubei Rd.',31.23311,121.48088,'裕兴记面馆 湖北路'),
('xiejia','food','Xie Jia Da Yuan','蟹家大院, crab noodles near the Bund, 59 Guangdong Rd.',31.23392,121.48995,'蟹家大院 广东路'),
('zhuangshi','food','Zhuangshi Longxing','Noodle shop, 441 Zhejiang Middle Rd.',31.23677,121.47748,'庄氏隆兴 浙江中路'),
('weixiang','food','Wei Xiang Zhai','味香斋, sesame noodles, 14 Yandang Rd. Addictive but heavy; pair with beef soup.',31.22072,121.46987,'味香斋 雁荡路'),
('longtang','food','Longtang Mianguan','弄堂面馆, pork liver and offal noodles, 665 Weihai Rd. Queue moves fast.',31.22644,121.45896,'弄堂面馆 威海路'),
('fuchun','food','Fu Chun Xiaolong','富春小笼, xiaolongbao, 650 Yuyuan Rd. 09:30 to 21:30.',31.22106,121.43656,'富春小笼 愚园路'),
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
('apoli','cafe','Apoli Itabakery','Harry Potter style bakery by Tianzifang. The Lemon8 favourite; there is a Wukang Rd one too.',31.20787,121.4695,'Apoli 泰康路'),
('marzo','cafe','13DE MARZO','Teddy bear drinks, 164 Zhenning Rd. No seats, always busy.',31.21816,121.43742,'13DE MARZO 镇宁路'),
('rac','cafe','RAC Coffee & Bar','322 Anfu Rd. Crepes and brunch courtyard.',31.21323,121.44009,'RAC 安福路322号'),
('bakerspice','cafe','Baker & Spice','195 Anfu Rd. Bakery with street seats.',31.21394,121.44372,'Baker & Spice 安福路'),
('volcan','cafe','Cafe del Volcan','80 Yongkang Rd, the small coffee street.',31.21092,121.45785,'Cafe del Volcan 永康路'),
('ops','cafe','O.P.S. Cafe','177 Taiyuan Rd. Tiny, creative signature drinks only.',31.20561,121.45535,'O.P.S. Cafe 太原路'),
('metal','cafe','Metal Hands','Specialty coffee near Huaihai Rd.',31.21787,121.46501,'铁手咖啡 Metal Hands'),
('seesaw','cafe','Seesaw Coffee','433 Yuyuan Rd, the courtyard original.',31.22237,121.44043,'Seesaw 愚园路433号'),
('mai','cafe','Mai Coffee','551 Beijing West Rd.',31.23346,121.46333,'Mai Coffee 北京西路551号'),
('pressfd','cafe','The Press, Fudan','300 Guonian Rd, beside campus.',31.2963,121.50493,'The Press 国年路300号'),
]
out=[]
for i,c,n,t,la,ln,q in P:
    a,b=wgs(la,ln);out.append([i,c,n,t,a,b,q])
if __name__=='__main__':
    for o in out:
        if o[0] in('shtower','captain','wukang','fudan','jingan'):print(o[0],o[4],o[5])
    json.dump(out,open('/home/claude/work/sh_pl.json','w'),ensure_ascii=False)
    print(len(out))
