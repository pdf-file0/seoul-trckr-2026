import json,re,math,sys,os
src=open('/home/claude/work/build_map.py').read()
D='/home/claude/osm/'
# ---- streets file: same builder, Shanghai inputs
s=src.replace("B=dict(s=37.46,n=37.66,w=126.80,e=127.16)","B=dict(s=31.14,n=31.36,w=121.33,e=121.62)").replace("math.radians(37.55)","math.radians(31.23)")
s=s.replace("for f in('major','tert','small'):","for f in('sh_major','sh_tert','sh_small'):").replace("L('water')","L('sh_waterw')").replace("L('parkr')","L('sh_rel')").replace("L('park')","L('sh_parkw')").replace("L('peaks')","[]").replace("L('uni')","L('sh_univ')")
s=s.replace("/home/claude/seoul-trckr-2026/map.json","/home/claude/seoul-trckr-2026/map-sh.json").replace("TOL={0:9,1:7,2:7,3:6,4:4}","TOL={0:10,1:8,2:8,3:7,4:4}")
s=s.replace("if inb(p) and plen(p)>300","if inb(p) and plen(p)>500")
def J(f):
    try:return json.load(open(D+f+'.json'))['elements']
    except Exception:return []
def W(f,e):json.dump({'elements':e},open(D+f+'.json','w'))
_u={e['id']:e for f in('sh_small0','sh_small1','sh_small2') for e in J(f)};W('sh_small',list(_u.values()));print('small',len(_u))
W('sh_waterw',[e for e in J('sh_water')])
W('sh_rel',J('sh_waterr')+J('sh_parkr'))
W('sh_parkw',[e for e in J('sh_park') if e['tags'].get('leisure')=='park'])
W('sh_univ',[e for e in J('sh_park') if e['tags'].get('amenity')=='university'])
exec(s)
# ---- districts
KX=111320*math.cos(math.radians(31.23));KY=110574
def enc4(p):
    out=[];pa=pb=0
    for a,b in p:
        x=round((b-126)*1e4);y=round((a-37)*1e4)
        if out and x==pa and y==pb:continue
        out+=[x-pa,y-pb];pa,pb=x,y
    return out
gu=[]
for e in J('sh_dist'):
    t=e['tags'];n=t.get('name:en','').replace('\u2019',"'").replace(' District','');k=t.get('name','')
    if not n:continue
    rs=[r for r in rings(e) if len(r)>8 and r[0]==r[-1] and any(31.0<a<31.45 and 121.2<b<121.95 for a,b in r)]
    if not rs:continue
    rs.sort(key=relabs,reverse=True);R=rs[0]
    if not any(31.0<a<31.45 and 121.2<b<121.95 for a,b in R):continue
    c=[sum(b for a,b in R)/len(R),sum(a for a,b in R)/len(R)]
    gu.append({'n':n,'k':k,'c':[round(c[0],4),round(c[1],4)],'p':[[enc4(dp(r,70))] for r in rs if relabs(r)>2e5]})
print([(g['n'],g['k'],g['c']) for g in gu],len(json.dumps(gu)))
# ---- metro stations with their lines
st={};
M=J('sh_metro');nodes={e['id']:e for e in M if e['type']=='node'};ln={}
for e in M:
    if e['type']!='relation':continue
    ref=e['tags'].get('ref','');ref=re.sub(r'\D','',ref) or ref
    for m in e['members']:
        if m['type']=='node' and m['ref'] in nodes:
            nm=nodes[m['ref']]['tags'].get('name')
            if nm:ln.setdefault(nm.replace('站',''),set()).add(ref)
for e in J('sh_stn'):
    t=e['tags'];n=(t.get('name:en') or t.get('name')).replace('\u2019',"'");k=t.get('name','').replace('站','')
    n=n.replace('Site of the First CPC National Congress·','')
    if not n.isascii():continue
    q=st.setdefault(n.replace(' Station',''),[[],[],k]);q[0].append(e['lat']);q[1].append(e['lon'])
ML=json.load(open('/home/claude/work/metro.json'))['sh'];ML.sort(key=lambda l:int(l[0].split()[1]))
fix={'National Exhibiation and Convention Center':'National Exhibition Center','Pudong Airport Terminal 1&2':'Pudong Airport T1 T2'}
acc={}
for l in ML:
    for x in l[2]:
        x[0]=fix.get(x[0],x[0]);q=acc.setdefault(x[0],[[],[],[]]);q[0].append(x[1]);q[1].append(x[2]);k='L'+l[0].split()[1]
        if k not in q[2]:q[2].append(k)
