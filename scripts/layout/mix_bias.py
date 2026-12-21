"""Mixer (schematic or PEX) with its replica tail bias (v2e) over temperature / supply / corner: conversion gain, common-mode
level of the IF outputs, the regulated nodes (replica rr0 against the reference vrf, tail gate nbm) and their settling.
tb_mixer (ideal 8-phase LO, bias_gen), transient 0.75 us.
usage: mix_bias.py [sch | pex | <netlist>]   -> stdout (doc/v2/mix_bias.log)"""
import os, sys, re
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v2"))
os.environ.setdefault("PDK", "gf180mcuD"); os.environ.setdefault("PDK_ROOT", os.path.expanduser("~/pdk"))
import pexsim, ifiq_ac
from pexsim import run
CASES = [("tt", "tt", "tt", T, "3.3") for T in ("-40", "27", "85", "125")] + [("tt", "tt", "tt", "27", "3.0"), ("tt", "tt", "tt", "27", "3.6"),
         ("ss", "ss", "ss", "85", "3.135"), ("ff", "ff", "ff", "-20", "3.465"), ("ss", "ss", "ss", "-40", "3.0"), ("ff", "ff", "ff", "125", "3.6"),
         ("tt", "ss", "tt", "27", "3.3"), ("tt", "ff", "tt", "27", "3.3"), ("sf", "tt", "tt", "27", "3.3"), ("fs", "tt", "tt", "27", "3.3")]
SRC = sys.argv[1] if len(sys.argv) > 1 else "sch"
BASE = open(os.path.join(pexsim.PROJ, "sim", "netlist", "tb_mixer.spice")).read()


def fit(t, y, f):
    A = np.column_stack([np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t), np.ones_like(t), t])
    c = np.linalg.lstsq(A, y, rcond=None)[0]
    return np.hypot(c[0], c[1]), np.degrees(np.arctan2(-c[1], c[0]))


def one(c):
    name = "mixb_%s_%s" % (os.path.basename(SRC).split(".")[0] if SRC not in ("sch", "pex") else SRC, "_".join(c))
    t = ifiq_ac.corner(BASE, *c)
    pre = "xm."
    if SRC != "sch":
        t = pexsim.swap(t, "mixer_iq", pex=None if SRC == "pex" else SRC); pre = "xm.xpex."
    nodes = ["v(%s%s)" % (pre, n) for n in ("nbm", "rr0", "vrf")]
    if SRC != "sch":      # the internal nodes are renamed by the extraction: not looked at (placeholders keep the columns)
        nodes = ["v(ifin)", "v(ifqp)", "v(ifqn)"]
    a = "linearize v(ifip) v(ifin) v(ifqp) v(ifqn) v(rfp) v(rfn)"; assert t.count(a) == 1
    t = t.replace(a, a + " " + " ".join(nodes) + " i(VDD)")
    a = "wrdata tb_mixer_out vi vq"; assert t.count(a) == 1
    t = t.replace(a, "wrdata %s_out vi vq vrf v(ifip) %s i(VDD)" % (name, " ".join(nodes)))
    out = run.ngspice(t, name, timeout=20000)
    try:
        d = np.loadtxt(os.path.join(pexsim.PROJ, "sim", name + "_out")); tt = d[:, 0]; m = tt > 0.35e-6
        ai, pi_ = fit(tt[m], d[m, 1], 4.092e6); aq, pq = fit(tt[m], d[m, 3], 4.092e6); ar, _ = fit(tt[m], d[m, 5], 1575.42e6)
        e = (tt > 0.15e-6) & (tt < 0.25e-6); l = tt > 0.65e-6
        return ("%s/%s/%s %4s C %5s V: CG I / Q %.2f / %.2f dB, phase %.1f deg; out CM %.3f V (drop %.3f = %.3f VDD); rr0 %.3f vrf %.3f V; "
                "nbm %.4f V (0.15-0.25 us %.4f, pp %.1f mV); supply %.2f mA" % (c + (20 * np.log10(ai / ar), 20 * np.log10(aq / ar), (pi_ - pq + 180) % 360 - 180,
                d[l, 7].mean(), float(c[4]) - d[l, 7].mean(), (float(c[4]) - d[l, 7].mean()) / float(c[4]), d[l, 11].mean(), d[l, 13].mean(),
                d[l, 9].mean(), d[e, 9].mean(), np.ptp(d[l, 9]) * 1e3, -d[l, 15].mean() * 1e3)))
    except Exception as ex:
        return "%s FAILED %s | %s" % (c, str(ex)[:80], " ".join(x for x in out.splitlines() if "rror" in x)[:200])


if __name__ == "__main__":
    with ThreadPoolExecutor(7) as ex:
        for r in ex.map(one, CASES):
            print(r, flush=True)
