import sys,pickle,os;sys.path.insert(0,"analysis/standouts")
import numpy as np,draw
from final import T,F
from exploratores.colour import colour_pair
S={}
for p in F:
    try: S.update(pickle.load(open(f"final_{p}.pkl","rb")))
    except FileNotFoundError: pass
# per-target look: smoothing in pixels, faint level in noise units, brightest percentile
LOOK={k:(.8,2.2,99.7) for k in T}
for k in T:
    if T[k][3]<=14: LOOK[k]=(.9,3,99.9)
    if k[0]=="g": LOOK[k]=(2.5,1.2,97)
LOOK.update(m5=(1.5,1.2,99.3),m7=(1.5,1.2,99.3),m8=(1.8,1.2,99.3),m6=(1.4,1.2,99.4),m4=(1.2,1.6,99.5),o2=(1.4,1.3,99.6),o7=(1.6,1.2,99.4),o8=(1.4,1.3,99.6),o11=(.7,4,99.7),g6=(1.5,2,99),g2=(1.8,1.6,98.5),x4=(1.2,2.2,99.9),x5=(1.1,2.2,99.8),l3=(.9,2.5,99.9))
FETCHED={'m1':(52.6857,-52.1485),'o4':(52.8040,-52.4335),'o5':(58.2470,-49.3420)}  # centres the stamps were cut on
def make(k,crop=None):
    p,_,_,w=T[k]; d=S[k]; n=int(w/.055); cx=cy=650; I=[]
    if k in FETCHED:
        r0,d0=FETCHED[k]; cx+=int(round(-(T[k][1]-r0)*np.cos(np.radians(d0))*3600/.055)); cy+=int(round((T[k][2]-d0)*3600/.055))
    sm,kk,hi=LOOK[k]
    for f in ("f158","f106","f062"):
        if f in d: I.append(d[f][0][cy-n//2:cy+n//2,cx-n//2:cx+n//2].astype(float))
        else: I.append(None)
    wt=(1,1.2,2.4) if I[1] is not None else (1,1,2.4)
    if I[1] is None: I[1]=(I[0]+2.4*I[2])/2
    J=[];
    for a,q in zip(I,wt): J.append(draw.sm(a-np.nanpercentile(a,8 if k in("m8","m5","g6","m7") else 15),sm)*q)
    L=np.nanmean(J,0); v=L[np.isfinite(L)]; m=np.median(v); s=1.48*np.median(np.abs(v[v<m]-m)); 
    raw=[draw.sm(a,sm) for a in I]; 
    # pixel noise after smoothing, from neighbour differences (immune to galaxy light)
    s=np.median([1.48*np.nanmedian(np.abs(x[8:]-x[:-8]))/1.41*q for x,q in zip(raw,wt)])
    b=max(np.nanpercentile(L,hi),14*s)
    return colour_pair(*[x+.2*s for x in J],kk*s,b,1.5)
if __name__=="__main__":
    L=[(f"{k} {T[k][3]}\"",make(k)[0]) for k in T if k in S and (len(sys.argv)<2 or k in sys.argv[1].split(","))]
    for j in range(0,len(L),20): draw.sheet(L[j:j+20],f"fin_{j//20}.png",5,310)
    print(len(L))
    for k in ("g1","g2","g3","g4","g5","g6"):
        for f in ("f062","f158"):
            a=S[k][f][0]; 
    
