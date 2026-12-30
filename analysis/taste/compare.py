"""Compare picks with the rest. Run after measure.py, from the same folder."""
import json

import numpy as np

from measure import PICKS, test

table = json.load(open("taste.json"))
ids = np.array(list(table))
rng = np.random.default_rng(1)
for title, keep in (("All 40", ids), ("Oddballs, rings and jellyfish only", ids[[i[0] in "OR" for i in ids]])):
    picked = np.isin(keep, PICKS)
    print(f"{title}: {picked.sum()} picks, {(~picked).sum()} others")
    for name, sign in (("visibility", 1), ("clutter", -1), ("size", 1), ("light", 1)):
        x = np.array([table[i][name] for i in keep])
        a, p = test(sign * x, picked, rng)
        print(f"  {name:10s} median picks {np.median(x[picked]):7.3f}, others {np.median(x[~picked]):7.3f}, AUC {a:.2f}, chance {p:.3f}")
