import pickle,sys,collections,re
L=pickle.load(open("tri.pkl","rb"))
S={"ring":"2292 1546 592 3019 2263 1896 3664 1322 627 2262 2440 2685 90 1091 4141 796 3631 1814 1040 2654 3829 3778 1870 3228 4169 2662 3501 1428",
"spiral":"2152 2515 2512 786 3651 3782 902 2118 2550 3810 1652 3186 2598 2308 2612 996 3881 2636 483 3402 953 1209",
"edge":"2196 538 3510 237 1290 856 2551 2364 179",
"odd":"4030 1289 2350 2821 908 848 2477 4170 1154 2564 1053 3139 2388 967 81 3233 2579 533 2174 3530"}
C={int(i):k for k,v in S.items() for i in v.split()}
FL={"1012":["f184","f158","f106"]}
if __name__=="__main__":
    import stamp,numpy as np
    p=sys.argv[1]; T={i:(L[i]["ra"],L[i]["dec"]) for i in C if L[i]["prog"]==p}
    if p=="1084": F=["f184","f158","f129","f106","f087","f062"]
    else: F=FL.get(p,["f158","f106","f062"])
    if p=="1049": F=["f158","f062"]
    s=stamp.stamps(p,T,F,1000,workers=int(sys.argv[2])); pickle.dump(s,open(f"col_{p}.pkl","wb"))
    print(p,len(T),{k:{f:(v[1],round(float(np.isfinite(v[0]).mean()),2)) for f,v in d.items()} for k,d in s.items()})
