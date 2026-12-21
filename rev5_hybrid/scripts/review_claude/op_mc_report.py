"""summary of op_mc.py: spread of the key nodes and the devices whose saturation margin becomes small with mismatch"""
import json, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for c in sys.argv[1:] or ["tt"]:
    r = json.load(open(os.path.join(HERE, f"op_mc_{c}.json"))); N = r["node"]; n = len(r["seeds"])
    print(f"== {c}: {n-1} mismatch samples + nominal; seeds without DC convergence in the time limit: {r['failed']}")
    a = lambda k: np.array(N[k])
    def st(name, x, unit="V", sc=1.0):
        x = np.asarray(x)*sc; print(f"  {name}: nominal {x[0]:.4g}, mean {x[1:].mean():.4g}, sigma {x[1:].std(ddof=1):.3g}, min {x[1:].min():.4g}, max {x[1:].max():.4g} {unit}")
    st("VCM_BG (TIA common mode)", a("v(vcm_bg)")); st("VBG_MON", a("v(vbg_mon)"))
    st("LNA output common mode", (a("v(lna_p)") + a("v(lna_n)"))/2); st("LNA output difference", a("v(lna_p)") - a("v(lna_n)"), "mV", 1e3)
    st("RF gm output common mode", (a("v(gm_p)") + a("v(gm_n)"))/2); st("TIA I output common mode", (a("v(tia_ip)") + a("v(tia_in)"))/2)
    st("TIA I output offset", a("v(tia_ip)") - a("v(tia_in)"), "mV", 1e3)
    st("ADC input I common mode", (a("v(aip)") + a("v(ain)"))/2); st("ADC input I offset (gain code 111000 setting of op_all)", a("v(aip)") - a("v(ain)"), "mV", 1e3)
    st("ADC input Q offset", a("v(aqp)") - a("v(aqn)"), "mV", 1e3); st("I(VDD)", -a("i(vdd)"), "mA", 1e3); st("I(VDDV)", -a("i(vddv)"), "mA", 1e3)
    rows = []
    for p, d in r["dev"].items():
        i = np.array(d["id"]); m = np.array(d["mg"])
        if i[0] < 0.2e-6: continue
        rows.append((m[1:].min(), m[0], m[1:].std(ddof=1), i[0], i[1:].std(ddof=1)/max(i[0], 1e-12), d["sub"], d["inst"], d["W"], d["L"], p))
    rows.sort()
    seen = set(); k = 0
    print("  devices with the smallest saturation margin |vds| - |vdsat| over the samples (one per cell and instance name):")
    for mn, m0, sg, i0, si, sub, inst, W, L, p in rows:
        if (sub, inst) in seen: continue
        seen.add((sub, inst)); k += 1
        print(f"    {sub:14s} {inst:9s} W/L {W}/{L}: margin nominal {m0*1e3:+.0f} mV, worst {mn*1e3:+.0f} mV (sigma {sg*1e3:.0f} mV), id {i0*1e6:.1f} uA (sigma {si*100:.1f} %)")
        if k >= 14: break
    neg = {(sub, inst) for mn, m0, sg, i0, si, sub, inst, W, L, p in rows if mn < 0 and m0 >= 0}
    print(f"  devices in saturation at nominal that leave it in at least one sample: {len(neg)} {sorted(neg)[:12]}")
    cur = [(si, sub, inst, i0) for mn, m0, sg, i0, si, sub, inst, W, L, p in rows if i0 > 5e-6]; cur.sort(reverse=True)
    print("  largest relative current spread (devices above 5 uA): " + "; ".join(f"{sub}/{inst} {si*100:.1f} % of {i0*1e6:.0f} uA" for si, sub, inst, i0 in cur[:8]))
