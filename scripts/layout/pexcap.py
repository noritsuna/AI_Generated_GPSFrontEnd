"""Parasitic capacitance per net of an extracted netlist (layout/mag/<cell>.pex.spice): total, the largest partners, and the MOS
terminals on the net (d/g/s + W/L, to recognise anonymous nets).   usage: pexcap.py <cell> [n nets, default 40] [name filter regex]"""
import re, sys, os, collections
import pexsim
U = {"f": 1e-15, "p": 1e-12, "a": 1e-18, "n": 1e-9, "u": 1e-6}
base = lambda n: re.sub(r"\.[tn]\d+$", "", n)


def val(x):
    return float(x[:-1]) * U[x[-1]] if x[-1] in U else float(x)


def load(f):
    s = open(f).read().replace("\n+", " ")
    cc = collections.defaultdict(collections.Counter); dev = collections.defaultdict(collections.Counter); rr = collections.Counter()
    for l in s.split("\n"):
        p = l.split()
        if not p:
            continue
        if p[0][0] == "C":
            a, b = base(p[1]), base(p[2])
            if a != b:
                cc[a][b] += val(p[3]); cc[b][a] += val(p[3])
        elif p[0][0] == "R":
            rr[base(p[1])] += val(p[3])
        elif p[0][0] == "X" and "fet" in l:
            w = re.search(r" w=(\S+)", l).group(1); L = re.search(r" l=(\S+)", l).group(1)
            for term, n in zip("dgsb", p[1:5]):
                dev[base(n)][term + w + "/" + L] += 1
    return cc, dev, rr


if __name__ == "__main__":
    cc, dev, rr = load(os.path.join(pexsim.MAG, sys.argv[1] + ".pex.spice"))
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40; flt = sys.argv[3] if len(sys.argv) > 3 else "."
    tot = {k: sum(c.values()) for k, c in cc.items() if k not in ("VSS", "VDD") and re.search(flt, k)}
    for k in sorted(tot, key=tot.get, reverse=True)[:n]:
        print("%-16s %6.1f fF, R %5.0f | %s | %s" % (k, tot[k] * 1e15, rr[k], ", ".join("%s %.1f" % (a, v * 1e15) for a, v in cc[k].most_common(4)),
                                                 " ".join("%s:%d" % kv for kv in sorted(dev[k].items()))[:80]))
