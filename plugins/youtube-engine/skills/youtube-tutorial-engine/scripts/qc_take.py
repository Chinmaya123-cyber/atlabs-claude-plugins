#!/usr/bin/env python3
# Compare an H3 take's own audio with the voice clip it was given: lag and how closely the recording was reused.
# usage: qc_take.py <take.mp4> <voice.wav>   (needs numpy: use the venv from check_setup.sh)
import sys, wave, subprocess, numpy as np
sys.dont_write_bytecode = True
from numpy.fft import rfft, irfft
def load(p):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-vn","-ar","16000","-ac","1","-f","s16le","-"],capture_output=True)
    return np.frombuffer(r.stdout,dtype=np.int16).astype(np.float32)/32768
a=load(sys.argv[1]); b=load(sys.argv[2])
N=1<<int(np.ceil(np.log2(len(a)+len(b))))
x=irfft(rfft(a,N)*np.conj(rfft(b,N)),N); j=int(x.argmax()); lag=j if j<N//2 else j-N
peak=x.max()/np.sqrt((a**2).sum()*(b**2).sum())
def env(v,h=160):
    n=len(v)//h; e=np.sqrt((v[:n*h].reshape(n,h)**2).mean(1)); return e-e.mean()
ea,eb=env(a),env(b); c=np.correlate(ea,eb,'full'); k=int(c.argmax())-(len(eb)-1)
print(f"{sys.argv[1]}: waveform lag {lag/16000*1000:+.0f} ms, match {peak:.2f} (1.00 = identical recording); loudness-shape lag {k*10:+d} ms, match {c.max()/np.sqrt((ea**2).sum()*(eb**2).sum()):.2f}")
