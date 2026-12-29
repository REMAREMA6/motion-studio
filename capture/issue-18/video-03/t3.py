import cv2,numpy as np,pickle
exec(open('t.py').read().split("R=read")[0])
rows,CL,SHOT=pickle.load(open('track.pkl','rb'))
R=read('../san/ref-03.mp4',288)
c=next(i for i,p in enumerate(CL) if '0145-0159' in p)
S=read(CL[c],480)[:130]
def norm(a):
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1); m=cv2.blur(a,(41,41)); sd=np.sqrt(cv2.blur((a-m)**2,(41,41)))+8
    return (a-m)/sd
ids=list(range(121,169)); n=len(S)
R3=read('../san/ref-03.mp4',384)
NS=[norm(s) for s in S]
V=np.zeros((len(ids),n));G={}
for t,i in enumerate(ids):
    T=[]
    for w in (180,192,204,216,230,246):
        hs=round(w*4/3); q=cv2.resize(R3[i],(w,hs),interpolation=cv2.INTER_AREA)
        y0,y1,x0,x1=int(hs*.26),int(hs*.87),int(w*.10),int(w*.88); T.append((q[y0:y1,x0:x1],w,x0,y0))
    rn=norm(R[i])[96:315,11:259]
    for j in range(n):
        best=(-2,)
        for tm,w,x0,y0 in T:
            if tm.shape[0]>S[j].shape[0]: continue
            _,v,_,l=cv2.minMaxLoc(cv2.matchTemplate(S[j],tm,5))
            if v>best[0]: best=(v,w,l[0]-x0,l[1]-y0)
        v,w,X,Y=best; G[t,j]=(w,X,Y); q=288/w
        o=cv2.warpAffine(NS[j],np.float32([[q,0,-X*q],[0,q,-Y*q]]),(288,384))[96:315,11:259]
        e=np.abs(o-rn); V[t,j]=-np.sort(e,axis=None)[-e.size//5:].mean()
D=V[0].copy();B=np.zeros(V.shape,int)
for t in range(1,len(ids)):
    N=np.empty(n)
    for j in range(n):
        lo=max(0,j-3);m=lo+int(np.argmax(D[lo:j+1]));B[t,j]=m;N[j]=D[m]+V[t,j]-.01*abs(j-m-1)
    D=N
j=int(np.argmax(D));path=[]
for t in range(len(ids)-1,-1,-1): path.append(j);j=B[t,j]
path=path[::-1]
print(path[::3],'err %.2f'%-np.mean([V[t,p] for t,p in enumerate(path)]))
for t,i in enumerate(ids): r=list(rows[i]);r[3]=path[t];r[4],r[5],r[6]=G[t,path[t]];rows[i]=tuple(r)
pickle.dump((rows,CL,SHOT),open('track.pkl','wb'))
