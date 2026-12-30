import re,requests,collections
from concurrent.futures import ThreadPoolExecutor
S=requests.Session();B="https://stpubdata.s3.us-east-1.amazonaws.com/"
def ls(prefix):
    out=[];tok=None
    while 1:
        p={"list-type":"2","prefix":prefix}
        if tok:p["continuation-token"]=tok
        t=S.get(B,params=p,timeout=60).text
        out+=re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>",t,re.S)
        m=re.search(r"<NextContinuationToken>([^<]+)",t)
        if not m:return out
        tok=m.group(1)
t=S.get(B,params={"list-type":"2","prefix":"roman/public/","delimiter":"/"}).text
ps=re.findall(r"<Prefix>(roman/public/\d+/)</Prefix>",t)
def f(p): return p,ls(p+"L3/"),ls(p+"L4/")
import pickle
R={}
with ThreadPoolExecutor(16) as ex:
    for p,a,b in ex.map(f,ps):
        c=[k for k,_ in a if k.endswith("_coadd.asdf")]; d=[k for k,_ in b if k.endswith("_cat.parquet")]
        R[p]=(a,b)
        cells=collections.Counter(re.search(r"_f(\d+)_coadd",k).group(1) if re.search(r"_f(\d+)_coadd",k) else '?' for k in c)
        reg=collections.Counter(re.search(r"_(\d+[pm]\d+)x",k).group(1) for k in c)
        if c or d: print(p,len(c),"coadd",len(d),"cat",dict(cells),dict(reg.most_common(6)))
pickle.dump(R,open("inv.pkl","wb"))
