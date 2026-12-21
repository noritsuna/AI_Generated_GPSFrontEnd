"""LO leak of the mixer into the RF port, I half against Q half (ideal 8-phase LO of tb_mixer, no RF tone, mixer alone).
The LO pairs of one half are held static (P high, N low), so only the other half switches; the component at
fLO = 1571.33 MHz at RFP / RFN is fitted over the last 40 LO periods.  With the LNA connected this leak is amplified and mixed
down to DC, so a different leak of the two halves shows as a different DC at the I and Q outputs (scripts/layout/mix_dc.py).
usage: mix_leak.py <tag>=<sch | pex | netlist file> ...   TSTOP (default 2.5e-7)   -> sim/mix_leak/<tag>_<I|Q|IQ>.txt"""
import os, re, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pexsim
from pexsim import run
HALVES = os.environ.get("HALF", "I,Q,IQ").split(",")
OUT = os.path.join(pexsim.PROJ, "sim", "mix_leak"); TSTOP = float(os.environ.get("TSTOP", "2.5e-7")); TLO = 1272.809e-12 / 2


def deck(src, half, fn):
    t = open(os.path.join(pexsim.PROJ, "sim", "netlist", "tb_mixer.spice")).read()
    a = "XB nb pb vdd 0 bias_gen\n"; assert t.count(a) == 1; t = t.replace(a, "VNB nb 0 pwl(0 0 5n 0.9598)\nVPB pb 0 pwl(0 0 5n 2.0564)\n")
    t = re.sub(r"sin\(0 ARF", "sin(0 0", t)
    for k in "1234":
        if (k in "13") != (half == "I") and half != "IQ":
            for pn, v in (("P", "pwl(0 0 2n 2.0)"), ("N", "0")):      # (a 2 V source from t = 0 with "uic": time step too small)
                t, n = re.subn(r"^VL%s%s (\S+) 0 pulse.*$" % (k, pn), r"VL%s%s \1 0 %s" % (k, pn, v), t, flags=re.M); assert n == 1
    if src != "sch":
        t = pexsim.swap(t, "mixer_iq", pex=None if src == "pex" else src)
    a = t.index(".control"); b = t.index(".endc")
    ctl = (".option method=gear\n.control\nset num_threads=1\ntran 5p %g %g 5p uic\nlinearize v(rfp) v(rfn) v(ifip) v(ifin) v(ifqp) v(ifqn)\n"
           "wrdata %s v(rfp) v(rfn) v(ifip)-v(ifin) v(ifqp)-v(ifqn)\n" % (TSTOP, TSTOP - 45 * TLO, fn))
    return t[:a] + ctl + t[b:]


def go(a):
    tag, src, half = a; fn = os.path.join(OUT, "%s_%s.txt" % (tag, half))
    run.ngspice(deck(src, half, fn), "mix_leak_%s_%s" % (tag, half), timeout=20000)
    d = np.loadtxt(fn); t = d[:, 0]; m = t >= t[-1] - 40 * TLO; w = np.exp(-2j * np.pi * t[m] / TLO)
    p, n = 2 * np.mean(d[m, 1] * w), 2 * np.mean(d[m, 3] * w)
    return tag, half, (p + n) / 2, p - n, d[m, 5].mean(), d[m, 7].mean()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = [(a.split("=")[0], a.split("=")[1], h) for a in sys.argv[1:] for h in HALVES]
    with ThreadPoolExecutor(9) as ex:
        res = {(r[0], r[1]): r[2:] for r in ex.map(go, jobs)}
    for a in sys.argv[1:]:
        tag = a.split("=")[0]; f = lambda z: "%.3f mV %+6.1f deg" % (abs(z) * 1e3, np.degrees(np.angle(z)))
        for h in HALVES:
            cm, df, di, dq = res[(tag, h)]
            print("%-8s %-2s switching: common %s, differential %s; out DC I %+.2f Q %+.2f mV" % (tag, h, f(cm), f(df), di * 1e3, dq * 1e3))
        if "Q" in HALVES and "I" in HALVES:
          print("%-8s common-mode leak Q half / I half = %.3f, phase Q - I = %+.1f deg" % (
            tag, abs(res[(tag, "Q")][0]) / abs(res[(tag, "I")][0]), np.degrees(np.angle(res[(tag, "Q")][0] / res[(tag, "I")][0]))))
