"""Stream whole Roman mosaics from the public bucket, keeping only tiles that MAST lists."""
import pickle,re,os,json,time,numpy as np,asdf,fsspec,requests,sys

from astropy.wcs import WCS
B="https://stpubdata.s3.us-east-1.amazonaws.com/"
_R=None
def inv():
    global _R
    if _R is None:_R=pickle.load(open("inv.pkl","rb"))
    return _R
def keys(prog,filt,sub=None):
    return [k for k,z in inv()[f"roman/public/{prog}/"][0] if k.endswith(f"_{filt}_coadd.asdf") and (sub is None or re.search(sub,k))]
def load(key,arrays=("data",)):
    import roman_datamodels as rdm

    f=fsspec.open(B+key,block_size=8<<20,cache_type="readahead").open()
    m=rdm.open(asdf.open(f,lazy_load=True,memmap=False))
    w=dict(m.meta.wcsinfo); out=[np.array(m[a]) for a in arrays]
    f.close(); return w,out
_M={}
def mast(prog):
    if prog not in _M:
        from astropy.table import Table
        _M[prog]=set(Table.read(f"foot_{prog}.ecsv")["fileSetName"])
    return _M[prog]
_keys0=keys
def keys(prog,filt,sub=None):
    """Only tiles the MAST search lists. The bucket also holds superseded ones on a mirrored grid."""
    return [k for k in _keys0(prog,filt,sub) if k.split('/')[-1][:-11] in mast(prog)]
