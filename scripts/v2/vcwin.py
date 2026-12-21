"""VCTRL window comparators (vc_win behind vmon_buf): thresholds and hysteresis over corners.
usage: vcwin.py [gen] [<mos>_<res>_<temp>_<vdd> ...]     log: doc/v2/vcwin.log"""
import os, re, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run

LIB = {"tt": "typical", "ss": "ss", "ff": "ff", "sf": "sf", "fs": "fs"}
K = ["hi_on", "hi_off", "lo_on", "lo_off", "idd", "vm", "vi"]


def gen():
    import gen_cells as g, gen_tb
    g.vmon_buf(); g.vc_win(); gen_tb.tb_vcwin()
    return run.netlist("tb_vcwin")


def one(case):
    mos, res, temp, vdd = case.split("_")
    t = open(os.path.join(run.NET, "tb_vcwin.spice")).read()
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + LIB[mos]).replace("res_typical", "res_" + LIB[res])
    t = t.replace(".control", ".temp %s\n.control" % temp, 1)
    t, n = re.subn(r"^VDD vdd 0 3.3", "VDD vdd 0 %s" % vdd, t, flags=re.M); assert n == 1
    t = t.replace("=1.5 ", "=%.3f " % (float(vdd) / 2))
    if os.environ.get("PEX"):          # extracted vc_win (scripts/v2/pex_v2.py)
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layout")); import pexsim
        t = pexsim.swap(t, "vc_win")
    log = run.ngspice(t, "v2_vcwin_" + case + ("_pex" if os.environ.get("PEX") else ""))
    try:
        return case, {k: run.meas(log, k)[0] for k in K}
    except Exception:
        return case, "\n".join(log.splitlines()[-10:])


def main():
    a = sys.argv[1:]
    if "gen" in a:
        gen(); a.remove("gen")
    cases = a or ["%s_%s_%s_%s" % (m, r, t, v) for m in ("tt", "ss", "ff", "sf", "fs") for r in ("tt", "ss", "ff") for t in ("-20", "27", "85") for v in ("3.135", "3.3", "3.465")]
    with ProcessPoolExecutor(14) as ex:
        res = dict(ex.map(one, cases))
    print("%-18s | HI on, off: V (x VDD) | LO on, off: V (x VDD) | hysteresis HI, LO mV | buffer error at 1.7 V, mV | supply uA" % "corner")
    R = {k: [] for k in ("hi_on", "hi_off", "lo_on", "lo_off", "hh", "hl")}
    for c in cases:
        o = res[c]; v = float(c.split("_")[-1])
        if isinstance(o, str):
            print(c, "FAILED\n" + o); continue
        for k in ("hi_on", "hi_off", "lo_on", "lo_off"):
            R[k].append(o[k] / v)
        R["hh"].append(o["hi_on"] - o["hi_off"]); R["hl"].append(o["lo_off"] - o["lo_on"])
        print("%-18s | %.3f %.3f (%.3f %.3f) | %.3f %.3f (%.3f %.3f) | %5.1f %5.1f | %+5.1f | %.0f" % (c, o["hi_on"], o["hi_off"], o["hi_on"] / v, o["hi_off"] / v,
              o["lo_on"], o["lo_off"], o["lo_on"] / v, o["lo_off"] / v, 1e3 * (o["hi_on"] - o["hi_off"]), 1e3 * (o["lo_off"] - o["lo_on"]), 1e3 * (o["vm"] - o["vi"]), -1e6 * o["idd"]))
    for k, n in (("hi_on", "HI on / VDD"), ("hi_off", "HI off / VDD"), ("lo_on", "LO on / VDD"), ("lo_off", "LO off / VDD")):
        print("  %-13s %.3f ... %.3f" % (n, min(R[k]), max(R[k])))
    print("  hysteresis HI %.1f ... %.1f mV, LO %.1f ... %.1f mV" % (1e3 * min(R["hh"]), 1e3 * max(R["hh"]), 1e3 * min(R["hl"]), 1e3 * max(R["hl"])))


if __name__ == "__main__":
    main()
