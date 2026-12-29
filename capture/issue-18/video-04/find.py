import cv2,numpy as np,glob,pickle
from multiprocessing import Pool
cv2.setNumThreads(1)
CL=sorted(glob.glob('../clips/src-04trent*'))
T=[34.43,36.13,36.57,37.03,37.37,37.87,38.17,38.67,39.47,39.97,40.37,40.63,41.17,41.53,41.97,42.33,42.8,43.63,43.9,44.8,45.3,46.13,46.53,46.97,47.37,47.83,48.23,48.63,49.0,49.5,49.9,50.33,50.7,51.17,51.53,51.97,52.8,53.2,53.63,53.97,54.47,54.9,55.3,55.67,56.1,57.37,57.83,58.2,59.43,59.83,60.33,60.67,61.17,61.5,61.97,62.7]
B=[round(t*30) for t in T[1:]]
def read(p):
    c=cv2.VideoCapture(p);L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        L.append(cv2.cvtColor(cv2.resize(im,(200,113),interpolation=cv2.INTER_AREA),6))
    return L
R=[]
c=cv2.VideoCapture('../san/ref-04.mp4')
while True:
    ok,f=c.read()
    if not ok: break
    R.append(cv2.cvtColor(f,6))
S=[read(p) for p in CL]
def one(a,ci,j,ws):
    hs=round(ws*.75); q=cv2.resize(R[a],(ws,hs),interpolation=cv2.INTER_AREA)
    t=q[int(hs*.08):int(hs*.8),int(ws*.08):int(ws*.92)]
    im=S[ci][j]
    if t.shape[0]>im.shape[0] or t.shape[1]>im.shape[1] or t.std()<3: return -2,0,0
    _,v,_,l=cv2.minMaxLoc(cv2.matchTemplate(im,t,cv2.TM_CCOEFF_NORMED))
    return v,l[0]-int(ws*.08),l[1]-int(hs*.08)
def shot(k):
    a,b=B[k],B[k+1]; res=[]
    for x in (.3,.7):
        p=a+int((b-a)*x); C=[]
        for ci in range(len(S)):
            for j in range(0,len(S[ci]),4):
                for ws in (100,120,136,150):
                    v=one(p,ci,j,ws)[0]; C.append((v,ci,j,ws))
        C.sort(reverse=True); best=(-2,0,0,150)
        for v,ci,j,ws in C[:30]:
            for jj in range(max(0,j-3),min(len(S[ci]),j+4)):
                for w in (ws-8,ws,ws+8):
                    v2=one(p,ci,jj,w)[0]
                    if v2>best[0]: best=(v2,ci,jj,w)
        res.append((p,)+best)
    return k,res
if __name__=='__main__':
    out={}
    with Pool(2) as P:
        for k,r in P.imap(shot,range(len(B)-1)):
            out[k]=r; print(k,B[k],B[k+1],' | '.join('f%d %.2f c%d j%d w%d'%r_ for r_ in r),flush=True)
            pickle.dump((out,CL,B),open('find.pkl','wb'))
