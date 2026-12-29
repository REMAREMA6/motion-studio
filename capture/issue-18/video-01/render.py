import cv2,numpy as np,glob,pickle,sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
out,P,B=pickle.load(open('track.pkl','rb'))
B[13]=456
P[6]=P[2]
K=1.875;W,H=1080,960
class Clip:
    def __init__(s,p):
        s.c=cv2.VideoCapture(p);s.n=int(s.c.get(7));s.pos=0;s.buf={};s.p=p
    def __len__(s): return s.n
    def __getitem__(s,j):
        if j in s.buf: return s.buf[j]
        if j<s.pos or j>s.pos+60: s.c.set(1,j);s.pos=j
        while s.pos<=j:
            ok,im=s.c.read()
            if not ok: return s.buf[max(s.buf)]
            s.buf[s.pos]=im;s.pos+=1
            while len(s.buf)>12: del s.buf[min(s.buf,key=lambda k:abs(k-j)*-1)]
        return s.buf[j]
def load(p,full):
    c=cv2.VideoCapture(p);fps=c.get(5)
    if 'ref-01' in p:
        L=[]
        while True:
            ok,im=c.read()
            if not ok: break
            L.append(im)
        return L,fps
    return Clip(p),fps
ref,_=load('../san/ref-01.mp4',1);ref=[r[256:768] for r in ref]
cache={}
def src(n):
    if P[n] not in cache:
        if len(cache)>2: cache.clear()
        cache[P[n]]=load(P[n],1)
    return cache[P[n]]
def fit22():
    L,_=src(22);g=cv2.cvtColor(ref[568],cv2.COLOR_BGR2GRAY)
    t=cv2.resize(g,(144,128),interpolation=cv2.INTER_AREA)[2:108,2:142];best=(-2,)
    for j in range(80,111,3):
        im=cv2.cvtColor(cv2.resize(L[j],(640,360)),cv2.COLOR_BGR2GRAY)
        for q in np.arange(1.9,3.0,0.04):
            r=cv2.resize(im,None,fx=q/4,fy=q/4,interpolation=cv2.INTER_AREA)
            _,v,_,l=cv2.minMaxLoc(cv2.matchTemplate(r,t,cv2.TM_CCOEFF_NORMED))
            if v>best[0]: best=(v,q,(2-l[0])*4,(2-l[1])*4)
    z=1+0.0015*12;q,tx,ty=best[1:]
    print('jaguar',best)
    return q/z,288-(288-tx)/z,256-(256-ty)/z
S22=fit22()
# ---- timing and framing per shot
track={}
for n in range(1,23):
    a,b=B[n-1],B[n];idx=np.arange(a,b)
    L,fps=src(n);k=fps/30
    rows=out[n]
    if n==1:
        r=np.array([(x[0],x[3],x[4],x[5]) for x in rows],float)
        good=np.array([x[2]>0.9 for x in rows]);r=r[good]
        V=np.zeros((len(idx),3))
        for t,i in enumerate(idx):
            p=np.searchsorted(r[:,0],i,'right')-1;p=max(p,0);q=min(p+1,len(r)-1)
            if r[q,0]>r[p,0] and abs(r[q,1]-r[p,1])<0.15 and i>=r[p,0]:
                f=(i-r[p,0])/(r[q,0]-r[p,0]);V[t]=r[p,1:]*(1-f)+r[q,1:]*f
            else: V[t]=r[p,1:]
        J=[min(i+127,len(L)-1) for i in idx]
    else:
        if n in (2,3,6,14,22):
            if n==3: s,tx,ty=2.1,-411,-140; J=[28+int((i-a)*0.55) for i in idx]
            if n==2: s,tx,ty=1.93,-190,-90.7; J=[13+int((i-a)*0.8) for i in idx]
            if n==22: s,tx,ty=S22; J=[min(79+int((i-a)*0.62),111) for i in idx]
            if n==6: s,tx,ty=3.0,288-3*372,256-3*158; J=[13+int((i-a)*0.3) for i in idx]
            if n==14: s,tx,ty=1.95,288-1.95*215,256-1.95*180; J=[19+int((i-a)*0.6) for i in idx]
            z=0.0015 if n in (2,22) else 0.004
            V=np.array([[s*(1+z*(i-a)),tx-(288-tx)*z*(i-a),ty-(256-ty)*z*(i-a)] for i in idx])
        else:
            r=np.array([(x[0],x[1],x[3],x[4],x[5]) for x in rows],float)
            V=np.stack([np.polyval(np.polyfit(r[:,0],r[:,c],1),idx) for c in (2,3,4)],1)
            j0=np.median(r[:,1]-r[:,0]*k)
            J=[int(np.clip(round(j0+i*k),0,len(L)-2)) for i in idx]
            if len(set(J))<len(J)*0.4: J=[int(np.clip(J[0]+(i-a)*k,0,len(L)-2)) for i in idx]
    if n==20: J=[min(78+int((i-a)*0.7),90) for i in idx]
    if n==21: J=[24+int((i-a)*0.8) for i in idx]
    track[n]=(J,V)
