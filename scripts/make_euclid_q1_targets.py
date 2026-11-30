"""List the catalog TARGETIDs inside the public Euclid Q1 colour footprint (CDS MOC).

interactive.html uses the list to know which galaxies have a Euclid cutout; outside the
footprint hips2fits returns a blank white image rather than an error. Re-run after every
catalog update:  python scripts/make_euclid_q1_targets.py
"""
import json
import urllib.request

import healpy as hp
import numpy as np
import pyarrow.parquet as pq

# Both layers on the page must have data, so intersect their footprints.
LAYERS = ["CDS/P/Euclid/Q1/color", "CDS/P/Euclid/Q1/VIS"]
URL = "https://alasky.cds.unistra.fr/MocServer/query?ID={}&get=moc&fmt=json"

t = pq.read_table("desi_dwarfs.parquet", columns=["TARGETID", "RA", "DEC"]).to_pandas()
covered = np.ones(len(t), bool)
for layer in LAYERS:
    moc = json.load(urllib.request.urlopen(URL.format(layer.replace("/", "%2F")), timeout=60))
    inside = np.zeros(len(t), bool)
    for order, cells in moc.items():
        pix = hp.ang2pix(2 ** int(order), t.RA.values, t.DEC.values, nest=True, lonlat=True)
        inside |= np.isin(pix, cells)
    covered &= inside

ids = [str(i) for i in t.TARGETID[covered]]   # strings: int64 exceeds JS safe integers
with open("euclid_q1_targets.json", "w") as f:
    json.dump(ids, f, separators=(",", ":"))
print(f"{len(ids):,} of {len(t):,} galaxies have Euclid Q1 imaging")
