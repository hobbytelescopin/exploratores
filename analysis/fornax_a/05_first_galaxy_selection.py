"""First simple rule for picking galaxies from the F158 catalogs. A starting point, not finished.

Run: uv run python analysis/fornax_a/05_first_galaxy_selection.py
Fetches 40 catalogs (467 MB) once. Known problems: big galaxies are split into
pieces, and bright stars may pass. See the top of docs/session-log.md.
"""
import warnings; warnings.filterwarnings("ignore")
import sys,time,requests,numpy as np
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import astropy.units as u
from exploratores.access import find_skycell_coadds
from exploratores.wide import FORNAX_A
names=[str(n) for n in find_skycell_coadds(FORNAX_A,"F158",13*u.arcmin)["fileSetName"]]; Path("data/cache/cat").mkdir(parents=True,exist_ok=True)
def g(n):
    p=Path(f"data/cache/cat/{n}_cat.parquet")
    if not p.exists():
        for k in range(4):
            r=requests.get("https://mast.stsci.edu/search/roman/api/v0.1/retrieve_product",params={"product_name":n+"_cat.parquet"})
            if r.ok and r.content[:4]==b"PAR1": break
            time.sleep(3)
        r.raise_for_status(); p.write_bytes(r.content)
    return p.stat().st_size
t=time.time()
with ThreadPoolExecutor(4) as ex: s=list(ex.map(g,names))
print(len(s),"catalogs",round(sum(s)/1e6),"MB",round(time.time()-t),"s")
import glob,numpy as np,pyarrow.parquet as pq,time
C=["ra_centroid","dec_centroid","x_centroid","y_centroid","semimajor","ellipticity","fluxfrac_radius_50","is_extended","kron_abmag","warning_flags"]
t0=time.time(); tot=0; out=[]
for p in sorted(glob.glob("data/cache/cat/*_f158_cat.parquet")):
    a=pq.read_table(p,columns=C); d={c:a[c].to_numpy() for c in C}; tot+=a.num_rows
    dx=(d["ra_centroid"]-50.67412)*np.cos(np.radians(37.2))*60; dy=(d["dec_centroid"]+37.2082)*60
    k=d["is_extended"].astype(bool)&(d["fluxfrac_radius_50"]>.8)&(d["kron_abmag"]<20)&(np.hypot(dx,dy)>4)&(np.hypot(dx-.5,dy-6.27)>1.8)
    for c in "xy": k&=(d[c+"_centroid"]>100)&(d[c+"_centroid"]<4900)     # tiles overlap by 200 px, so this also removes repeats
    for i in np.flatnonzero(k): out.append((float(d["kron_abmag"][i]),float(d["fluxfrac_radius_50"][i]),float(d["ellipticity"][i]),float(d["ra_centroid"][i]),float(d["dec_centroid"][i]),p[-28:-17],int(d["warning_flags"][i])))
out.sort(); print("rows",tot,"| pass",len(out),"|",round(time.time()-t0,1),"s")
for r in out[:25]: print("mag %.1f r50 %.1f e %.2f  %.5f %.5f %s flag %d"%r)
