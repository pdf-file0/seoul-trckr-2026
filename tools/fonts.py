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
FX={'Sweep':(52,52,sweep()),'Pulse':(44,44,pulse()),'Led':(4,4,[{(x,y) for x in range(4) for y in range(4)},set()])}
def glyph(c,w,h):
    pen=TTGlyphPen(None)
    for j in range(h):
        i=0
        while i<w:
            if (i,j) in c:
                k=i
                while k<w and (k,j) in c:k+=1
                a,b,t,u=i*U,k*U,(h-j)*U,(h-j-1)*U;pen.moveTo((a,u));pen.lineTo((a,t));pen.lineTo((b,t));pen.lineTo((b,u));pen.closePath();i=k
            else:i+=1
    return pen.glyph()
def font(fx,w,h,frames):
    n=len(frames);fr=[f"f{i:02d}" for i in range(n)];order=[".notdef","space","blank","colon"]+D+fr
    gl={g:TTGlyphPen(None).glyph() for g in order};adv={g:0 for g in order}
    for i,g in enumerate(fr):gl[g]=glyph(frames[i],w,h);adv[g]=w*U-15 if w>8 else w*U-2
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
pl={"PayloadType":"Configuration","PayloadVersion":1,"PayloadIdentifier":"widget.tripradar.motion","PayloadUUID":str(uuid.uuid5(ns,"p")).upper(),"PayloadDisplayName":"Trip radar motion","PayloadDescription":"Adds 4 fonts and nothing else: the radar sweep, the pulse, the blinking light and the pixel clock for the Trip Radar widget.","PayloadRemovalDisallowed":False,
"PayloadContent":[{"PayloadType":"com.apple.font","PayloadVersion":1,"PayloadIdentifier":"widget.tripradar.motion."+os.path.basename(p)[:-4],"PayloadUUID":str(uuid.uuid5(ns,p)).upper(),"PayloadDisplayName":os.path.basename(p)[:-4],"Name":os.path.basename(p),"Font":open(p,"rb").read()} for p in paths]}
plistlib.dump(pl,open("TripRadar-Motion.mobileconfig","wb"));print([(p,os.path.getsize(p)) for p in paths],os.path.getsize("TripRadar-Motion.mobileconfig"))
