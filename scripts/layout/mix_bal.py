"""Balance of the LO couplings into the mixer's switch nodes (extracted netlist): the DC they make at the I / Q outputs.
A capacitor C from an LO gate line g into a node m between the lower and the upper switches injects C dV/dt, which the upper
switches commutate: DC ~ -sin(phase of g relative to the upper LO), with the sign s(m) of the node (mpa +, mpb -, mna -, mnb +).
Per half: sum over nodes and gate lines of s(m) * w(g) * C(g, m), in fF (the built-in gate-drain overlaps cancel in this sum).
usage: mix_bal.py [netlist file ...]   (default layout/mag/mixer_iq.pex.spice)"""
import os, re, sys, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pexsim, pexcap
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gen_cells
TRIM = {"%gu" % w: "gl" + k[1:].lower() for k, w in gen_cells.LO_TRIM.items()}     # the gate lines are recognised by their trim device
PH = {"1": 0, "2": -45, "3": -90, "4": 45}; UP = {"I": "1", "Q": "2"}; LOW = {"I": "3", "Q": "4"}
SG = {"pa": 1, "pb": -1, "na": -1, "nb": 1}


def nodes(f):
    cc, dev, rr = pexcap.load(f); s = open(f).read().replace("\n+", " "); b = pexcap.base
    mos = [[b(x) for x in l.split()[1:4]] for l in s.split("\n") if l[:1] == "X" and "nfet" in l]
    gl = {n: TRIM[k.split("/")[0][1:]] for n, g in dev.items() for k in g if k[0] == "g" and k.endswith("/2u") and k.split("/")[0][1:] in TRIM}
    tail = {x for d, g, s_ in mos if g == "NB" for x in (d, s_)} - {"VSS"}
    x = {}
    for d, g, s_ in mos:
        if g in ("RFP", "RFN"):
            for t in (d, s_):
                if t not in tail:
                    x[t] = "p" if g == "RFP" else "n"
    m = {}
    for d, g, s_ in mos:
        if gl.get(g, "")[2:3] in "34" and gl.get(g):
            for a, c in ((d, s_), (s_, d)):
                if a in x:
                    k = gl[g][2]; m[c] = "m%s%s%s" % (x[a], "a" if gl[g][3] == "n" else "b", "I" if k == "3" else "Q")
    return cc, gl, m


def bal(f, show=False):
    cc, gl, m = nodes(f); out = {}
    for h in "IQ":
        tot = 0; rows = []
        for n, name in sorted(m.items(), key=lambda kv: kv[1]):
            if name[-1] != h:
                continue
            row = []
            for g, gn in sorted(gl.items(), key=lambda kv: kv[1]):
                w = -math.sin(math.radians(PH[gn[2]] - PH[UP[h]])) * (1 if gn[3] == "p" else -1)
                c = cc[n].get(g, 0) * 1e15; tot += SG[name[1:3]] * w * c
                if abs(w) > 0.1 and c > 0.02:
                    row.append("%s %.2f" % (gn, c))
            rows.append("    %s: %s" % (name, "  ".join(row)))
        out[h] = tot
        if show:
            print("  %s half: %+.2f fF" % (h, tot)); print("\n".join(rows))
    return out


if __name__ == "__main__":
    for f in sys.argv[1:] or [os.path.join(pexsim.MAG, "mixer_iq.pex.spice")]:
        print(f[-60:]); bal(f, True)
