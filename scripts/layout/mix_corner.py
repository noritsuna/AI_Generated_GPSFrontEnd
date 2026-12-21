"""Mixer PEX over corners: load of the 8 LO pins (as lo_trim.py: AC at fLO/2, operating point of tb_mixer) and conversion gain /
I-Q phase (as pex_mixer.py: tb_mixer transient, ideal LO).  The LO trims (gen_cells.LO_TRIM) were set at TT only.
usage: mix_corner.py [tag=<mixer pex netlist> ...] (default v2d = layout/mag)   -> stdout"""
import os, sys, re
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v2"))
os.environ.setdefault("PDK", "gf180mcuD"); os.environ.setdefault("PDK_ROOT", os.path.expanduser("~/pdk"))
import pexsim, ifiq_ac
from pexsim import run
PINS = ["L1P", "L1N", "L2P", "L2N", "L3P", "L3N", "L4P", "L4N"]; F = 785.664e6
CORNERS = [("tt", "tt", "tt", "27", "3.3"), ("ss", "ss", "ss", "125", "3.0"), ("ff", "ff", "ff", "-40", "3.6"), ("ss", "ss", "ss", "-40", "3.6"),
           ("ff", "ff", "ff", "125", "3.0"), ("tt", "tt", "ss", "27", "3.3"), ("tt", "tt", "ff", "27", "3.3")]
BASE = open(os.path.join(pexsim.PROJ, "sim", "netlist", "tb_mixer.spice")).read()


def fit(t, y, f):
    A = np.column_stack([np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t), np.ones_like(t), t])
    c = np.linalg.lstsq(A, y, rcond=None)[0]
    return np.hypot(c[0], c[1]), np.degrees(np.arctan2(-c[1], c[0]))


def one(a):
    tag, src, c = a; name = "mixc_%s_%s" % (tag, "_".join(c))
    t0 = ifiq_ac.corner(pexsim.swap(BASE, "mixer_iq", pex=src), *c)
    # LO pin loads
    t = re.sub(r"^(VL[1-4][PN] \S+ 0) pulse\(.*$", r"\1 dc 1.0 ac 0", t0, flags=re.M)
    ctl = [".control", "set num_threads=1"]
    for p in PINS:
        q = p[1:]
        ctl += ["alter @VL%s[acmag] = 1" % q, "ac lin 1 %g %g" % (F, F), "print imag(i(VL%s))" % q, "alter @VL%s[acmag] = 0" % q]
    out = run.ngspice(re.sub(r"^\.control.*?^\.endc", "\n".join(ctl + [".endc"]), t, flags=re.M | re.S), name + "_ac", timeout=8000)
    v = [abs(float(x)) / (2 * np.pi * F) * 1e15 for x in re.findall(r"^imag\(i\(vl[1-4][pn]\)\) = (\S+)", out, re.M)]
    # conversion gain / phase
    run.ngspice(t0.replace("wrdata tb_mixer_out vi vq", "wrdata %s_out vi vq vrf" % name), name, timeout=20000)
    try:
        d = np.loadtxt(os.path.join(pexsim.PROJ, "sim", name + "_out")); tt = d[:, 0]; m = tt > 0.35e-6
        ai, pi_ = fit(tt[m], d[m, 1], 4.092e6); aq, pq = fit(tt[m], d[m, 3], 4.092e6); ar, _ = fit(tt[m], d[m, 5], 1575.42e6)
        g = "CG I / Q %.2f / %.2f dB (diff %+.2f), phase %.1f deg" % (20 * np.log10(ai / ar), 20 * np.log10(aq / ar), 20 * np.log10(ai / aq), (pi_ - pq + 180) % 360 - 180)
    except Exception as e:
        g = "transient FAILED %s" % str(e)[:60]
    ld = ("LO pin load %s fF, spread %.1f fF (%.1f %%)" % (" ".join("%.1f" % x for x in v), max(v) - min(v), 100 * (max(v) - min(v)) / np.mean(v))) if len(v) == 8 else "AC FAILED"
    return "%-4s mos/res/cap %s/%s/%s %4s C %s V: %s; %s" % ((tag,) + c + (ld, g))


if __name__ == "__main__":
    srcs = [a.split("=") for a in sys.argv[1:]] or [["v2d", os.path.join(pexsim.MAG, "mixer_iq.pex.spice")]]
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(one, [(tag, src, c) for tag, src in srcs for c in CORNERS]):
            print(r, flush=True)
