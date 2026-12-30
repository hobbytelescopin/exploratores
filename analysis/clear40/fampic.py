"""Final pictures of the three famous galaxies, plus the hooked spiral, from 0.11 arcsec pixels."""
import numpy as np,re,glob,sys
from PIL import Image
from exploratores.colour import colour_pair
import fam
def save(n,pair,size):
    for a,t in zip(pair,("standard","blueyellow")):
        p=Image.fromarray((np.nan_to_num(a)[::-1]*255).astype(np.uint8)); p.thumbnail((size,size),Image.LANCZOS); p.save(f"page2/{n}-{t}.jpg",quality=90)
if __name__=="__main__":
    import os; os.makedirs("page2",exist_ok=True)
    A=np.load("ant_flat.npy"); save("ant",colour_pair(*[(a-.012)*w for a,w in zip(A,(1,1.25,1.9))],.012,4,1.35),1000)
    M=np.load("m51_flat.npy"); 
    save("m51",colour_pair(*[(a-.02)[250:,100:1650]*w for a,w in zip(M,(1.3,1,2.2))],.03,10,1.35),1000)
    N=np.load("n1433_flat.npy"); save("n1433",colour_pair(*[(a-s)[40:1190,260:1410]*w for a,s,w in zip(N,(.015,.013,.007),(1,1.1,1.9))],.02,8,1.5),1000)
    I=fam.mos("180m18",["f158","f087","f062"],1); y,x=2330,1150; h=170
    H=[i[y-h:y+h,x-h:x+h] for i in I]; H=[(a-np.nanpercentile(a,15))*w for a,w in zip(H,(1,1.25,1.9))]; save("hook",colour_pair(*H,.02,2,1.4),640)
