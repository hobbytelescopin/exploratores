import sys,re,glob,numpy as np,draw,os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw
prog=sys.argv[1]; F=sys.argv[2].split(","); N=int(sys.argv[3]) if len(sys.argv)>3 else 4; B=int(sys.argv[4]) if len(sys.argv)>4 else 8
D={}
for f in glob.glob(f"bin/{prog}/*.npy"):
    m=re.search(r"(\d+[pm]\d+)x(\d+)y(\d+)_(f\d+)",f); D[(int(m[2]),int(m[3]),m[4])]=f
xs=[k[0] for k in D]; ys=[k[1] for k in D]
def cell(a):
    cx,cy=a; I=[]
    for f in F:
        if (cx,cy,f) not in D: return a,None
        d=np.load(D[(cx,cy,f)]).astype(np.float32)[50:2450,50:2450]; b=B//2; d=np.nanmean(d.reshape(2400//b,b,2400//b,b),axis=(1,3)); d-=np.nanpercentile(d,20); I.append(d)
    return a,np.array(I)
if __name__=="__main__":
    import warnings;warnings.filterwarnings("ignore")
    s=4800//B; cells=sorted({(k[0],k[1]) for k in D}); 
    with ProcessPoolExecutor(4) as ex: C=dict(ex.map(cell,cells))
    n=0
    for by in range(min(ys),max(ys)+1,N):
        for bx in range(min(xs),max(xs)+1,N):
            W=np.full((3,N*s,N*s),np.nan,np.float32);h=0
            for i in range(N):
                for j in range(N):
                    c=C.get((bx+i,by+j))
                    if c is not None: W[:,j*s:(j+1)*s,i*s:(i+1)*s]=c;h+=1
            if not h: continue
            im=draw.rgb(W[0],W[1],W[2],(1,1.2,2.2),k=2.5,hi=99.5,ex=1.3)
            p=Image.fromarray((np.nan_to_num(im)[::-1]*255).astype(np.uint8)); d=ImageDraw.Draw(p)
            for i in range(N):
                for j in range(N): d.text((i*s+4,(N-1-j)*s+4),f"x{bx+i}y{by+j}",fill="white"); d.line([(i*s,0),(i*s,N*s)],fill=(60,60,60)); d.line([(0,j*s),(N*s,j*s)],fill=(60,60,60))
            p.save(f"ov_{prog}_{bx}_{by}.png"); n+=1; print(bx,by,h)
