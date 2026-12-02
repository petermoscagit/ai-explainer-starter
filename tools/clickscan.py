# Finds mouth clicks in a voice take: short high-frequency spikes inside pauses.
# Usage: python3 clickscan.py <take>.wav   (prints time, spike strength, level around it)
# Listen to each hit before fixing. A fix that worked (Oct 2026): duck the click
# 30 dB over about 9 ms with 1.5 ms ramps (ffmpeg volume filter with enable='between(t,a,b)').
# Compare video audio against video audio; the raw WAV vs the encoded cut gives false differences.
import sys,wave,array,math
w=wave.open(sys.argv[1]); sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels()
a=array.array('h'); a.frombytes(w.readframes(n))
if ch>1: a=a[::ch]
W=int(sr*0.003); m=len(a)//W
hf=[0.0]*m; fb=[0.0]*m
for k in range(m):
    s=a[k*W:(k+1)*W]; p=s[0]; h=0; f=0
    for v in s:
        d=v-p; h+=d*d; f+=v*v; p=v
    hf[k]=math.sqrt(h/W)+1e-6; fb[k]=math.sqrt(f/W)+1e-6
def db(x): return 20*math.log10(x/32768)
res=[]
for k in range(15,m-15):
    nb=hf[k-15:k-2]+hf[k+3:k+16]; nb.sort(); med=nb[len(nb)//2]
    if hf[k]>8*med:
        # surrounding level (excluding spike +-2 windows) must be pause-like
        around=fb[k-12:k-2]+fb[k+3:k+13]
        lvl=db(math.sqrt(sum(x*x for x in around)/len(around)))
        if lvl<-45: res.append((k*W/sr, hf[k]/med, db(fb[k]), lvl))
last=-1
for t,r,pk,l in res:
    if t-last>0.05: print(f"{int(t//60)}:{t%60:05.2f}  ({t:7.2f}s)  x{r:5.1f}  click {pk:6.1f} dBFS  around {l:6.1f} dBFS")
    last=t