def frame(n,i,size):
    """source frame of shot n at ref frame i, warped to size=(w,h)"""
    a=B[n-1];J,V=track[n];t=int(np.clip(i-a,0,len(J)-1));L,fps=src(n)
    k=fps/30
    j=J[t]+(int(round((i-a-t)*k)) if n>1 else (i-a-t))
    j=int(np.clip(j,0,len(L)-1))
    s,tx,ty=V[t];im=L[j];h,w=im.shape[:2];f=size[0]/576
    q=s*640/w
    M=np.float32([[q*f,0,tx*f],[0,q*f,ty*f]])
    return cv2.warpAffine(im,M,size,flags=cv2.INTER_LANCZOS4 if f>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
# ---- colour match per shot
def mask(i):
    m=np.ones((512,576),bool);m[:105,:0]=1
    if i<149: m[190:280,0:150]=0
    else: m[430:,410:]=0
    if i<306: m[285:345,:]=0
    return m
LUT={}
for n in range(1,23):
    a,b=B[n-1],B[n]
    probes=[30,75,200,240,270] if n==1 else [a+int((b-a)*x) for x in (.45,.6,.75)]
    if n in (3,6,14): probes=None
    if probes is None or n==2: LUT[n]=None;continue
    A=[];Bv=[]
    for i in probes:
        if n==22 and i>585: continue
        m=mask(i);A.append(frame(n,i,(576,512))[m]);Bv.append(ref[i][m])
    A=np.vstack(A);Bv=np.vstack(Bv)
    qs=np.linspace(2,98,9)
    lut=np.zeros((256,1,3),np.uint8)
    for c in range(3):
        x=np.percentile(A[:,c],qs);y=np.percentile(Bv[:,c],qs)
        xu,ix=np.unique(x,return_index=True);y=y[ix]
        v=np.interp(np.arange(256),xu,y)
        lo,hi=int(xu[0]),int(xu[-1])
        v[:lo]=y[0]*np.arange(lo)/max(lo,1)
        v[hi:]=y[-1]+(255-y[-1])*(np.arange(256-hi))/max(255-hi,1)
        d=np.clip(np.diff(v),0.3,2.2);v2=np.concatenate([[v[0]],v[0]+np.cumsum(d)]);v2+=np.mean(y-v2[xu.astype(int)])
        v2=cv2.GaussianBlur(v2.reshape(-1,1).astype(np.float32),(1,9),0).ravel()
        lut[:,0,c]=np.clip(v2,0,255)
    LUT[n]=lut
# substitutes borrow the warm grade of a close shot
x=np.arange(256)
warm=np.dstack([np.clip(x*0.84,0,255),np.clip(x*0.93,0,255),np.clip(x*1.03,0,255)]).reshape(256,1,3).astype(np.uint8)
LUT[2]=LUT[4] if False else np.dstack([np.clip(x*0.9,0,255),np.clip(x*0.98,0,255),np.clip(x*1.05,0,255)]).reshape(256,1,3).astype(np.uint8)
LUT[3]=warm;LUT[6]=LUT[2];LUT[14]=warm
def graded(n,i,size):
    assert LUT[n] is not None and LUT[n].shape==(256,1,3) and LUT[n].flags['C_CONTIGUOUS'],(n,i,None if LUT[n] is None else (LUT[n].shape,LUT[n].dtype,LUT[n].flags['C_CONTIGUOUS']))
    return cv2.LUT(frame(n,i,size),LUT[n])
def shot_of(i):
    for n in range(1,23):
        if B[n-1]<=i<B[n]: return n
# ---- captions
FB='mont.ttf'
FA='anton.ttf'
_f=ImageFont.truetype(FB,100);bb=_f.getbbox('BECOMING')
size=int(round(105*291*K/(bb[2]-bb[0])));font=ImageFont.truetype(FB,size)
def textimg(s):
    bb=font.getbbox(s,stroke_width=3)
    w,h=bb[2]-bb[0]+60,bb[3]-bb[1]+60
    sh=Image.new('RGBA',(w,h));d=ImageDraw.Draw(sh);o=(30-bb[0],30-bb[1])
    d.text(o,s,font=font,fill=(0,0,0,170),stroke_width=5,stroke_fill=(0,0,0,170));sh=sh.filter(ImageFilter.GaussianBlur(7))
    ImageDraw.Draw(sh).text(o,s,font=font,fill=(255,255,255,255),stroke_width=2,stroke_fill=(35,35,35,255))
    if w>W-6: sh=sh.resize((W-6,int(h*(W-6)/w)),Image.LANCZOS)
    return sh
def tall(s,bw,bh):
    f=ImageFont.truetype(FA,600);bb=f.getbbox(s,stroke_width=10)
    im=Image.new('RGBA',(bb[2]-bb[0]+20,bb[3]-bb[1]+20));d=ImageDraw.Draw(im)
    d.text((10-bb[0],10-bb[1]),s,font=f,fill=(255,255,255,40),stroke_width=11,stroke_fill=(255,255,255,245))
    return im.resize((int(bw),int(bh)),Image.LANCZOS)
# start, end, text, stretched
C=[(9,15,'DOES',0),(15,17,'DOES YOUR',1),(17,27,'GIRLFRIEND',0),(27,37,'THINK',0),(37,48,"THINK YOU'RE",0),(48,52,"THINK YOU'RE A",0),(52,58,'F*CKING',0),(58,71,'F*CKING WORTHLESS',0),(71,98,'LOSER?',0),
(132,136,'PICK',0),(136,138,'PICK UP',0),(138,141,'PICK UP',1),(141,145,'THE',0),(145,153,'THE PHONE',0),(153,156,'THE PHONE',1),(156,166,'AND',0),(166,174,'AND START',0),(174,196,'DIALING.',0),
(204,209,'I',0),(209,216,'I WANT',0),(216,219,'I WANT YOU',0),(220,224,'TO',0),(224,231,'TO DEAL',0),(231,233,'TO DEAL',1),(234,239,'WITH',0),(239,243,'WITH YOUR',1),(243,255,'PROBLEMS',0),(255,257,'PROBLEMS',1),(258,273,'BY',0),(273,285,'BECOMING',0),(285,287,'BECOMING',1)]
def paste(canvas,im,cx,cy,alpha=1.0):
    a=np.array(im).astype(np.float32);h,w=a.shape[:2]
    x=int(cx-w/2);y=int(cy-h/2);x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,W),min(y+h,H)
    a=a[y0-y:y1-y,x0-x:x1-x];al=a[...,3:4]/255*alpha
    canvas[y0:y1,x0:x1]=(canvas[y0:y1,x0:x1]*(1-al)+a[...,2::-1]*al).astype(np.uint8)
