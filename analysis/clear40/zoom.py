import sys,numpy as np,col,rank
from PIL import Image,ImageDraw
S=col.load(); T=[(int(a.split(":")[0]),float(a.split(":")[1])) for a in sys.argv[2:]]
F=("f184","f158","f129","f106","f087","f062"); px=300
W=Image.new("L",(px*6,px*len(T))); D=ImageDraw.Draw(W)
from scipy.ndimage import gaussian_filter
for r,(i,w) in enumerate(T):
    n=int(w/.055)//2
    for c,f in enumerate(F):
        if f not in S[i]: continue
        a=S[i][f][0][500-n:500+n,500-n:500+n].astype(float)
        if not np.isfinite(a).any(): continue
        W.paste(rank.grey(a,px-3,.12,99.8),(c*px,r*px)); D.text((c*px+4,r*px+2),f"{i} {f} x{S[i][f][1]}",fill=255)
W.save(sys.argv[1])
