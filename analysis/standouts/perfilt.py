import sys,numpy as np;sys.path.insert(0,"analysis/standouts")
import render as R,draw
from final import T
from PIL import Image
ks=sys.argv[2].split(","); L=[]
for k in ks:
    n=int(T[k][3]/.055);c=650
    for f in ("f062","f106","f158"):
        if f not in R.S[k]: continue
        a=draw.sm(R.S[k][f][0][c-n//2:c+n//2,c-n//2:c+n//2].astype(float),max(1.0,n/300)); a=a-np.nanpercentile(a,15); s=1.48*np.nanmedian(np.abs(a[a<np.nanmedian(a)]-np.nanmedian(a)))+1e-9
        v=np.clip(np.arcsinh(a/(2*s))/np.arcsinh(max(np.nanpercentile(a,99.7),15*s)/(2*s)),0,1); L.append((f"{k} {f}",np.repeat(v[...,None],3,2)))
draw.sheet(L,sys.argv[1],9,170)
