"""DC at the mixer outputs from the LO leak that goes through the LNA (self-mixing), without the PLL: tb_mixer with its ideal
8-phase LO, fixed bias voltages, and the LNA of the macro (lna_nc, no RF tone) driving the RF port instead of the 50 ohm sources.
The macro-only runs show this DC only after hours (sim/macro); this bench shows it in minutes, for any mixer netlist.
  DC I / Q = mean of the differential outputs over the last 40 LO periods and over the 40 before (to see the settling)
usage: mix_lna.py <tag>=<sch | pex | mixer netlist file> ...   env LNA=sch|pex|<file> (default pex), TSTOP (default 3e-7)
       -> sim/mix_leak/lna_<tag>.txt"""
import os, re, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pexsim
from pexsim import run
OUT = os.path.join(pexsim.PROJ, "sim", "mix_leak"); TSTOP = float(os.environ.get("TSTOP", "3e-7")); TLO = 1272.809e-12 / 2
LNA = os.environ.get("LNA", "pex")


def deck(src, fn):
    t = open(os.path.join(pexsim.PROJ, "sim", "netlist", "tb_mixer.spice")).read()
    a = "XB nb pb vdd 0 bias_gen\n"; assert t.count(a) == 1; t = t.replace(a, "VNB nb 0 pwl(0 0 5n 0.9598)\nVPB pb 0 pwl(0 0 5n 2.0564)\n")
    for l in ("VRFP sp 0", "VRFN sn 0", "RSP sp rfp_s", "RSN sn rfn_s", "CCP rfp_s rfp", "CCN rfn_s rfn"):
        t, n = re.subn(r"^%s .*\n" % l, "", t, flags=re.M); assert n == 1, l
    t = t.replace("XM rfp rfn", "VIN sp 0 0\nRSP sp sps 50\nCCP sps rfin 10p\nXLNA rfin pb rfp rfn vdd 0 lna_nc\nXM rfp rfn", 1)
    g = open(os.path.join(pexsim.PROJ, "sim", "netlist", "gnss_afe_analog.spice")).read()
    sub = re.search(r"^\.subckt lna_nc .*?^\.ends.*?$", g, flags=re.M | re.S).group(0)
    t = t.replace(".end\n", "").rstrip() + "\n" + sub + "\n.end\n"
    if src != "sch":
        t = pexsim.swap(t, "mixer_iq", pex=None if src == "pex" else src)
    if LNA != "sch":
        t = pexsim.swap(t, "lna_nc", pex=None if LNA == "pex" else LNA)
    a = t.index(".control"); b = t.index(".endc")
    ctl = (".option method=gear\n.control\nset num_threads=1\ntran 5p %g %g 5p uic\nlinearize v(rfp) v(rfn) v(ifip) v(ifin) v(ifqp) v(ifqn)\n"
           "wrdata %s v(rfp) v(rfn) v(ifip)-v(ifin) v(ifqp)-v(ifqn)\n" % (TSTOP, TSTOP - 125 * TLO, fn))
    return t[:a] + ctl + t[b:]


def go(a):
    tag, src = a; fn = os.path.join(OUT, "lna_%s.txt" % tag)
    run.ngspice(deck(src, fn), "mix_lna_%s" % tag, timeout=40000)
    d = np.loadtxt(fn); t = d[:, 0]; r = [tag]
    for k in (3, 2, 1):
        m = (t >= t[-1] - k * 40 * TLO) & (t <= t[-1] - (k - 1) * 40 * TLO)
        r.append((d[m, 5].mean() + 1j * d[m, 7].mean()) * 1e3)
    m = t >= t[-1] - 40 * TLO; w = np.exp(-2j * np.pi * t[m] / TLO)
    return r + [2 * np.mean(d[m, 1] * w), 2 * np.mean(d[m, 3] * w)]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(8) as ex:
        for tag, z3, z2, z1, p, n in ex.map(go, [a.split("=") for a in sys.argv[1:]]):
            print("%-8s LNA %s: DC I / Q %+.2f / %+.2f mV (|%.1f| at %.0f deg; before %+.2f / %+.2f, %+.2f / %+.2f); leak at the mixer input: "
                  "common %.2f mV, differential %.2f mV" % (tag, os.path.basename(LNA)[:12], z1.real, z1.imag, abs(z1), np.degrees(np.angle(z1)) % 360,
                                                         z3.real, z3.imag, z2.real, z2.imag, abs(p + n) / 2 * 1e3, abs(p - n) * 1e3), flush=True)
