from astroquery.mast import MastMissions
import sys
from concurrent.futures import ThreadPoolExecutor
m=MastMissions(mission="roman")
cols=["fileSetName","dataset_category","program","optical_element","skycell_name","max_exposure_time","ra","dec"]
def q(p):
    try:
        t=MastMissions(mission="roman").query_criteria(program=p,dataset_category="skycell",select_cols=cols,limit=50000)
        t.write(f"foot_{p}.ecsv",overwrite=True); 
        return p,len(t),t["ra"].min(),t["ra"].max(),t["dec"].min(),t["dec"].max(),max(t["max_exposure_time"])
    except Exception as e: return p,repr(e)[:200]
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(q,[1060,1061,1049,1062,1089,1084,1088,1012,1015,1033,1034,1042,1096,1019,1020,1023]): print(r,flush=True)
