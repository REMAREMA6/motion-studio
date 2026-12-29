import cv2,numpy as np,pickle,glob,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(2)
exec(open('st.py').read())
ST.update({29:(1,2226),36:(1,410),39:(1,866),42:(3,476),50:(1,330),52:(1,1457)})
CX={1:1050,2:780,3:820,12:800,13:870,14:640,15:950,16:720,20:650,25:1100,26:850,27:430,28:880,29:1150,30:1150,31:520,32:860,33:700,34:900,35:850,36:700,
37:950,38:1100,39:600,40:880,41:900,42:1000,43:700,45:620,47:720,48:1050,49:800,50:700,51:1150,52:500,53:880}
FOUND={0,4,5,6,7,8,9,10,11,17,18,19,21,22,23,24,44,46}
out,_,B=pickle.load(open('find.pkl','rb'))
CR=glob.glob('../clips/src-04cross*')[0]
tf,pairs,_=pickle.load(open('tfa.pkl','rb'))
R=[]
c=cv2.VideoCapture('../san/ref-04.mp4')
while True:
    ok,f=c.read()
    if not ok: break
    R.append(f)
N=len(R)
# plan: for each ref frame (clip, source frame)
def atime(i): return int(round((i/30+(9.29 if i<26 else 10.36))*25))
FOUNDR={}
for k in FOUND:
    best=max(out[k],key=lambda r:r[1]); p,v,ci,j,ws=best; FOUNDR[k]=(ci,j,p,ws)
def plan(i):
    if i<B[0]: return (CR,atime(i),None)
    k=max(n for n in range(len(B)-1) if B[n]<=i)
    if k in FOUND:
        ci,j,p,ws=FOUNDR[k]; return (CL[ci],int(round(j+(i-p)*25/30)),k)
    ci,s=ST[k]; t=(i-B[k])/30*25
    return (CL[ci],int(round(s+t)),k)
P=[plan(i) for i in range(N)]
ids=list(range(N)) if len(sys.argv)<3 else [int(x) for x in sys.argv[2:]]
need={}
for i in ids: need.setdefault(P[i][0],set()).add(P[i][1])
for k,(ci,j,p,ws) in FOUNDR.items(): need.setdefault(CL[ci],set()).add(j)
CACHE={}
for path,s in need.items():
    cap=cv2.VideoCapture(path); i=0; top=max(s); last=None
    while i<=top:
        ok,f=cap.read()
        if not ok: f=last
        last=f
        if i in s: CACHE[path,i]=cv2.imencode('.jpg',f,[1,95])[1]
        i+=1
def get(path,j): return cv2.imdecode(CACHE[path,j],1)
# crop position of matched shots (in source pixels)
BOX={}
for k,(ci,j,p,ws) in FOUNDR.items():
    q=cv2.resize(cv2.cvtColor(R[p],6),(ws,round(ws*.75)),interpolation=cv2.INTER_AREA); hs=q.shape[0]
    t=q[int(hs*.08):int(hs*.8),int(ws*.08):int(ws*.92)]
    g=cv2.cvtColor(cv2.resize(get(CL[ci],j),(200,113),interpolation=cv2.INTER_AREA),6)
    _,_,_,l=cv2.minMaxLoc(cv2.matchTemplate(g,t,cv2.TM_CCOEFF_NORMED))
    BOX[k]=((l[0]-int(ws*.08))*9.6,(l[1]-int(hs*.08))*1080/113,ws*9.6)
