# video 03, second version: hits land on "money"; grey only while he acts
import sys
args=sys.argv[1:]
exec(open('r.py').read().split("if len(sys.argv)>1:")[0])
MONEY=[1.42+1.672*k for k in range(15)]
FPS=24.917
hit=lambda k:int(round(MONEY[k]*FPS))-2            # picture a touch ahead of the word
# shot start, end, (frame the hit should land on, frame the hit was on before), last usable source frame
ACT=[(43,121,hit(1),89,134),(121,169,hit(3),134,86),(169,216,hit(4),184,99),(251,293,hit(6),271,199),
     (293,335,hit(7),311,45),(335,376,hit(8),349,81),(376,417,hit(9),389,224),(539,600,hit(13),572,120)]
JA={121:14,169:0}
warps={}; known={}; GREY={}
for a,b,T,old,lim in ACT:
    ja=JA.get(a,P[a][2]); jc=P[old][2]; je=min(jc+(b-1-T),lim)
    for i in range(a,b):
        warps[i]=float(np.interp(i,[a,T,b-1],[ja,jc,je]))
        if T<=i<T+18: GREY[i]=1
    c=P[a][0]; known[a]={P[i][2]:P[i][3:] for i in range(a,b)}
    # framing for source frames the reference never showed: follow the camera from the nearest known frame
    S=src(c)
    small=lambda j:cv2.cvtColor(cv2.resize(S[j],(480,round(480*S[j].shape[0]/S[j].shape[1]))),6).astype(np.float32)
    lo,hi=min(known[a]),max(known[a])
    for start,stop,step in ((lo,int(np.floor(ja))-1,-1),(hi,int(np.ceil(je))+1,1)):
        w,X,Y=known[a][start]; prev=small(start)
        for j in range(start+step,stop+step,step):
            if not 0<=j<len(S): break
            cur=small(j); (dx,dy),_=cv2.phaseCorrelate(prev,cur); prev=cur
            X+=dx; Y+=dy; known[a][j]=(w,X,Y)
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def between(c,j):
    S=src(c); j0=int(j); f=j-j0
    A=S[j0]
    if f<.12: return A
    B=S[min(j0+1,len(S)-1)]
    if f>.88: return B
    h,w=A.shape[:2]; sw,sh=640,round(640*h/w)
    ga=cv2.cvtColor(cv2.resize(A,(sw,sh)),6); gb=cv2.cvtColor(cv2.resize(B,(sw,sh)),6)
    gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    def move(img,g0,g1,t):
        fl=cv2.resize(DIS.calc(g0,g1,None),(w,h))*(w/sw)
        return cv2.remap(img,gx-fl[...,0]*t,gy-fl[...,1]*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(move(A,ga,gb,f),1-f,move(B,gb,ga,1-f),f,0)
def frame(i):
    k=cut(i); c,fl=P[i][0],P[i][1]
    act=next((x for x in ACT if x[0]<=i<x[1]),None)
    if act:
        j=warps[i]; K_=known[act[0]]; js=sorted(K_)
        w,X,Y=[float(np.interp(j,js,[K_[q][n] for q in js])) for n in range(3)]
    else: c,fl,j,w,X,Y=P[i]
    if act and act[0]==539: j=round(j)        # fast action near real speed: whole frames, no ghosting
    im=between(c,float(np.clip(j,0,len(src(c))-1)))
    if fl: im=im[:,::-1]
    h0,w0=im.shape[:2]; q=W/w; a=480/w0*q
    pic=cv2.warpAffine(im,np.float32([[a,0,-X*q],[0,a,-Y*q]]),(W,H),flags=cv2.INTER_CUBIC if a>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    if i in GREY: pic=grade(pic,4 if k in (1,2) else k)
    elif k==0: pic=grade(pic,0)
    if k in (0,14):   # keep the fade in and fade out
        rm=lum(SM[i]); cm=lum(cv2.resize(pic,(SW,SH),interpolation=cv2.INTER_AREA))
        base=max(lum(SM[25]),1) if k==0 else max(lum(SM[610]),1)
        if rm<base*.8: pic=cv2.convertScaleAbs(pic,alpha=rm/base)
    cv=np.zeros((1920,1080,3),np.uint8); cv[TOP:TOP+H]=pic
    m=CAP[...,3:]/255; y=TOP+204; reg=cv[y:y+120,0:820]
    cv[y:y+120,0:820]=(reg*(1-m)+CAP[...,2::-1]*m).astype(np.uint8)
    return cv
if args:
    T_=[]
    for i in map(int,args[1:]):
        b=cv2.resize(frame(i)[TOP:TOP+H],(360,480)); cv2.putText(b,str(i)+(' grey' if i in GREY else ''),(3,470),0,.55,(0,255,255),1); T_.append(b)
    while len(T_)%5: T_.append(np.zeros_like(T_[0]))
    cv2.imwrite(args[0],np.vstack([np.hstack(T_[n:n+5]) for n in range(0,len(T_),5)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24917/1000','-i','-','-i','../san/ref-03.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-03.mp4'],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print('done',p.returncode,[hit(k) for k in (1,3,4,6,7,8,9,13)])
