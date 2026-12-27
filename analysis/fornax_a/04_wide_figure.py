"""Draw the wide map with the published positions. Needs 03_loops.py for all three filters.

Run: uv run python analysis/fornax_a/04_wide_figure.py path/to/map.npz
"""
import warnings; warnings.filterwarnings("ignore")
import sys,numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=40*.055/60; q={f:np.load(f"data/work/w3_{f}.npz") for f in ("F146","F158","F062")}
for f,z in q.items():
    B=z["B"]; y,x=np.mgrid[:B.shape[0],:B.shape[1]]; W=(x-z["cx"])*S;N=(y-z["cy"])*S; r=np.hypot(W,N)
    m=lambda g:1e4*np.nanmedian(B[g]); band=abs(N)<5
    print(f,"blank-ish sky level (1e-4): far east (11-13.5') %.0f | far west (11-13.5') %.0f | far south-east %.0f | far north-west %.0f"%(m(band&(W<-11)&(W>-13.5)),m(band&(W>11)&(W<13.5)),m((W<-6)&(N<-6)&(r<14)),m((W>7)&(N>7)&(r<14))))
fig,ax=plt.subplots(1,2,figsize=(15,7.6),layout="constrained"); z=q["F158"]; B=z["B"]; ny,nx=B.shape; e=[z["cx"]*S,(z["cx"]-nx)*S,-z["cy"]*S,(ny-z["cy"])*S]
w=np.load(sys.argv[1]); d=w["F158_data"]+w["F158_correction"]; lo=np.nanpercentile(d,3)
h=ax[0].imshow(np.log10(np.clip(d-lo,1e-3,None)),origin="lower",cmap="cividis",vmin=-2.4,vmax=.2,extent=e); ax[0].set_title("Fornax A in F158, 40 tiles joined"); fig.colorbar(h,ax=ax[0],label="log brightness above a low level (MJy/sr)",shrink=.75)
h=ax[1].imshow(1e4*z["R"],origin="lower",cmap="cividis",vmin=-400,vmax=600,extent=e); ax[1].set_title("Extra light, with published positions outlined"); fig.colorbar(h,ax=ax[1],label="difference from typical light at that distance (0.0001 MJy/sr)",shrink=.75)
for k,t in (("L1",(-7.8,-5.8)),("L2",(11.3,2.8))):
    p=z[k]; ax[1].plot(-np.append(p[:,0],p[0,0]),np.append(p[:,1],p[0,1]),"w--",lw=2); ax[1].text(*t,k,color="white",weight="bold",fontsize=15,ha="center")
for p in ([(-2.1,-7.4),(2.,-8.),(6.6,-6.5)],[(-3.6,-7.6),(1.,-8.9)]): p=np.array(p); ax[1].plot(-p[:,0],p[:,1],"w:",lw=2.5)
ax[1].text(1.5,-10.3,"sharp edges",color="white",weight="bold",fontsize=12,ha="center")
for a in ax: a.set(xlabel="arcmin east",ylabel="arcmin north",xlim=(13.3,-13.3),ylim=(-13,13.3))
ax[0].text(3,7.8,"NGC 1317",color="white",weight="bold",ha="center",fontsize=12)
fig.savefig("outputs/fornax_wide_loops.png",dpi=80)
