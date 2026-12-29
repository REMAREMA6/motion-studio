import cv2,numpy as np,glob,pickle,json
from multiprocessing import Pool
cv2.setNumThreads(1)
CL=sorted(glob.glob('../newclips/src-02*'))+sorted(glob.glob('../clips/src-02*'))
def read(p,w):
    c=cv2.VideoCapture(p);L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        h,W=im.shape[:2];L.append(cv2.cvtColor(cv2.resize(im,(w,round(w*h/W)),interpolation=cv2.INTER_AREA),6))
    return L
R=read('../san/ref-02.mp4',256)   # 256x192
m=json.load(open('../san/m_02.json'))
B=[0]+[x['frame'] for x in m] if False else None
cuts=[0]
exec(open('cuts.py').read())
S=[read(p,160) for p in CL]; S2=[read(p,320) for p in CL]
FL=[[x[:,::-1] for x in s] for s in S]
x0,x1,y0,y1=.16,.84,.05,.80
def crop(g,w,h):
    q=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA)
    return q[int(h*y0):int(h*y1),int(w*x0):int(w*x1)]
def one(a,c,j,fl,ws,sr):
    """a=ref frame; template scaled so the full ref width = ws px of src"""
    t=crop(R[a],ws,int(ws*.75)); im=sr[c][j]
    if t.shape[0]>im.shape[0] or t.shape[1]>im.shape[1]: return (-2,0,0)
    if t.std()<3: return (-2,0,0)
    r=cv2.matchTemplate(im,t,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(r)
    return (v,l[0]-int(ws*x0),l[1]-int(int(ws*.75)*y0))
def shot(k):
    a,b=CUTS[k],CUTS[k+1]
    probes=sorted({a+int((b-a)*x) for x in (.25,.5,.75)})
    res=[]
    for p in probes:
        best=(-2,)
        for c in range(len(CL)):
            for j in range(0,len(S[c]),3):
                for fl,sr in ((0,S),(1,FL)):
                    for ws in (50,58,66,74,84,96,110,128):
                        v,x,y=one(p,c,j,fl,ws,sr)
                        if v>best[0]: best=(v,p,c,j,fl,ws,x,y)
        res.append(best)
    return k,res
if __name__=='__main__':
    with Pool(2) as P: out=dict(P.map(shot,range(len(CUTS)-2),chunksize=1))
    pickle.dump((out,CL,CUTS),open('coarse.pkl','wb'))
    for k in sorted(out):
        b=max(out[k]); print(k+1,CUTS[k],'%.2f'%b[0],CL[b[2]].split('/')[-1][7:14],b[3],'fl' if b[4] else '',b[5],' | '+' '.join('%.2f:%d:%d'%(r[0],r[2],r[3]) for r in out[k]))