def captions(pic,i):
    for a,b,s,st in C:
        if a<=i<b:
            im=textimg(s);al=1.0
            if st: im=im.resize((min(int(im.width*1.18),W),int(im.height*0.78)),Image.LANCZOS);al=0.75
            elif i-a<2: al=0.6+0.2*(i-a)
            paste(pic,im,W/2,314*K,al)
    if 109<=i<130:
        paste(pic,tall('GOOD',236*K,328*K),289*K,257*K,min(1,(i-108)/4))
    if 287<=i<311:
        g=1+max(0,i-292)*0.0045
        al=min(1,(i-286)/3) if i<306 else max(0,(311-i)/6)
        paste(pic,tall('RICH!',212*K*g,322*K*g),289*K,258*K,al)
def hblur(im,k,shift=0):
    if shift: im=np.roll(im,int(shift),axis=1)
    return cv2.blur(im,(max(1,int(k)),1),borderType=cv2.BORDER_REFLECT)
def base(i,size=(W,H)):
    n=shot_of(i);pic=graded(n,i,size)
    w=size[0]
    if i==369 or i==371: pic=255-graded(7,max(i,369),size)
    if i in (494,496): pic=255-graded(17,i,size)
    if i in (331,332,333):          # inset zoom into next shot
        sc={331:.4,332:.68,333:.88}[i];nx=graded(4,334,size);h=size[1]
        sm=cv2.resize(nx,(int(w*sc),int(h*sc)),interpolation=cv2.INTER_AREA)
        x=(w-sm.shape[1])//2;y=(h-sm.shape[0])//2;pic=graded(3,330,size).copy();pic[y:y+sm.shape[0],x:x+sm.shape[1]]=sm
    swipe={380:(30,30),381:(150,150),382:(190,-170),383:(110,-80),384:(40,-20),480:(40,40),481:(150,150),482:(190,-170),483:(100,-80),484:(30,-10)}
    if i in swipe:
        k,sh=swipe[i];f=w/1080;pic=hblur(pic,k*f,sh*f)
    if i in (431,432):              # slide-in wipe
        frac={431:.45,432:.8}[i];nx=graded(12,i,size);x=int(w*frac);pic=graded(11,430,size).copy();pic[:,:x]=nx[:,w-x:]
    if i in (530,531,532):
        nx=graded(20,max(i,531),size);rad=int(w*{530:.03,531:.32,532:.52}[i]);h=size[1]
        m=np.zeros((h,w),np.uint8);cv2.circle(m,(w//2,h//2),rad,255,-1,cv2.LINE_AA)
        pic=graded(19,i,size).copy();pic=np.where(m[...,None]>127,nx,pic);cv2.circle(pic,(w//2,h//2),rad,(235,235,235),max(2,w//180),cv2.LINE_AA)
    return pic
FLASH=[(306,311),(356,360),(406,410),(456,460),(506,511),(556,561)]
DIM=[(98,132),(287,306),(355,356),(405,406),(455,456),(505,506),(555,556),(585,606)]
def build(i):
    pic=base(i)
    fl=any(a<=i<b for a,b in FLASH);dm=any(a<=i<b for a,b in DIM)
    if fl or dm:
        m=mask(i);small=cv2.resize(pic,(576,512),interpolation=cv2.INTER_AREA)
        cm=np.median(small[m].mean(1));rm=np.median(ref[i][m].mean(1))
        if fl and rm>cm:
            al=np.clip((rm-cm)/(252-cm),0,.97);pic=cv2.addWeighted(pic,1-al,np.full_like(pic,252),al,0)
        elif dm:
            g=np.clip(small[m].mean(),1,None);g=np.clip(ref[i][m].mean()/g,0,1.05)
            pic=cv2.convertScaleAbs(pic,alpha=float(g))
    captions(pic,i)
    cv=np.zeros((1920,1080,3),np.uint8);cv[480:1440]=pic
    return cv
if len(sys.argv)>1:
    for i in map(int,sys.argv[2:]): cv2.imwrite(f'p{i}.png',build(i))
    ids=list(map(int,sys.argv[2:]))
    T=[]
    for i in ids:
        a=cv2.resize(ref[i],(216,192));b=cv2.resize(cv2.imread(f'p{i}.png')[480:1440],(216,192))
        cv2.putText(a,str(i),(3,16),0,0.55,(0,255,255),1);T.append(np.vstack([a,b,np.zeros((6,216,3),np.uint8)]))
    while len(T)%6: T.append(np.zeros_like(T[0]))
    cv2.imwrite('cmp.jpg',np.vstack([np.hstack(T[k:k+6]) for k in range(0,len(T),6)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','../san/ref-01.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-01.mp4'],stdin=subprocess.PIPE)
    for i in range(606): p.stdin.write(build(i).tobytes())
    p.stdin.close();p.wait();print('done',p.returncode)
