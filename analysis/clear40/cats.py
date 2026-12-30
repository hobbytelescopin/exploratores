"""Large galaxies from the F158 skycell catalogs of every useful public field."""
import re,pickle,io,sys,requests,pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc,numpy as np,time
from concurrent.futures import ThreadPoolExecutor
from astropy.table import Table
R=pickle.load(open("inv.pkl","rb")); B="https://stpubdata.s3.us-east-1.amazonaws.com/"; S=requests.Session()
S.mount("https://",requests.adapters.HTTPAdapter(pool_maxsize=32))
progs="1089 1020 1023 1062 1061 1060 1049 1012 1084".split()
best={}
for p in progs:
    ok=set(Table.read(f"foot_{p}.ecsv")["fileSetName"])
    for k,z in R[f"roman/public/{p}/"][1]:
        m=re.search(r"_(\d+[pm]\d+x\d+y\d+)_f158_cat.parquet",k)
        if m and k.split('/')[-1][:-12] in ok:
            q=(p,m[1])
            if q not in best or int(z)>best[q][1]: best[q]=(k,int(z))
print(len(best),sum(z for _,z in best.values())/1e9,flush=True)
def get(a):
    (p,c),(k,z)=a
    for i in range(4):
        try: b=S.get(B+k,timeout=60).content; return p,c,k,pq.read_table(io.BytesIO(b))
        except Exception as e: time.sleep(1)
    print("FAIL",k); return None
if __name__=="__main__":
    shard=int(sys.argv[1])
    if 0:
        p,c,k,t=get(next(iter(best.items()))); print(t.num_rows,t.column_names); sys.exit()
    out=[]; t0=time.time()
    cols=pickle.load(open("cols.pkl","rb"))
    def one(a):
        r=get(a)
        if r is None: return
        p,c,k,t=r; d=t.select([x for x in cols if x in t.column_names]).replace_schema_metadata(None)
        d=d.filter(pc.greater(d["segment_area"],12)); n=len(d)
        for a,v in (("prog",p),("cell",c),("key",k)): d=d.append_column(a,pa.array([v]*n,pa.string()))
        return d
    with ThreadPoolExecutor(24) as ex: out=[d for d in ex.map(one,list(best.items())[shard::4]) if d is not None and len(d)]
    D=pa.concat_tables(out,promote_options="permissive"); pq.write_table(D,f"bigsrc_{shard}.parquet"); print(len(D),time.time()-t0); print(D["prog"].value_counts())
    sys.stdout.flush(); import os; os._exit(0)
