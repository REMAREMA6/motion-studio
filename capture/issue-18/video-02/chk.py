import cv2,numpy as np
a=cv2.VideoCapture('video-02.mp4'); b=cv2.VideoCapture('../san/ref-02.mp4'); exec(open('cuts.py').read())
bad=[]; i=0
while True:
    ok,x=a.read(); ok2,y=b.read()
    if not ok or not ok2 or i>=416: break
    x=cv2.cvtColor(cv2.resize(x[555:1365],(96,72)),6)[4:58,15:81].astype(float)
    y=cv2.cvtColor(cv2.resize(y,(96,72)),6)[4:58,15:81].astype(float)
    if y.std()>6:
        c=np.corrcoef(x.ravel(),y.ravel())[0,1]
        if c<.6: bad.append((i,round(float(c),2)))
    i+=1
print(bad)
