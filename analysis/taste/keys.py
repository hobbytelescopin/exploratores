import json,re,numpy as np
import render,final
src=open("page.py").read(); L={"Mergers":"M","Lenses":"L","Oddballs":"O","Rings and jellyfish":"R","Ghostly":"G"}; n={};o={}
for sec,k in re.findall(r'^\("(Mergers|Lenses|Oddballs|Rings and jellyfish|Ghostly)","(\w+)"',src,re.M):
    n[sec]=n.get(sec,0)+1; k0="x6" if k=="o6x" else k; r,d,w=final.T[k0][1:]; dx=dy=0
    if k0 in render.FETCHED: r0,d0=render.FETCHED[k0]; dx=int(round(-(r-r0)*np.cos(np.radians(d0))*3600/.055)); dy=int(round((d-d0)*3600/.055))
    o[f"{L[sec]}{n[sec]}"]=[k0,dx,dy,w]
json.dump(o,open("keys.json","w"),indent=0); print(len(o))
