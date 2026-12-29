import cv2,numpy as np,pickle,glob
cv2.setNumThreads(1)
sift=cv2.SIFT_create(1500); bf=cv2.BFMatcher()
R=cv2.VideoCapture('../san/ref-04.mp4'); C=cv2.VideoCapture(glob.glob('../clips/src-04cross*')[0])
SP=[0,None]
def getsrc(j):
    while SP[0]<=j:
        ok,f=C.read(); SP[1]=f; SP[0]+=1
    return SP[1]
def stime(i): return (i/30+(9.29 if i<26 else 10.36))*25
BOUND=[0,26,43,81,127,1033,1084]
tf={}; i=0; pairs=[]
while i<1084:
    ok,f=R.read()
    if not ok: break
    if i%5==0 or i+1 in BOUND or i in BOUND:
        m=np.full(f.shape[:2],255,np.uint8); m[230:330,:]=0; m[470:,500:]=0; m[220:350,:200]=0
        j=int(round(stime(i))); g=getsrc(j)
        k1,d1=sift.detectAndCompute(cv2.cvtColor(f,6),m); k2,d2=sift.detectAndCompute(cv2.cvtColor(g,6),None)
        if d1 is not None and len(k1)>8:
            good=[a for a,b in bf.knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]
            if len(good)>=8:
                M,inl=cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in good]),np.float32([k2[x.trainIdx].pt for x in good]),ransacReprojThreshold=4)
                n=int(inl.sum())
                if M is not None and n>=8:
                    tf[i]=(M,n)
                    if i%30==0:
                        w=cv2.warpAffine(g,M,(768,576),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR)
                        pairs.append((f[m>0].reshape(-1,3),w[m>0].reshape(-1,3),i))
    i+=1
pickle.dump((tf,pairs,BOUND),open('tfa.pkl','wb'))
for a,b in zip(BOUND,BOUND[1:]):
    v=[(k,np.hypot(tf[k][0][0,0],tf[k][0][1,0]),tf[k][0][0,2],tf[k][0][1,2],tf[k][1]) for k in tf if a<=k<b]
    print(a,b,len(v))
    for x in v[::max(1,len(v)//6)]: print('   f%d s%.2f x%.0f y%.0f n%d'%x)
