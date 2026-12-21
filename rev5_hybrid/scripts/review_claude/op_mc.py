"""Monte Carlo (device mismatch, PDK switch sw_stat_mismatch) of the DC operating point of the whole macro (schematic),
built on op_all.py (2026-11-30).  Per seed: saturation margin (|vds| - |vdsat|) of every analog device, bias currents,
reference voltages, common-mode levels and output offsets.  usage: op_mc.py corner nseed  -> op_mc_<corner>.json"""
import csv, json, os, re, sys
import numpy as np
import op_all
from op_check import DIG
c = sys.argv[1]; n = int(sys.argv[2]); HERE = op_all.HERE
KEYS = ["v(vcm_bg)", "v(vbg_mon)", "v(vmon)", "v(lna_p)", "v(lna_n)", "v(gm_p)", "v(gm_n)", "v(tia_ip)", "v(tia_in)", "v(aip)", "v(ain)", "v(aqp)", "v(aqn)", "i(vdd)", "i(vddv)"]
J = os.path.join(HERE, f"op_mc_{c}.json")
res = json.load(open(J)) if os.path.exists(J) else {"node": {k: [] for k in KEYS}, "dev": {}, "seeds": [], "failed": []}
res.setdefault("seeds", []); res.setdefault("failed", [])
for seed in range(0, n + 1):                      # seed 0 = nominal (no mismatch)
    if seed in res["seeds"] or seed in res["failed"]: continue
    try:
        tag, o = op_all.run(c, extra=(f".param sw_stat_mismatch=1\n.option seed={seed}" if seed else ""), sfx="_mc", timeout=420)
        rows = list(csv.DictReader(open(os.path.join(HERE, tag + ".csv"))))
    except Exception as e:                        # no convergence of the DC solution within the time limit
        res["failed"].append(seed); json.dump(res, open(J, "w")); print(c, "seed", seed, "FAILED", type(e).__name__, flush=True)
        import subprocess; continue
    for k in KEYS:
        m = re.search(r"^%s = ([-+0-9.eE]+)" % re.escape(k), o, re.M | re.I); res["node"][k].append(float(m.group(1)) if m else float("nan"))
    for r in rows:
        if DIG.match(r["subckt"]): continue
        i = abs(float(r["id"])); res["dev"].setdefault(r["path"], dict(sub=r["subckt"], inst=r["inst"], W=r["W"], L=r["L"], id=[], mg=[]))
        res["dev"][r["path"]]["id"].append(i); res["dev"][r["path"]]["mg"].append(abs(float(r["vds"])) - abs(float(r["vdsat"])))
    res["seeds"].append(seed); json.dump(res, open(J, "w"))
    print(c, "seed", seed, "done", flush=True)
