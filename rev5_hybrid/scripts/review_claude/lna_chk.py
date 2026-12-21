"""LNA (+ RF gm as its load): bias currents, gain and noise figure at 1575.42 MHz, S11.
usage: lna_chk.py new|old sch|pex      (old = netlist before the M2 bias loop, schematic only)"""
import os, re, sys, numpy as np
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__)); ver, kind = sys.argv[1], sys.argv[2]
def lib():
    if ver == "old":
        L = open(pc.R5 + "/backup_pre_0p5x1_20261128/before_review_fix/gnss_afe_analog_r5.spice").read().splitlines()
        i = next(k for k, l in enumerate(L) if l.lower().startswith(".subckt "))
        return "\n".join(l for l in L[i:] if not l.lower().startswith(".end") or l.lower().startswith(".ends"))
    return pc.plib(["lna_nc_r5"], noisy=False) if kind == "pex" else pc.lib()
for c, vdd, temp in (("tt", 3.3, 27), ("tt", 3.0, 27), ("tt", 3.6, 27), ("ss", 3.135, 85), ("ff", 3.465, -20), ("ss", 3.0, -40), ("ff", 3.6, 85)):
    i, _ = pc.inc(c); i = re.sub(r"\.temp -?\d+", ".temp %d" % temp, i).replace(".option klu", "")
    tag = "lc_%s_%s" % (ver, kind)
    deck = f"""* lna check {ver} {kind} {c} {vdd} {temp}
{i}
{lib()}
VDD vdd 0 {vdd}
IB1 vdd ilna 47.2u
IB2 vdd igm 47.2u
VRF src 0 dc 0 ac 1
RS src rfa 50
CAC rfa rfin 100p
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
CL1 gmp 0 1p
CL2 gmn 0 1p
.control
set num_threads=2
op
print i(VDD)
ac lin 1 1575.42e6 1575.42e6
let av = abs(v(lnap)-v(lnan))/abs(v(rfa))
let zin = v(rfa)/((v(src)-v(rfa))/50)
let s11 = db((zin-50)/(zin+50))
print av s11
noise v(lnap,lnan) VRF lin 1 1575.42e6 1575.42e6
setplot noise1
print inoise_spectrum
.endc
.end
"""
    o = pc.ng(deck, tag, 3000)
    def val(k):
        m = re.search(r"^%s(?:\[\d+\])? = ([-+0-9.eE]+)" % re.escape(k), o, re.M); return float(m.group(1)) if m else float("nan")
    inz = val("inoise_spectrum"); nf = 10*np.log10(inz**2/(4*1.380649e-23*(temp + 273.15)*50)) if inz == inz else float("nan")
    print(f"{ver} {kind} {c} {vdd} V {temp:4d} C: I(VDD, LNA + RF gm) {abs(val('i(vdd)'))*1e3:6.2f} mA, gain (RFIN -> LNA out diff) {20*np.log10(val('av')):5.2f} dB, "
          f"S11 {val('s11'):6.1f} dB, NF (LNA + RF gm load, T = ambient) {nf:4.2f} dB", flush=True)
