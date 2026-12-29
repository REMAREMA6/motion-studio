import cv2,numpy as np,glob,pickle
R=[];c=cv2.VideoCapture('../san/ref-01.mp4')
while True:
    ok,im=c.read()
    if not ok: break
    R.append(cv2.cvtColor(im[256:768],cv2.COLOR_BGR2GRAY))
def load(p):
    c=cv2.VideoCapture(p);L=[]
    while True:
        ok,im=c.read()
        if not ok: break
        h,w=im.shape[:2];L.append(cv2.cvtColor(cv2.resize(im,(640,round(640*h/w)),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
    return L
N=lambda k:glob.glob('../newclips/src-01-'+k+'*')[0]
P={1:glob.glob('../clips/src-01speech*')[0],2:N('GNGCav9fRhc-0218'),3:N('GNGCav9fRhc-0145'),4:N('aKupiJzvWDA-0303'),5:N('3xy4FrFC_NI-0112'),6:N('GNGCav9fRhc-0145'),7:N('_95PnZKlxok-0004'),8:N('aKupiJzvWDA-0523'),9:N('_UNXlDuTTpk'),10:N('3xy4FrFC_NI-0000'),11:N('3xy4FrFC_NI-0112'),12:N('aKupiJzvWDA-0458'),13:N('V_RJ'),14:N('GNGCav9fRhc-0145'),15:N('zpN7'),16:N('aKupiJzvWDA-0443'),17:N('3xy4FrFC_NI-0000'),18:N('3xy4FrFC_NI-0008'),19:N('aKupiJzvWDA-0343'),20:N('_95PnZKlxok-0054'),21:N('qfbx'),22:glob.glob('../clips/src-01jaguar*')[0]}
B=[0,306,319,331,344,356,369,382,394,406,419,431,444,460,469,482,494,506,519,531,544,556,606]
def tm(i,img,scales,top=108):
    t=cv2.resize(R[i],(144,128),interpolation=cv2.INTER_AREA)[2:top,2:142]
    if i<306: t=t.copy()
    best=(-2,0,0,0)
    for s in scales:
        r=cv2.resize(img,None,fx=s/4,fy=s/4,interpolation=cv2.INTER_AREA)
        if r.shape[0]<t.shape[0] or r.shape[1]<t.shape[1]: continue
        m=cv2.matchTemplate(r,t,cv2.TM_CCOEFF_NORMED); _,v,_,l=cv2.minMaxLoc(m)
        if v>best[0]: best=(v,s,(2-l[0])*4,(2-l[1])*4)   # ref = s*src + t
    return best
out={}
import sys
for n in range(1,23):
    a,b=B[n-1],B[n];src=load(P[n])
    if n==6: out[n]=None;continue
    rows=[]
    if n==1:
        s0=2.1
        for i in range(0,306,2):
            top=60
            cands=[]
            for j in (i+127,i+128,i+126):
                if 0<=j<len(src): cands.append((tm(i,src[j],np.arange(1.7,3.2,0.04),top),j))
            (v,s,tx,ty),j=max(cands)
            rows.append((i,j,v,s,tx,ty))
    else:
        probes=[a+int((b-a)*x) for x in ((.4,.6,.8) if n!=22 else (.3,.4,.5))]
        first=[]
        for i in probes:
            (v,s,tx,ty),j=max((tm(i,src[j],np.arange(1.3,3.0,0.08)),j) for j in range(0,len(src),2))
            first.append((v,i,j,s))
        v,i0,j0,s0=max(first)
        fps=cv2.VideoCapture(P[n]).get(5);k=fps/30
        for i in range(a+2,b-1 if n<22 else 586,1 if n<22 else 3):
            pj=int(round(j0+(i-i0)*k))
            js=[j for j in range(pj-6,pj+7) if 0<=j<len(src)]
            if not js: continue
            (v,s,tx,ty),j=max((tm(i,src[j],np.arange(s0-.14,s0+.15,0.02)),j) for j in js)
            rows.append((i,j,v,s,tx,ty))
    out[n]=rows
    vs=[r[2] for r in rows]
    print(n,len(rows),'corr med %.2f'%np.median(vs),'s %.2f-%.2f'%(min(r[3] for r in rows),max(r[3] for r in rows)),'j',rows[0][1],rows[-1][1],flush=True)
pickle.dump((out,P,B),open('track.pkl','wb'))
