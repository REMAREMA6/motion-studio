"""find real shot cuts in each source clip (colour-histogram jump plus pixel jump), save single-shot windows to cuts.json
usage: cuts.py SRC_DIR"""
import sys,glob,os,json,subprocess
import numpy as np
def grays(path):
    o=subprocess.run(['ffmpeg','-v','error','-i',path,'-an','-vf','fps=25,scale=96:54:flags=fast_bilinear,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    a=np.frombuffer(o,np.uint8); n=len(a)//(96*54); return a[:n*96*54].reshape(n,96*54).astype(np.float32)
def hists(path):
    o=subprocess.run(['ffmpeg','-v','error','-i',path,'-an','-vf','fps=25,scale=96:54:flags=fast_bilinear','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    a=np.frombuffer(o,np.uint8); n=len(a)//(96*54*3); a=a[:n*96*54*3].reshape(n,54*96,3)
    q=(a//32).astype(np.int32); idx=q[...,0]*64+q[...,1]*8+q[...,2]
    h=np.stack([np.bincount(i,minlength=512) for i in idx]).astype(np.float32)/(54*96)
    return h
res={}
for p in sorted(glob.glob(sys.argv[1]+'/*.mp4')):
    h=hists(p); d=np.abs(np.diff(h,axis=0)).sum(axis=1)/2
    # also 2-frame distance to catch dissolves
    d2=np.abs(h[2:]-h[:-2]).sum(axis=1)/2
    cuts=[i+1 for i in np.where(d>0.30)[0]]
    cuts+= [i+2 for i in np.where(d2>0.38)[0]]
    g=grays(p); dp=np.abs(np.diff(g,axis=0)).mean(axis=1)
    for i in range(len(dp)):
        lo=max(0,i-12); hi=min(len(dp),i+13)
        nb=np.concatenate([dp[lo:i],dp[i+1:hi]])
        if dp[i]>max(9,3.0*np.median(nb)) and dp[i]>1.8*nb.max() if len(nb) else False: cuts.append(i+1)
    cuts=sorted(set(cuts))
    # merge cuts within 3 frames
    m=[]
    for c in cuts:
        if not m or c-m[-1]>3: m.append(c)
    cuts=m
    t=[c/25 for c in cuts]; dur=len(h)/25
    bounds=[0]+t+[dur]
    wins=[(round(a,2),round(b,2)) for a,b in zip(bounds[:-1],bounds[1:]) if b-a>=3.6]
    res[os.path.basename(p)]={'dur':round(dur,1),'cuts':[round(x,2) for x in t],'windows':wins}
    print(os.path.basename(p),'dur',round(dur,1),'cuts',len(t),'windows>=3.6s',len(wins),sum(b-a for a,b in wins))
json.dump(res,open('cuts.json','w'))
