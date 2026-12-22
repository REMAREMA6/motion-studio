"""Build a synthetic video with KNOWN answers.
Hard cuts at 2.0, 3.5, 4.5, 7.0 s; freeze 5.5-7.0 s; fade to black 7.6-8.2 s; cut from black at 8.2 s.
Audio: low noise bed, digital silence 5.5-7.0 s, short clicks at the cut times.
Every source moves all the time (so the only still stretch is the made freeze).
"""
import subprocess, sys, os, numpy as np, wave
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = "25"; S = "320x180"
def seg(name, src, dur, extra=""):
    vf = "format=yuv420p" + ("," + extra if extra else "")
    subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",(f"{src}:size={S}:rate={R}" if "=" in src else f"{src}=size={S}:rate={R}"),"-t",str(dur),"-vf",vf,"-r",R,f"{out}/{name}.mp4"],check=True)
seg("s1","testsrc2",2.0); seg("s2","testsrc2",1.5,"vflip,hue=h=120"); seg("s3","mandelbrot",1.0)
seg("s4","testsrc2",2.5,"trim=duration=1.0,tpad=stop_mode=clone:stop_duration=1.5")
seg("s5","cellauto",1.2,"fade=t=out:st=0.6:d=0.6")
seg("s6","testsrc2",1.0,"negate,hue=h=240")
open(f"{out}/list.txt","w").write("".join(f"file '{out}/s{i}.mp4'\n" for i in range(1,7)))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{out}/list.txt","-c:v","libx264","-pix_fmt","yuv420p","-crf","14","-r",R,f"{out}/v.mp4"],check=True)
sr=22050; n=int(9.2*sr); rng=np.random.default_rng(3)
a=rng.normal(0,0.01,n); a[int(5.5*sr):int(7.0*sr)]=0
for t in (2.0,3.5,4.5,7.0,8.2):
    i=int(t*sr); m=int(0.06*sr); a[i:i+m]+=0.6*np.sin(2*np.pi*1000*np.arange(m)/sr)*np.hanning(m)
w=wave.open(f"{out}/a.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a,-1,1)*32767).astype("<i2").tobytes()); w.close()
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{out}/v.mp4","-i",f"{out}/a.wav","-c:v","copy","-c:a","aac","-shortest",f"{out}/test.mp4"],check=True)
# a copy with the clicks shifted away from the cuts (should NOT sync)
b=rng.normal(0,0.01,n); b[int(5.5*sr):int(7.0*sr)]=0
for t in (1.1,2.9,4.05,6.3,8.7):
    i=int(t*sr); m=int(0.06*sr); b[i:i+m]+=0.6*np.sin(2*np.pi*1000*np.arange(m)/sr)*np.hanning(m)
w=wave.open(f"{out}/b.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(b,-1,1)*32767).astype("<i2").tobytes()); w.close()
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{out}/v.mp4","-i",f"{out}/b.wav","-c:v","copy","-c:a","aac","-shortest",f"{out}/test_offsync.mp4"],check=True)
print("ok")
