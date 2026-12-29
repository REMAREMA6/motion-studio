# video 03, fourth version: six hits, each = run-up in colour (Van Dijk marked) -> hit on "money" -> grey + zoomed slow replay
import sys
args=sys.argv[1:]
exec(open('r2.py').read().split("if args:")[0])
# keypoints (source frame, x, y of his body, his height), read off 640-wide sheets (x3 = source pixels)
HITS=[ # seg start, hit frame, seg end, clip, first usable, contact, last usable, run zoom, replay zoom, keypoints
 (43,hit(1),125,2,3,23,99,1.35,2.2,[(0,8,170,36),(8,62,162,36),(16,108,147,36),(23,148,140,36),(30,180,126,36),(38,208,112,36),(46,235,96,36)]),
 (125,hit(3),208,3,128,152,188,1.35,2.2,[(118,575,225,45),(128,570,225,45),(138,424,190,42),(145,357,160,38),(152,325,150,28),(158,292,150,28),(165,285,143,35),(180,275,143,38)]),
 (208,hit(5),292,4,8,47,81,1.35,2.2,[(8,140,232,40),(18,150,245,40),(28,152,240,40),(38,155,235,40),(47,160,232,40),(54,165,250,36),(60,183,263,36),(72,229,268,40)]),
 (292,hit(7),375,6,69,102,134,1.35,2.1,[(68,227,145,40),(82,217,153,44),(92,213,147,44),(102,212,146,42),(112,260,156,32),(124,295,140,40)]),
 (375,hit(9),459,7,14,36,86,1.0,1.35,[(14,480,175,200),(20,420,165,200),(26,320,175,200),(31,310,185,200),(36,282,188,200),(42,225,200,190),(48,192,195,170),(64,170,190,150),(86,170,190,150)]),
 (459,hit(11),545,5,68,86,95,1.0,1.1,[(68,510,150,310),(78,515,150,310),(92,505,155,310),(104,220,150,310)]),
]
def pos(kp,j):
    J=[k[0] for k in kp]
    return [float(np.interp(j,J,[k[n] for k in kp]))*3 for n in (1,2,3)]
def crop(im,cx,cy,z):
    ch=1080/z; cw=810/z
    x0=min(max(cx-cw/2,0),1920-cw); y0=min(max(cy-ch/2,0),1080-ch); s=W/cw
    return cv2.warpAffine(im,np.float32([[s,0,-x0*s],[0,s,-y0*s]]),(W,H),flags=cv2.INTER_CUBIC),x0,y0,s
def title(pic):
    cv=np.zeros((1920,1080,3),np.uint8); cv[TOP:TOP+H]=pic
    m=CAP[...,3:]/255; y=TOP+204; reg=cv[y:y+120,0:820]
    cv[y:y+120,0:820]=(reg*(1-m)+CAP[...,2::-1]*m).astype(np.uint8)
    return cv
def marker(pic,x,y):
    x=int(x); y=int(max(y,60))
    t=np.array([[x-24,y-46],[x+24,y-46],[x,y-10]])
    cv2.fillPoly(pic,[t],(255,255,255),cv2.LINE_AA); cv2.polylines(pic,[t],True,(0,0,0),3,cv2.LINE_AA)
def seg(i):
    a,T,b,c,jmin,jc,lim,z1,z2,kp=next(h for h in HITS if h[0]<=i<h[2])
    grey=i>=T; replaying=i>=T+14
    if not grey:
        j0=max(jmin,jc-(T-a)*K); j=j0+(jc-j0)*(i-a)/(T-a); z=z1
    elif not replaying:
        j=min(jc+(i-T)*K,lim); z=z1
    else:
        j0=max(jmin,jc-9); j1=min(lim,jc+9); j=j0+(j1-j0)*(i-T-14)/(b-1-T-14); z=z2
    x,y,hh=pos(kp,j)
    pic,x0,y0,s=crop(between(c,float(np.clip(round(j) if hh>300 else j,0,len(src(c))-1))),x,y,z)
    if grey: pic=grade(pic,4)
    elif hh<300: marker(pic,(x-x0)*s,(y-hh/2-y0)*s)
    return title(pic)
def closer(i):
    c,fl,_,w,X,Y=P[600]; t=(i-545)/99
    j=70*t
    im=between(c,j)
    if fl: im=im[:,::-1]
    q=W/w; a=480/im.shape[1]*q
    pic=cv2.warpAffine(im,np.float32([[a,0,-X*q],[0,a,-Y*q]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    if i>625: pic=cv2.convertScaleAbs(pic,alpha=max(0,(644-i)/19))
    return title(pic)
def out(i): return frame(i) if i<43 else seg(i) if i<545 else closer(i)
if args:
    T_=[]
    for i in map(int,args[1:]):
        b=cv2.resize(out(i)[TOP:TOP+H],(270,360)); cv2.putText(b,str(i),(3,355),0,.5,(0,255,255),1); T_.append(b)
    while len(T_)%8: T_.append(np.zeros_like(T_[0]))
    cv2.imwrite(args[0],np.vstack([np.hstack(T_[n:n+8]) for n in range(0,len(T_),8)]))
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24917/1000','-i','-','-i','../san/ref-03.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','video-03.mp4'],stdin=subprocess.PIPE)
    for i in range(645): p.stdin.write(out(i).tobytes())
    p.stdin.close(); p.wait(); print('done',p.returncode)
