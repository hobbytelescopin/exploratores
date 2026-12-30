import pickle,os,io,requests,numpy as np,re,sys,time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
L=[z for z in pickle.load(open("sel.pkl","rb")) if z["area"]>60 or (z["ell"]<.35 and z["area"]>45)]
L.sort(key=lambda z:(z["prog"],-z["area"])); S=requests.Session(); S.mount("https://",requests.adapters.HTTPAdapter(pool_maxsize=40))
B="https://stpubdata.s3.us-east-1.amazonaws.com/"
def g(k):
    o="prev/"+k.split("/")[-1][:-12]+".npy"
    if os.path.exists(o): return
    for i in range(3):
        try:
            im=Image.open(io.BytesIO(S.get(B+k.replace("/L4/","/L3/").replace("_cat.parquet","_preview.png"),timeout=40).content)).convert("L"); np.save(o,np.asarray(im)); return
        except Exception as e: err=e
    print("fail",k,err)
ks=sorted({z["key"] for z in L}); t=time.time()
with ThreadPoolExecutor(32) as ex: list(ex.map(g,ks))
print(len(L),len(ks),time.time()-t,flush=True)
pickle.dump(L,open("tri.pkl","wb"))
