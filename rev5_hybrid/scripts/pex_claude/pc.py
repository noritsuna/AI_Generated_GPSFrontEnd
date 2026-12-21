"""helpers: netlist library with chosen cells replaced by their PEX netlists; poly resistors with thermal noise"""
import os, re, subprocess, sys, numpy as np
R5 = os.environ.get("R5") or os.path.expanduser("~/GPS/rev5_hybrid"); HERE = os.path.dirname(os.path.abspath(__file__)); MAG = R5 + "/layout/mag"
M = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
CORN = {"tt": ("typical", "typical", 27, 3.3), "ss": ("ss", "ss", 85, 3.135), "ff": ("ff", "ff", -20, 3.465)}
# extra conditions outside the three standard corners (2026-11-29: head-room check of the Gm-C filter)
CORN.update({"ttc": ("typical", "typical", -40, 3.3), "ffc": ("ff", "ff", -40, 3.465), "ssc": ("ss", "ss", -40, 3.135)})
CORN.update({"ss30h": ("ss", "ss", 125, 3.0), "ss30c": ("ss", "ss", -40, 3.0), "ss30": ("ss", "ss", 85, 3.0), "tt30h": ("typical", "typical", 125, 3.0)})
def inc(c):
    mos, pas, t, v = CORN[c]
    dt = t - 25; rt = 1 - 9.39e-4*dt + 2.51e-6*dt*dt
    # ppolyf_u_1k of the PDK has a behavioural body resistor (no thermal noise in .noise): same cell with a plain resistor
    noisy = f""".subckt ppolyf_u_1k_n 1 2 3 r_length=1u r_width=1u dtemp=0 par=1 s=1
.param r_w='r_width-2*0.0148e-6'
.param r_l='s*(r_length-2*3.85e-11)'
rt1 1 11 ppolyf_u_1k_t l='s*1u' w=r_w
c1 1 3 fox_sub l='r_l/2' w=r_w
rb 11 21 r='{rt:.6f}*r_l/r_w*rsh_ppolyf_u_1k'
rt2 21 2 ppolyf_u_1k_t l='s*1u' w=r_w
c2 2 3 fox_sub l='r_l/2' w=r_w
.model ppolyf_u_1k_t r rsh=85.45 tc1=-7.92e-3 tc2=4.25e-5 tnom=25
.model fox_sub c cj=8.85e-05
.ends
"""
    return "\n".join([".include %s/design.ngspice" % M, ".lib %s/sm141064.ngspice %s" % (M, mos)] +
                     [".lib %s/sm141064.ngspice %s_%s" % (M, k, pas) for k in ("bjt", "diode", "res", "mimcap")] + [".temp %d" % t, ".option klu", noisy]), v
def lib():
    L = open(R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().splitlines()
    i = next(k for k, l in enumerate(L) if l.lower().startswith(".subckt "))
    return "\n".join(l for l in L[i:] if not l.lower().startswith(".end") or l.lower().startswith(".ends"))
def load_pex(cell):
    txt = open(os.path.join(MAG, cell + ".pex.spice")).read().replace("\n+", " ")
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", txt, re.M); ports = m.group(2).split()
    txt = re.sub(r"^\.subckt\s+\S+", ".subckt %s_pex" % cell, txt, count=1, flags=re.M)
    # cells with a deep n-well: magic names the p-substrate outside the well VSUBS (not a port).  On the chip it is
    # tied to VSS by the substrate taps, so the parasitic capacitances to it go to VSS here (left floating, they
    # would act as a coupling star between all nets).
    txt = re.sub(r"\bVSUBS\b", "VSS", txt)
    return re.sub(r"^\.ends\b.*$", ".ends", txt, flags=re.M), ports
def plib(cells, noisy=True):
    """schematic library; each cell of `cells` becomes a wrapper around its PEX netlist (same name, same port order)"""
    t = lib().replace("\n+", " ")
    for c in cells:
        m = re.search(r"^\.subckt %s (.*?)$.*?^\.ends.*?$" % c, t, flags=re.M | re.S | re.I); ports = m.group(1).split()
        px, pp = load_pex(c); up = {p.upper() for p in ports}; assert {p.upper() for p in pp} == up, (c, pp, ports)
        w = ".subckt %s %s\nX0 %s %s_pex\n.ends" % (c, " ".join(ports), " ".join(pp), c)
        t = t.replace(m.group(0), px + "\n" + w)
    if noisy:
        t = re.sub(r"\bppolyf_u_1k\b", "ppolyf_u_1k_n", t)
    return t
def _digits(deck):
    """2026-12-02: `meas` prints times with 6 significant digits (10 ps at 1..10 us, 100 ps above 10 us), too coarse for
    periods and edge times.  Print every measured value again with 12 digits; g() takes the last match."""
    out = []
    for l in deck.split("\n"):
        out.append(l)
        if l.strip().lower() == ".control": out.append("set numdgt=12")
        m = re.match(r"\s*meas\s+tran\s+(\w+)\s", l)
        if m: out.append("print " + m.group(1))
    return "\n".join(out)
def ng(deck, tag, timeout=30000):
    deck = _digits(deck)
    p = os.path.join(HERE, tag + ".spice"); open(p, "w").write(deck)
    r = subprocess.run(["ngspice", "-b", p], cwd=HERE, capture_output=True, text=True, timeout=timeout)
    o = (r.stdout + r.stderr); open(os.path.join(HERE, tag + ".log"), "w").write(o); return o
def g(log, key):
    m = re.findall(r"^%s\s*=\s*([-+0-9.eE]+)" % key, log, re.M | re.I); return float(m[-1]) if m else float("nan")

def gm_pexfix(t, cw="35", rk="10", extra=""):
    """2026-12-07: the proposed fix of the rf_gm common-mode loop applied to the PEX netlist of the present layout (parasitics of the
    present layout kept, the new parts ideal): XCC_CM (X44, vbp_gm to VDD) removed, rk kohm + MIM of cw um square from each
    internal output (a_7859_7439, a_8211_7439) to vbp_gm (a_18541_1419)."""
    m = re.search(r"^\.subckt rf_gm_pex .*?^\.ends", t, flags=re.M | re.S); sub = m.group(0); L = sub.split("\n")
    k = [i for i, l in enumerate(L) if l.startswith("X44 a_18541_1419.t4 VDD cap_mim_2f0_m4m5_noshield")]; assert len(k) == 1, k; del L[k[0]]
    for x, o_ in (("P", "a_7859_7439.t0"), ("N", "a_8211_7439.t0")):
        L.insert(-1, f"XRM_{x} {o_} mil_{x} VSS ppolyf_u_1k r_width=1u r_length={rk}u\nXCM_{x} mil_{x} a_18541_1419.t4 cap_mim_2f0_m4m5_noshield c_width={cw}e-6 c_length={cw}e-6 m=1")
    if extra: L.insert(-1, extra)
    return t.replace(sub, "\n".join(L))
