"""F158 stamps of every large catalog galaxy. One file per tile, resumable."""
import pickle,os,sys,time,numpy as np,collections,warnings
warnings.filterwarnings("ignore")
import rom
from concurrent.futures import ProcessPoolExecutor,as_completed
L=pickle.load(open("tri.pkl","rb")); G=collections.defaultdict(list)
for i,z in enumerate(L): G[z["key"]].append(i)
def one(k):
    o="cut/"+k.split("/")[-1][:-12]+".pkl"
    if os.path.exists(o): return 0
    for i in range(3):
        try: _,(d,)=rom.load(k.replace("/L4/","/L3/").replace("_cat.parquet","_coadd.asdf")); break
        except Exception as e: err=e
    else: return repr(err)[:80]
    R={}
    for i in G[k]:
        z=L[i]; h=int(max(200,min(480,1.5*np.sqrt(z["area"]/np.pi/max(.2,1-z["ell"]))/.055))); x,y=int(z["x"]),int(z["y"]); s=np.full((2*h,2*h),np.nan,np.float32)
        x0,y0=max(0,x-h),max(0,y-h); x1,y1=min(5000,x+h),min(5000,y+h); s[y0-y+h:y1-y+h,x0-x+h:x1-x+h]=d[y0:y1,x0:x1]
        b=2; s=np.nanmean(s[:2*h//b*b,:2*h//b*b].reshape(2*h//b,b,2*h//b,b),axis=(1,3)); R[i]=s.astype(np.float16) if np.nanmax(s)<6e4 else s
    pickle.dump(R,open(o+".t","wb")); os.replace(o+".t",o); return 0
if __name__=="__main__":
    lim=float(sys.argv[1]); t=time.time(); pr=sys.argv[2].split(",")
    ks=[k for k in sorted(G,key=lambda k:-max(L[i]["area"] for i in G[k])) if k.split("/")[2] in pr and not os.path.exists("cut/"+k.split("/")[-1][:-12]+".pkl")]
    n=0
    ex=ProcessPoolExecutor(8)
    it=iter(ks); fs={ex.submit(one,k) for _,k in zip(range(8),it)}
    from concurrent.futures import wait,FIRST_COMPLETED
    while fs:
        d,fs=wait(fs,return_when=FIRST_COMPLETED)
        for f in d:
            n+=1
            if f.result(): print(f.result())
            if time.time()-t<lim:
                k=next(it,None)
                if k: fs.add(ex.submit(one,k))
    print(n,"of",len(ks),time.time()-t)
