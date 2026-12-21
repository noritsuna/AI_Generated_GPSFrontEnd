"""v2 IF chain (if_iq, tb_ifiq) against the v1 chain (if_chain, tb_if): gain, band edges, image, aliases, noise, supply current.
usage: ifiq_ac.py [gen] [case ...]    case = <mos>_<res>_<cap>_<temp>_<vdd>_<code>_<g1><g2><g3>   code: 0..15 or c = the code chosen by
                                       the calibration (sim/v2/rccal_codes.json); g = gain code 0..3 of VGA1..3, e.g. tt_tt_tt_27_3.3_c_000
       ifiq_ac.py pvt [g]              all R / C / temperature / MOS / supply corners at gain code g (default 000)
       IFIQ_PEX=1 ifiq_ac.py case ...  with the extracted if_iq (layout/mag/if_iq.pex.spice, made by scripts/v2/pex_v2.py)
log: doc/v2/ifiq_ac.log"""
import json, os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run

FIF = 4.092e6
LIB = {"tt": "typical", "ss": "ss", "ff": "ff", "sf": "sf", "fs": "fs"}
OUT = os.path.join(run.SIM, "v2")
db = lambda x: 20 * np.log10(np.abs(x))


def gen():
    import gen_cells as g, gen_tb
    [f(k) for k in "bc" for f in (g.vga, g.vga_fix)]; g.bias_vga(); g.opamp_fd(); g.cbank(); [g.cbpf_stage(k) for k in g.CBPF_R]; g.cbpf(); g.bias_iq(); g.if_iq(); gen_tb.tb_ifiq()
    run.netlist("tb_ifiq"); run.netlist("tb_if")


def corner(t, mos, res, cap, temp, vdd):
    t = t.replace("sm141064.ngspice typical", "sm141064.ngspice " + LIB[mos]).replace("res_typical", "res_" + LIB[res]).replace("mimcap_typical", "mimcap_" + LIB[cap])
    t = t.replace(".control", ".temp %s\n.control" % temp, 1)
    t, n = re.subn(r"^VDD vdd 0 3.3", "VDD vdd 0 %s" % vdd, t, flags=re.M); assert n == 1
    return t


def bits(t, g, vdd):
    for k, c in enumerate(g):
        for j, b in enumerate("AB"):
            t, n = re.subn(r"^VG%d%s g%d%s 0 \S+" % (k + 1, b, k + 1, b.lower()), "VG%d%s g%d%s 0 %s" % (k + 1, b, k + 1, b.lower(), vdd if (int(c) >> j) & 1 else "0"), t, flags=re.M); assert n == 1
    return t


def code_of(case):
    mos, res, cap, temp, vdd, code, g = case.split("_")
    if code != "c":
        return int(code)
    return json.load(open(os.path.join(OUT, "rccal_codes.json")))["_".join((mos, res, cap, temp, vdd))]


