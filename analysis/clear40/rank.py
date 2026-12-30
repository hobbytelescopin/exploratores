"""Contact sheets in rank order. usage: rank.py name struct|ring axmin lo hi"""
import pickle,sys,numpy as np,glob
from PIL import Image,ImageDraw
L=pickle.load(open("tri.pkl","rb"));Z=[z for z in pickle.load(open("score.pkl","rb")) if z[1]=="ok"]
def stamps(ids):
    F={}
    for i in ids: F.setdefault("cut/"+L[i]["key"].split("/")[-1][:-12]+".pkl",[]).append(i)
    return {i:pickle.load(open(f,"rb"))[i].astype(np.float32) for f,v in F.items() for i in v}
def grey(s,px,soft=.05,hi=99.5):
    s=s-np.nanpercentile(s,20); n=1.48*np.nanmedian(np.abs(s[4:]-s[:-4]))/1.41; b=max(np.nanpercentile(s,hi),15*n)
    g=np.arcsinh(np.clip(np.nan_to_num(s)-n,0,None)/(b*soft))/np.arcsinh(1/soft); return Image.fromarray((np.clip(g,0,1)[::-1]*255).astype(np.uint8)).resize((px,px),Image.LANCZOS)
def sheet(ids,out,cols=14,px=140,lab=None):
    S=stamps(ids); W=Image.new("L",(cols*px,-(-len(ids)//cols)*px)); D=ImageDraw.Draw(W)
    for j,i in enumerate(ids):
        s=S[i]; rm=info[i]["rmax"]/.11 if i in info else 100; h=s.shape[0]//2; w=int(np.clip(1.5*rm,45,h)); s=s[h-w:h+w,h-w:h+w]
        x,y=j%cols*px,j//cols*px; W.paste(grey(s,px-2),(x,y)); D.rectangle([x,y,x+27,y+10],fill=0); D.text((x+1,y-1),str(i),fill=255)
    W.save(out)
info={z[0]:z[5] for z in Z}
if __name__=="__main__":
    name,by,ax,lo,hi=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    k={"ring":2,"struct":3,"bump":4}[by]
    A=[z for z in Z if z[3]<.75 and z[5]["ax"]>=ax and z[5]["hw"]<400]; NEW=len(sys.argv)>6; old=pickle.load(open(sys.argv[6],"rb")) if NEW else set(); A=[z for z in A if z[0] not in old]; A.sort(key=lambda z:-z[k]); print(len(Z),len(A),[round(z[k],3) for z in A[lo:hi:35]])
    sheet([z[0] for z in A[lo:hi]],f"tri/{name}.png")
