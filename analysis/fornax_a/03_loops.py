"""Test L1, L2, the sharp boundaries and NGC 1317 on the wide map.

Run: uv run python analysis/fornax_a/03_loops.py F158 path/to/map.npz   (also F146, F062)
The map comes from `python -m exploratores.wide`. Results: docs/ngc1316-known-features.md.
"""
import warnings; warnings.filterwarnings("ignore")
import sys,numpy as np
from matplotlib.path import Path as P
from scipy.ndimage import map_coordinates,median_filter
from photutils.isophote import Ellipse,EllipseGeometry,build_ellipse_model
z=np.load(sys.argv[2]); S=40*.055/60; f=sys.argv[1]
d=(z[f+"_data"]+z[f+"_correction"]).astype(float); E=np.nan_to_num(z[f+"_edge"])>0; ny,nx=d.shape
cx=(64700+419-int(z[f+"_x0"]))/40-.5; cy=(45500+4583-int(z[f+"_y0"]))/40-.5; y,x=np.mgrid[:ny,:nx]; W=(x-cx)*S; N=(y-cy)*S
n17=np.hypot(W+.5,N-6.27)                                   # distance to NGC 1317
star=d-median_filter(np.where(np.isfinite(d),d,np.nanmedian(d)),15)>.004*(1 if f!="F062" else .6)
star&=np.hypot(W,N)>3; bad=~np.isfinite(d)|star; m=np.ma.array(np.nan_to_num(d-np.nanpercentile(d,3)),mask=bad|(n17<2.3))
eps,pa=.27,np.radians(140)     # one fixed shape for every filter, from the earlier core fit in F158
u0=W*np.cos(pa)+N*np.sin(pa); v0=(-W*np.sin(pa)+N*np.cos(pa))/(1-eps); sma=np.hypot(u0,v0)
B0=np.where(bad|(n17<2.3),np.nan,m.data); ring=(sma/.15).astype(int); typ=np.array([np.nanmedian(B0[ring==k]) if np.isfinite(B0[ring==k]).sum()>30 else np.nan for k in range(ring.max()+1)])
R=B0-typ[ring]; print(f"== {f} (fixed fix: typical light per ring); stars masked {star.mean():.0%}")
def back(rot):   # where each pixel came from, if shapes are moved round the galaxy by rot (elliptical)
    u=W*np.cos(pa)+N*np.sin(pa); v=(-W*np.sin(pa)+N*np.cos(pa))/(1-eps); r=np.radians(rot); a,b=u*np.cos(r)+v*np.sin(r),(-u*np.sin(r)+v*np.cos(r))*(1-eps)
    return a*np.cos(pa)-b*np.sin(pa),a*np.sin(pa)+b*np.cos(pa)
L1=[(.8,-5.5),(3.3,-4.9),(6.1,-3.),(8.7,0),(9.1,-.3),(7.6,-3.),(5.4,-5.3),(1.8,-5.9)]
L2=[(-5.5,3.7),(-8.4,2.1),(-9.7,-.3),(-9.2,-2.2),(-8.,-3.3),(-7.,-2.6),(-8.2,-1.8),(-8.7,-.3),(-7.5,1.7)]
def reg(poly,rot,sc=1.):
    a,b=back(rot); return P(np.array(poly)*sc).contains_points(np.c_[a.ravel(),b.ravel()]).reshape(d.shape)
B=B0
for name,poly in (("L1",L1),("L2",L2)):
    rows=[]
    for rot in range(0,360,10):
        if 0<min(rot,360-rot)<30: continue
        g=reg(poly,rot); ok=g&np.isfinite(R)
        if ok.sum()<.6*reg(poly,0).sum(): continue
        i,o=[np.nanmedian(B[reg(poly,rot,s)]) for s in (.82,1.18)]; rows.append((rot,np.median(R[ok])*1e4,(np.median(B[ok])-np.sqrt(max(i,1e-9)*max(o,1e-9)))*1e4))
    r=np.array(rows); c=r[1:]; g=reg(poly,0)
    print(f"{name}: extra light {r[0,1]:+.0f} vs {len(c)} controls {c[:,1].min():+.0f}..{c[:,1].max():+.0f} (rank {1+(c[:,1]>=r[0,1]).sum()}) | local contrast {r[0,2]:+.0f} vs {c[:,2].min():+.0f}..{c[:,2].max():+.0f} (rank {1+(c[:,2]>=r[0,2]).sum()}) | light there {np.nanmedian(B[g])*1e4:.0f} | edges {E[g].mean():.0%} vs {E[np.isfinite(d)].mean():.0%}")
    print("    controls near the top:",[(int(a),int(b),int(q)) for a,b,q in c[np.argsort(-c[:,1])][:4]])
