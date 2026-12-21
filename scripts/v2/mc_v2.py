"""Mismatch Monte Carlo of the v2 blocks (sw_stat_mismatch = 1: MOS only, the PDK has no mismatch model for resistors and MIM;
a FET with m > 1 gets par = m as in scripts/review/final_mc.py).  Seed 0 = nominal.
  ifiq   IF chain (tb_ifiq), TT 27 C 3.3 V, capacitor code 6, gain code 111: gain, band, image, DC of the four outputs
  vcwin  window comparators (tb_vcwin), TT: thresholds
  rccal  RC replica (tb_rccal), TT: code found and the interpolated crossing
usage: mc_v2.py ifiq|vcwin|rccal [n=40] [jobs=4]     -> doc/v2/mc_<kind>.log (stdout)"""
import os, re, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run, mc_mismatch as mc
_ng = run.ngspice
SEED = [0]


def ngspice(text, tag, **kw):
    t, k = re.subn(r"\bm=(\d+) par=1\b", lambda m: "m=%s par=%s" % (m.group(1), m.group(1)), text); assert k > 0
    t = t.replace("echo RES op ", "let dci = v(oip)-v(oin)\nlet dcq = v(oqp)-v(oqn)\necho RESDC $&dci $&dcq $&v(oip) $&v(oqp)\necho RES op ", 1)
    out = _ng(mc.mm(t, SEED[0]), "%s_mm%d" % (tag, SEED[0]), **kw)
    DC[:] = [l for l in out.splitlines() if l.startswith("RESDC")]
    return out


DC = []
run.ngspice = ngspice


def ifiq(seed):
    import ifiq_ac
    SEED[0] = seed; ifiq_ac.OUT = os.path.join(run.SIM, "v2", "mc%d" % seed); os.makedirs(ifiq_ac.OUT, exist_ok=True)
    r = ifiq_ac.new("tt_tt_tt_27_3.3_6_111")
    return "seed %3d %s | %s" % (seed, r[r.index("code"):] if "code" in r else r[:300], DC[0] if DC else "")


def vcwin(seed):
    import vcwin as v
    SEED[0] = seed; c, r = v.one("tt_tt_27_3.3")
    return "seed %3d %s" % (seed, " ".join("%s %.4f" % (k, r[k]) for k in v.K) if isinstance(r, dict) else r[:300])


def rccal(seed):
    import rccal as v
    SEED[0] = seed; c, code, r = v.one("tt_tt_tt_27_3.3")
    return "seed %3d %s" % (seed, r[:300])


if __name__ == "__main__":
    kind = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 40; jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    with Pool(jobs) as p:
        rows = list(p.imap(globals()[kind], range(n + 1)))
    for r in rows:
        print(r)
    num = lambda pat: np.array([[float(x) for x in m] for r in rows[1:] for m in re.findall(pat, r)])
    st = lambda name, a, u="": print("  %-34s mean %9.4f  sigma %8.4f  min %9.4f  max %9.4f %s" % (name, a.mean(), a.std(ddof=1), a.min(), a.max(), u))
    print("== %d seeds (seed 0 = nominal, not counted)" % n)
    if kind == "ifiq":
        a = num(r"g\(4\.092\) +([\d.+-]+) dB, -3 dB +([\d.]+)\.\.([\d.]+) MHz.*?image -4\.092: +([\d.+-]+) dB.*?RESDC (\S+) (\S+) (\S+) (\S+)")
        for k, nm in enumerate(("gain at 4.092 MHz, dB", "-3 dB low, MHz", "-3 dB high, MHz", "image -4.092 MHz, dB", "DC of the I output (diff), V", "DC of the Q output (diff), V", "level of OUTIP, V", "level of OUTQP, V")):
            st(nm, a[:, k])
    elif kind == "vcwin":
        a = num(r"hi_on (\S+) hi_off (\S+) lo_on (\S+) lo_off (\S+)")
        for k, nm in enumerate(("HI on", "HI off", "LO on", "LO off")):
            st(nm + ", V", a[:, k]); st(nm + " / VDD", a[:, k] / 3.3)
    else:
        a = num(r"code +(\d+).*?crossing at code +([\d.+-]+)")
        st("code found", a[:, 0]); st("interpolated crossing, codes", a[:, 1])
