"""Is gallery galaxy 13 a real pair? Wider picture, and a test of the faint bridge to a third galaxy.

Run after 02_cutouts.py: uv run python analysis/gallery/06_galaxy_13.py
A is the ringed disk, B the edge-on disk (not measured here), C the small blue galaxy.
Working script, not pipeline code. Results: docs/taste/favourites.md
"""
import numpy as np,json,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, astropy.units as u
from scipy import ndimage; from astropy.coordinates import SkyCoord
from exploratores.cutouts import make_cutout
from exploratores.colour import measure_sky,colour_pair
c={k:make_cutout(SkyCoord(50.6712,-36.9890,unit="deg"),k,30*u.arcsec,cache_dir="data/cache") for k in("F062","F158","F213")}
s={k:measure_sky(v.pixels) for k,v in c.items()}; im={k:v.pixels-s[k].level for k,v in c.items()}
W={"F062":3.194722295034305,"F158":1,"F213":0.8886334237361146}
sm=[ndimage.gaussian_filter(np.nan_to_num(im[k]*W[k]),1.5) for k in("F213","F158","F062")]
n=im["F158"].shape[0]
g=ndimage.gaussian_filter(np.nan_to_num(im["F158"]),4)/s["F158"].noise+ndimage.gaussian_filter(np.nan_to_num(im["F062"]),4)/s["F062"].noise
f,a=plt.subplots(1,3,figsize=(27,9),layout="constrained")
for x,p in zip(a,colour_pair(*sm,faint=s["F158"].noise*.8,bright=s["F158"].noise*60,exaggerate=1.2)): x.imshow(p,origin="lower"); x.axis("off")
a[2].imshow(g,origin="lower",cmap="cividis",vmin=0,vmax=3); a[2].axis("off")
for x,q in zip(a,("Standard colour","Blue-yellow","Faint light, F062 + F158 (yellow = more light)")): x.set_title(q,fontsize=24)
for x in a:
    for q,px,py in (("A",409,395),("B",515,430),("C",222,275)): x.text(px,py,q,color="white",fontsize=26,weight="bold")
    x.annotate("bridge?",(278,262),(255,175),color="white",fontsize=22,arrowprops=dict(color="white",arrowstyle="->"))
f.savefig("outputs/gallery/galaxy_13.png",dpi=55)
np.savez("data/work/galaxy_13.npz",**im); print({k:(v.level,v.noise) for k,v in s.items()})

# Test: is the median light in a strip between galaxy A and the small galaxy C above parallel strips each side,
# in each filter separately? Control: same strips rotated about C and about A's end, and slid over empty sky.
im=np.load("data/work/galaxy_13.npz"); n=im["F158"].shape[0]
C=np.array([222.,237.]);A=np.array([409.,320.]); L=np.hypot(*(A-C)); u0=(A-C)/L
def strip(img,o,u,r0=36,r1=88,half=8):
    v=np.array([-u[1],u[0]]); s=np.arange(r0,r1); 
    def med(off):
        t=np.arange(-half,half+1)+off; S,T=np.meshgrid(s,t); x=o[0]+S*u[0]+T*v[0]; y=o[1]+S*u[1]+T*v[1]
        if x.min()<0 or y.min()<0 or x.max()>n-1 or y.max()>n-1: return np.nan
        return np.nanmedian(ndimage.map_coordinates(img,[y,x],order=0))
    return med(0)-(med(24)+med(-24))/2
for k in im:
    b=strip(im[k],C,u0); a0=np.arctan2(u0[1],u0[0])
    rot=[strip(im[k],C,(np.cos(a),np.sin(a))) for a in a0+np.radians(np.arange(40,321,10))]
    rng=np.random.default_rng(3); sl=[]
    for _ in range(1500):
        o=rng.uniform(60,480,2); a=rng.uniform(0,2*np.pi); mid=o+62*np.array([np.cos(a),np.sin(a)])
        d=mid-A; # keep away from the two big galaxies and C
        if np.hypot(*d)<190 or np.hypot(*(mid-C))<60 or np.hypot(*(mid-np.array([490,390])))<150: continue
        sl.append(strip(im[k],o,(np.cos(a),np.sin(a))))
    sl=np.array(sl); sl=sl[np.isfinite(sl)]; rot=np.array(rot); rot=rot[np.isfinite(rot)]
    sd=1.4826*np.median(abs(sl-np.median(sl)))
    print(k,"bridge %.5f | sky controls sd %.5f n %d, share >= bridge %.3f | rotated about C max %.5f n %d"%(b,sd,len(sl),(sl>=b).mean(),rot.max(),len(rot)), "AB mag/arcsec2 %.1f"%(-2.5*np.log10(b*1e6/3631/4.2545e10)) if b>0 else "")
def ap(k,x,y,r=20):
    yy,xx=np.mgrid[:n,:n]; q=np.hypot(xx-x,yy-y); return np.nansum(im[k][q<r]-np.nanmedian(im[k][(q>32)&(q<45)]))
for nm,p in(("C",C),("A core",A)): print(nm,"F062-F158 %.2f  F158-F213 %.2f  F158 mag %.2f"%(-2.5*np.log10(ap("F062",*p)/ap("F158",*p)),-2.5*np.log10(ap("F158",*p)/ap("F213",*p)),-2.5*np.log10(ap("F158",*p)*(.055/206265)**2*1e6/3631)))
