"""Fit the resistor lengths of the complex band-pass filter to the 3-pole Butterworth response (TT, 27 C, nominal code):
the finite op amp bandwidth shifts the poles, so RF / RC of every stage are pre-distorted.
RIN follows from RF (gain 2 per stage; stage A has the 2 kohm VGA output in series).
usage: cbpf_fit.py [iterations=120]    prints the CBPF_R table for scripts/gen_cells.py"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cbpf_ac as ca
import gen_cells as g

RK = lambda L: 1.028 * L + 0.18            # kohm of a 1 um wide ppolyf_u_1k (TT 27 C)
LK = lambda r: (r - 0.18) / 1.028
CASE = "tt_tt_tt_27_3.3_6"
ST = "ABC"


def table(x):
    t = {}
    for k, st in enumerate(ST):
        rf, rc = x[2 * k], x[2 * k + 1]
        rin = LK(RK(rf) / 2 - (2.0 if st == g.CBPF_ORDER[0] else 0))
        t[st] = (round(rin, 2), round(rf, 2), round(rc, 2))
    return t


def subs(t):
    s = []
    for st in ST:
        for nm, v in zip(("RI", "RF", "RC"), t[st]):
            s.append((r"^(X%s[IQ][PN] .* ppolyf_u_1k r_width=1u) r_length=\S+" % nm, r"\1 r_length=%.2fu" % v))
    return s


def sim(x, tag="fit"):
    t = table(x); txt = ca.text(CASE)
    # the three stage subcircuits have the same instance names: substitute inside each .subckt body
    for st in ST:
        m = re.search(r"\.subckt cbpf_%s .*?\.ends" % st.lower(), txt, re.S); b = m.group(0)
        for a, r in subs({k: t[st] for k in ST}):
            b, n = re.subn(a, r, b, flags=re.M); assert n == 4, (a, n)
        txt = txt[:m.start()] + b + txt[m.end():]
    txt = txt.replace("ac_" + CASE, "ac_" + tag).replace("nz_" + CASE, "nz_" + tag)
    ca.run.ngspice(txt, "v2_cbpf_" + tag)
    return ca.resp(tag)


def resid(x, tag="fit"):
    f, gp, gn = sim(x, tag)
    e = []
    for ff, gg in ((f, gp), (-f, gn)):
        m = (ff >= -6e6) & (ff <= 15e6); idl = ca.ideal(ff[m])
        w = np.where(np.abs(ff[m] - ca.FIF) <= 3.3e6, 2.0, 1.0)
        e.append(w * 20 * np.log10(np.abs(gg[m]) / idl))
    return np.concatenate(e)


if __name__ == "__main__":
    from scipy.optimize import least_squares
    x0 = [float(a) for a in sys.argv[1:7]] if len(sys.argv) > 6 else [v for st in ST for v in g.CBPF_R[st][1:]]
    print("start", table(x0), "rms %.3f dB" % np.sqrt(np.mean(resid(x0) ** 2)))
    r = least_squares(resid, x0, x_scale=x0, diff_step=0.02, max_nfev=12, bounds=(2, 60))
    t = table(r.x)
    print("CBPF_R = {" + ", ".join('"%s": (%.2f, %.2f, %.2f)' % ((k,) + t[k]) for k in ST) + "}   rms error %.3f dB" % np.sqrt(np.mean(r.fun ** 2)))
