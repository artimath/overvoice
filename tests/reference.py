"""Compare local recordings. Requires numpy, scipy and FFmpeg. Never saves PCM."""
import sys, subprocess, re
import numpy as np
from scipy.signal import find_peaks

def check(path, start=0, end=None):
    args=["ffmpeg","-nostats","-loglevel","info","-i",path]
    if end: args+=["-ss",str(start),"-t",str(end-start)]
    proc=subprocess.run(args+["-ar","48000","-ac","2","-f","f32le","-"],capture_output=True,check=True)
    a=np.frombuffer(proc.stdout,dtype="<f4").reshape(-1,2).astype(np.float64)
    data=subprocess.run(["ffmpeg","-nostats","-f","f32le","-ar","48000","-ac","2","-i","-","-af","ebur128=peak=true","-f","null","-"],input=proc.stdout,capture_output=True,check=True)
    log=data.stderr.decode().split("Summary:")[-1]
    print(path.split("/")[-1],start, end, re.findall(r'(?:I|Peak|LRA):\s*([-+.\d]+)',log))
    db=lambda value:10*np.log10(np.maximum(1e-12,value))
    mono=a.mean(axis=1)
    bins=[25,65,125,250,500,2000,5000,10000,16000]
    slices=mono[:len(mono)//4800*4800].reshape(-1,4800)
    spectrum=abs(np.fft.rfft(slices*np.hanning(4800)))**2
    bands=np.array([spectrum[:,round(x/10):round(y/10)].sum(axis=1) for x,y in zip(bins,bins[1:])])
    energy=bands.sum(axis=1)
    print("band dB",np.round(db(energy/energy.sum()),1),"mono loss",round(db(np.mean(mono**2)/np.mean(a**2)),2),"crest",round(db(np.max(a*a)/np.mean(a*a)),1))
    if not end:
        # Low end, upper midrange and transient activity every four seconds.
        env=np.mean(slices**2,axis=1)
        line=lambda e: "".join(" .:!+=o0#%@"[int(np.clip(10+(db(x.mean())-db(e.max()))/1.9,0,10))] for x in np.array_split(e,round(len(e)/40)))
        for tag,e in zip(("mix","low","mid","top"),(env,bands[0]+bands[1],bands[4],bands[6])):print(tag,line(e))
        print("4s RMS",np.round(db(np.array([x.mean() for x in np.array_split(env,round(len(env)/40))]))).astype(int).tolist())
    else:
        # Correlation of low-frequency onsets in the selected phrase.
        chunks=np.lib.stride_tricks.sliding_window_view(mono,2400)[::240]
        e=np.linalg.norm(np.fft.rfft(chunks*np.hanning(2400))[:,2:7],axis=1)
        d=np.maximum(0,np.diff(e)); d-=d.mean()
        ac=np.correlate(d,d,"full")[len(d)-1:]
        peaks=find_peaks(ac[:210],distance=7)[0]
        print("bass onset periods ms",[(int(i*5),round(float(ac[i]/ac[0]),2)) for i in sorted((k for k in peaks if k>=30),key=lambda k:-ac[k])[:4]])
for spec in sys.argv[1:]:
    path,*bounds=spec.split("@")
    check(path,*map(float,bounds))
