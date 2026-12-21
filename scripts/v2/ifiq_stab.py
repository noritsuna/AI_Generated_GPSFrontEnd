"""v2 IF chain (if_iq, PEX: I and Q chain, filter and bias in one block): stability through the shared supply, as scripts/layout/if_stab.py for v1.
if_iq and the bias generator sit on one VDD / VSS pair that reaches the board through bond wires (L, R per rail); if_iq has RG ohm of on-chip
grid in each rail.  All VGAs at maximum gain (code 333), capacitor code 6, a 1 mV x 5 ns kick on the I input at 2 us; the outputs must ring
down (no sustained oscillation).  The decoupling capacitor of the macro (66 pF) is left out (as in v1: the harder case).
  cases: tt ideal / tt 2 nH 0.3 ohm / tt 5 nH 0.5 ohm / ss 5 nH / ff 5 nH
usage: ifiq_stab.py [case ...]   -> doc/v2/ifiq_stab.log (stdout)"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layout"))
import run, pexsim

RG = 3.0
CORN = {"tt": ("typical", 27, 3.3), "ss": ("ss", 85, 3.135), "ff": ("ff", -20, 3.465)}
CASES = [("tt_ideal", "tt", None, 0), ("tt_2n", "tt", "2n", 0.3), ("tt_5n", "tt", "5n", 0.5), ("ss_5n", "ss", "5n", 0.5), ("ff_5n", "ff", "5n", 0.5)]


def deck(tag, corner, L, R):
    lib, temp, v = CORN[corner]
    t = open(os.path.join(run.NET, "tb_ifiq.spice")).read()

    def rep(a, b):
        nonlocal t
        assert t.count(a) == 1, a; t = t.replace(a, b)
    rep("XB nb pb vdd 0 bias_gen", "XB nb pb vddc vssc bias_gen")
    rep("XIF iip iin iqp iqn g1a g1b g2a g2b g3a g3b pb nb t0 t1 t2 t3 oip oin oqp oqn vdd 0 if_iq",
        "XIF iip iin iqp iqn g1a g1b g2a g2b g3a g3b pb nb t0 t1 t2 t3 oip oin oqp oqn vddi vssi if_iq\nRGV vddc vddi %g\nRGS vssc vssi %g" % (RG, RG))
    sup = ("LBV vdd lv %s\nRBV lv vddc %g\nLBS 0 ls %s\nRBS ls vssc %g\n" % (L, R, L, R)) if L else "RBV vdd vddc 1m\nRBS 0 vssc 1m\n"
    rep("VDD vdd 0 3.3\n", "VDD vdd 0 %g\n" % v + sup)
    rep("VIP iip 0 dc 2.1 ac 0.5\n", "VIP iip vssc pulse(2.1 2.101 2u 1n 1n 5n 1)\n")
    rep("VIN iin 0 dc 2.1 ac 0.5 180\n", "VIN iin vssc dc 2.1\n")
    rep("VQP iqp 0 dc 2.1 ac 0\n", "VQP iqp vssc dc 2.1\n"); rep("VQN iqn 0 dc 2.1 ac 0\n", "VQN iqn vssc dc 2.1\n")
    for b in ("G1A", "G1B", "G2A", "G2B", "G3A", "G3B"):
        t, k = re.subn(r"^V%s (\S+) 0 0$" % b, r"V%s \1 vssc %g" % (b, v), t, flags=re.M); assert k == 1
    for k in range(4):
        t, n = re.subn(r"^VT%d t%d 0 \S+$" % (k, k), "VT%d t%d vssc %g" % (k, k, v if k in (1, 2) else 0), t, flags=re.M); assert n == 1
    t, n = re.subn(r"^(CLO\w+ \w+) 0 ", r"\1 vssc ", t, flags=re.M); assert n == 4
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + lib).replace("res_typical", "res_" + lib).replace("mimcap_typical", "mimcap_" + lib)
    fn = os.path.join(run.SIM, "v2", "ifiq_stab_" + tag)
    ctl = ".temp %g\n.option rshunt=1e13\n.control\nset num_threads=2\ntran 0.2n 7u\nwrdata %s v(oip)-v(oin) v(oqp)-v(oqn) v(vddc)-v(vssc) i(VDD)\n.endc" % (temp, fn)
    t, k = re.subn(r"^\.control.*?^\.endc", lambda m: ctl, t, flags=re.M | re.S); assert k == 1
    return pexsim.swap(t, "if_iq"), fn


def go(job):
    tag, t, fn = job
    o = run.ngspice(t, "v2_ifiq_stab_" + tag, timeout=200000)
    try:
        d = np.loadtxt(fn)
    except Exception:
        return tag, "no data: " + o[-400:]
    tt, yi, yq, s, i = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7]
    res = ["IDD %.2f mA" % (-i[(tt > 1.5e-6) & (tt < 2e-6)].mean() * 1e3)]
    for a, b in ((1.5e-6, 2e-6), (2.0e-6, 2.5e-6), (2.5e-6, 3e-6), (3e-6, 4e-6), (4e-6, 5e-6), (5e-6, 6e-6), (6e-6, 7e-6)):
        m = (tt >= a) & (tt < b)
        res.append("%.1f-%.1f us  I out pp %8.3f mV  Q out pp %8.3f mV  supply pp %7.3f mV" % (a * 1e6, b * 1e6, np.ptp(yi[m]) * 1e3, np.ptp(yq[m]) * 1e3, np.ptp(s[m]) * 1e3))
    return tag, res


if __name__ == "__main__":
    cs = [c for c in CASES if not sys.argv[1:] or c[0] in sys.argv[1:]]
    jobs = [(c[0],) + deck(*c) for c in cs]
    with ThreadPoolExecutor(len(jobs)) as ex:
        for tag, r in ex.map(go, jobs):
            print("==", tag); print("\n".join(r) if isinstance(r, list) else r, flush=True)
