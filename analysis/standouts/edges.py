import sys,re,json,numpy as np
import stamp,rom
from final import T
from exploratores.artifacts import detector_edges
from concurrent.futures import ProcessPoolExecutor
def one(k):
    p,r,d,w=T[k]; h=int(w/.055/2); best=[]
    for reg,cx,cy,x,y in stamp.where(str(p),r,d,0):
        for key in rom.keys(str(p),"f158",f"_{reg}x{cx}y{cy}_"):
            try: _,(ctx,)=rom.load(key,("context",))
            except Exception as e: continue
            y0,y1,x0,x1=max(0,int(y)-h),min(5000,int(y)+h),max(0,int(x)-h),min(5000,int(x)+h)
            from exploratores.stars import exposure_count
            cnt=exposure_count(ctx[:,y0:y1,x0:x1])
            if cnt.max()==0: continue
            e=detector_edges(ctx)[y0:y1,x0:x1]; best.append((round(float(e.mean()),3),int(np.median(cnt)),int(cnt.min())))
    return k,best
if __name__=="__main__":
    ks=sys.argv[1].split(",")
    for k in ks: stamp.regions(str(T[k][0]))
    with ProcessPoolExecutor(4) as ex: r=dict(ex.map(one,ks))
    for k,v in r.items(): print(k,v[:4])
