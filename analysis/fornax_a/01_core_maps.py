"""Shrink the four central tiles to one map per filter (streams about 100 MB per tile).

Run once per filter:  uv run python analysis/fornax_a/01_core_maps.py F158   (also F062)
Writes data/work/map_<filter>.npz, used by 02_plume.py.
"""
import warnings; warnings.filterwarnings("ignore")
import sys,numpy as np, astropy.units as u
from pathlib import Path
from astropy.coordinates import SkyCoord
from exploratores.background import solve_field
from exploratores.cutouts import make_cutout
f=sys.argv[1]; sky={"F062":.1162,"F158":.2154,"F213":1.1291}[f]
G=SkyCoord(50.67412,-37.20820,unit="deg"); Path("data/work").mkdir(parents=True,exist_ok=True)
s=solve_field(G,f,f"data/cache/background_ngc1316_{f.lower()}.json"); r=[v for k,v in s.tiles.items() if "x64y54" in k][0]
c=make_cutout(SkyCoord(50.67412,-37.20820,unit='deg'),f,460*u.arcsec,cache_dir="data/cache",background=s)
B=20;n=c.pixels.shape[0]//B; b=lambda a:np.nanmedian(a[:n*B,:n*B].reshape(n,B,n,B).transpose(0,2,1,3).reshape(n,n,-1),axis=2)
np.savez(f"data/work/map_{f}.npz",a=b(c.pixels)-sky-np.mean(r.levels-[s.common[e] for e in r.exposures]),b=b(c.pixels-c.correction)-sky)
print(f,len(c.tiles),"tiles, missing",round(c.missing_fraction,4),"worst seam before/after x1e4",round(1e4*max(abs(x.step) for x in c.seams_before),1),round(1e4*max(abs(x.step) for x in c.seams),2))
