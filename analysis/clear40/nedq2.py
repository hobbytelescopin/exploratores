import requests,json,time,numpy as np
from concurrent.futures import ThreadPoolExecutor
import short,short2
L=short.L; C={**short.C,**short2.C}
import csv
def q(a):
    i,r,d,w=a
    s=f"select prefname,ra,dec,prefphytype,z,z_bibcode,zflag,n_crosref from NEDTAP.objdir where CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{r},{d},{w/3600}))=1"
    x="ERR"
    for t in range(3):
        try:
            x=requests.get("https://ned.ipac.caltech.edu/tap/sync",params=dict(QUERY=s,REQUEST="doQuery",LANG="ADQL",FORMAT="csv"),timeout=30).text
            if x.startswith("prefname"): break
        except Exception as e: x=repr(e)
        time.sleep(1)
    else: return i,x[:80]
    return i,sorted((round(float(np.hypot((float(q[1])-r)*np.cos(np.radians(d)),float(q[2])-d)*3600),1),q[0],q[3],q[4],q[6],q[5]) for q in csv.reader(x.strip().split("\n")[1:]) if len(q)>6)
if __name__=="__main__":
    T=[(i,L[i]["ra"],L[i]["dec"],12) for i in C]+[(9001,180.5454,-18.9110,12)]
    with ThreadPoolExecutor(8) as ex: R=dict(ex.map(q,T))
    json.dump(R,open("ned2.json","w"))
    for i,o in R.items(): print(i,C.get(i),[list(x) for x in o[:3]] if isinstance(o,list) else o)
