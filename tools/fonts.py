# Motion fonts. Same trick as the YouTrip widget: a live timer's digits are swapped for picture frames, one a second.
import math,os,plistlib,uuid
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
os.chdir('/home/claude/widget');os.makedirs('fonts',exist_ok=True)
U=10;D="zero one two three four five six seven eight nine".split()
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def sweep():
    out=[]
    for f in range(12):
        s=set();a0=f*30
        for y in range(52):
            for x in range(52):
                dx,dy=x+.5-26,y+.5-26;r=math.hypot(dx,dy)
                if r<2.2 or r>23.6:continue
                t=(a0-math.degrees(math.atan2(dx,-dy)))%360
                if t<70 and (1-t/70)**1.2*16>BAY[y%4][x%4]+.5:s.add((x,y))
        out.append(s)
    return out
def pulse():
    out=[]
    for R,step in((13,1),(16,2),(19,2),(21.5,3)):
        s=set();n=int(R*7)
        for i in range(n):
            if step>1 and i%(step*2)>=step:continue
            a=i/n*2*math.pi;s.add((int(22+math.cos(a)*R),int(22+math.sin(a)*R)))
        out.append(s)
    return out
# Smooth set. Each font is one timer; timer k starts k/N of a second later, so N of them stacked give N frames a second.
# S00-S19 light the beam, slice by slice. E00-E19 lie on top in the colour of the disc and take the dots away again one after another, which makes the fading tail.
N=20;P=6
def smooth():
    J=N*P;on=[set() for _ in range(J)];off=[set() for _ in range(J)]
    for y in range(52):
        for x in range(52):
            dx,dy=x+.5-26,y+.5-26;r=math.hypot(dx,dy)
            if r<2.2 or r>23.6:continue
            j=int(math.degrees(math.atan2(dx,-dy))%360/360*J)%J;life=1-((BAY[y%4][x%4]+.5)/16)**(1/1.2);m=max(1,round(life*N));on[j].add((x,y))
            if m<N:off[(j+m)%J].add((x,y))
    return on,off
NP=8;PP=3
def ping():
    J=NP*PP;out=[set() for _ in range(J)]
    for y in range(44):
        for x in range(44):
            r=math.hypot(x+.5-22,y+.5-22);u=(r-10)/(21.8-10)
            if 0<=u<1 and (1-u)*6.5+1.2>BAY[y%4][x%4]+.5:out[int(u*(J-NP))].add((x,y))
    return out
ON,OFF=smooth();PG=ping()
FX={'Led':(4,4,[{(x,y) for x in range(4) for y in range(4)},set()])}
for k in range(N):FX[f'S{k:02d}']=(52,52,[ON[n*N+k] for n in range(P)]);FX[f'E{k:02d}']=(52,52,[OFF[n*N+k] for n in range(P)])
for k in range(NP):FX[f'P{k:02d}']=(44,44,[PG[n*NP+k] for n in range(PP)])
def glyph(c,w,h,g=0):
    pen=TTGlyphPen(None)
    for j in range(h):
        i=0
        while i<w:
            if (i,j) in c:
                k=i
                while k<w and (k,j) in c:k+=1
                a,b,t,u=i*U-g,k*U+g,(h-j)*U+g,(h-j-1)*U-g;pen.moveTo((a,u));pen.lineTo((a,t));pen.lineTo((b,t));pen.lineTo((b,u));pen.closePath();i=k
            else:i+=1
    return pen.glyph()
def font(fx,w,h,frames):
    n=len(frames);fr=[f"f{i:02d}" for i in range(n)];order=[".notdef","space","blank","colon"]+D+fr
    gl={g:TTGlyphPen(None).glyph() for g in order};adv={g:0 for g in order}
    for i,g in enumerate(fr):gl[g]=glyph(frames[i],w,h,.5 if fx[0]=='E' else 0);adv[g]=w*U-15 if w>8 else w*U-2
    fb=FontBuilder(1000,isTTF=True);fb.setupGlyphOrder(order);fb.setupCharacterMap({32:"space",58:"colon",**{48+i:d for i,d in enumerate(D)}});fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({g:(adv[g],getattr(gl[g],"xMin",0) if gl[g].numberOfContours else 0) for g in order})
    A=h*U;fb.setupHorizontalHeader(ascent=A,descent=0,lineGap=0);name="TripRadar"+fx
    fb.setupNameTable({"familyName":name,"styleName":"Regular","uniqueFontIdentifier":name+"-1","fullName":name,"psName":name,"version":"Version 1.0"})
    fb.setupOS2(sTypoAscender=A,sTypoDescender=0,sTypoLineGap=0,usWinAscent=A,usWinDescent=0,fsSelection=0x40);fb.setupPost(isFixedPitch=0)
    pairs="\n".join(f"  sub {D[t]} {D[o]} by {fr[(t*10+o)%n]};" for t in range(6) for o in range(10));d=" ".join(D)
    addOpenTypeFeaturesFromString(fb.font,f"""languagesystem DFLT dflt; languagesystem latn dflt;
@ALL=[{d} colon]; @DIG=[{d}];
lookup BL {{ sub @ALL by blank; }} BL;
lookup HIDE {{ sub @ALL' lookup BL @ALL @ALL; }} HIDE;
lookup PICK {{
{pairs}
}} PICK;
feature ccmp {{ lookup HIDE; lookup PICK; }} ccmp;""")
    p=f"fonts/{name}.ttf";fb.save(p);return p
paths=[font(k,*v) for k,v in FX.items()]+['/home/claude/seoul-trckr-2026/PressStart2P-Regular.ttf']
ns=uuid.UUID("0d9c1c0e-52f1-4b8e-9a63-7f6b1f4f2027")
pl={"PayloadType":"Configuration","PayloadVersion":1,"PayloadIdentifier":"widget.tripradar.motion","PayloadUUID":str(uuid.uuid5(ns,"p")).upper(),"PayloadDisplayName":"Trip radar motion","PayloadDescription":"Adds 50 tiny fonts and nothing else: the smooth radar sweep, the pulse, the blinking light and the pixel clock for the Trip Radar widget.","PayloadRemovalDisallowed":False,
"PayloadContent":[{"PayloadType":"com.apple.font","PayloadVersion":1,"PayloadIdentifier":"widget.tripradar.motion."+os.path.basename(p)[:-4],"PayloadUUID":str(uuid.uuid5(ns,p)).upper(),"PayloadDisplayName":os.path.basename(p)[:-4],"Name":os.path.basename(p),"Font":open(p,"rb").read()} for p in paths]}
plistlib.dump(pl,open("TripRadar-Motion.mobileconfig","wb"));print(len(paths),sum(os.path.getsize(p) for p in paths),os.path.getsize("TripRadar-Motion.mobileconfig"))
