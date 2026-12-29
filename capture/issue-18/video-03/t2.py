import cv2,numpy as np,pickle
exec(open('t.py').read().split("R=read")[0])
rows,CL,SHOT=pickle.load(open('track.pkl','rb'))
R=read('../san/ref-03.mp4',384)
def idx(s): return next(i for i,p in enumerate(CL) if s in p)
def dp(k,c,j0,j1,wss):
    S=read(CL[c],480)[j0:j1]; a,b=CUTS[k],CUTS[k+1]; n=len(S)
    V=np.full((b-a,n),-1.0); I={}
    for t,i in enumerate(range(a,b)):
        T=[]
        for w in wss:
            hs=round(w*4/3); q=cv2.resize(R[i],(w,hs),interpolation=cv2.INTER_AREA)
            y0,y1,x0,x1=int(hs*.26),int(hs*.87),int(w*.16),int(w*.84); T.append((q[y0:y1,x0:x1],w,x0,y0))
        for j in range(n):
            for tm,w,x0,y0 in T:
                if tm.shape[0]>S[j].shape[0] or tm.shape[1]>S[j].shape[1]: continue
                _,v,_,l=cv2.minMaxLoc(cv2.matchTemplate(S[j],tm,5))
                if v>V[t,j]: V[t,j]=v; I[t,j]=(w,l[0]-x0,l[1]-y0)
    # time only moves forward, at most 4 source frames per output frame
    D=V[0].copy(); B=np.zeros(V.shape,int)
    for t in range(1,b-a):
        N=np.empty(n)
        for j in range(n):
            lo=max(0,j-4); m=lo+int(np.argmax(D[lo:j+1]-.004*np.abs(j-np.arange(lo,j+1)-1))); B[t,j]=m
            N[j]=D[m]-.004*abs(j-m-1)+V[t,j]
        D=N
    j=int(np.argmax(D)); path=[]
    for t in range(b-a-1,-1,-1): path.append(j); j=B[t,j]
    path=path[::-1]
    for t,i in enumerate(range(a,b)):
        j=path[t]; w,X,Y=I[t,j]; rows[i]=(k,c,0,j+j0,w,X,Y,V[t,j])
    v=[V[t,path[t]] for t in range(b-a)]
    print(k,CL[c][-25:],'corr med %.2f min %.2f'%(np.median(v),min(v)),'j',[p+j0 for p in path][::4])
dp(3,idx('0145-0159'),0,110,(168,180,192,204,216,232,252))
dp(11,idx('0019-0023'),0,100,(150,162,174,186,198,210))
pickle.dump((rows,CL,SHOT),open('track.pkl','wb'))
