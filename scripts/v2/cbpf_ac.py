"""Complex band-pass IF filter (cbpf): AC response of both sidebands, noise, supply current.
usage: cbpf_ac.py [gen] [case ...]     case = <mos>_<res>_<cap>_<temp>_<vdd>_<code>, e.g. tt_tt_tt_27_3.3_6
       cbpf_ac.py pvt                   corners with the code that the RC calibration would choose (nearest to nominal RC)
log: doc/v2/cbpf_ac.log"""
import os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run

FIF = 4.092e6; BW = 3.0e6; FS = 16.368e6
LIB = {"tt": "typical", "ss": "ss", "ff": "ff", "sf": "sf", "fs": "fs"}
OUT = os.path.join(run.SIM, "v2")


def gen():
    import gen_cells as g, gen_tb
    g.opamp_fd(); g.cbank(); [g.cbpf_stage(k) for k in g.CBPF_R]; g.cbpf(); gen_tb.tb_cbpf()
    return run.netlist("tb_cbpf")


def text(case, subs=()):
    mos, res, cap, temp, vdd, code = case.split("_")
    t = open(os.path.join(run.NET, "tb_cbpf.spice")).read()
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + LIB[mos]).replace("res_typical", "res_" + LIB[res]).replace("mimcap_typical", "mimcap_" + LIB[cap])
    t = t.replace(".control", ".temp %s\n.control" % temp, 1)
    t, n = re.subn(r"^VDD vdd 0 3.3", "VDD vdd 0 %s" % vdd, t, flags=re.M); assert n == 1
    t, n = re.subn(r"^VCMI cmi 0 1.19", "VCMI cmi 0 %g" % (0.36 * float(vdd)), t, flags=re.M); assert n == 1
    for k in range(4):
        t, n = re.subn(r"^VT%d t%d 0 \S+" % (k, k), "VT%d t%d 0 %s" % (k, k, vdd if (int(code) >> k) & 1 else "0"), t, flags=re.M); assert n == 1
    for a, b in subs:
        t, n = re.subn(a, b, t, flags=re.M); assert n >= 1, a
    return t.replace("cbpf_ac.data", os.path.join(OUT, "ac_%s.data" % case)).replace("cbpf_noise.data", os.path.join(OUT, "nz_%s.data" % case))


def resp(case):
    d = np.loadtxt(os.path.join(OUT, "ac_%s.data" % case))
    f = d[:, 0]; hi = d[:, 1] + 1j * d[:, 2]; hq = d[:, 4] + 1j * d[:, 5]
    return f, hi + 1j * hq, hi - 1j * hq           # frequency, G(+f), G(-f) (magnitude is what counts)


def ideal(f):
    return 2 / np.sqrt(1 + ((f - FIF) / BW) ** 6)


def one(a):
    case, subs = a if isinstance(a, tuple) else (a, ())
    log = run.ngspice(text(case, subs), "v2_cbpf_" + case)
    op = [l for l in log.splitlines() if l.startswith("RES op")]
    if not op:
        return case + "  FAILED\n" + "\n".join(log.splitlines()[-15:])
    f, gp, gn = resp(case); a = 20 * np.log10(np.abs(gp)); an = 20 * np.log10(np.abs(gn))
    at = lambda x, y=a: float(np.interp(x, f, y))
    pk = a.max(); i = np.where(a >= pk - 3)[0]; m = (f >= 2.0e6) & (f <= 6.2e6); m1 = (f >= 3.0e6) & (f <= 5.2e6)
    d = np.loadtxt(os.path.join(OUT, "nz_%s.data" % case)); nz = float(np.interp(FIF, d[:, 0], d[:, 1]))
    o = dict(x.split("=") for x in op[0].split()[2:])
    return ("%-22s g(4.092) %5.2f dB, peak %5.2f at %4.2f MHz, -3 dB %4.2f..%4.2f MHz, 3.0-5.2 MHz %+5.2f..%+5.2f dB, 2.0-6.2 MHz %+5.2f..%+5.2f dB | "
            "image -4.092: %5.1f dB, alias +20.46: %5.1f, -12.276: %5.1f dB | out noise %5.1f nV/rtHz (in %4.1f) | out %.2f V, x1 %.2f V, %.2f mA"
            % (case, at(FIF), pk, f[a.argmax()] / 1e6, f[i[0]] / 1e6, f[i[-1]] / 1e6, a[m1].min() - at(FIF), a[m1].max() - at(FIF), a[m].min() - at(FIF), a[m].max() - at(FIF),
               at(FIF, an) - at(FIF), at(20.46e6) - at(FIF), at(12.276e6, an) - at(FIF), nz * 1e9, nz * 1e9 / 10 ** (at(FIF) / 20),
               float(o["yip"]), float(o["x1"]), -float(o["idd"]) * 1e3))


def main():
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if "gen" in a:
        gen(); a.remove("gen")
    if "pvt" in a:
        # code = the one an ideal RC calibration picks: units = 20 / (R C relative to TT 27 C), R: ss / ff +-19.7 %, -20 / 85 C +5.5 / -5.0 %, C: +-10 %
        a = []
        for rc in ("tt", "ss", "ff"):
            for temp in ("-20", "27", "85"):
                k = {"tt": 1.0, "ss": 1.197 * 1.10, "ff": 0.803 * 0.90}[rc] * {"-20": 1.055, "27": 1.0, "85": 0.95}[temp]
                code = min(15, max(0, int(round(20 / k)) - 14))
                a += ["%s_%s_%s_%s_%s_%d" % (mos, rc, rc, temp, vdd, code) for mos in ("tt", "ss", "ff", "sf", "fs") for vdd in ("3.135", "3.3", "3.465")]
    cases = a or ["tt_tt_tt_27_3.3_6"]
    with ProcessPoolExecutor(14) as ex:
        for r in ex.map(one, cases):
            print(r, flush=True)


if __name__ == "__main__":
    main()
