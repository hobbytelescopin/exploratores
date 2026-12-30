"""Antennae and M51: fit a plane to blank sky, avoiding the galaxies, and make gentle pictures."""
import numpy as np,sys
from scipy.ndimage import binary_dilation,gaussian_filter
from exploratores.colour import composite
from PIL import Image
def pic(name,I,wt,k,b,ex,crop=None):
    J=[]
    for a,w in zip(I,wt): J.append(a*w)
    if crop: y0,y1,x0,x1=crop; J=[j[y0:y1,x0:x1] for j in J]
    im=composite(*J,k,b,ex); p=Image.fromarray((np.nan_to_num(im)[::-1]*255).astype(np.uint8)); p.thumbnail((1300,1300)); p.save(name)
def plane(a,skymask):
    yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; s=30; ok=skymask&np.isfinite(a); P=[]
    for y in range(0,a.shape[0]-s,s):
        for x in range(0,a.shape[1]-s,s):
            m=ok[y:y+s,x:x+s]
            if m.mean()>.8: P.append((x+s/2,y+s/2,np.percentile(a[y:y+s,x:x+s][m],30)))
    P=np.array(P); w=np.ones(len(P),bool)
    for _ in range(6):
        A=np.c_[P[:,0],P[:,1],np.ones(len(P))]; c=np.linalg.lstsq(A[w],P[w,2],rcond=None)[0]; r=P[:,2]-A@c; w=np.abs(r-np.median(r[w]))<2.5*1.48*np.median(np.abs(r[w]-np.median(r[w])))
    print(c,w.sum(),len(P)); return a-(c[0]*xx+c[1]*yy+c[2])
if __name__=="__main__":
    I=np.load("mos_180m18.npy"); H,W=I[0].shape; yy,xx=np.mgrid[:H,:W]; r=np.hypot(xx-870,yy-(H-980))
    # tails run on the left; keep sky right of the body and lower left corner
    m=((xx>1150)&(np.hypot(xx-1230,yy-(H-230))>260))|((xx<420)&(yy<H-1150))
    m&=~((xx<650)&(yy>H-1100)) 
    I=[plane(a,m) for a in I]; np.save("ant_flat.npy",np.array(I))
    pic("tri/ant.png",I,(1,1.35,2.2),.004,3,2.2)
    M=np.load("mos_202p46.npy"); H,W=M[0].shape; yy,xx=np.mgrid[:H,:W]; m=(xx>1650)|((xx<250)&(yy<H-900)); M=[plane(a,m) for a in M]; np.save("m51_flat.npy",np.array(M))
    pic("tri/m51.png",M,(1.35,1.0,2.6),.01,8,2.2)
    N=np.load("mos_056m46.npy"); H,W=N[0].shape; yy,xx=np.mgrid[:H,:W]; m=(xx<370)&~((xx<130)&(yy>H-130)); N=[plane(a,m) for a in N]; np.save("n1433_flat.npy",np.array(N)); pic("tri/n1433.png",N,(1,1.15,2.1),.006,6,2.2)