stn=[[n,round(sum(a)/len(a),5),round(sum(b)/len(b),5),' '.join(c)] for n,(a,b,c) in sorted(acc.items())]
far=[(n,max(a)-min(a),max(b)-min(b)) for n,(a,b,c) in acc.items() if max(a)-min(a)>.006 or max(b)-min(b)>.006];print('spread',far)
metro=[[l[0],l[1],[x[0] for x in l[2]]] for l in ML]
print(len(stn),[x for x in stn if "People" in x[0] or 'Nanjing' in x[0] or 'Airport' in x[0]])
pl=json.load(open('/home/claude/work/sh_pl.json'))
fd=[p for p in pl if p[0]=='fudan'][0]
pl.insert(0,['home','stay','baseLITE Huangxing','baseLITE serviced apartment, No. 3, Lane 625, Yingkou Rd, Yangpu. For drivers: 杨浦区营口路625弄3号. Check-in from 14:00. Tel +86 21 6567 8686. Huangxing Park Stn (Line 8) is about 300 m away.',31.29519,121.52991,'佰舍服务式公寓 营口路625弄3号'])
hoods=[['THE BUND',31.2385,121.4865,'East Nanjing Road'],["PEOPLE'S SQUARE",31.2310,121.4690,"People's Square"],['LUJIAZUI',31.2385,121.4985,'Lujiazui'],['XINTIANDI',31.2210,121.4705,'Xintiandi'],["JING'AN",31.2262,121.4425,"Jing'an Temple"],['FRENCH CONCESSION',31.2135,121.4530,'South Shaanxi Road'],['WUKANG / ANFU',31.2110,121.4360,'Jiao Tong University'],['OLD TOWN',31.2275,121.4850,'Yuyuan Garden'],['FUDAN',31.3000,121.4960,'Jiangwan Stadium'],['WUJIAOCHANG',31.3045,121.5125,'Wujiaochang'],['HUANGXING PARK',31.2965,121.5270,'Huangxing Park'],['NORTH BUND',31.2535,121.4960,'International Cruise Terminal'],['WEST BUND',31.1750,121.4590,'Longhua'],['XUJIAHUI',31.1960,121.4330,'Xujiahui'],['PUDONG AIRPORT',31.1500,121.8050,'Pudong Airport T1 T2']]
names={x[0] for x in stn}
for h in hoods:
    if h[3] not in names:print('no station',h[3],[n for n in names if h[3].split()[0] in n][:5]);h[3]=''
regions=[['SHANGHAI',31.23,121.45],['PUDONG',31.21,121.57],['HUANGPU RIVER',31.265,121.535],['YANGTZE',31.40,121.55],['EAST SEA',31.2,121.93]]
lm=[['Oriental Pearl',31.23976,121.49535,'twr',.02],['Shanghai Tower',31.23554,121.50119,'sky',.02],['World Financial Center',31.23469,121.50282,'sky',.09],['Jin Mao Tower',31.23712,121.50146,'sky',.12],['Customs House',31.23770,121.48560,'hall',.12],['Peace Hotel',31.24140,121.48520,'hall',.12],['Waibaidu Bridge',31.24560,121.48570,'brg',.09]]
want={'Oriental Pearl Tower':0,'Oriental Pearl TV Tower':0,'Shanghai Tower':1,'Shanghai World Financial Center':2,'Jin Mao Tower':3,'Customs House':4,'Peace Hotel':5,'Waibaidu Bridge':6,'Garden Bridge':6}
extra={'Shanghai Museum':('hall',.07),'Shanghai Exhibition Centre':('hall',.08),'Shanghai Exhibition Center':('hall',.08),'China Art Museum':('pal',.05),'Shanghai Railway Station':('stn',.05),'1933 Laochangfang':('hall',.12),'City God Temple':('pal',.12),'Jade Buddha Temple':('pal',.09),'Nanpu Bridge':('brg',.04),'Yangpu Bridge':('brg',.04),'Lupu Bridge':('brg',.05),'Fuxing Park':('hill',.1),'Lu Xun Park':('hill',.08),'Century Park':('hill',.05),'Shanghai Stadium':('dome',.06),'Jiangwan Stadium':('dome',.08),'Hongkou Football Stadium':('dome',.08),'Tank Shanghai':('dome',.1),'Xujiahui Cathedral':('chur',.1),'St. Ignatius Cathedral':('chur',.1),'Longhua Pagoda':('pal',.12),'Shanghai Natural History Museum':('hall',.1),'Shanghai Library':('hall',.12)}
seen=set()
for e in sorted(J('sh_lm'),key=lambda e:{'relation':0,'way':1,'node':2}[e['type']]):
    t=e['tags'];n=t.get('name:en')
    if t.get('highway') and 'Bridge' not in n or t.get('railway') in('stop','subway_entrance') or t.get('public_transport')=='stop_position' or t.get('type')=='route':continue
    if t.get('station')=='subway':continue
    c=e.get('center',e)
    if n in want and n not in seen:lm[want[n]][1:3]=[round(c['lat'],5),round(c['lon'],5)];seen.add(n)
    elif n in extra and n not in seen:
        seen.add(n);nn={'St. Ignatius Cathedral':'Xujiahui Cathedral','Shanghai Exhibition Center':'Exhibition Center','Shanghai Exhibition Centre':'Exhibition Center'}.get(n,n)
        if nn in [x[0] for x in lm]:continue
        lm.append([nn,round(c['lat'],5),round(c['lon'],5),*extra[n]])
