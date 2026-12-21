"""start-up and supply step of the v2 VGA bias (bias_vga in tb_vgac): VDD ramps 0 -> vdd in <tr>, then steps by +5 % and back.
Prints the values after start-up against the operating point, the overshoot of the tail current and the ringing after the steps.
usage: vga_start.py [<mos>_<res>_<temp>_<vdd>_<tr us> ...]   (tb_vgac must be netlisted: vga_stage.py gen)"""
import os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run
from vga_stage import LIB

SIG = ["vdd", "nbv", "pcm", "xbv.pg", "xbv.ro", "ac0p", "acfp", "ab0p"]


def one(case):
    mos, res, temp, vdd, tr = case.split("_"); vdd = float(vdd); tr = float(tr) * 1e-6
    t = open(os.path.join(run.NET, "tb_vgac.spice")).read()
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + LIB[mos]).replace("res_typical", "res_" + LIB[res])
    t0 = 5e-6; t1 = t0 + tr + 400e-6; t2 = t1 + 200e-6; t3 = t2 + 200e-6
    pwl = "pwl(0 0 %g 0 %g %g %g %g %g %g %g %g %g %g)" % (t0, t0 + tr, vdd, t1, vdd, t1 + 1e-6, vdd * 1.05, t2, vdd * 1.05, t2 + 1e-6, vdd)
    t, n = re.subn(r"^VDD vdd 0 3.3", "VDD vdd 0 " + pwl, t, flags=re.M); assert n == 1
    dat = os.path.join(run.SIM, "v2_vgast_%s.txt" % case)
    ctl = "\n".join([".temp " + temp, ".control", "set num_threads=1", "set wr_singlescale", "tran 50n %g uic" % t3,
                     "wrdata %s %s i(VTNBV)" % (dat, " ".join("v(%s)" % s for s in SIG)), ".endc"])
    t = t[:t.index(".control")] + ctl + t[t.index(".endc") + 5:]
    log = run.ngspice(t, "v2_vgast_" + case)
    if not os.path.exists(dat):
        return case, None
    d = np.loadtxt(dat); os.remove(dat); tt = d[:, 0]; v = {s: d[:, i + 1] for i, s in enumerate(SIG)}; it = -8e3 * d[:, -1]
    at = lambda x, ts: x[np.searchsorted(tt, ts) - 1]
    o = {s: at(v[s], t1) for s in SIG}; o["it"] = at(it, t1); o["itmax"] = it[tt < t1].max()
    m = tt < t1; bad = np.where(m & (abs(v["ac0p"] - o["ac0p"]) > 0.02 * vdd))[0]; o["tset"] = tt[bad[-1]] - t0 - tr if len(bad) else 0
    for k, (ta, tb) in (("up", (t1, t2)), ("dn", (t2, t3))):
        m = (tt > ta + 1e-6) & (tt < tb); x = v["pcm"][m] - v["vdd"][m]; e = at(v["pcm"] - v["vdd"], tb); s = at(v["pcm"] - v["vdd"], ta)
        o["os" + k] = max(0, (x - e).max() if e > s else (e - x).max()) / max(abs(e - s), 1e-3)     # overshoot of VDD - PCM / its change
        o["o" + k] = at(v["acfp"], tb)
    return case, o


def main():
    cases = sys.argv[1:] or ["%s_%s_%s_%s_%s" % (m, r, t, vd, tr) for m in ("tt", "ss", "ff") for r in ("ss", "ff") for t in ("-20", "85") for vd in ("3.135", "3.465") for tr in ("10", "1000")]
    with ProcessPoolExecutor(14) as ex:
        res = dict(ex.map(one, cases))
    print("%-24s | after start-up: nbv pcm c-stage out (code 0, fix) b out | tail mA, its maximum | settled after ramp, us | +5 %% step: fix out, overshoot of PCM | -5 %%: same" % "corner_ramp us")
    for c in cases:
        o = res[c]
        if o is None:
            print(c, "FAILED"); continue
        print("%-24s | %.3f %.3f %.3f %.3f %.3f | %.3f %.3f | %6.1f | %.3f %3.0f %% | %.3f %3.0f %%" % (c, o["nbv"], o["pcm"], o["ac0p"], o["acfp"], o["ab0p"], o["it"], o["itmax"], o["tset"] * 1e6,
              o["oup"], 100 * o["osup"], o["odn"], 100 * o["osdn"]))


if __name__ == "__main__":
    main()
