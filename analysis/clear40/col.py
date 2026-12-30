"""Colour pictures of finalists from full-resolution stamps."""
import pickle,glob,sys,numpy as np,draw
from PIL import Image,ImageDraw
from exploratores.colour import colour_pair
import short,short2
L=short.L; C={**short.C,**short2.C}
info={z[0]:z[5] for z in pickle.load(open("score.pkl","rb")) if z[1]=="ok"}
def load():
    S={}
    for f in glob.glob("col_*.pkl")+glob.glob("col2_*.pkl"): S.update(pickle.load(open(f,"rb")))
    return S
W={"f184":.8,"f158":1,"f129":1.05,"f106":1.25,"f087":1.5,"f062":2.4}
def pick3(d):
    n=[f for f in("f184","f158","f129","f106","f087","f062") if f in d and np.isfinite(d[f][0][400:600,400:600]).mean()>.98]
    if "f158" in n and "f062" in n: m=[f for f in("f106","f129","f087") if f in n]; return ["f158",m[0] if m else None,"f062"]
    if len(n)>=3: return [n[0],n[len(n)//2],n[-1]]
    if len(n)==2: return [n[0],None,n[1]]
    return [n[0]]*3 if n else None
def make(i,S,width=None,sm=.8,kk=2.2,hi=99.7,ex=1.5,dx=0,dy=0):
    F=pick3(S[i]); w=width or float(np.clip(3.0*info[i]["rmax"]*1.05,9,50)); n=int(w/.055); c=500; y0,x0=c+dy-n//2,c+dx-n//2
    I=[S[i][f][0][max(0,y0):y0+n,max(0,x0):x0+n].astype(float)*W[f] if f else None for f in F]
    if I[1] is None: I[1]=(I[0]+I[2])/2
    J=[draw.sm(a-np.nanpercentile(S[i][f][0] if f else a/1,12)*(W[f] if f else 1),sm) for a,f in zip(I,F)]
    s=np.median([1.48*np.nanmedian(np.abs(x[8:]-x[:-8]))/1.41 for x in J]); LL=np.nanmean(J,0); b=max(np.nanpercentile(LL,hi),14*s)
    return colour_pair(*[x-.3*s for x in J],kk*s,b,ex),F,w
def sheet(ids,out,S,cols=6,px=320):
    P=Image.new("RGB",(cols*px,-(-len(ids)//cols)*px)); D=ImageDraw.Draw(P)
    for j,i in enumerate(ids):
        (a,_),F,w=make(i,S); im=Image.fromarray((np.nan_to_num(a)[::-1]*255).astype(np.uint8)).resize((px-3,px-3),Image.LANCZOS); x,y=j%cols*px,j//cols*px; P.paste(im,(x,y)); D.text((x+4,y+3),f"{i} {w:.0f}\" {'/'.join(f or '-' for f in F)}",fill="white")
    P.save(out)
if __name__=="__main__":
    S=load(); ids=[i for i in C if i in S and pick3(S[i])]; done=set(sys.argv[2].split(",")) if len(sys.argv)>2 else set(); print(len(ids),[i for i in C if i not in S])
    p=sys.argv[1]; ids=[i for i in ids if L[i]["prog"] in p.split(",")]
    for k in range(0,len(ids),24): sheet(ids[k:k+24],f"tri/col_{p.split(',')[0]}_{k//24}.png",S); print(len(ids))
