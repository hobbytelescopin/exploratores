import sys,os,re,json,time,numpy as np,warnings
warnings.filterwarnings("ignore")

import rom
from astropy.wcs import WCS
from concurrent.futures import ProcessPoolExecutor
RC="regions.json"
def regions(prog):
    d=json.load(open(RC)) if os.path.exists(RC) else {}
    if prog not in d:
        d[prog]={}
        ks=[k for k,z in rom.inv()[f"roman/public/{prog}/"][0] if k.endswith("_coadd.asdf")]
        for r in {re.search(r"_(\d+[pm]\d+)x",k).group(1) for k in ks}:
            import fsspec,asdf,roman_datamodels as rdm
            k=next(k for k in ks if f"_{r}x" in k)
            f=fsspec.open(rom.B+k,block_size=1<<20).open(); m=rdm.open(asdf.open(f,lazy_load=True,memmap=False))
            w=m.meta.wcsinfo; d[prog][r]=[float(w["ra_ref"]),float(w["dec_ref"]),float(w["x_ref"]),float(w["y_ref"]),k,np.array(w["rotation_matrix"]).tolist()]
        json.dump(d,open(RC,"w"))
    return d[prog]
def wcs(ra0,dec0):
    w=WCS(naxis=2); w.wcs.ctype=["RA---TAN","DEC--TAN"]; w.wcs.crval=[ra0,dec0]; w.wcs.crpix=[1,1]; s=1.5277777777777777e-05; w.wcs.cd=[[-s,0],[0,s]]; return w
def where(prog,ra,dec,half=0):
    """[(region,cx,cy,x,y)] tiles holding the position; x,y pixel in tile"""
    out=[]
    for r,v in regions(prog).items():
        px,py=wcs(v[0],v[1]).all_world2pix(ra,dec,0)
        if not np.isfinite(px): continue
        for cx in range(int((px+2500)//4800)+49,int((px+2500)//4800)+52):
            for cy in range(int((py+2500)//4800)+49,int((py+2500)//4800)+52):
                x=px-((cx-50)*4800-2500); y=py-((cy-50)*4800-2500)
                if -half<x<5000+half and -half<y<5000+half: out.append((r,cx,cy,float(x),float(y)))
    return out
def _one(a):
    k,items=a
    for i in range(3):
        try: _,(d,)=rom.load(k); break
        except Exception as e: err=e
    else: return [(t,None) for t,*_ in items]
    res=[]
    for tag,x,y,n in items:
        h=n//2; o=np.full((n,n),np.nan,np.float32); x0,y0=int(round(x))-h,int(round(y))-h
        xs,xe=max(0,x0),min(5000,x0+n); ys,ye=max(0,y0),min(5000,y0+n)
        if xe>xs and ye>ys: o[ys-y0:ye-y0,xs-x0:xe-x0]=d[ys:ye,xs:xe]
        res.append((tag,o))
    return res
def stamps(prog,targets,filts,n,sub=None,workers=8):
    """targets {name:(ra,dec)}; returns {name:{filt:(mean image, n visits)}}"""
    need={}
    for nm,(ra,dec) in targets.items():
        for r,cx,cy,x,y in where(prog,ra,dec,n//2):
            for f in filts:
                for k in rom.keys(prog,f,f"_{r}x{cx}y{cy}_"):
                    if sub is None or re.search(sub,k): need.setdefault(k,[]).append(((nm,f,k.split('_')[2]),x,y,n))
    got={}
    t=time.time(); print("loads",len(need),flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for res in ex.map(_one,need.items()):
            for (nm,f,v),o in res:
                if o is None or not np.isfinite(o).any(): continue
                b=got.setdefault(nm,{}).setdefault(f,{})
                b[v]=np.where(np.isfinite(b[v]),b[v],o) if v in b else o
    print("took",time.time()-t,flush=True)
    out={}
    for nm,fs in got.items():
        out[nm]={}
        for f,vs in fs.items():
            a=np.stack([v-np.nanpercentile(v,20) for v in vs.values()]); out[nm][f]=(np.nanmean(a,0),len(vs))
    return out
