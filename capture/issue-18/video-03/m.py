import cv2,numpy as np,glob,pickle
from multiprocessing import Pool
cv2.setNumThreads(1)
CL=sorted(glob.glob('../newclips/src-03*'))+sorted(glob.glob('../clips/src-03*'))
CUTS=[0,43,85,121,169,216,251,293,335,376,417,459,497,539,600,645]
def read(p,w):
    c=cv2.VideoCapture(p);L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        h,W=im.shape[:2];L.append(cv2.cvtColor(cv2.resize(im,(w,round(w*h/W)),interpolation=cv2.INTER_AREA),6))
    return L
R=read('../san/ref-03.mp4',288)
S=[read(p,160) for p in CL]
x0,x1,y0,y1=.16,.84,.26,.87
def one(a,c,j,fl,ws):
    hs=round(ws*4/3)
    q=cv2.resize(R[a],(ws,hs),interpolation=cv2.INTER_AREA)
    t=q[int(hs*y0):int(hs*y1),int(ws*x0):int(ws*x1)]
    im=S[c][j]
    if fl: im=im[:,::-1]
    if t.shape[0]>im.shape[0] or t.shape[1]>im.shape[1] or t.std()<3: return (-2,0,0)
    _,v,_,l=cv2.minMaxLoc(cv2.matchTemplate(im,t,cv2.TM_CCOEFF_NORMED))
    return (v,l[0]-int(ws*x0),l[1]-int(hs*y0))
def shot(k):
    a,b=CUTS[k],CUTS[k+1];res=[]
    for x in (.3,.7):
        p=a+int((b-a)*x); C=[]
        for c in range(len(CL)):
            for j in range(0,len(S[c]),5):
                for ws in (36,44,52,60,68,76):
                    v,X,Y=one(p,c,j,0,ws); C.append((v,c,j,0,ws,X,Y))
        C.sort(reverse=True); best=C[0]; seen=[]
        for v,c,j,fl,ws,X,Y in C:
            if len(seen)>=12: break
            if any(s[0]==c and abs(s[1]-j)<15 for s in seen): continue
            seen.append((c,j,ws))
        for c,j,ws in seen:
            for jj in range(max(0,j-4),min(len(S[c]),j+5)):
                for w in (ws-4,ws,ws+4):
                    for fl in (0,1):
                        v,X,Y=one(p,c,jj,fl,w)
                        if v>best[0]: best=(v,c,jj,fl,w,X,Y)
        res.append((best[0],p)+best[1:])
    return k,res
if __name__=='__main__':
    with Pool(2) as P: out=dict(P.map(shot,range(len(CUTS)-1),chunksize=1))
    pickle.dump((out,CL,CUTS),open('coarse.pkl','wb'))
    for k in sorted(out):
        print(k,CUTS[k],' | '.join('f%d %.2f %s j%d fl%d ws%d'%(r[1],r[0],CL[r[2]][-30:-4],r[3],r[4],r[5]) for r in out[k]))
