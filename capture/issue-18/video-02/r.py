import cv2,numpy as np,pickle,sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
exec(open('cuts.py').read()); CUTS=[0, 14, 59, 106, 125, 137, 144, 161, 166, 181, 186, 197, 219, 231, 240, 266, 270, 282, 287, 305, 319, 346, 352, 369, 397, 406, 416, 515, 528, 542, 557, 584, 595, 611, 625, 640, 655, 670, 682, 697, 710, 721, 734, 751, 820, 827, 866, 901, 926, 941, 963, 980, 995, 1007, 1022, 1036, 1049, 1062, 1063, 1183]
T=pickle.load(open('track.pkl','rb')); out,CL,_=pickle.load(open('coarse.pkl','rb'))
W,H,TOP=1080,810,555; K=1080/768
c=cv2.VideoCapture('../san/ref-02.mp4'); REF=[]
while True:
    ok,im=c.read()
    if not ok: break
    REF.append(cv2.resize(im,(384,288),interpolation=cv2.INTER_AREA))
N=len(REF)
class Clip:
    def __init__(s,p): s.wm='ILaRpedBMKk-0041' in p; s.c=cv2.VideoCapture(p); s.n=int(s.c.get(7)); s.pos=0; s.buf={}
    def get(s,j):
        j=int(np.clip(j,0,s.n-1))
        if j in s.buf: return s.buf[j]
        if j<s.pos or j>s.pos+90: s.c.set(1,j); s.pos=j; s.buf={}
        while s.pos<=j:
            ok,im=s.c.read()
            if not ok: return s.buf[max(s.buf)]
            if s.wm:
                h,w=im.shape[:2]; y0,y1,x0,x1=int(h*.06),int(h*.18),int(w*.74),int(w*.93)
                roi=im[y0:y1,x0:x1]; g=cv2.cvtColor(roi,6)
                m=((cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((11,11),np.uint8))>28)).astype(np.uint8)
                im[y0:y1,x0:x1]=cv2.inpaint(roi,cv2.dilate(m,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
            s.buf[s.pos]=im; s.pos+=1
            for k in [k for k in s.buf if k<s.pos-8]: del s.buf[k]
        return s.buf[j]
_c={}
def clip(c):
    if c not in _c:
        if len(_c)>1: _c.clear()
        _c[c]=Clip(CL[c])
    return _c[c]
def params(k):
    a,b=CUTS[k],CUTS[k+1]
    if not T.get(k) or not T[k][3]: return None
    c,fl,sl,rows=T[k]; r=np.array(rows,float)
    good=r[r[:,2]>max(.6,np.median(r[:,2])-.1)]
    if len(good)<2: good=r
    idx=np.arange(a,b); k0=cv2.VideoCapture(CL[c]).get(5)/29.97
    w=np.median(good[:,3])
    X=[]
    for col in (4,5):
        v=good[:,col]/good[:,3]     # in ref-width units
        deg=1 if len(good)>3 else 0
        cf=np.polyfit(good[:,0],v,deg); X.append(np.polyval(cf,np.clip(idx,good[0,0],good[-1,0]))*w)
    if np.std(good[:,3])>3 and len(good)>5:
        cf=np.polyfit(good[:,0],good[:,3],1); WS=np.polyval(cf,np.clip(idx,good[0,0],good[-1,0]))
    else: WS=np.full(len(idx),w)
    X=[x*WS/w for x in X]
    s=np.polyfit(good[:,0],good[:,1],1)[0] if len(good)>2 else sl
    if not 0<=s<=2.5*k0 or np.median(r[:,2])<.75: s=k0*0.75 if not .2<=sl<=2.5*k0 else sl
    off=np.median(good[:,1]-s*good[:,0]); J=np.round(off+s*idx)
    return c,fl,J,X[0],X[1],WS
P={k:params(k) for k in range(len(CUTS)-1)}
# keep every shot inside one source shot, so no frame from a neighbouring scene slips in
def source_cuts(p):
    c=cv2.VideoCapture(p); prev=None; d=[]
    while True:
        ok,im=c.read()
        if not ok: break
        g=cv2.cvtColor(cv2.resize(im,(96,54)),6).astype(np.float32)
        d.append(0 if prev is None else float(np.abs(g-prev).mean())); prev=g
    d=np.array(d); return [i for i in range(1,len(d)) if d[i]>22 and d[i]>3*np.median(d[max(0,i-8):i+9])]
SC={}
for k,v in P.items():
    if v is None: continue
    c,fl,J,X,Y,WS=v
    if c not in SC: SC[c]=source_cuts(CL[c])
    mid=J[len(J)//2]
    lo=max([x for x in SC[c] if x<=mid],default=0); hi=min([x for x in SC[c] if x>mid],default=10**6)-1
    J2=np.clip(J,lo,hi)
    if np.abs(J2-J).max()<=6: P[k]=(c,fl,J2,X,Y,WS)     # only trim small spill-overs, not flashes mistaken for cuts
def warp(k,i,size):
    c,fl,J,X,Y,WS=P[k]; t=max(i-CUTS[k],0); im=clip(c).get(J[t])
    if fl: im=im[:,::-1]
    h,w=im.shape[:2]; q=size[0]/WS[t]; a=320/w*q
    M=np.float32([[a,0,-X[t]*q],[0,a,-Y[t]*q]])
    return cv2.warpAffine(im,M,size,flags=cv2.INTER_CUBIC if a>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
def reg(a):   # area free of watermarks
    return a[int(288*.05):int(288*.80),int(384*.16):int(384*.84)]
LUT={}
for k in P:
    if P[k] is None: continue
    a,b=CUTS[k],CUTS[k+1]; A=[];Bv=[]
    for x in (.2,.35,.5,.65,.8):
        i=a+int((b-a)*x)
        if REF[i].mean()<16: continue
        A.append(reg(warp(k,i,(384,288))).reshape(-1,3)); Bv.append(reg(REF[i]).reshape(-1,3))
    if not A: LUT[k]=None; continue
    A=np.vstack(A);Bv=np.vstack(Bv); qs=np.linspace(1,99,13); lut=np.zeros((256,1,3),np.uint8)
    for ch in range(3):
        x=np.percentile(A[:,ch],qs);y=np.percentile(Bv[:,ch],qs); xu,ix=np.unique(x,return_index=True); y=y[ix]
        v=np.interp(np.arange(256),np.r_[0,xu,255] if 0<xu[0] and xu[-1]<255 else xu, np.r_[y[0]*.5,y,y[-1]+(255-y[-1])*.6] if 0<xu[0] and xu[-1]<255 else y)
        v=np.maximum.accumulate(v); v=cv2.GaussianBlur(v.reshape(-1,1).astype(np.float32),(1,11),0).ravel()
        lut[:,0,ch]=np.clip(v,0,255)
    LUT[k]=lut
def K_(i): return max(k for k in range(len(CUTS)-1) if CUTS[k]<=i)
print('lut done',flush=True)
def shot(i): return max(k for k in range(len(CUTS)-1) if CUTS[k]<=i)
BLACK=(16,15,14)
DL=None

# start,end,clip,seconds,speed,zoom,cx,cy,saturation
SUB=[(527,542,4,13.6,.5,1.05,.5,.5,1),(542,557,4,10.8,.4,1.45,.5,.42,.55),(557,584,4,13.9,.4,1.15,.5,.5,1),
(625,640,4,14.2,.3,1.6,.5,.4,1),(655,670,3,23.0,.5,1.7,.52,.55,.6),(670,682,4,17.45,.4,1.1,.55,.5,1),(682,697,3,19.8,.6,1.2,.55,.5,.7),
(697,710,4,14.1,.4,1.45,.5,.42,.5),(721,734,4,18.6,.5,1.15,.45,.5,.4),(734,751,4,16.8,.3,1.1,.45,.5,.35),(751,775,4,12.2,.2,1.1,.45,.5,.25),
(775,797,3,22.4,.6,1.35,.5,.5,.3),(797,819,4,17.5,.35,1.4,.5,.45,.35),(819,827,3,23.4,.5,1.5,.5,.5,.3),
(827,866,3,12.75,.25,1.05,.5,.5,1),(866,901,4,15.3,.3,1.1,.55,.5,1),(901,926,4,15.4,.2,1.3,.55,.45,1),(926,941,4,16.75,.25,1.2,.5,.5,1),(941,963,4,17.25,.2,1.3,.45,.45,1),
(980,992,4,11.2,.3,1.15,.5,.45,.9),(963,980,3,19.6,.5,1.5,.55,.55,.7),(1007,1022,4,11.0,.4,1.5,.5,.45,.7),
(1022,1035,4,2.7,.5,1.0,.5,.5,.12),(1035,1048,4,3.1,.5,1.25,.5,.5,.12),(1048,1063,4,3.3,.3,2.0,.5,.42,.12)]
FPS={c:cv2.VideoCapture(CL[c]).get(5) for c in (3,4)}
def subframe(e,i,size):
    a,b,c,t,sp,z,cx,cy,sat=e; im=clip(c).get(int(t*FPS[c]+(i-a)*sp*FPS[c]/29.97)); h,w=im.shape[:2]
    ch=h*.66/z; cw=ch*size[0]/size[1]; z2=1+.004*(i-a); cw/=z2; ch/=z2
    M=np.float32([[size[0]/cw,0,-(w*cx-cw/2)*size[0]/cw],[0,size[1]/ch,-(h*cy-ch/2)*size[1]/ch]])
    return cv2.warpAffine(im,M,size,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def qlut(A,Bv,mix):
    qs=np.linspace(1,99,11); lut=np.zeros((256,1,3),np.uint8)
    for ch in range(3):
        x=np.percentile(A[:,ch],qs); y=np.percentile(Bv[:,ch],qs); xu,ix=np.unique(x,return_index=True); y=y[ix]
        v=np.interp(np.arange(256),np.r_[0,xu,255],np.r_[0,y,255]); v=np.maximum.accumulate(v)
        lut[:,0,ch]=np.clip(v*mix+np.arange(256)*(1-mix),0,255)
    return lut
SL={}
for e in SUB:
    a,b=e[0],e[1]; A=[]; Bv=[]
    for x in (.2,.5,.8):
        i=a+int((b-a)*x); A.append(subframe(e,i,(384,288)).reshape(-1,3)); Bv.append(reg(REF[i]).reshape(-1,3))
    SL[a]=qlut(np.vstack(A),np.vstack(Bv),.22 if a>=1022 else (.35 if a in (527,697) else .6))
def subpic(e,i):
    pic=subframe(e,i,(W,H))
    pic=cv2.LUT(pic,SL[e[0]])
    if e[8]<1:
        g=cv2.cvtColor(cv2.cvtColor(pic,6),8); pic=cv2.addWeighted(pic,e[8],g,1-e[8],0)
    cm=reg(cv2.cvtColor(cv2.resize(pic,(384,288)),6)).mean(); rm=reg(cv2.cvtColor(REF[i],6)).mean()
    if rm>cm+4: al=min((rm-cm)/max(236-cm,1),(0 if e[0]>=1022 else .28)); pic=cv2.addWeighted(pic,1-al,np.full_like(pic,238),al,0)
    elif rm<cm-4: pic=cv2.convertScaleAbs(pic,alpha=float(rm/max(cm,1)))
    if e[0] in (527,697,827,1022,1035,1048):   # remove haze: deepen the blacks
        lo=float(np.percentile(pic,2))
        if lo>14: pic=np.clip((pic.astype(np.float32)-lo)*((250-14)/(250-lo))+14,0,255).astype(np.uint8)
        if e[0]>=1022: pic=cv2.LUT(pic,np.uint8(255*(np.arange(256)/255)**0.8))
    return pic
def picture(i):
    k=shot(i); ref=REF[i]; rg=reg(cv2.cvtColor(ref,6)).astype(np.float32)
    sub=next((e for e in SUB if e[0]<=i<e[1]),None)
    if rg.mean()<15 and (416<=i<515 or rg.mean()<6): return np.full((H,W,3),BLACK,np.uint8)
    if sub: pic=subpic(sub,i)
    elif 266<=i<305:
        im=clip(3).get(i-17); q=W/172; a=320/im.shape[1]*q
        M=np.float32([[a,0,-74*q],[0,a,-25*q]])
        pic=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        global DL
        if DL is None:
            im0=clip(3).get(283-17); p0=cv2.warpAffine(im0,M,(384*1,288),flags=cv2.INTER_AREA) if False else cv2.resize(cv2.warpAffine(im0,M,(W,H)),(384,288))
            DL=qlut(reg(p0).reshape(-1,3),reg(REF[283]).reshape(-1,3),.9)
        pic=cv2.LUT(pic,DL)
    elif P[k] is None or LUT[k] is None: return np.full((H,W,3),BLACK,np.uint8)
    else: pic=cv2.LUT(warp(k,min(i,215) if CUTS[k] in (197,) else i,(W,H)),LUT[k])
    small=cv2.resize(pic,(384,288),interpolation=cv2.INTER_AREA); g=reg(cv2.cvtColor(small,6)).astype(np.float32)
    # flashes and dips
    cm,rm=g.mean(),rg.mean()
    if sub is None:
        if rm>cm+4:
            al=min((rm-cm)/max(236-cm,1),.97); pic=cv2.addWeighted(pic,1-al,np.full_like(pic,238),al,0)
        elif rm<cm-4: pic=cv2.convertScaleAbs(pic,alpha=float(rm/max(cm,1)))
    # soften where the reference is blurred
    small=cv2.resize(pic,(384,288),interpolation=cv2.INTER_AREA)
    s1=cv2.Laplacian(reg(cv2.cvtColor(small,6)),cv2.CV_32F).std(); s0=cv2.Laplacian(rg.astype(np.uint8),cv2.CV_32F).std()
    if sub is None and s1>s0*1.5 and s1>4:
        sg=min((s1/max(s0,1)-1)*3.0,14); pic=cv2.GaussianBlur(pic,(0,0),sg)
    # soft bloom on highlights
    hi=cv2.resize(pic,(270,202)).astype(np.float32); hi=np.clip(hi-170,0,None)
    hi=cv2.resize(cv2.GaussianBlur(hi,(0,0),7),(W,H))*(0 if i>=1022 else 1)
    pic=np.clip(pic+hi*.55,0,255).astype(np.uint8)
    # rounded window
    if 590<=i<1063 and ref[30:250,0:7].mean()<26 and ref[30:250,-7:].mean()<26:
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle([int(26*K),int(19*K),int(743*K),int(555*K)],radius=38,fill=255)
        m=np.array(m.filter(ImageFilter.GaussianBlur(2.5)),np.float32)[...,None]/255
        pic=(pic*m+np.array(BLACK,np.float32)*(1-m)).astype(np.uint8)
    return pic
F=ImageFont.truetype('../v1/mont.ttf',29); FH=ImageFont.truetype('../v1/mont.ttf',40)
CAP=[(22,50,'I SWEAR'),(50,56,'YOU'),(56,60,'YOU WILL'),(60,68,'YOU WILL BEG'),(68,76,'YOU WILL BEG FOR'),(76,86,'YOU WILL BEG FOR|HELL'),(86,96,'LONG'),(96,108,'LONG BEFORE'),(108,118,'LONG BEFORE I'),(118,126,'LONG BEFORE I GRANT'),(126,146,'LONG BEFORE I GRANT IT!')]
def capimg(s):
    main,_,big=s.partition('|'); sp=2
    wm=sum(F.getlength(ch)+sp for ch in main); wb=FH.getlength(big)+14 if big else 0
    im=Image.new('RGBA',(int(wm+wb)+50,90)); sh=Image.new('RGBA',im.size)
    for layer,col in ((sh,None),(im,1)):
        d=ImageDraw.Draw(layer); x=25
        for ch in main:
            d.text((x,30),ch,font=F,fill=(246,206,170,255) if col else (0,0,0,230),stroke_width=1 if col else 4,stroke_fill=(150,80,60,255) if col else (0,0,0,230)); x+=F.getlength(ch)+sp
        if big:
            t=Image.new('RGBA',(int(wb)+30,80)); ImageDraw.Draw(t).text((14,16),big,font=FH,fill=(232,150,120,255) if col else (0,0,0,230),stroke_width=1 if col else 4,stroke_fill=(120,50,40,255) if col else (0,0,0,230))
            t=t.transform(t.size,Image.AFFINE,(1,.22,-9,0,1,0)); layer.alpha_composite(t,(int(x)-4,10))
    sh=sh.filter(ImageFilter.GaussianBlur(5)); sh.alpha_composite(im); return sh
def paste(cv,im,cx,cy,al=1.0):
    a=np.array(im).astype(np.float32);h,w=a.shape[:2];x=int(cx-w/2);y=int(cy-h/2)
    x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,cv.shape[1]),min(y+h,cv.shape[0]);a=a[y0-y:y1-y,x0-x:x1-x];m=a[...,3:]/255*al
    cv[y0:y1,x0:x1]=(cv[y0:y1,x0:x1]*(1-m)+a[...,2::-1]*m).astype(np.uint8)
def slashes(pic,i):
    for gx,gy in ((40,150),(225,58),(285,52)):
        for r in range(3):
            for q in range(3):
                x=int((gx+q*15-r*5)*K); y=int((gy+r*22)*K)
                cv2.line(pic,(x,y+17),(x+6,y),(240,240,240),3,cv2.LINE_AA)
SER='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def endcard(i):
    t=i-1063; pic=np.full((H,W,3),BLACK,np.uint8)
    f=ImageFont.truetype(SER,92); name='VICTOR'; widths=[f.getlength(c)+10 for c in name]; x=W/2-sum(widths)/2
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); order=[2,3,1,4,0,5]
    for n,ch in enumerate(name):
        st=10+order[n]*5
        if t>=st:
            off=max(0,14-(t-st))*(6 if n%2 else -6)
            d.text((x+off,H/2-58),ch,font=f,fill=(70,190,90,min(255,60+(t-st)*25)))
        x+=widths[n]
    a=np.array(im).astype(np.float32); al=a[...,3:]/255; al[::4]*=.55
    col=a[...,2::-1]; glow=cv2.GaussianBlur(col*al,(0,0),14)
    out_=pic*(1-al)+col*al+glow*.8
    fade=min(1,max(0,(1183-i)/14))
    pic=np.clip(out_*fade+np.array(BLACK)*(1-fade),0,255).astype(np.uint8)
    if t<9:
        al_=1-t/9; green=np.zeros_like(pic); green[:]=(62,108,49)
        pic=cv2.addWeighted(pic,1-al_,green,al_,0)
    return pic
def build(i):
    if i>=1063: pic=endcard(i)
    else:
        pic=picture(i)
        if 768<=i<806 and (i//3)%4!=3: slashes(pic,i)
        for a,b,s in CAP:
            if a<=i<b:
                im=capimg(s)
                if i in (48,49,84,85): im=im.resize((int(im.width*.8),int(im.height*1.6))).transform((int(im.width*.8),int(im.height*1.6)),Image.AFFINE,(1,.35,-15,.06,1,-4))
                paste(pic,im,W/2,310*K,.95)
    cv=np.zeros((1920,1080,3),np.uint8); cv[TOP:TOP+H]=pic
    return cv
if len(sys.argv)>1:
    ids=list(map(int,sys.argv[2:])); Tl=[]
    for i in ids:
        a=cv2.resize(REF[i],(256,192)); b=cv2.resize(build(i)[TOP:TOP+H],(256,192))
        cv2.putText(a,str(i),(3,16),0,.55,(0,255,255),1); Tl.append(np.vstack([a,b,np.full((8,256,3),(0,0,180),np.uint8)]))
    while len(Tl)%6: Tl.append(np.zeros_like(Tl[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(Tl[k:k+6]) for k in range(0,len(Tl),6)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30000/1001','-i','-','-i','../san/ref-02.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-02.mp4'],stdin=subprocess.PIPE)
    for i in range(1183): p.stdin.write(build(i).tobytes())
    p.stdin.close(); p.wait(); print('done',p.returncode)