def new(case):
    mos, res, cap, temp, vdd, code, g = case.split("_"); code = code_of(case)
    t = bits(corner(open(os.path.join(run.NET, "tb_ifiq.spice")).read(), mos, res, cap, temp, vdd), g, vdd)
    for k in range(4):
        t, n = re.subn(r"^VT%d t%d 0 \S+" % (k, k), "VT%d t%d 0 %s" % (k, k, vdd if (code >> k) & 1 else "0"), t, flags=re.M); assert n == 1
    pf = os.environ.get("IFIQ_PEX", ""); px = "" if not pf else "_pex" if pf == "1" else "_" + os.path.basename(pf).split(".")[1]   # IFIQ_PEX=<file if_iq.<tag>.spice>: a variant of the PEX netlist
    if px:
        # extracted if_iq (scripts/v2/pex_v2.py): the nodes inside the block have no names any more -> 0 in the op line, the filter columns repeat the outputs
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "layout")); import pexsim
        t = re.sub(r"\$&v\(xif\.[\w.]+\)", "0", t).replace("v(xif.fip)-v(xif.fin) v(xif.fqp)-v(xif.fqn)", "v(oip)-v(oin) v(oqp)-v(oqn)")
        t = pexsim.swap(t, "if_iq", pex=None if pf == "1" else pf)
        # the extract has nodes with a parasitic capacitor only ("FLOATING"): without a DC path the matrix is singular and the
        # operating point of the gain codes above 000 is not found in 50 minutes
        t = t.replace(".control", ".option rshunt=1e13\n.control", 1)
    fa = os.path.join(OUT, "ifiq_ac_%s%s.data" % (case, px)); fn = os.path.join(OUT, "ifiq_nz_%s%s.data" % (case, px))
    log = run.ngspice(t.replace("ifiq_ac.data", fa).replace("ifiq_noise.data", fn), "v2_ifiq_" + case + px)
    op = [l for l in log.splitlines() if l.startswith("RES op")]
    if not op:
        return case + "  FAILED\n" + "\n".join(log.splitlines()[-15:])
    d = np.loadtxt(fa); f = d[:, 0]; hi = d[:, 1] + 1j * d[:, 2]; hq = d[:, 4] + 1j * d[:, 5]
    a = db(hi + 1j * hq); an = db(hi - 1j * hq); at = lambda x, y=a: float(np.interp(x, f, y))
    pk = a.max(); i = np.where(a >= pk - 3)[0]; m1 = (f >= 3.0e6) & (f <= 5.2e6)
    z = np.loadtxt(fn); nz = float(np.interp(FIF, z[:, 0], z[:, 1])); o = dict(x.split("=") for x in op[0].split()[2:])
    return (case + " PEX" if px else "%-26s" % case) + (" code %2d: g(4.092) %5.2f dB, -3 dB %4.2f..%4.2f MHz, 3.0-5.2 MHz %+5.2f..%+5.2f dB | image -4.092: %5.1f dB, alias +20.46: %5.1f, -12.276: %5.1f dB | "
            "input noise %5.2f nV/rtHz | out %.2f V, a1 %.2f, a3 %.2f, filter %.2f V, pcm %.2f V, %.2f mA" % (
                code, at(FIF), f[i[0]] / 1e6, f[i[-1]] / 1e6, a[m1].min() - at(FIF), a[m1].max() - at(FIF), at(FIF, an) - at(FIF), at(20.46e6) - at(FIF),
                at(12.276e6, an) - at(FIF), nz * 1e9 / 10 ** (at(FIF) / 20), float(o["out"]), float(o["a1"]), float(o["a3"]), float(o["f"]), float(o["pcm"]), -float(o["idd"]) * 1e3))


def old(case):
    """v1 chain (one channel, real filter: the image is not attenuated), nominal trim; only the gain code k = all three VGAs alike is in tb_if"""
    mos, res, cap, temp, vdd, code, g = case.split("_")
    t = corner(open(os.path.join(run.NET, "tb_if.spice")).read(), mos, res, cap, temp, vdd)
    t, n = re.subn(r"^VBWK bwk 0 3.3", "VBWK bwk 0 %s" % vdd, t, flags=re.M); assert n == 1
    t = re.sub(r"dc = 3\.3\b", "dc = %s" % vdd, t)
    log = run.ngspice(t, "v2_ifold_" + "_".join((mos, res, cap, temp, vdd)))
    r = [l for l in log.splitlines() if l.startswith("RES code=%s " % g[0])]
    if not r:
        return case + "  v1 chain FAILED"
    o = dict(x.split("=") for x in r[0].split()[1:]); z = np.loadtxt(os.path.join(run.SIM, "if_noise_code%s" % g[0]))
    nz = float(np.interp(FIF, z[:, 0], z[:, 3])) / 10 ** (float(o["g4"]) / 20)          # output noise / differential gain (run one v1 case at a time: fixed file names)
    return "%-26s v1 chain, gain code %s%s%s: g(4.092) %5.2f dB, -3 dB %4.2f..%4.2f MHz, 11.25 MHz %+5.1f dB, 16.4 MHz %+5.1f dB | input noise %5.2f nV/rtHz" % (
        case, g[0], g[0], g[0], float(o["g4"]), float(o["fl"]) / 1e6, float(o["fh"]) / 1e6, float(o["g11.25"]) - float(o["g4"]), float(o["g16.4"]) - float(o["g4"]), nz * 1e9)


def main():
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if "gen" in a:
        gen(); a.remove("gen")
    v1 = "v1" in a
    if v1:
        a.remove("v1")
    if "pvt" in a:
        g = a[a.index("pvt") + 1] if len(a) > a.index("pvt") + 1 else "000"
        a = ["%s_%s_%s_%s_%s_c_%s" % (mos, rc, rc, temp, vdd, g) for rc in ("tt", "ss", "ff") for temp in ("-20", "27", "85")
             for mos in ("tt", "ss", "ff", "sf", "fs") for vdd in ("3.135", "3.3", "3.465")]
    cases = a or ["tt_tt_tt_27_3.3_6_000"]
    with ProcessPoolExecutor(1 if v1 else 14) as ex:
        for r in ex.map(old if v1 else new, cases):
            print(r, flush=True)


if __name__ == "__main__":
    main()
