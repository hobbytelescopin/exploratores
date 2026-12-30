import pyarrow.parquet as pq,pyarrow as pa,numpy as np,glob,os,pickle,collections
D=pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob("bigsrc_?.parquet"))],promote_options="permissive")
c={k:D[k].to_numpy(zero_copy_only=False) for k in D.column_names}
ra,dec,a,r,m=[c[k].astype(float) for k in("ra_centroid","dec_centroid","segment_area","fluxfrac_radius_50","kron_abmag")]
conc=c["aper02_flux"]/c["aper16_flux"]
bad=np.zeros(len(D),bool)
for x,y,q in ((84.6,-69.1,4),(138.2,-69.8,2),(337.4,-20.8,1.0)): bad|=np.hypot((ra-x)*np.cos(np.radians(y)),dec-y)<q
ok=~bad&np.isfinite(ra+dec+a+r+m)
s=ok&(r>.9)&(m<20.5)&(a>30)&(conc<.6)
i=np.flatnonzero(s); i=i[np.argsort(-a[i])]
from astropy.coordinates import SkyCoord
from scipy.spatial import cKDTree
u=SkyCoord(ra[i],dec[i],unit="deg").cartesian.xyz.value.T; t=cKDTree(u); keep=[];dead=np.zeros(len(i),bool)
for j in range(len(i)):
    if dead[j]: continue
    keep.append(i[j]); dead[t.query_ball_point(u[j],np.radians(4/3600))]=True
L=[dict(ra=ra[k],dec=dec[k],area=a[k],r=r[k],m=m[k],ell=float(c["ellipticity"][k]),prog=str(c["prog"][k]),key=str(c["key"][k]),x=float(c["x_centroid"][k]),y=float(c["y_centroid"][k])) for k in keep]
pickle.dump(L,open("sel.pkl","wb")); print(s.sum(),len(L),collections.Counter(z["prog"] for z in L)); print(len({z["key"] for z in L}))
for lo in (40,50,60,80): print(lo,sum(z["area"]>lo for z in L),collections.Counter(z["prog"] for z in L if z["area"]>lo))
os._exit(0)
