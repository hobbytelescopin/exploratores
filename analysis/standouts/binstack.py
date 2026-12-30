"""Binned, visit-stacked tiles: one file per tile and filter."""
import sys,os,re,time,collections,numpy as np,warnings

import rom
from concurrent.futures import ProcessPoolExecutor
def one(a):
    warnings.filterwarnings("ignore")
    out,ks=a
    if os.path.exists(out): return
    s=np.zeros((2500,2500),np.float32);n=np.zeros((2500,2500),np.float32)
    for k in ks:
        d=None
        for i in range(3):
            try: _,(d,)=rom.load(k); break
            except Exception as e: time.sleep(1)
        if d is None: print("FAIL",k,flush=True); continue
        b=np.nanmean(d.reshape(2500,2,2500,2),axis=(1,3))
        if np.isfinite(b).sum()<1e4: continue
        b-=np.nanpercentile(b,20); m=np.isfinite(b); s[m]+=b[m]; n+=m
    s[n==0]=np.nan; np.save(out+".tmp.npy",(s/np.maximum(n,1)).astype(np.float16)); os.replace(out+".tmp.npy",out)
if __name__=="__main__":
    prog,filts,sub=sys.argv[1],sys.argv[2].split(","),sys.argv[3]
    d=f"bin/{prog}"; os.makedirs(d,exist_ok=True); g=collections.defaultdict(list)
    for f in filts:
        for k in rom.keys(prog,f,sub)+rom.mast_keys(prog,f,sub): g[f"{d}/s_"+re.search(r"_(\d+[pm]\d+x\d+y\d+)_",k)[1]+f"_{f}.npy"].append(k)
    t=time.time(); g=sorted(g.items()); print(len(g),sum(len(v) for _,v in g),flush=True)
    with ProcessPoolExecutor(int(os.environ.get("W",8))) as ex:
        for n,_ in enumerate(ex.map(one,g)):
            if n%40==0: print(n,round(time.time()-t),flush=True)
    print("done",time.time()-t)
