import sys
import numpy as np
from exploratores.colour import composite
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
def sm(a,s):
    if not s: return a
    m=np.isfinite(a); return np.where(m,gaussian_filter(np.where(m,a,0),s)/np.maximum(gaussian_filter(m.astype(float),s),.01),np.nan)
def rgb(long,mid,short,wt=(1,1.4,2.6),smooth=0,k=3,hi=99.7,ex=1.5):
    I=[]
    for a,w in zip((long,mid,short),wt):
        a=a.astype(float); a=a-np.nanpercentile(a,25); I.append(sm(a,smooth)*w)
    L=np.nanmean(I,0); v=L[np.isfinite(L)]
    n=1.48*np.median(np.abs(v[v<np.median(v)]-np.median(v))) if len(v) else 1
    b=max(np.percentile(v,hi),12*n)
    return composite(*[i+n*0.3 for i in I],max(k*n,1e-6),b,ex)
def sheet(items,out,cols=5,px=300):
    rows=-(-len(items)//cols); W=Image.new("RGB",(cols*px,rows*(px+18)));D=ImageDraw.Draw(W)
    for i,(n,im) in enumerate(items):
        p=Image.fromarray((np.nan_to_num(im)[::-1]*255).astype(np.uint8)).resize((px,px),Image.LANCZOS)
        x,y=i%cols*px,i//cols*(px+18); W.paste(p,(x,y+18)); D.text((x+3,y+3),n,fill="white")
    W.save(out)
