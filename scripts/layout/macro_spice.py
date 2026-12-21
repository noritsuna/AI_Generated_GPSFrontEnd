"""v2: the analog macro alone (no pad frame, no digital core), schematic against post-layout (PEX), 3.3 V / TT / 27 C.
The macro is the one of chip_spice.py (analog(): sch = schematic netlist; pex = the blocks vco_ring4, pll_core, lna_nc, mixer_iq,
if_iq, adc2b, afc_dac, vmon_buf, rc_cal, vc_win replaced by their extracted netlists + the top-level wiring of top_wires.json),
with the same reference, RF tone (CW 11.2 uV at 1575.42 MHz, no noise) and bond wires on the analog supplies.
Instead of the digital core the 21 control pins are held at the levels of the SPI word W of chip_spice.py from t = 0
(manual: gain 01 / 01 / 01, band 0, AFC7 = 1, capacitor code 6), the 6 calibration pins are low, and every digital output of the
macro sees CMAC.  So the difference sch -> pex is the layout of the macro only, in a run several times shorter than pex_c30.
  sch : VCTRL / loop filter start at 1.7 V (as the schematic chip runs), pex : at VC0 (post-layout lock point)
The result file is written at every STOPS time, so a run can be looked at before it ends.
usage: macro_spice.py run [sch] [pex] | macro_spice.py smoke <tend> [case] | macro_spice.py ana [sch] [pex]"""
import os, re, sys, subprocess
import numpy as np
import chip_spice
from chip_spice import PDK, ROOT, VDD, W, DT, wire, analog, pex_ic, tone
from core_spice import CTL, CAL, RCX
OUT = os.path.join(ROOT, "sim", "macro")
TEND = 4.2e-6; STOPS = (1.0e-6, 1.6e-6, 2.2e-6, 2.8e-6, 3.5e-6)
# variants of pex, to find which part of the layout causes a difference (3.3 us, 2 threads):
#   pex_xif / pex_xmix / pex_xlna : if_iq / mixer_iq / lna_nc as schematic, pex_xcc : no coupling of the XCC wires (mixer and IF outputs, bias) to other top-level wires,
#   pex_norf : no RF tone, pex_xnb / pex_xa : as pex_xcc for the bias wires only / the IF outputs only
VAR = {"pex_xif": ("if_iq",), "pex_xmix": ("mixer_iq",), "pex_xlna": ("lna_nc",), "pex_xcc": (), "pex_norf": (), "pex_xnb": (), "pex_xa": ()}
VTEND = 3.3e-6
XCC = {"pex_xcc": "mip min mqp mqn aip ain aqp aqn nb pb".split(), "pex_xnb": ["nb", "pb"], "pex_xa": "aip ain aqp aqn".split()}
CMAC = 100e-15
FRF, FREF = 1575.42e6, 16.368e6
OUTS = "I_SIGN I_MAG Q_SIGN Q_MAG CLKOUT CAL_OUT VC_HI VC_LO".split()
SAVE = ["v(xdut.aip,xdut.ain)", "v(xdut.aqp,xdut.aqn)", "v(xdut.mip,xdut.min)", "v(xdut.mqp,xdut.mqn)", "v(xdut.vctrl_i)",
        "v(n_clkout)", "v(n_i_sign)", "v(n_i_mag)", "v(n_q_sign)", "v(n_q_mag)", "v(vdda)", "v(vssa)", "v(vddv)", "i(VSUP)"]
COL = dict(zip("ifI ifQ mixI mixQ vctrl clkout isign imag qsign qmag vdda vssa vddv isup".split(), range(len(SAVE))))


def deck(case, tend=None):
    tend = tend or (VTEND if case in VAR else TEND); pex = case.startswith("pex")
    chip_spice.SCHCELLS = VAR.get(case, ()); chip_spice.NOCC = XCC.get(case, ())
    lev = (W & ((1 << len(CTL)) - 1)) ^ RCX
    x = ["VSUP vb 0 %g" % VDD] + wire("vdda", "vb", "vdda", 1) + wire("vddv", "vb", "vddv", 1) + wire("vssa", "0", "vssa", 4)
    node = {"VDDV": "vddv", "VDD": "vdda", "VSS": "vssa"}
    for k, p in enumerate(CTL):
        x.append("V%s n_%s vssa %g" % (p, p.lower(), VDD * ((lev >> k) & 1)))
    x += ["V%s n_%s vssa 0" % (p, p.lower()) for p in CAL] + ["CO%s n_%s vssa %g" % (p, p.lower(), CMAC) for p in OUTS]
    ports = analog(ports=True)
    assert set(ports) == set(CTL) | set(CAL) | set(OUTS) | set(node) | {"RFIN", "REFIN", "AFCOUT", "VCTRL"}, ports
    x.append("XDUT " + " ".join(node.get(p, ("a_" if p in ("RFIN", "REFIN", "AFCOUT", "VCTRL") else "n_") + p.lower()) for p in ports)
             + " gnss_afe_analog")
    x += ["VREF a_refin 0 sin(1.65 0.4 %g)" % FREF, "RSP sp sps 50", "CCP sps a_rfin 10p", "RAFC a_afcout 0 100k",
          "VRFP sp 0 sin(0 %s %g)" % ("0" if case == "pex_norf" else "11.2u", FRF)]
    sv = " ".join(SAVE)
    sav = sorted(set(re.findall(r"[\w.\[\]]+", sv.replace("v(", " ").replace("i(", " ").replace(")", " ").replace(",", " "))) - {"VSUP"})
    stops = [s for s in STOPS if s < tend] or [tend / 3, 2 * tend / 3]      # short trial runs: two stops as well
    ctl = "".join("stop when time = %g\n" % s for s in stops) + "tran %g %g 0 %g uic\n" % (DT, tend, DT)
    ctl += "".join("wrdata %s_out %s\nresume\n" % (case, sv) for s in stops)
    return """* analog macro alone (%s), no pad frame and no digital core
.include %s/libs.tech/ngspice/design.ngspice
.lib %s/libs.tech/ngspice/sm141064.ngspice typical
.lib %s/libs.tech/ngspice/sm141064.ngspice res_typical
.lib %s/libs.tech/ngspice/sm141064.ngspice mimcap_typical
.lib %s/libs.tech/ngspice/sm141064.ngspice diode_typical
.lib %s/libs.tech/ngspice/sm141064.ngspice moscap_typical
%s
.temp 27
%s
.option method=gear reltol=2e-4 minbreak=1e-12
.ic v(vdda)=%g v(vddv)=%g %s
.control
set num_threads=%d
save %s i(VSUP)
%srusage time
wrdata %s_out %s
.endc
.end
""" % ("post-layout" if pex else "schematic", PDK, PDK, PDK, PDK, PDK, PDK, analog(pex), "\n".join(x), VDD, VDD,
       pex_ic() if pex else "v(a_vctrl)=1.7 v(xdut.vctrl_i)=1.7 v(xdut.xpll.xlf.z)=1.7 v(xdut.xpll.vcp)=1.7 v(xdut.xvco.xcore.p4)=0 v(xdut.xvco.xcore.n4)=1",
       4 if case in ("pex_xnb", "pex_xa") or case not in VAR else 2, " ".join("v(%s)" % n for n in sav), ctl, case, sv)


