"""The 40 chosen for clarity: which, how wide, and how to show them."""
import numpy as np,sys,json,pickle,os
sys.path[:0]=["analysis/taste","analysis/standouts"]
from scipy.ndimage import distance_transform_edt
from PIL import Image
import col,draw
from exploratores.colour import colour_pair
# key: width in arcsec, dx, dy in arcsec (right, up), faint level in noise units, brightest percentile, smoothing in pixels
V={1870:(19,-1.5,2.5,2.2,99.7,.8),627:(15,0,0,2.2,99.7,.8),2440:(26,-1,0,2.2,99.7,.8),2685:(13,0,0,2.4,99.7,1),1091:(23,0,0,2,99.7,1),796:(22,0,0,2.2,99.7,.8),3631:(20,0,0,2.2,99.7,.8),1322:(15,-1,0,2.2,99.7,.8),592:(21,0,-1.5,2.4,99.7,1),3782:(16,0,-1,2.4,99.7,.8),3912:(19,0,0,2.4,99.7,.9),1449:(11,0,0,2.4,99.7,1),786:(17,0,0,2.4,99.7,.8),
1289:(27,0,0,2,99.7,.9),1154:(42,0,0,2,99.7,1),1473:(32,-2,1,2,99.6,.9),1534:(23,-1.5,0,2.4,99.7,.9),3233:(36,0,4,2.2,99.7,.8),4170:(20,2,-1,3.5,99.8,1.1),2821:(13,0,0,2.4,99.7,.8),908:(25,0,0,2.2,99.7,.9),848:(26,-2,0,2.2,99.7,.9),
2152:(34,0,0,2.2,99.7,.7),2118:(19,0,0,2.4,99.7,.9),996:(17,0,0,2.4,99.7,.8),2512:(36,0,0,2.2,99.7,.7),2598:(20,0,0,2.4,99.7,.8),953:(22,0,.5,2.4,99.7,.9),81:(24,0,0,2.4,99.7,.9),
2364:(30,0,0,2.4,99.7,.8),237:(48,0,0,2.4,99.7,.8),1290:(22,-1,0,2.4,99.7,.8),3770:(21,0,0,2.4,99.7,.8),
3530:(7,0,0,1.6,99.6,.9),3941:(18,-1,0,2.2,99.7,.8),2174:(33,1,-2,2.2,99.7,.7)}
STEP={4170:{'f158':.0013,'f062':.0036}}  # a background step beside the galaxy, levelled
def fill(a,far=6):
    """Fill gaps up to a few pixels wide with the nearest good pixel."""
    bad=~np.isfinite(a)
    if not bad.any() or bad.all(): return a,0
    d,(iy,ix)=distance_transform_edt(bad,return_indices=True); m=bad&(d<=far); b=a.copy(); b[m]=a[iy[m],ix[m]]; return b,float(m.mean())
def make(i,S):
    w,dx,dy,kk,hi,sm=V[i]; F=col.pick3(S[i]); n=int(w/.055); c=500; y0,x0=int(c+dy/.055)-n//2,int(c+dx/.055)-n//2; J=[];g=0
    for f in F:
        if f is None: J.append(None); continue
        a,q=fill(S[i][f][0].astype(float)); a[:,:533]-=STEP.get(i,{}).get(f,0); g=max(g,q); a=(a-np.nanpercentile(a[max(0,y0-60):y0+n+60,max(0,x0-60):x0+n+60],12))*col.W[f]; J.append(draw.sm(a,sm)[y0:y0+n,x0:x0+n])
    if J[1] is None: J[1]=(J[0]+J[2])/2
    s=np.median([1.48*np.nanmedian(np.abs(x[8:]-x[:-8]))/1.41 for x in J]); b=max(np.nanpercentile(np.mean(J,0),hi),14*s)
    return colour_pair(*[x-.4*s for x in J],kk*s,b,1.45 if F[0]!=F[-1] else 1),F,g
if __name__=="__main__":
    os.makedirs("page2",exist_ok=True); S=col.load(); from measure import measure; M={}
    for i in V:
        pair,F,g=make(i,S)
        for a,t in zip(pair,("standard","blueyellow")):
            p=Image.fromarray((np.nan_to_num(a)[::-1]*255).astype(np.uint8)); p.resize((800,800),Image.LANCZOS if p.width>400 else Image.BICUBIC).save(f"page2/{i}-{t}.jpg",quality=87)
        w,dx,dy=V[i][:3]; m,_,_=measure(S[i]["f158"][0].astype(float),dx/.055,dy/.055,w); M[i]=dict(m,filters=F,filled=round(g,4),visits={f:S[i][f][1] for f in F if f})
    json.dump(M,open("meas2.json","w"),indent=1)
    for i,m in M.items(): print(i,round(m["visibility"],1),round(m["clutter"],2),round(m["size"],2),m["filters"],m["filled"])
    W=Image.new("RGB",(8*240,5*240))
    for n,i in enumerate(V): W.paste(Image.open(f"page2/{i}-standard.jpg").resize((237,237)),(n%8*240,n//8*240))
    W.save("tri/final2.png")
