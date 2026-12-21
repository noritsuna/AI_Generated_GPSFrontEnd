"""saturation margin / overdrive of the analog devices over the corners (reads op_*.csv of op_all.py)"""
import csv, glob, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
DIG = re.compile(r"^(inv_|nand|nor|dff|div|pfd|cdm|decap|lo_diff2se|maneatis|pmix|sa_comp|afc_dac|adc2b|top$)")
C = {}
for f in sorted(glob.glob(HERE + "/op_*.csv")):
    C[os.path.basename(f)[3:-4]] = {r["path"]: r for r in csv.DictReader(open(f))}
corners = list(C); ref = C["tt"]
seen = collections.OrderedDict()
for p, r in ref.items():
    if DIG.match(r["subckt"]): continue
    key = (r["subckt"], r["inst"])
    if key in seen: continue          # first instance of each cell is enough (identical cells)
    seen[key] = p
rows = []
for (sub, inst), p in seen.items():
    r = ref[p]; W, L = float(r["W"]), float(r["L"])
    d = {}
    for c in corners:
        q = C[c][p]; i = abs(float(q["id"])); vds = abs(float(q["vds"])); vsat = abs(float(q["vdsat"]))
        vov = abs(float(q["vgs"])) - abs(float(q["vth"])); gm = float(q["gm"])
        d[c] = (i, vds - vsat, vov, gm / i if i > 1e-9 else 0, vds, vsat)
    rows.append((sub, inst, r["model"][0], W, L, r["nf"], r["m"], r["D"], r["G"], r["S"], d))
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "flag"
    print("corners:", corners)
    for sub, inst, t, W, L, nf, m, D, G, S, d in rows:
        itt = d["tt"][0]
        if itt < 0.2e-6 and all(v[0] < 0.2e-6 for v in d.values()): continue      # off devices (switches, startup)
        mmin = min(v[1] for v in d.values()); cmin = min(d, key=lambda c: d[c][1])
        if mode == "flag" and mmin > 0.10: continue
        print("%-14s %-8s %s W=%-5g L=%-4g nf=%-2s m=%-2s D=%-9s G=%-9s S=%-6s | TT id=%8.2fuA vds=%.3f vdsat=%.3f margin=%+.3f vov=%+.3f gm/id=%4.1f | worst margin %+.3f @%s (id %.2fuA)" % (
            sub, inst, t, W, L, nf, m, D, G, S, itt*1e6, d["tt"][4], d["tt"][5], d["tt"][1], d["tt"][2], d["tt"][3], mmin, cmin, d[cmin][0]*1e6))
    if mode == "table":
        with open(os.path.join(HERE, "op_table.txt"), "w") as f:
            f.write("# cell inst type W/L(xnf,m) gate | TT: id[uA] vds vdsat margin vov gm/id | worst margin @corner | id min..max over corners [uA]\n")
            for sub, inst, t, W, L, nf, m, D, G, S, d in rows:
                if all(v[0] < 0.2e-6 for v in d.values()): continue
                cmin = min(d, key=lambda c: d[c][1]); a = d["tt"]; ii = [v[0]*1e6 for v in d.values()]
                f.write("%-13s %-8s %s %5g/%-4g x%-2s m%-2s G=%-9s| %8.1f %.2f %.2f %+.2f %+.2f %4.1f | %+.2f @%-10s | %.1f..%.1f\n" % (
                    sub, inst, t, W, L, nf, m, G, a[0]*1e6, a[4], a[5], a[1], a[2], a[3], d[cmin][1], cmin, min(ii), max(ii)))