def run(cases):
    os.makedirs(OUT, exist_ok=True)
    for c in cases:
        open(os.path.join(OUT, c + ".spice"), "w").write(deck(c))
        for f in (c + ".end", c + "_out"):
            if os.path.exists(os.path.join(OUT, f)):
                os.remove(os.path.join(OUT, f))
        subprocess.Popen(["nohup", "sh", "-c", "date > %s.start; ngspice -b %s.spice > %s.log 2>&1; date > %s.end" % ((c,) * 4)], cwd=OUT,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        print("started", c)


def load(c, pre=""):
    d = np.loadtxt(os.path.join(OUT, pre + c + "_out"))
    return d[:, 0], d[:, 1::2]


def freq(t, v, a, b, thr):
    """mean frequency of v in a..b from its rising crossings of thr"""
    m = (t >= a) & (t <= b); tt, vv = t[m], v[m]
    i = np.nonzero((vv[:-1] < thr) & (vv[1:] >= thr))[0]
    if len(i) < 3:
        return float("nan")
    tc = tt[i] + (thr - vv[i]) * (tt[i + 1] - tt[i]) / (vv[i + 1] - vv[i])
    return (len(tc) - 1) / (tc[-1] - tc[0])


def ana(cases, pre=""):
    for c in cases:
        t, d = load(c, pre); te = t[-1]; g = lambda n: d[:, COL[n]]
        print("== %s%s: %.2f us simulated" % (pre, c, te * 1e6))
        for a, b in [(x, min(x + 0.6e-6, te)) for x in np.arange(0.4e-6, te - 0.3e-6, 0.6e-6)]:
            m = (t >= a) & (t <= b)
            # the IF tone: scan the frequency around FRF - 96 * FREF for the best fit of the mixer output
            best = max(np.arange(3.0e6, 5.4e6, 0.02e6), key=lambda f: tone(t, g("mixI"), f, a, b)[0])
            am = [tone(t, g(n), best, a, b)[0] for n in ("mixI", "mixQ", "ifI", "ifQ")]
            rms = [np.std(tone(t, g(n), best, a, b)[1]) for n in ("ifI", "ifQ")]
            print("  %.1f-%.1f us: VCTRL %.4f V (%.1f mV pp), IF tone %.2f MHz -> fLO %.2f MHz; mixer out %.1f / %.1f uV, IF out %.2f / %.2f mV "
                  "(rest %.2f / %.2f mV rms), IF/mixer %.1f / %.1f dB; CLKOUT %.4f MHz; supply %.2f mA; VDDA-VSSA %.4f V"
                  % (a * 1e6, b * 1e6, g("vctrl")[m].mean(), np.ptp(g("vctrl")[m]) * 1e3, best / 1e6, (FRF - best) / 1e6, am[0] * 1e6, am[1] * 1e6,
                     am[2] * 1e3, am[3] * 1e3, rms[0] * 1e3, rms[1] * 1e3, 20 * np.log10(am[2] / am[0]), 20 * np.log10(am[3] / am[1]),
                     freq(t, g("clkout"), a, b, VDD / 2) / 1e6, -g("isup")[m].mean() * 1e3, (g("vdda") - g("vssa"))[m].mean()))
        m = t >= te - min(1e-6, te / 2)
        for n in ("isign", "imag", "qsign", "qmag"):
            print("  %s: high %.1f %% of the last %.1f us, swing %.2f .. %.2f V" % (n, 100 * (g(n)[m] > VDD / 2).mean(), (te - t[m][0]) * 1e6,
                                                                              g(n)[m].min(), g(n)[m].max()))


if __name__ == "__main__":
    if sys.argv[1] == "smoke":
        os.makedirs(OUT, exist_ok=True)
        c = sys.argv[3] if len(sys.argv) > 3 else "sch"
        open(os.path.join(OUT, "smoke_%s.spice" % c), "w").write(deck(c, float(sys.argv[2])).replace(c + "_out", "smoke_%s_out" % c))
    elif sys.argv[1] == "run":
        run(sys.argv[2:] or ["sch", "pex"])
    else:
        ana(sys.argv[2:] or ["sch", "pex"], os.environ.get("PRE", ""))
