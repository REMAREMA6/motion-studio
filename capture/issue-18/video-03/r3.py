# video 03, third version: a zoomed, slightly slow grey replay after each short hit
import sys
args=sys.argv[1:]
exec(open('r2.py').read().split("if args:")[0])
RL=18
#      shot start: hit point in the picture (x,y), zoom
ZOOM={121:(470,860,1.35),169:(450,560,1.8),251:(690,590,1.8),293:(430,600,1.8),335:(480,940,1.8),376:(620,550,1.8)}
REPLAY={}
for a,b,T,old,lim in ACT:
    if a not in ZOOM: continue
    jc=P[old][2]; j0=jc-7; j1=min(jc+5,lim)
    for n in range(RL): REPLAY[b+n]=(a,float(np.interp(n,[0,RL-1],[j0,j1])))
# the clip after a replay starts later: run it at normal speed up to its hit
for a,b,T,old,lim in ACT:
    a2=a+RL
    if a in REPLAY:
        jc=P[old][2]; ja2=max(warps[a],jc-(T-a2)); je=warps[b-1]
        for i in range(a2,b): warps[i]=float(np.interp(i,[a2,T,b-1],[ja2,jc,je]))
def replay(i):
    a,j=REPLAY[i]; c,fl=P[a][0],P[a][1]; cx,cy,z=ZOOM[a]
    K_=known[a]; js=sorted(K_); w,X,Y=[float(np.interp(j,js,[K_[q][n] for q in js])) for n in range(3)]
    im=between(c,float(np.clip(j,0,len(src(c))-1)))
    if fl: im=im[:,::-1]
    q=W/w; s=480/im.shape[1]*q
    cx=min(max(cx,W/2/z),W-W/2/z); cy=min(max(cy,H/2/z),H-H/2/z)
    pic=cv2.warpAffine(im,np.float32([[s*z,0,(-X*q-cx)*z+W/2],[0,s*z,(-Y*q-cy)*z+H/2]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    k=cut(a); pic=grade(pic,4 if k in (1,2) else k)
    cv=np.zeros((1920,1080,3),np.uint8); cv[TOP:TOP+H]=pic
    m=CAP[...,3:]/255; y=TOP+204; reg=cv[y:y+120,0:820]
    cv[y:y+120,0:820]=(reg*(1-m)+CAP[...,2::-1]*m).astype(np.uint8)
    return cv
def out(i): return replay(i) if i in REPLAY else frame(i)
if args:
    T_=[]
    for i in map(int,args[1:]):
        b=cv2.resize(out(i)[TOP:TOP+H],(270,360)); cv2.putText(b,str(i)+(' replay' if i in REPLAY else ''),(3,355),0,.5,(0,255,255),1); T_.append(b)
    while len(T_)%6: T_.append(np.zeros_like(T_[0]))
    cv2.imwrite(args[0],np.vstack([np.hstack(T_[n:n+6]) for n in range(0,len(T_),6)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24917/1000','-i','-','-i','../san/ref-03.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-03.mp4'],stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(out(i).tobytes())
    p.stdin.close(); p.wait(); print('done',p.returncode)
