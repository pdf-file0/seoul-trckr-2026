# Makes the widget's files from the app itself: map tiles (w/kr, w/sh), art + pixel text (w/art.json), motion fonts.
import json,http.server,threading,functools,os,shutil,math,base64
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D='/home/claude/seoul-trckr-2026/';O=D+'w/'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
h=http.server.ThreadingHTTPServer(('127.0.0.1',8126),functools.partial(Q,directory=D));threading.Thread(target=h.serve_forever,daemon=True).start()
JS='''(()=>{const N=192,out={};lw=N;lh=N;base.width=N;base.height=N;PS=2;cam.s=.2;setTurn(0);ST.z=null;
 const B=[proj(BB.n,BB.w),proj(BB.s,BB.e)];const x0=Math.floor(B[0][0]/1920),x1=Math.floor(B[1][0]/1920),y0=Math.floor(B[0][1]/1920),y1=Math.floor(B[1][1]/1920);
 const lab={};const put=(k,n,x,y,e)=>{const t=Math.floor(x/1920)+'_'+Math.floor(y/1920);(lab[t]=lab[t]||[]).push([k,n,Math.round(x),Math.round(y),e||0])};
 for(const [cls,rows] of Object.entries({0:MAPD.r0,1:MAPD.r1,2:MAPD.r2,3:MAPD.r3,4:MAPD.r4})){const best={};for(const o of rows){if(!o.n)continue;for(const {p} of o.f)for(let i=2;i<p.length;i+=2){const x=(p[i]+p[i-2])/2,y=(p[i+1]+p[i-1])/2,L=Math.hypot(p[i]-p[i-2],p[i+1]-p[i-1]);const hx=Math.floor(x/960),hy=Math.floor(y/960),k=hx+','+hy+','+o.n,d=Math.hypot(x/960-hx-.5,y/960-hy-.5)-L/2000;if(!(k in best)||d<best[k][0])best[k]=[d,x,y,o.n]}}for(const b of Object.values(best))put('r'+cls,b[3],b[1],b[2])}
 for(const o of MAPD.p)if(o.n&&o.b[2]-o.b[0]>300)put('p',o.n,(o.b[0]+o.b[2])/2,(o.b[1]+o.b[3])/2,Math.round(o.b[2]-o.b[0]));
 for(const o of MAPD.u)if(o.n&&o.b[2]-o.b[0]>250)put('u',o.n,(o.b[0]+o.b[2])/2,(o.b[1]+o.b[3])/2,Math.round(o.b[2]-o.b[0]));
 for(const s of STN){const q=proj(s[1],s[2]);put('s',s[0],q[0],q[1],s[3]||0)}
 for(const l of LMK)put('l',l.n,l.x,l.y,l.k);
 let bad=0;for(let ty=y0;ty<=y1;ty++)for(let tx=x0;tx<=x1;tx++){cam.x=(tx+.5)*1920;cam.y=(ty+.5)*1920;renderBase();const D=bctx.getImageData(0,0,N,N).data;let s='',pi=-1,c=0;
  for(let i=0;i<N*N;i++){const o=i*4,k=qIdx(D[o],D[o+1],D[o+2]);if(k===pi)c++;else{if(c)s+=String.fromCharCode(97+pi)+(c>1?c:'');pi=k;c=1}}s+=String.fromCharCode(97+pi)+(c>1?c:'');
  out[tx+'_'+ty]=s+'\\n'+JSON.stringify(lab[tx+'_'+ty]||[])}
 return {out,pal:PALL,range:[x0,y0,x1,y1],lat0:LAT0,lng0:LNG0,kx:KX,ky:KY,art:{ICON,LSP,LCOL,CAT,AVS,AVP,AVPOOL,AVCAT}}})()'''
meta={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for city,bb in {'kr':'{w:126.86,e:127.13,s:37.47,n:37.64}','sh':'{w:121.38,e:121.57,s:31.16,n:31.35}'}.items():
        c=b.new_context(viewport={'width':393,'height':759});pg=c.new_page();pg.add_init_script(f"sessionStorage.setItem('sttrk.city','{city}')")
        pg.goto('http://127.0.0.1:8126/index.html');pg.wait_for_function('MAPD!==null');pg.wait_for_timeout(500)
        r=pg.evaluate(JS.replace('BB.',f'({bb}).'));d=O+city;shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
        for k,v in r['out'].items():open(f'{d}/{k}.txt','w').write(v)
        meta[city]={k:r[k] for k in('range','lat0','lng0','kx','ky')};meta['pal']=r['pal'];art=r['art']
        print(city,r['range'],len(r['out']),sum(len(v) for v in r['out'].values())//1024,'KB')
    b.close()
# pixel text at phone resolution (3 dots a point), each glyph as runs: y,x,len
CH=''.join(map(chr,range(32,127)))+'·…°₩é—×©'
def font(f,px):
    F=ImageFont.truetype(D+f,px);out={}
    for ch in CH:
        w=round(F.getlength(ch));im=Image.new('1',(w+12,px+16));dr=ImageDraw.Draw(im);dr.fontmode='1';dr.text((0,4),ch,font=F,fill=1);a=im.load();runs=[]
        for y in range(im.height):
            x=0
            while x<im.width:
                if a[x,y]:
                    k=x
                    while x<im.width and a[x,y]:x+=1
                    runs+=[y,k,x-k]
                else:x+=1
        out[ch]=[w]+runs
    return out
art['FT']={'v15':font('VT323-Regular.ttf',45),'v17':font('VT323-Regular.ttf',51),'v20':font('VT323-Regular.ttf',60),'p6':font('PressStart2P-Regular.ttf',18),'p8':font('PressStart2P-Regular.ttf',24)}
json.dump({'meta':meta,**art},open(O+'art.json','w'),ensure_ascii=False,separators=(',',':'))
print('art',os.path.getsize(O+'art.json')//1024,'KB')
