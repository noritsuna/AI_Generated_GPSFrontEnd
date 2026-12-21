"""DC at the mixer outputs (I / Q) with the real LNA and VCO, short open-loop run: which layout part makes the I / Q DC differ.
The deck is the one of macro_spice.py with everything but the bias lines, VCO, LNA and mixer taken out of the macro:
VCTRL is a source (VC), the bias generator is replaced by sources at its operating-point levels (it needs ~1 us to start),
no RF tone.  A differential DC only appears with the LNA connected (the mixer alone, driven from a symmetric source, gives 0).
usage: mix_dc.py <tag>=<base>[:<cells as schematic, + separated>[:<mixer netlist file>[:<vc>]]] ...     base = sch | pex
       e.g. mix_dc.py s=sch p=pex xm=pex:mixer_iq xl=pex:lna_nc      TSTOP (default 6e-7 s).  results: sim/mix_dc/<tag>_out"""
import os, re, sys, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macro_spice, chip_spice
OUT = os.path.join(chip_spice.ROOT, "sim", "mix_dc")
TSTOP = float(os.environ.get("TSTOP", "6e-7"))
DROP = "XBIAS XMON XRMON XWIN XRB XPLL XIF XCAL XADI XADQ XCKO1 XCKO2 XAFC".split()
SAVE = "v(xdut.mip,xdut.min) v(xdut.mqp,xdut.mqn) v(xdut.rfp,xdut.rfn) v(xdut.rfp) v(xdut.rfn) v(xdut.l1p) v(vdda) i(VSUP)"


def deck(tag, base, sch, mixf, vc):
    macro_spice.VAR["pex_tmp"] = tuple(sch)
    t = macro_spice.deck("pex_tmp" if base == "pex" else "sch", TSTOP)
    a = t.index(".subckt gnss_afe_analog"); b = t.index(".ends", a)
    body = [l for l in t[a:b].splitlines() if l.split()[0] not in DROP]
    body += ["VVC vctrl_i VSS %g" % vc, "VNB nb VSS 0.9598", "VPB pb VSS 2.0564"]
    t = t[:a] + "\n".join(body) + "\n" + t[b:]
    t = re.sub(r"^VRFP sp 0 .*$", "VRFP sp 0 0", t, flags=re.M)
    if mixf:
        m = re.search(r"^\.subckt mixer_iq_flat .*?^\.ends.*?$", t, re.M | re.S); p = open(mixf).read()
        t = t[:m.start()] + re.search(r"^\.subckt mixer_iq_flat .*?^\.ends.*?$", p, re.M | re.S).group(0) + t[m.end():]
    a = t.index(".control"); b = t.index(".endc")
    ctl = (".option rshunt=1e12\n.control\nset num_threads=2\nsave %s\ntran %g %g 0 %g uic\nwrdata %s_out %s\n"
           % (SAVE.replace(",", ") v("), chip_spice.DT, TSTOP, chip_spice.DT, tag, SAVE))
    return t[:a] + ctl + t[b:]


def ana(tag):
    d = np.loadtxt(os.path.join(OUT, tag + "_out")); t = d[:, 0]; v = d[:, 1::2]; te = t[-1]
    o = []
    for a, b in ((te - 0.2e-6, te - 0.1e-6), (te - 0.1e-6, te)):
        m = (t >= a) & (t < b)
        o.append("%.2f-%.2f us: I %+6.2f Q %+6.2f mV" % (a * 1e6, b * 1e6, v[m, 0].mean() * 1e3, v[m, 1].mean() * 1e3))
    m = t >= te - 0.1e-6; f = macro_spice.freq(t, v[:, 5], te - 0.1e-6, te, 0.8)
    # LO leak at the RF nodes at fLO = 2 x ring: differential and common mode
    w = np.exp(-2j * np.pi * 2 * f * t[m]); df = 2 * np.mean(v[m, 2] * w); cm = np.mean((v[m, 3] + v[m, 4]) * w)
    return "%-10s %s | Q-I %+5.2f mV | fLO %.1f MHz, LO at RF: diff %.2f mV, common %.2f mV, %.2f mA" % (
        tag, ", ".join(o), (v[m, 1].mean() - v[m, 0].mean()) * 1e3, 2 * f / 1e6, abs(df) * 1e3, abs(cm) * 1e3, -v[m, 7].mean() * 1e3)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "ana":
        for tag in sys.argv[2:]:
            print(ana(tag))
        sys.exit()
    for a in sys.argv[1:]:
        tag, spec = a.split("=", 1); p = (spec.split(":") + ["", "", ""])[:4]
        open(os.path.join(OUT, tag + ".spice"), "w").write(deck(tag, p[0], [c for c in p[1].split("+") if c], p[2], float(p[3]) if p[3] else (1.447 if p[0] == "sch" else 2.139)))
        subprocess.Popen(["nohup", "sh", "-c", "ngspice -b %s.spice > %s.log 2>&1; date > %s.end" % ((tag,) * 3)], cwd=OUT,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        print("started", tag)
