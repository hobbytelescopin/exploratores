import sys,re,glob,os,numpy as np,pickle,warnings,time

from scipy.ndimage import gaussian_filter,label,find_objects,median_filter,zoom,binary_dilation,uniform_filter,map_coordinates
from concurrent.futures import ProcessPoolExecutor
warnings.filterwarnings("ignore")
prog=sys.argv[1]; mode=sys.argv[2]
D={}
for f in glob.glob(f"bin/{prog}/*.npy"):
    if ".tmp" in f: continue
    m=re.search(r"(\d+[pm]\d+)x(\d+)y(\d+)_(f\d+)",f)
    if prog=="1061" and int(m[3])<54: continue
    D[(m[1],int(m[2]),int(m[3]),m[4])]=f
def rd(c,f):
    d=np.load(D[(*c,f)]).astype(np.float32); return d
def loc(d,b=50):
    n=d.shape[0]//b; z=d[:n*b,:n*b].reshape(n,b,n,b).transpose(0,2,1,3).reshape(n,n,-1); g=np.nanpercentile(z,35,axis=2); m=~np.isfinite(g); g[m]=np.nanmedian(g); g=median_filter(g,5); return zoom(g,b,order=1)
def sig(d): v=d[np.isfinite(d)][::7]; m=np.median(v); return 1.48*np.median(np.abs(v[v<m]-m))
Y,X=np.mgrid[-34:35,-34:35]; R=np.hypot(X,Y)
TH=np.deg2rad(np.arange(0,360,5)); RR=np.arange(5,33)
def lens(c):
    if (*c,"f158") not in D or (*c,"f062") not in D: return []
    a,b=rd(c,"f158"),rd(c,"f062"); bad=~np.isfinite(a+b); 
    if bad.mean()>.95: return []
    a=a-loc(a); b=b-loc(b); a[bad]=0;b[bad]=0; sa,sb=sig(a),sig(b)
    A=gaussian_filter(a,1.2);Bs=gaussian_filter(b,1.0); nb=sig(Bs)
    from scipy.ndimage import maximum_filter
    pk=np.argwhere((A==maximum_filter(A,9))&(A>max(25*sa,.5))); o=[]
    for y,x in pk:
        if min(x,y)<40 or max(x,y)>2460: continue
        s1=a[y-34:y+35,x-34:x+35]; s2=Bs[y-34:y+35,x-34:x+35]
        fa=s1[R<4].sum(); fb=b[y-34:y+35,x-34:x+35][R<4].sum()
        core=fb/fa
        if core>0.22 or core<.005 or s1.max()>60: continue
        if (R[s1>s1[34,34]*.6]>9).any(): continue
        P=map_coordinates(s2,[34+RR[:,None]*np.sin(TH),34+RR[:,None]*np.cos(TH)],order=1)
        res=P-np.median(P,axis=1,keepdims=True); 
        hit=res>3.0*nb; best=(0,0,0)
        if hit[20:].mean()>.12 or np.median(P[-4:])>6*nb: continue
        PA=map_coordinates(A[y-34:y+35,x-34:x+35],[34+RR[:,None]*np.sin(TH),34+RR[:,None]*np.cos(TH)],order=1); ra=PA-np.median(PA,axis=1,keepdims=True)
        # allow a one-pixel wobble in radius
        h2=hit[:-1]|hit[1:]
        for i,row in enumerate(h2[:18]):
            r2=np.concatenate([row,row]);run=mx=0
            for v in r2:
                run=run+1 if v else 0; mx=max(mx,run)
            mx=min(mx,72)
            if mx*5<40 or mx*5>330: continue
            sel=row; exc=np.maximum(res[i],res[i+1])[sel].mean(); col=exc/max(np.maximum(ra[i],ra[i+1])[sel].mean(),sa*.7)
            L=np.deg2rad(mx*5)*RR[i]
            if col<core*2.2 or exc>40*nb: continue
            lo,hi=max(i-5,0),min(i+6,len(RR)-1)
            if max(res[lo][sel].mean() if lo<i-2 else -9,res[hi][sel].mean() if hi>i+2 else -9)>.45*exc: continue
            sc=L*min(exc/nb,12)/(1+4*max(0,(ra[4:20]>4*sa).mean()-.05)*5)
            if sc>best[0]: best=(sc,RR[i],mx*5,col)
        if best[0]>0: o.append((float(best[0]),c,int(x),int(y),best[1]*.11,best[2],float(core),float(best[3]),float(A[y,x])))
    return o
