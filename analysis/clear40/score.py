"""Rank stamps: ring score (light that rises again outwards), and structure (light not in a smooth ellipse)."""
import pickle,glob,numpy as np,os,sys
from scipy.ndimage import gaussian_filter,label
from concurrent.futures import ProcessPoolExecutor
L=pickle.load(open("tri.pkl","rb"))
def one(f):
    out=[]
    for i,s in pickle.load(open(f,"rb")).items():
        s=s[:s.shape[0]//2*2,:s.shape[0]//2*2].astype(float); h=s.shape[0]//2; nanf=np.isnan(s).mean()
        if nanf>.3 or np.isnan(s[h-6:h+6,h-6:h+6]).any(): out.append((i,"edge",0,0,0,0));continue
        s=s-np.nanpercentile(s,15); n=1.48*np.nanmedian(np.abs(s[4:]-s[:-4]))/1.41
        g=np.nan_to_num(s); sm=gaussian_filter(g,1.5)
        yy,xx=np.mgrid[-h:h,-h:h]; y,x=np.unravel_index(np.argmax(np.where(np.hypot(xx,yy)<15,sm,-1)),s.shape); 
        lab,_=label(gaussian_filter(g,2)>2.5*n); 
        if lab[y,x]==0: out.append((i,"faint",0,0,0,0));continue
        m=lab==lab[y,x]; q=np.clip(g,0,None)*m; 
        if (np.isnan(s)&(np.hypot(xx,yy)<h*.5)).sum()>200: out.append((i,"nan",0,0,0,0));continue
        # shape from the area above a mid level, so neighbours count less
        core=gaussian_filter(g,2)>max(3*n,.004*sm[y,x]); lc,_=label(core); core=lc==lc[y,x]; ys,xs=np.nonzero(core)
        if len(ys)<60: out.append((i,"small",0,0,0,0));continue
        cxx,cyy,cxy=((xs-x)**2).mean(),((ys-y)**2).mean(),((xs-x)*(ys-y)).mean(); w,v=np.linalg.eigh([[cxx,cxy],[cxy,cyy]]); ax=np.sqrt(max(w[0],1)/w[1])
        d=(np.stack([xx-(x-h),yy-(y-h)],-1)@v); rr=np.hypot(d[...,0]/ax,d[...,1]); rmax=2.1*np.sqrt(w[1])
        k=(rr/2).astype(int); nb=int(min(rmax,h)/2)
        if nb<5: out.append((i,"small",0,0,0,0));continue
        prof=np.array([np.median(g[k==j]) for j in range(nb)]); 
        mod=np.interp(rr/2-.5,np.arange(nb),prof,right=0); use=(rr<rmax)&(rr>4)
        res=gaussian_filter(np.where(use,g-mod,0),1); struct=np.clip(np.abs(res[use])-1.5*n*.3,0,None).sum()/max(prof[k[use].clip(0,nb-1)].sum(),1e-9)
        # ring: how far the profile climbs above its lowest inner point, in the outer part
        run=np.minimum.accumulate(prof); ring=0
        for j in range(4,nb): ring=max(ring,(prof[j]-run[j])/max(run[j],3*n)) if prof[j]>4*n else ring
        # softer: strongest bump relative to a smooth exponential decline
        lp=np.log(np.maximum(prof,n)); sl=np.gradient(gaussian_filter(lp,1)); bump=(sl[5:]-np.minimum.accumulate(sl)[5:]).max() if nb>8 else 0
        # star: spikes, black core or peak at the edge of the search circle
        sat=s[max(0,y-3):y+4,max(0,x-3):x+4]; ph=sm[y,x]; hw=(sm>ph/2)&(np.hypot(xx-x+h,yy-y+h)<12); 
        far=np.hypot(xx,yy)>h*.55; spike=(gaussian_filter(g,1)[far]>8*n).mean()
        out.append((i,"ok",float(ring),float(struct),float(bump),dict(ax=float(ax),hw=int(hw.sum()),spike=float(spike),peak=float(ph),rmax=float(rmax*.11),vis=float(np.median(g[core])/n))))
    return out
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex: R=[z for q in ex.map(one,glob.glob("cut/*.pkl"),chunksize=8) for z in q]
    pickle.dump(R,open("score.pkl","wb")); import collections; print(collections.Counter(z[1] for z in R))
