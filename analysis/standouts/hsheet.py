import sys,pickle,re,glob,numpy as np,draw
prog,mode,n0,n1,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); K=pickle.load(open(f"hunt_{prog}_{mode}.pkl","rb"))[n0:n1]
fl=glob.glob(f"bin/{prog}/*.npy"); G={}
def g(c,f):
    k=(c,f)
    if k not in G:
        p=[x for x in fl if f"{c[0]}x{c[1]}y{c[2]}_{f}" in x]; G[k]=np.load(p[0],mmap_mode="r") if p else None
    return G[k]
L=[]; F=("f158","f106","f062") if prog=="1062" else ("f158",None,"f062")
for i,z in enumerate(K):
    c,x,y=z[1:4]; I=[]
    for f in F:
        if f is None: I.append(None); continue
        d=g(c,f); o=np.full((2*h,2*h),np.nan,np.float32)
        if d is not None:
            ys,xs=max(0,y-h),max(0,x-h); s=np.array(d[ys:y+h,xs:x+h],dtype=np.float32); o[ys-y+h:ys-y+h+s.shape[0],xs-x+h:xs-x+h+s.shape[1]]=s
        I.append(o)
    if I[1] is None: I[1]=(I[0]+2*I[2])/2
    sm=float(sys.argv[6]) if len(sys.argv)>6 else .6
    L.append((f"{n0+i} {c[1]},{c[2]} {x},{y} {z[0]:.0f}",draw.rgb(*I,(1,1 if F[1] is None else 1.2,2.4),smooth=sm,k=float(sys.argv[7]) if len(sys.argv)>7 else 2.5,hi=99.8)))
draw.sheet(L,f"h_{prog}_{mode}_{n0}.png",10 if h<60 else 7,150 if h<60 else 210)
