"""Complex band-pass filter: start-up from a supply ramp (no latched state), differential step, common-mode step,
and the response far above the band (peaking of the op amp loops).
usage: cbpf_tran.py [case ...]   case as in cbpf_ac.py      log: doc/v2/cbpf_tran.log"""
import os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cbpf_ac as ca


def one(case):
    vdd = float(case.split("_")[4]); t = ca.text(case); o = os.path.join(ca.OUT, "tr_%s.data" % case); oh = os.path.join(ca.OUT, "hf_%s.data" % case)
    t = re.sub(r"^VDD vdd 0 \S+", "VDD vdd 0 pwl(0 0 1u %g)" % vdd, t, flags=re.M)
    t = re.sub(r"^VCMI cmi 0 (\S+)", lambda m: "VCMI cmi 0 pwl(0 0 1u %s 6u %s 6.001u %g)" % (m.group(1), m.group(1), float(m.group(1)) + 0.05), t, flags=re.M)
    t = re.sub(r"^VIP sip cmi .*", "VIP sip cmi dc 0 ac 0.5 pwl(0 0 4u 0 4.001u 5m)", t, flags=re.M)
    t = re.sub(r"^VIN sin cmi .*", "VIN sin cmi dc 0 ac 0.5 180 pwl(0 0 4u 0 4.001u -5m)", t, flags=re.M)
    c = "\n".join([".control", "set num_threads=1", "tran 0.2n 8u uic", "wrdata %s v(yip) v(yin) v(yqp) v(yqn) v(xf.s1ip) v(xf.s1in) v(xf.s2ip) v(xf.s2in)" % o,
                   "alter VDD dc = %g" % vdd, "alter VCMI dc = %g" % (0.36 * vdd), "ac dec 50 1e6 3e9", "wrdata %s v(yip)-v(yin) v(xf.s1ip)-v(xf.s1in) v(xf.s2ip)-v(xf.s2in)" % oh, ".endc"])
    t = t[:t.index(".control")] + c + t[t.index(".endc") + 5:]
    log = ca.run.ngspice(t, "v2_cbpftr_" + case)
    if not os.path.exists(o):
        return case + " FAILED\n" + "\n".join(log.splitlines()[-12:])
    d = np.loadtxt(o); tt = d[:, 0]; v = d[:, 1::2]
    cm = (v[:, 0] + v[:, 1]) / 2; df = v[:, 0] - v[:, 1]; at = lambda x, y: float(np.interp(x, tt, y))
    m1 = (tt > 1e-6) & (tt < 4e-6); m2 = (tt > 4e-6) & (tt < 6e-6); m3 = tt > 6e-6
    h = np.loadtxt(oh); f = h[:, 0]; g = [20 * np.log10(np.hypot(h[:, 1 + 3 * k], h[:, 2 + 3 * k])) for k in range(3)]; hf = f > 30e6
    # largest rise of the response above 30 MHz (a loop that peaks shows as a bump on the falling slope)
    bump = max(float(np.max(x[hf] - np.minimum.accumulate(x[hf]))) for x in g)
    return ("%-22s start-up: outputs at 2 us %.3f / %.3f V, 4 us %.3f / %.3f V (target %.3f) | step 10 mV: final %+.2f mV, peak %+.2f mV | "
            "common-mode step 50 mV: output cm %+.1f mV peak, %+.1f mV final, differential %.2f mV peak | above 30 MHz: largest bump %.2f dB, level at 300 MHz %.1f dB"
            % (case, at(2e-6, v[:, 0]), at(2e-6, v[:, 1]), at(3.99e-6, v[:, 0]), at(3.99e-6, v[:, 1]), 0.36 * vdd,
               (df[m2][-1] - at(3.99e-6, df)) * 1e3, (df[m2] - at(3.99e-6, df))[np.argmax(abs(df[m2] - at(3.99e-6, df)))] * 1e3,
               (cm[m3] - at(5.99e-6, cm))[np.argmax(abs(cm[m3] - at(5.99e-6, cm)))] * 1e3, (cm[-1] - at(5.99e-6, cm)) * 1e3, np.max(abs(df[m3] - at(5.99e-6, df))) * 1e3,
               bump, float(np.interp(300e6, f, g[0]))))


if __name__ == "__main__":
    cases = sys.argv[1:] or ["tt_tt_tt_27_3.3_6", "ss_ss_ss_-20_3.135_0", "ss_ss_ss_85_3.135_2", "ff_ff_ff_-20_3.465_12", "ff_ff_ff_85_3.465_15", "sf_tt_tt_27_3.3_6", "fs_tt_tt_27_3.3_6",
                             "ss_ff_ff_85_3.135_15", "ff_ss_ss_-20_3.465_0"]
    with ProcessPoolExecutor(9) as ex:
        for r in ex.map(one, cases):
            print(r, flush=True)
