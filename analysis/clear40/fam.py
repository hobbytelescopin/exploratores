import re,glob,sys,numpy as np,draw
from PIL import Image
def mos(reg,F,b=4):
    """Join tiles; offsets between tiles solved from their 100-pixel overlaps, then sky set by the darkest corner."""
    D={}
    for f in glob.glob(f"bin/1089/s_{reg}*.npy"):
        if ".tmp" in f: continue
        m=re.search(r"x(\d+)y(\d+)_(f\d+)\.npy",f); D[int(m[1]),int(m[2]),m[3]]=np.load(f).astype(np.float32)
    X=sorted({k[0] for k in D});Y=sorted({k[1] for k in D}); s=2400//b; O=[]
    for f in F:
        T=[(x,y) for x,y,g in D if g==f]; A=[];B=[]
        for i,(x,y) in enumerate(T):
            for dx,dy in((1,0),(0,1)):
                if (x+dx,y+dy) not in T: continue
                p,q=D[x,y,f],D[x+dx,y+dy,f]; u,v=(p[:,2400:],q[:,:100]) if dx else (p[2400:],q[:100])
                d=u-v; d=d[np.isfinite(d)]
                if len(d)<3000: continue
                r=np.zeros(len(T)); r[i]=1; r[T.index((x+dx,y+dy))]=-1; A.append(r); B.append(np.median(d))
        off=np.linalg.lstsq(np.array(A+[np.ones(len(T))*.01]),np.array(B+[0]),rcond=None)[0]; print(f,dict(zip(T,off.round(3))))
        W=np.full((s*(Y[-1]-Y[0]+1),s*(X[-1]-X[0]+1)),np.nan,np.float32)
        for (x,y),o in zip(T,off):
            d=D[x,y,f][50:2450,50:2450]-o; W[(y-Y[0])*s:(y-Y[0]+1)*s,(x-X[0])*s:(x-X[0]+1)*s]=np.nanmean(d.reshape(s,b,s,b),axis=(1,3))
        O.append(W)
    return O
def pic(I,out,wt,k,hi,ex,q=3):
    J=[(a-np.nanpercentile(a,q))*w for a,w in zip(I,wt)]
    from exploratores.colour import composite
    L=np.nanmean(J,0); n=np.median([1.48*np.nanmedian(np.abs(j[2:]-j[:-2]))/1.41 for j in J]); im=composite(*J,k*n,np.nanpercentile(L,hi),ex)
    p=Image.fromarray((np.nan_to_num(im)[::-1]*255).astype(np.uint8)); print(p.size); p.thumbnail((1300,1300)); p.save(out)
if __name__=="__main__":
    import warnings; warnings.filterwarnings("ignore")
    I=mos(sys.argv[1],sys.argv[2].split(",")); np.save("mos_"+sys.argv[1]+".npy",np.array(I)); pic(I,sys.argv[3],(1,1.2,2.2),1,99.7,1.3)