print(len(lm),[x[0] for x in lm])
plan=[['2026-12-31 18:55','2026-12-31 19:45','pvg','Land at T2, immigration, bags. Then walk to P2 Car Park B2, zone N7'],
['2026-12-31 20:55','2026-12-31 21:20','home','Check in, drop bags, quick bite nearby. Out again by 21:20'],
['2026-12-31 22:15','2027-01-01 00:10','skydome','Countdown: Skyline Dome (ticket not booked) or walk the Bund. Leave by 00:10 for the last metro'],
['2027-01-01 00:52','2027-01-01 01:30','home','Hotel'],
['2027-01-01 12:30', '2027-01-01 13:20', 'pearlcafe', 'Brunch at the Oriental Pearl cafe. Leave the hotel by 11:35'],
['2027-01-01 13:30', '2027-01-01 15:45', 'sbm', 'Super Brand Mall, then IFC. Duoyun Books at 15:00 if you get a slot'],
['2027-01-01 16:00', '2027-01-01 17:20', 'shtower', 'Shanghai Tower deck for sunset'],
['2027-01-01 17:55', '2027-01-01 18:50', 'xtd', 'Xintiandi lanes and gelato (Dip in or Doiceful)'],
['2027-01-01 19:20', '2027-01-01 20:25', 'dexing', 'Dinner at De Xing Guan. Arrive by 19:30'],
['2027-01-01 21:15', '2027-01-01 23:30', 'home', 'DIY facials and white elephant'],
['2027-01-02 13:00', '2027-01-02 17:35', 'harmaysh', 'Anfu Rd and Wukang Rd: brunch, shops, gelato'],
['2027-01-02 18:15', '2027-01-02 19:05', 'fuchun', 'Crab roe dumplings at Fu Chun'],
['2027-01-02 19:40', '2027-01-02 20:50', 'westbund', 'Open slot: West Bund market, or drinks near Anfu Rd'],
['2027-01-02 21:30', '2027-01-02 23:00', 'zen', 'Massage at Zen (book ahead)'],
['2027-01-02 23:50', '2027-01-03 00:30', 'home', 'Hotel'],
['2027-01-03 10:00', '2027-01-03 11:20', 'daxue', 'Cafes on Daxue Rd, by Fudan'],
['2027-01-03 11:40', '2027-01-03 12:20', 'home', 'Pack, check out, DiDi at 12:20'],
['2027-01-03 13:30','2027-01-03 15:50','pvg','CZ6524 15:50 to Dalian, then CZ675 19:30 to Incheon']]
j=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
rows=lambda a:'[\n'+',\n'.join(j(x) for x in a)+'\n]'
open('/home/claude/seoul-trckr-2026/shanghai.js','w').write('''/* Shanghai data for the map and the widget. Coordinates are plain GPS (WGS-84). Numbers copied from Google Maps or Amap in China are shifted by about 500 m: convert them first. Times are Shanghai time. */
const SHD={
/* [id, category, name, note, lat, lng, Chinese search words] */
pl:'''+rows(pl)+''',
/* [from, to, place id, what] */
plan:'''+rows(plan)+''',
/* [name, lat, lng, sprite, smallest zoom] */
lmk:'''+rows(lm)+''',
hoods:'''+rows(hoods)+''',
/* [station, shut from, open again] Countdown night. Based on last year's notice (East Nanjing Rd shut from 20:00). */
closed:[["East Nanjing Road",Date.UTC(2026,11,31,12,0),Date.UTC(2026,11,31,17,0)]],
regions:'''+j(regions)+''',
/* [station, lat, lng, lines] */
stn:'''+rows(stn)+''',
/* metro lines in stop order: [line, colour, stations] */
metro:'''+rows(metro)+''',
gu:'''+rows(gu)+'''
};
''')
print(os.path.getsize('/home/claude/seoul-trckr-2026/shanghai.js'))
