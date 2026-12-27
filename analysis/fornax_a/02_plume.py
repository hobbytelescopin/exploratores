"""Test for the plume and O1 at their published positions, against rotated controls.

Needs 01_core_maps.py for F062 and F158. Results: docs/ngc1316-known-features.md.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from photutils.isophote import Ellipse,EllipseGeometry,build_ellipse_model
from exploratores.artifacts import edge_overlap,detector_edges
from exploratores.cutouts import load_tile
S=20*.055/60  # arcmin per map pixel
img={f:np.load(f"data/work/map_{f}.npz")["a"] for f in ("F062","F158")}; n=img["F158"].shape[0]; y,x=np.mgrid[:n,:n]; q=n/2-.5
W=(x-q)*S; N=(y-q)*S     # arcmin west / north of the catalogue position
cy,cx=np.unravel_index(np.nanargmax(img["F158"]),img["F158"].shape); R={}
for f,i in img.items():
    iso=Ellipse(i,EllipseGeometry(cx,cy,30,.3,np.radians(140))).fit_image(sma0=30,minsma=3,maxsma=345,step=.12,sclip=2.5,nclip=3,fix_center=True,fflag=.4)
    m=build_ellipse_model(i.shape,iso,fill=np.nan); R[f]=100*(i/np.where(m>0,m,np.nan)-1)
    if f=="F158": k=np.argmin(abs(iso.sma-150)); eps,pa=float(iso.eps[k]),float(iso.pa[k])
print("galaxy shape used for controls: eps %.2f"%eps)
col=-2.5*np.log10(np.clip(img["F062"],1e-3,None)/np.clip(img["F158"],1e-3,None))
# region from Fig. 10 (49 px per arcmin, centre at 378,398)
def region(cw,cn,a,b,ang,rot=0):
    dx,dy=W*np.cos(pa)+N*np.sin(pa),(-W*np.sin(pa)+N*np.cos(pa))/(1-eps); r=np.radians(rot); ux,uy=dx*np.cos(r)+dy*np.sin(r),(-dx*np.sin(r)+dy*np.cos(r))*(1-eps)
    w,nn=ux*np.cos(pa)-uy*np.sin(pa),ux*np.sin(pa)+uy*np.cos(pa); p,s=(w-cw)*np.cos(ang)+(nn-cn)*np.sin(ang),-(w-cw)*np.sin(ang)+(nn-cn)*np.cos(ang)
    return (p/a)**2+(s/b)**2<1
P=dict(plume=((484-378)/49,(398-288)/49,81/49,28/49,np.arctan2(75,144)),O1=((400-378)/49,(398-478)/49,.62,.55,0.))
E=np.zeros((n,n),bool); 
for t,x0,y0 in [("63y60",-4800,0),("64y60",0,0),("63y61",-4800,4800),("64y61",0,4800)]:
    e=detector_edges(load_tile(f"r01060_p_v01001001003001_052m38x{t}_f158","context",cache_dir="data/cache").pixels)
    gx=np.round((x-q)*20+419).astype(int)-x0; gy=np.round((y-q)*20+4583).astype(int)-y0; ok=(gx>=0)&(gx<5000)&(gy>=0)&(gy<5000); E[ok]|=e[gy[ok],gx[ok]]
for name,a in P.items():
    rows=[]; print(name,"model covers",round(float(np.isfinite(R["F158"])[region(*a)].mean()),2),"of the region")
    for rot in [0]+list(range(30,331,10)):
        g=region(*a,rot=rot); g&=np.isfinite(R["F158"]); 
        if g.sum()<.5*region(*a).sum(): continue
        rows.append((rot,np.nanmedian(R["F062"][g]),np.nanmedian(R["F158"][g]),np.nanmedian(col[g])))
    print("   rot: F062% F158% colour ", " ".join("%d:%+.0f/%+.0f/%.2f"%t for t in rows))
    r=np.array(rows); c=r[1:]; z=lambda j:(r[0,j]-c[:,j].mean())/c[:,j].std(ddof=1)
    g=region(*a); o=edge_overlap(g,E)
    print(f"{name}: centre r={np.hypot(a[0],a[1]):.2f}' | excess F062 {r[0,1]:+.1f}% F158 {r[0,2]:+.1f}% | controls ({len(c)}) F062 {c[:,1].min():+.1f}..{c[:,1].max():+.1f}, F158 {c[:,2].min():+.1f}..{c[:,2].max():+.1f} | colour {r[0,3]:.3f} vs controls {c[:,3].min():.3f}..{c[:,3].max():.3f} | sigmas {z(1):.1f} {z(2):.1f} {z(3):.1f} | on edges {o[0]:.0%} vs {o[1]:.0%} by chance")
fig,ax=plt.subplots(1,2,figsize=(13,6),layout="constrained"); ex=[230/60,-230/60,-230/60,230/60]
for a,f in zip(ax,R):
    h=a.imshow(R[f],origin="lower",cmap="cividis",vmin=-15,vmax=15,extent=ex)
    for name,p in P.items(): a.contour(-W,N,region(*p),[.5],colors="white",linestyles="--"); a.text(-p[0],p[1]+(.8 if name=="plume" else -.85),name,color="white",ha="center",weight="bold",fontsize=12)
    for lab,(sx,sy) in dict(shell=(497,352),).items(): pass
    a.plot([-(497-378)/49,-(537-378)/49],[(398-352)/49,(398-358)/49],"w+",ms=11,mew=2); a.text(-(520-378)/49,.45,"shells",color="white",ha="center",weight="bold")
    a.set(title=f"{f} compared with smooth galaxy",xlabel="arcmin east",ylabel="arcmin north")
fig.colorbar(h,ax=ax,label="percent (bright = extra light)",shrink=.85); fig.savefig("outputs/fornax_plume_test.png",dpi=85)
