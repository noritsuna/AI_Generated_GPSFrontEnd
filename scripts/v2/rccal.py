"""RC calibration replica (rc_cal): the code it selects at each corner, against the code nearest to the nominal RC.
usage: rccal.py [gen] [one <mos>_<res>_<cap>_<temp>_<vdd>]     default: all corners
log: doc/v2/rccal.log, codes: sim/v2/rccal_codes.json (used by cbpf_ac.py cal)"""
import json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run

LIB = {"tt": "typical", "ss": "ss", "ff": "ff", "sf": "sf", "fs": "fs"}
OUT = os.path.join(run.SIM, "v2")
KR = {"tt": 1.0, "ss": 1.197, "ff": 0.803}; KC = {"tt": 1.0, "ss": 1.10, "ff": 0.90}; KT = {"-20": 1.055, "27": 1.0, "85": 0.95}


def gen():
    import gen_cells as g, gen_tb
    g.cbank(); g.rc_cal(); gen_tb.tb_rccal()
    return run.netlist("tb_rccal")


def ideal(case):
    mos, res, cap, temp, vdd = case.split("_")
    return 20 / (KR[res] * KC[cap] * KT[temp]) - 14         # units wanted beyond the fixed ones


def one(case):
    mos, res, cap, temp, vdd = case.split("_")
    t = open(os.path.join(run.NET, "tb_rccal.spice")).read()
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + LIB[mos]).replace("res_typical", "res_" + LIB[res]).replace("mimcap_typical", "mimcap_" + LIB[cap])
    t = t.replace(".control", ".temp %s\n.control" % temp, 1)
    t, n = re.subn(r"\b3\.3\b", vdd, t); assert n >= 3
    px = bool(os.environ.get("PEX"))
    if px:                             # extracted rc_cal (scripts/v2/pex_v2.py): only the decisions, the nodes x and vth have no names any more
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layout")); import pexsim
        t = pexsim.swap(re.sub(r"^meas tran (x\d+|vth) .*\n", "", t, flags=re.M), "rc_cal")
    log = run.ngspice(t, "v2_rccal_" + case + ("_pex" if px else ""))
    try:
        q = [run.meas(log, "q%d" % c)[0] > float(vdd) / 2 for c in range(16)]
        x = [run.meas(log, "x%d" % c)[0] for c in range(16)] if not px else None; vth = run.meas(log, "vth")[0] if not px else None
    except Exception:
        return case, None, "FAILED\n" + "\n".join(log.splitlines()[-12:])
    code = next((c for c in range(16) if not q[c]), 15); mono = all(q[c] >= q[c + 1] for c in range(15))
    if px:
        return case, code, "%-20s PEX code %2d%s (ideal %5.2f -> %2d)" % (case, code, "" if mono else " NOT MONOTONIC", ideal(case), min(15, max(0, round(ideal(case)))))
    # the code at which x would equal the threshold, interpolated: where the decision changes
    d = [x[c] - vth for c in range(16)]; j = next((c for c in range(15) if d[c] > 0 >= d[c + 1]), None)
    xc = (j + d[j] / (d[j] - d[j + 1])) if j is not None else float("nan")
    i = ideal(case)
    return case, code, "%-20s code %2d%s (ideal %5.2f -> %2d), threshold crossing at code %5.2f, x - vth at the chosen code %+6.1f mV, one below %+6.1f mV" % (
        case, code, "" if mono else " NOT MONOTONIC", i, min(15, max(0, round(i))), xc, d[code] * 1e3, d[code - 1] * 1e3 if code else float("nan"))


def main():
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if "gen" in a:
        gen(); a.remove("gen")
    if "one" in a:
        cases = a[a.index("one") + 1:]
    else:
        cases = ["%s_%s_%s_%s_%s" % (m, r, c, t, v) for r in KR for c in KC for t in KT for m in ("tt", "ss", "ff", "sf", "fs") for v in ("3.135", "3.3", "3.465")]
    codes = {}
    with ProcessPoolExecutor(14) as ex:
        for case, code, txt in ex.map(one, cases):
            print(txt, flush=True); codes[case] = code
    if "one" not in a and not os.environ.get("PEX"):
        json.dump(codes, open(os.path.join(OUT, "rccal_codes.json"), "w"), indent=0)


if __name__ == "__main__":
    main()