for rot0,lab in ((0,"map kept for figure"),): pass
# NGC 1317: is its own light lopsided, and is there any tail outside it?
raw=np.where(~np.isfinite(d),np.nan,d); ann=(n17>1.9)&(n17<2.6)&~bad; A=np.c_[np.ones(ann.sum()),W[ann],N[ann]]; keep=np.ones(ann.sum(),bool); v=raw[ann]
for _ in range(6): c=np.linalg.lstsq(A[keep],v[keep],rcond=None)[0]; r=v-A@c; keep=abs(r)<2.5*1.4826*np.median(abs(r[keep]))
def lop(cw,cn,r0,r1,bg,ell=False):
    J=raw-bg; jy,jx=np.mgrid[-60:61,-60:61]*1.; px,py=cx+cw/S,cy+cn/S
    win=J[int(py)-6:int(py)+7,int(px)-6:int(px)+7]; a,b=np.unravel_index(np.nanargmax(median_filter(np.nan_to_num(win),3)),win.shape); px,py=int(px)-6+b,int(py)-6+a
    q=map_coordinates(np.nan_to_num(J),[py+jy,px+jx],order=1); rr=np.hypot(jx,jy)*S; g=(rr>r0)&(rr<r1); D=median_filter(q-q[::-1,::-1],5); return np.abs(D[g]).sum()/np.abs(q[g]).sum()
plane=c[0]+c[1]*W+c[2]*N
print(f"NGC1317 lopsidedness {lop(-.5,6.27,.3,1.4,plane):.1%}; NGC1316 (known disturbed) {lop(0,0,.3,1.4,np.nanpercentile(d,3)):.1%} inner, {lop(0,0,.9,2.1,np.nanpercentile(d,3)):.1%} 0.9-2.1'")
ang=np.degrees(np.arctan2(N-6.27,W+.5))%360; sec=[np.nanmedian(np.where(bad,np.nan,raw-plane)[(n17>1.45)&(n17<1.9)&(ang>=a)&(ang<a+30)])*1e4 for a in range(0,360,30)]
print("NGC1317 light 1.45-1.9' out, by 30-deg sector (1e-4):",np.round(sec).astype(int),"| local light level",round(float(np.nanmedian(plane[ann])-np.nanpercentile(d,3))*1e4))
SH={"sharp1":[(-2.1,-7.4),(2.,-8.)],"sharp2":[(2.,-8.),(6.6,-6.5)],"sharp3":[(-3.6,-7.6),(1.,-8.9)]}
Bf=np.where(np.isfinite(B),B,np.nan); t=np.arange(-2,2.01,.08)
def prof(p,q,rot):
    p,q=map(np.array,(p,q)); L=q-p; nrm=np.array([L[1],-L[0]])/np.hypot(*L); 
    if nrm@((p+q)/2)<0: nrm=-nrm
    s=np.linspace(0,1,60); pts=p+s[:,None]*L; out=[];ed=[]
    c_,s_=np.cos(np.radians(rot)),np.sin(np.radians(rot))
    for a in t:
        w=pts+a*nrm; w=np.c_[w[:,0]*c_-w[:,1]*s_,w[:,0]*s_+w[:,1]*c_]; i=np.round(w[:,0]/S+cx).astype(int); j=np.round(w[:,1]/S+cy).astype(int); ok=(i>=0)&(i<nx)&(j>=0)&(j<ny)
        v=np.where(ok,Bf[j.clip(0,ny-1),i.clip(0,nx-1)],np.nan); out.append(np.nanmedian(v) if np.isfinite(v).mean()>.5 else np.nan); ed.append(E[j.clip(0,ny-1),i.clip(0,nx-1)].mean())
    return np.array(out),np.array(ed)
def drop(o,lo=-.8,hi=.8):   # biggest fall over 0.4 arcmin, near the line, as a fraction of light inside
    w=5; f_=np.array([o[i]-o[i+w] for i in range(len(o)-w)]); c=t[:-w]+w*.04; g=(c>lo)&(c<hi)&np.isfinite(f_)
    if g.sum()<10: return np.nan,np.nan,np.nan
    i=np.flatnonzero(g)[np.argmax(f_[g])]; return f_[i]*1e4,c[i],f_[i]/max(np.nanmean(o[max(0,i-3):i+1]),1e-4)
for n_,(p,q) in SH.items():
    o,e=prof(p,q,0); a=drop(o); C=[drop(prof(p,q,r)[0]) for r in range(30,331,10)]; C=np.array([c for c in C if np.isfinite(c[0])]); i=np.argmin(abs(t-a[1]))
    print(f"{n_}: fall {a[0]:.0f} ({a[2]:.0%} of light inside) at {a[1]:+.1f}' from published line | {len(C)} controls: fall {C[:,0].min():.0f}..{C[:,0].max():.0f}, fraction {C[:,2].min():.0%}..{C[:,2].max():.0%} (rank {1+(C[:,2]>=a[2]).sum()}) | on detector edges {e[max(0,i-3):i+4].mean():.0%} vs {E.mean()/np.isfinite(d).mean():.0%}")
np.savez(f"data/work/w3_{f}.npz",R=R,B=B,cx=cx,cy=cy,L1=np.array(L1),L2=np.array(L2))
