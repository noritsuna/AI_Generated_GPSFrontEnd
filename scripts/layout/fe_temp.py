"""Front end against temperature (schematic, TT): LNA gain / noise figure with the mixer as its load, and the noise of the mixer
at its IF outputs, to split the loss of gain seen in the macro at 85 C (sim/macro/sch_t85) and to estimate the loss of SNR.
  LNA   : tb_mixer + lna_nc of the macro in front (source 50 ohm + 10 pF as in macro_spice.py), bias_gen as it is, LO pins at their
          mid level; AC and .noise at 1575.42 MHz -> gain source EMF -> v(rfp,rfn), NF against a 290 K source
  mixer : .noise at 4.092 MHz at v(ifip,ifin) with the LO pins frozen at NT instants of the LO period (the mean of the noise
          power is taken).  This is only an estimate: a .noise analysis has no frequency translation.
usage: fe_temp.py [temp ...] (default 27 85)   env VDD (3.3)   -> stdout (doc/v2/fe_temp.log)"""
import os, re, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v2"))
os.environ.setdefault("PDK", "gf180mcuD"); os.environ.setdefault("PDK_ROOT", os.path.expanduser("~/pdk"))
import pexsim, ifiq_ac
from pexsim import run
BASE = open(os.path.join(pexsim.PROJ, "sim", "netlist", "tb_mixer.spice")).read()
FRF = 1575.42e6; FIF = 4.092e6; NT = 8; TP = 1272.809e-12; VDD = os.environ.get("VDD", "3.3")
K = 1.380649e-23


def lo_static(t, t0):
    def f(m):
        td = float(m.group(2).rstrip("p")) * 1e-12; x = (t0 - td) % TP
        v = 2.0 * (x / 60e-12 if x < 60e-12 else 1 if x < 636.404e-12 else 1 - (x - 636.404e-12) / 60e-12 if x < 696.404e-12 else 0)
        return "%s dc %g" % (m.group(1), v)
    t, n = re.subn(r"^(VL[1-4][PN] \S+ 0) pulse\(0 2\.0 (\S+) 60p 60p 576\.404p 1272\.809p\)", f, t, flags=re.M); assert n == 8
    return t


def ctl(t, lines):
    return re.sub(r"^\.control.*?^\.endc", "\n".join([".control"] + lines + [".endc"]), t, flags=re.M | re.S)


def lna(T):
    t = ifiq_ac.corner(BASE, "tt", "tt", "tt", T, VDD)
    for l in ("VRFP sp 0", "VRFN sn 0", "RSP sp rfp_s", "RSN sn rfn_s", "CCP rfp_s rfp", "CCN rfn_s rfn"):
        t, n = re.subn(r"^%s .*\n" % l, "", t, flags=re.M); assert n == 1, l
    t = t.replace("XM rfp rfn", "VIN sp 0 dc 0 ac 1\nRSP sp sps 50\nCCP sps rfin 10p\nXLNA rfin pb rfp rfn vdd 0 lna_nc\nXM rfp rfn", 1)
    g = open(os.path.join(pexsim.PROJ, "sim", "netlist", "gnss_afe_analog.spice")).read()
    t = t.replace(".end\n", "").rstrip() + "\n" + re.search(r"^\.subckt lna_nc .*?^\.ends.*?$", g, flags=re.M | re.S).group(0) + "\n.end\n"
    t = re.sub(r"^(VL[1-4][PN] \S+ 0) pulse\(.*$", r"\1 dc 1.0", t, flags=re.M)
    out = run.ngspice(ctl(t, ["op", "print i(VDD) v(nb) v(pb) v(xlna.op_i) v(xlna.on_i)", "ac lin 1 %g %g" % (FRF, FRF), "print vm(rfp,rfn) vm(rfin)",
                              "noise v(rfp,rfn) VIN lin 1 %g %g" % (FRF, FRF), "setplot noise1", "print onoise_spectrum"]), "fe_lna_%s" % T, timeout=900)
    v = {m.group(1): float(m.group(2)) for m in re.finditer(r"^([\w().,]+) = (\S+)", out, re.M)}
    gain = v["vm(rfp,rfn)"]; on = v["onoise_spectrum"]
    nf = 10 * np.log10(on ** 2 / (4 * K * 290 * 50 * gain ** 2))
    return ("%4s C LNA: gain EMF -> mixer input %.2f dB (RFIN pin %.3f of the EMF), NF %.2f dB, output noise %.2f nV/rtHz; supply %.2f mA, NB %.3f V, PB %.3f V, "
            "LNA outputs %.2f / %.2f V" % (T, 20 * np.log10(gain), v["vm(rfin)"], nf, on * 1e9, -v["i(vdd)"] * 1e3, v["v(nb)"], v["v(pb)"], v["v(xlna.op_i)"], v["v(xlna.on_i)"]))


def mix(T):
    p = []
    for k in range(NT):
        t = lo_static(ifiq_ac.corner(BASE, "tt", "tt", "tt", T, VDD), (k + 0.5) * TP / NT)
        t = re.sub(r"sin\(0 ARF", "dc 0 ac 1 sin(0 0", t)
        out = run.ngspice(ctl(t, ["noise v(ifip,ifin) VRFP lin 1 %g %g" % (FIF, FIF), "setplot noise1", "print onoise_spectrum"]), "fe_mix_%s_%d" % (T, k), timeout=900)
        m = re.search(r"^onoise_spectrum = (\S+)", out, re.M); p.append(float(m.group(1)) ** 2 if m else float("nan"))
    return "%4s C mixer: noise at one IF output pair %.1f nV/rtHz (mean over %d LO instants; %.1f .. %.1f)" % (T, np.sqrt(np.mean(p)) * 1e9, NT, np.sqrt(min(p)) * 1e9, np.sqrt(max(p)) * 1e9)


if __name__ == "__main__":
    ts = sys.argv[1:] or ["27", "85"]
    with ThreadPoolExecutor(4) as ex:
        for r in list(ex.map(lna, ts)) + list(ex.map(mix, ts)):
            print(r, flush=True)
