import pickle,sys,collections,re
L=pickle.load(open("tri.pkl","rb"))
S={"ring":"3912 2826 1608 1449 1657","spiral":"3802 1405 1275 1445","edge":"3770 1269","odd":"3941 1473 1534 1933 1380"}
C={int(i):k for k,v in S.items() for i in v.split()}
FL={"1012":["f184","f158","f106"]}
if __name__=="__main__":
    import stamp,numpy as np
    p=sys.argv[1]; T={i:(L[i]["ra"],L[i]["dec"]) for i in C if L[i]["prog"]==p}
    if p=="1084": F=["f184","f158","f129","f106","f087","f062"]
    else: F=FL.get(p,["f158","f106","f062"])
    if p=="1049": F=["f158","f062"]
    s=stamp.stamps(p,T,F,1000,workers=int(sys.argv[2])); pickle.dump(s,open(f"col2_{p}.pkl","wb"))
    print(p,len(T),{k:{f:(v[1],round(float(np.isfinite(v[0]).mean()),2)) for f,v in d.items()} for k,d in s.items()})