def lsb(c):
    """Broad, faint light in both filters after every compact source is masked. 0.44 arcsec pixels."""
    fs=[f for f in ("f158","f062") if (*c,f) in D]
    if len(fs)<2: return []
    I=[];M=np.zeros((625,625),bool)
    for f in fs:
        d=rd(c,f).reshape(625,4,625,4); d=np.nanmean(d,axis=(1,3)); bad=~np.isfinite(d)
        if bad.mean()>.9: return []
        z=d[:600,:600].reshape(12,50,12,50).transpose(0,2,1,3).reshape(12,12,-1); g=np.nanpercentile(z,35,axis=2); g[~np.isfinite(g)]=np.nanmedian(g); d=d-np.pad(zoom(median_filter(g,3),50,order=1),((0,25),(0,25)),mode="edge")
        d[bad]=0; M|=bad|(gaussian_filter(d,.8)>5*sig(gaussian_filter(d,.8))); I.append(d)
    M=binary_dilation(M,iterations=1); W=(~M).astype(np.float32); w=gaussian_filter(W,6); wb=np.maximum(gaussian_filter(W,30),.02)
    S=[]
    for d in I:
        e=d*W; g=gaussian_filter(e,6)/np.maximum(w,.02)-gaussian_filter(e,30)/wb; ok=w>.35; S.append(g/(1.48*np.median(np.abs(g[ok]-np.median(g[ok])))))
    q=np.minimum(S[0],S[1]*1.3); q[w<.45]=-9
    from scipy.ndimage import maximum_filter
    ang=np.deg2rad(np.arange(0,360,30)); o=[]
    for y,x in np.argwhere((q==maximum_filter(q,25))&(q>3)):
        if min(x,y)<30 or max(x,y)>595: continue
        ok=True
        for i in (0,1):  # a blob: fainter in every direction, not the slope of a halo
            e=I[i]*W; g=gaussian_filter(e[max(0,y-60):y+61,max(0,x-60):x+61],3); n=gaussian_filter(W[max(0,y-60):y+61,max(0,x-60):x+61],3); g=np.where(n>.15,g/np.maximum(n,.15),np.nan); cy,cx=min(60,y),min(60,x)
            r=[g[np.clip(int(cy+28*np.sin(t)),0,g.shape[0]-1),np.clip(int(cx+28*np.cos(t)),0,g.shape[1]-1)] for t in ang]; r=np.array(r); c0=np.nanmean(g[cy-2:cy+3,cx-2:cx+3])
            if np.isfinite(r).sum()<8 or not c0>np.nanmax(r)+.15*abs(c0-np.nanmedian(r)): ok=False
        if ok: o.append((float(q[y,x]),c,int(4*x),int(4*y),float(S[0][y,x]),float(S[1][y,x]),float(w[y,x])))
    return o
if __name__=="__main__":
    cells=sorted({k[:3] for k in D}); t=time.time()
    with ProcessPoolExecutor(4) as ex: r=[z for q in ex.map(lens if mode=="lens" else lsb,cells) for z in q]
    r.sort(reverse=True)
    # remove repeats from tile overlap
    keep=[]
    for z in r:
        gx=(z[1][1]*2400+z[2],z[1][2]*2400+z[3])
        if all(z[1][0]!=k[1][0] or abs(gx[0]-(k[1][1]*2400+k[2]))+abs(gx[1]-(k[1][2]*2400+k[3]))>25 for k in keep[:400]): keep.append(z)
    pickle.dump(keep,open(f"hunt_{prog}_{mode}.pkl","wb")); print(len(cells),len(r),len(keep),time.time()-t); [print(*k) for k in keep[:12]]
