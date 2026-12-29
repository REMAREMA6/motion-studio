import cv2,numpy as np,pickle
exec(open('m.py').read().split("def read")[0])
out,CL,_=pickle.load(open('coarse.pkl','rb'))
K=25/24.917
def read(p,w):
    c=cv2.VideoCapture(p);L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        L.append(cv2.cvtColor(cv2.resize(im,(w,round(w*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA),6))
    return L
R=read('../san/ref-03.mp4',384)
SHOT={}
for k in range(len(CUTS)-1):
    if k==5: continue
    best=max(out[k],key=lambda r:r[0])
    if k==11: best=max([r for r in out[k] if '0019-0023' in CL[r[2]]],key=lambda r:r[0])
    v,p,c,j,fl,ws,_,_=best; SHOT[k]=(c,fl,j-p*K,ws*3)
C={}
rows={}
for k,(c,fl,off,ws0) in SHOT.items():
    if c not in C: C[c]=read(CL[c],480)
    S=C[c]; ws=ws0
    for i in range(CUTS[k],CUTS[k+1]):
        cand=[]
        pj=int(round(off+i*K))
        for j in range(max(0,pj-2),min(len(S),pj+3)):
            for w in (ws-6,ws,ws+6):
                hs=round(w*4/3); q=cv2.resize(R[i],(w,hs),interpolation=cv2.INTER_AREA)
                a,b,x0,x1=int(hs*.26),int(hs*.87),int(w*.16),int(w*.84); t=q[a:b,x0:x1]
                im=S[j][:,::-1] if fl else S[j]
                if t.shape[0]>im.shape[0] or t.shape[1]>im.shape[1] or t.std()<3: continue
                _,v,_,l=cv2.minMaxLoc(cv2.matchTemplate(im,t,5))
                cand.append((v,j,w,l[0]-x0,l[1]-a))
        if cand:
            v,j,w,X,Y=max(cand); rows[i]=(k,c,fl,j,w,X,Y,v)
            if v>.7: ws=w
pickle.dump((rows,CL,SHOT),open('track.pkl','wb'))
for k in SHOT:
    r=[rows[i] for i in range(CUTS[k],CUTS[k+1]) if i in rows]
    v=np.array([x[7] for x in r]); off=[x[3]-i*K for i,x in zip(range(CUTS[k],CUTS[k+1]),r)]
    print(k,len(r),'corr med %.2f min %.2f'%(np.median(v),v.min()),'off %.0f..%.0f'%(min(off),max(off)),'ws %d..%d'%(min(x[4] for x in r),max(x[4] for x in r)))
