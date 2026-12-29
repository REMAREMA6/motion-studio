import cv2,numpy as np,pickle
from multiprocessing import Pool
exec(open('m.py').read().split("def shot")[0])
out,CL,CUTS=pickle.load(open('coarse.pkl','rb'))
FL2=[[x[:,::-1] for x in s] for s in S2]
def track(k):
    a,b=CUTS[k],CUTS[k+1]
    res=[r for r in out.get(k,[]) if len(r)>2]
    if not res: return k,None
    probes=sorted({a+int((b-a)*x) for x in (.25,.5,.75)})
    best=max(res,key=lambda r:r[0]); _,p0,c,j0,fl,ws,_,_=best
    same=[(r[1],r[3]) for r in res if r[2]==c and r[4]==fl and abs(r[5]-ws)<=20 and r[0]>best[0]-.2]
    fps=cv2.VideoCapture(CL[c]).get(5); k0=fps/29.97
    if len(same)>1:
        sl=np.polyfit([s[0] for s in same],[s[1] for s in same],1)[0]
        if not 0<=sl<=k0*2.5: sl=k0
    else: sl=k0
    sr=FL2 if fl else S2; rows=[]; step=1 if b-a<30 else 2
    for i in range(a+1 if b-a>3 else a,b,step):
        pj=int(round(j0+(i-p0)*sl))
        cand=[(one(i,c,j,0,w,sr),j,w) for j in range(max(0,pj-8),min(len(sr[c]),pj+9)) for w in (2*ws-8,2*ws,2*ws+8)]
        if not cand: continue
        (v,x,y),j,w=max(cand)
        rows.append((i,j,v,w,x,y))
    return k,(c,fl,sl,rows)
if __name__=='__main__':
    with Pool(2) as P: T=dict(P.map(track,range(len(CUTS)-2),chunksize=1))
    pickle.dump(T,open('track.pkl','wb'))
    for k in sorted(T):
        if T[k] and T[k][3]:
            c,fl,sl,rows=T[k]; print(k+1,'%.2f'%np.median([r[2] for r in rows]),c,fl,'sl %.2f'%sl,end='; ')