def crop(im,x0,y0,w):
    s=1080/w
    return cv2.warpAffine(im,np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(1080,810),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# colour
def feats(x): x=x.astype(np.float32)/255; return np.hstack([x,x**2,np.ones((len(x),1),np.float32)])
def fit(X,Y):
    keep=np.ones(len(X),bool)
    for _ in range(3):
        M=np.linalg.lstsq(feats(X[keep]),Y[keep].astype(np.float32),rcond=None)[0]
        e=np.abs(feats(X)@M-Y).mean(1); keep=e<np.percentile(e,75)
    return M
def lut(im,M): h,w=im.shape[:2]; return np.clip(feats(im.reshape(-1,3))@M,0,255).astype(np.uint8).reshape(h,w,3)
MA=fit(np.vstack([b[::97] for a,b,i in pairs]),np.vstack([a[::97] for a,b,i in pairs]))
X=[];Y=[]
for k,(ci,j,p,ws) in FOUNDR.items():
    x0,y0,w=BOX[k]
    s=cv2.resize(crop(get(CL[ci],j),x0,y0,w),(192,144),interpolation=cv2.INTER_AREA)
    r=cv2.resize(R[p],(192,144),interpolation=cv2.INTER_AREA)
    m=np.ones((144,192),bool); m[100:,130:]=0; m[:12,170:]=0
    X.append(s[m]); Y.append(r[m])
MB=fit(np.vstack(X),np.vstack(Y))
# captions
CAPS=[(6,11,'HIT'),(12,27,'HIT THE CROSSBAR!'),(40,55,'YEAH HIT THE CROSSBAR'),(113,129,"YEAH BUT IT'S NOT LIKE"),(130,147,'YOU COULD DO THAT'),(148,163,'THAT STRAIGHT AWAY BRO'),
(172,189,"YOU DON'T THINK I WOULD?"),(191,205,'YEAH...'),(272,289,'NO WAY!'),(310,342,'BROTHER NEVER AY'),(355,374,'UHH NO!'),(376,393,'I HOPE YOU KNOW'),(394,417,"THERE'S NO EDITING"),(418,439,'HERE YOU KNOW'),
(443,471,"NO I DON'T NEED EDITS!"),(472,489,'HIT THE CROSSBAR'),(490,505,'RIGHT NOW'),(526,537,"YOU'RE NOT GONNA"),(538,567,'DO IT FIRST TIME BRO'),(610,617,'CAN YOU GO'),(618,639,'A LITTLE BIT CLOSER'),
(646,679,'AHH IF YOU WANT ME TO'),(718,731,'REGARDLESS'),(732,749,"YOU'RE NOT GONNA DO IT"),(750,769,"NOT IN THE LV'S"),(791,821,'NAH I NEED TO'),(874,907,'NEVER FIRST TIME!'),(916,935,'NEVER'),(941,975,"HE AIN'T GOT THE MINERALS")]
FS=60
FS=int(60*510/ImageFont.truetype('bebas.woff2',60).getlength('"HIT THE CROSSBAR!"'))
FONT=ImageFont.truetype('bebas.woff2',FS)
def caption(cv,i):
    for a,b,t in CAPS:
        if a<=i<=b:
            al=min(1,(b-i+1)/5); L=Image.new('RGBA',(1080,160)); d=ImageDraw.Draw(L)
            d.text((543,83),f'"{t}"',font=FONT,anchor='mm',fill=(0,0,0,150)); d.text((540,80),f'"{t}"',font=FONT,anchor='mm',fill=(255,255,255,255))
            L=np.array(L); m=L[...,3:]/255*al; y=952-80; reg=cv[y:y+160]
            cv[y:y+160]=(reg*(1-m)+L[...,2::-1]*m).astype(np.uint8)
CREAM=np.array([190,238,240],np.float32)
def wipe(pic,i):
    if i<B[0]: return pic
    r=R[i][:430].astype(np.float32)
    col=(np.abs(r-CREAM).max(2)<30).mean(0)>.9
    if col.sum()<12: return pic
    m=cv2.resize(col.astype(np.float32)[None,:],(1080,1),interpolation=cv2.INTER_LINEAR)[0][None,:,None]
    return (pic*(1-m)+CREAM*m).astype(np.uint8)
def zfit(i):
    K=sorted(tf); v=np.array([[tf[k][0][0,0],tf[k][0][0,2],tf[k][0][1,2]] for k in K])
    if i<26 or i>=1033:
        lo,hi=(0,26) if i<26 else (1033,B[0])
        S=[n for n,k in enumerate(K) if lo<=k<hi]
        return [np.interp(i,[K[n] for n in S],v[S,d]) for d in range(3)]
    return [1.66,323,14]
def frame(i):
    path,j,k=P[i]; im=get(path,j)
    if k is None:
        s,x,y=zfit(i); pic=lut(crop(im,x,y,768*s),MA)
    else:
        if k in FOUND:
            x0,y0,w=BOX[k]
            if k==17: w=1110; x0=min(max(x0+165,0),1920-w); y0=0
        else:
            w=1110; x0=min(max(CX[k]-w/2,0),1920-w); y0=0
        pic=lut(crop(im,x0,y0,w),MB)
    pic=wipe(pic,i)
    if i<6:
        a=max(0,(6-i)/6); pic=(pic*(1-a)+CREAM*a).astype(np.uint8)
    cv=np.zeros((1920,1080,3),np.uint8); cv[555:1365]=pic
    caption(cv,i)
    if i>N-20: cv=cv2.convertScaleAbs(cv,alpha=max(0,(N-1-i)/19))
    return cv
if len(sys.argv)>1:
    T=[]
    for i in ids:
        b=cv2.resize(frame(i)[555:1365],(256,192)); r=cv2.resize(R[i],(256,192)); cv2.putText(b,str(i),(3,188),0,.45,(0,255,255),1)
        T.append(np.vstack([r,b,np.zeros((6,256,3),np.uint8)]))
    while len(T)%8: T.append(np.zeros_like(T[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[n:n+8]) for n in range(0,len(T),8)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i','../san/ref-04.mp4','-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-04.mp4'],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print('done',p.returncode,N)
