import cv2,numpy as np,pickle,sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
exec(open('m.py').read().split("def read")[0])
rows,CL,SHOT=pickle.load(open('track.pkl','rb'))
K=25/24.917
def load(p):
    c=cv2.VideoCapture(p);L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        L.append(im)
    return L
REF=load('../san/ref-03.mp4');N=len(REF)
class Clip:
    def __init__(s,p): s.c=cv2.VideoCapture(p); s.n=int(s.c.get(7)); s.pos=0; s.buf={}
    def __len__(s): return s.n
    def __getitem__(s,j):
        if j in s.buf: return s.buf[j]
        if j<s.pos or j>s.pos+90: s.c.set(1,j); s.pos=j; s.buf={}
        while s.pos<=j:
            ok,im=s.c.read()
            if not ok: return s.buf[max(s.buf)]
            s.buf[s.pos]=im; s.pos+=1
            for k in [k for k in s.buf if k<s.pos-12]: del s.buf[k]
        return s.buf[j]
CC={}
def src(c):
    if c not in CC:
        if len(CC)>2: CC.clear()
        CC[c]=Clip(CL[c])
    return CC[c]
W,H,TOP=1080,1440,240
P={}
cut_of=lambda i:max(k for k in range(len(CUTS)-1) if CUTS[k]<=i)
for k in SHOT:
    ids=[i for i in range(CUTS[k],CUTS[k+1]) if i in rows]
    a=np.array([[rows[i][3]-i*K,rows[i][4],rows[i][5],rows[i][6],rows[i][7]] for i in ids])
    good=a[:,4]>max(.6,np.median(a[:,4])-.2); off=np.median(a[good,0]); x=np.array(ids,float)
    cols=[]
    for n in (1,2,3):
        v=np.interp(x,x[good],a[good,n]); p=np.pad(v,3,mode='edge')
        cols.append(v if k==3 else np.array([np.median(p[t:t+7]) for t in range(len(v))]))
    for t,i in enumerate(ids): P[i]=[SHOT[k][0],SHOT[k][1],int(rows[i][3]) if k==3 else int(round(off+i*K)),cols[0][t],cols[1][t],cols[2][t]]
# two shots have no source footage: other wide play from the same match stands in
for i in range(216,251):
    u=(i-216)/34
    P[i]=[2,0,65+(i-216),204,55+25*u,0]
for i in range(459,497):
    u=(i-459)/37
    P[i]=[1,0,35+(i-459),204,40+12*u,0]
for i in range(645):
    if i not in P:
        n=min(P,key=lambda m:(cut_of(m)!=cut_of(i),abs(m-i)));q=list(P[n]);q[2]+=i-n;P[i]=q
