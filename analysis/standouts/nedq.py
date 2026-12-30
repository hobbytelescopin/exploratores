import requests,csv,math,sys

from final import T
from concurrent.futures import ThreadPoolExecutor
def q(a):
    n,(p,r,d,w)=a
    s=f"select prefname,ra,dec,prefphytype,z,z_bibcode,zflag,n_crosref from NEDTAP.objdir where CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{r},{d},{max(w/2,6)/3600}))=1"
    x="ERR"
    for t in range(2):
        try: x=requests.get("https://ned.ipac.caltech.edu/tap/sync",params=dict(QUERY=s,REQUEST="doQuery",LANG="ADQL",FORMAT="csv"),timeout=30).text;break
        except Exception: pass
    o=[(round(math.hypot((float(q[1])-r)*math.cos(math.radians(d)),float(q[2])-d)*3600,1),q[0],q[3],q[4],q[6],q[5]) for q in csv.reader(x.strip().split("\n")[1:]) if len(q)>6]
    return n,sorted(o)
new={k:v for k,v in T.items() if k in "m2,m3,m4,m6,j1,j2,j3,r1,r3,r4,g4,g5,o3,o4,o9,l3,f1,f2,f3,x6".split(",")}
with ThreadPoolExecutor(8) as ex:
    for n,o in ex.map(q,new.items()): print(n,[x for x in o if x[3]][:5] or o[:2])