SUBX={}
def warp(i,size):
    c,fl,j,w,X,Y=P[i]; S=src(c); im=S[int(np.clip(j,0,len(S)-1))]
    if fl: im=im[:,::-1]
    h0,w0=im.shape[:2]; s=480/w0               # source -> tracking size
    q=size[0]/w; a=s*q
    M=np.float32([[a,0,-X*q],[0,a,-Y*q]])
    return cv2.warpAffine(im,M,size,flags=cv2.INTER_CUBIC if a>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
SW,SH=288,384
SM=[cv2.resize(f,(SW,SH),interpolation=cv2.INTER_AREA) for f in REF]
MASK=np.ones((SH,SW),bool)
MASK[int(SH*.15):int(SH*.25),:int(SW*.68)]=0          # caption
MASK[int(SH*.44):int(SH*.55),:int(SW*.24)]=0          # watermarks
MASK[int(SH*.86):,int(SW*.74):]=0
def feat(p):
    p=p.astype(np.float32)/255; b,g,r=p[...,0],p[...,1],p[...,2]
    return np.stack([b,g,r,b*b,g*g,r*r,b*g,g*r,b*r,np.ones_like(b)],-1)
def cut(i): return max(k for k in range(len(CUTS)-1) if CUTS[k]<=i)
GRADE={}
for k in range(len(CUTS)-1):
    a,b=CUTS[k],CUTS[k+1]
    if k in (5,11): continue
    A=[];B=[];pairs=[]
    for x in (.2,.35,.5,.65,.8):
        i=a+int((b-a)*x)
        o=cv2.resize(warp(i,(W//2,H//2)),(SW,SH),interpolation=cv2.INTER_AREA)
        o=cv2.GaussianBlur(o,(0,0),.8); r=cv2.GaussianBlur(SM[i],(0,0),.8)
        A.append(feat(o)[MASK]); B.append(r[MASK].astype(np.float32)/255); pairs.append((o,r))
    A=np.vstack(A);B=np.vstack(B)
    q=np.minimum((B*8).astype(int),7); key=q[:,0]*64+q[:,1]*8+q[:,2]
    bal=(np.bincount(key,minlength=512)[key].astype(np.float32))**-.25; bal/=bal.mean()
    w=bal.copy()
    for it in range(3):
        M=np.linalg.lstsq(A*w[:,None],B*w[:,None],rcond=None)[0]
        e=np.abs(A@M-B).mean(1); w=bal/np.maximum(e/.12,1)
    # low-frequency light falloff (vignette)
    R_=[];O_=[]
    for o,r in pairs:
        oo=np.clip(feat(o)@M,0,1); lo=oo.mean(2); lr=r.astype(np.float32).mean(2)/255
        lo[~MASK]=0; lr[~MASK]=0; O_.append(lo); R_.append(lr)
    O_=cv2.GaussianBlur(np.sum(O_,0).astype(np.float32),(0,0),30); R_=cv2.GaussianBlur(np.sum(R_,0).astype(np.float32),(0,0),30)
    gain=np.clip((R_+.02)/(O_+.02),.7,1.35)
    GRADE[k]=(M.astype(np.float32),cv2.resize(gain,(W,H))[...,None])
GRADE[5]=GRADE[11]=GRADE[4]
def grade(pic,k):
    M,gain=GRADE[k]; out_=np.empty((H,W,3),np.float32)
    for y in range(0,H,240): out_[y:y+240]=feat(pic[y:y+240])@M
    return np.clip(out_*gain*255,0,255).astype(np.uint8)
txtw=lambda f: f.getlength('Van Dijk vs PSG')+58
FS=min(range(40,90),key=lambda z:abs(txtw(ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',z))-650))
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',FS)
def caption():
    im=Image.new('RGBA',(820,120));sh=Image.new('RGBA',(820,120));txt='Van Dijk vs PSG'
    ImageDraw.Draw(sh).text((17,29),txt,font=F,fill=(0,0,0,180),stroke_width=2,stroke_fill=(0,0,0,180))
    ImageDraw.Draw(im).text((15,26),txt,font=F,fill=(255,255,255,255),stroke_width=0)
    e=Image.new('RGBA',(150,140));ImageDraw.Draw(e).text((0,0),'\u2620\ufe0f',font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True)
    e=e.crop(e.getbbox()).resize((54,54),Image.LANCZOS); im.alpha_composite(e,(int(15+F.getlength(txt)+4),27))
    sh=sh.filter(ImageFilter.GaussianBlur(4));sh.alpha_composite(im); return np.array(sh).astype(np.float32)
CAP=caption()
def lum(a): return float(cv2.cvtColor(a,6)[MASK].mean())
def build(i):
    k=cut(i); pic=grade(warp(i,(W,H)),k)
    small=cv2.resize(pic,(SW,SH),interpolation=cv2.INTER_AREA); r=SM[i]
    if k not in (5,11):
        rm,cm=lum(r),lum(small)
        if rm<cm-3: pic=cv2.convertScaleAbs(pic,alpha=rm/max(cm,1))
        elif rm>cm+6: al=min((rm-cm)/max(240-cm,1),.9); pic=cv2.addWeighted(pic,1-al,np.full_like(pic,240),al,0)
        small=cv2.resize(pic,(SW,SH),interpolation=cv2.INTER_AREA)
        s0=cv2.Laplacian(cv2.cvtColor(r,6),cv2.CV_32F)[MASK].std(); s1=cv2.Laplacian(cv2.cvtColor(small,6),cv2.CV_32F)[MASK].std()
        if s1>s0*1.4 and s1>4: pic=cv2.GaussianBlur(pic,(0,0),min((s1/max(s0,1)-1)*4,18))
    cv=np.zeros((1920,1080,3),np.uint8); cv[TOP:TOP+H]=pic
    m=CAP[...,3:]/255; y=TOP+204; reg=cv[y:y+120,0:820]
    cv[y:y+120,0:820]=(reg*(1-m)+CAP[...,2::-1]*m).astype(np.uint8)
    return cv
if len(sys.argv)>1:
    Tl=[]
    for i in map(int,sys.argv[2:]):
        a=cv2.resize(REF[i],(240,320));b=cv2.resize(build(i)[TOP:TOP+H],(240,320))
        cv2.putText(a,str(i),(3,16),0,.55,(0,255,255),1);Tl.append(np.hstack([a,b,np.full((320,8,3),(0,0,200),np.uint8)]))
    while len(Tl)%4: Tl.append(np.zeros_like(Tl[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(Tl[k:k+4]) for k in range(0,len(Tl),4)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24917/1000','-i','-','-i','../san/ref-03.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-03.mp4'],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(build(i).tobytes())
    p.stdin.close();p.wait();print('done',p.returncode)
