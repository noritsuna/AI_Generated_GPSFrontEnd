"""LNA lna_nc_r5 (2026-12-11): gain, input match and noise figure, schematic or extracted, loaded by rf_gm (same kind).
Bench: 50 ohm source, 100 pF DC block, no pad / bond wire / matching parts (bare LNA, so that the versions can be compared);
bias 50 uA; resistors with thermal noise.  NF = 10 log10(input-referred noise / 4kT*50) at 1575.42 MHz (T = corner temperature).
usage: [R5=...] l1.py corner sch|pex"""
import sys, math
from pc import *
c, src = sys.argv[1], sys.argv[2]; i, vdd = inc(c); ver = os.path.basename(R5).replace("rev5_hybrid_", "")
T = float(re.search(r"\.temp (-?\d+)", i).group(1)) + 273.15
L = plib(['lna_nc_r5', 'rf_gm'] if src == "pex" else [], noisy=True)
deck = f"""* lna {c} {ver} {src}
{i}
{L}
VDD vc 0 {vdd}
IB1 vc ilna 50u
IB2 vc igm 50u
VRF rfsrc 0 dc 0 ac 1
RS rfsrc a0 50
CAC a0 rfin 100p
XLNA rfin ilna lnap lnan vc 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vc 0 rf_gm
RLP gmp vl 200
RLN gmn vl 200
VL vl 0 0.785
.control
set num_threads=1
op
print v(rfin) v(lnap) v(lnan) i(VDD)
ac lin 3 1575.42Meg 1575.44Meg
let vin = v(a0)
let s11 = db(2*vin - 1)
let vg = db((v(lnap) - v(lnan)) / 0.5)
print s11[0] vg[0]
noise v(lnap,lnan) VRF lin 3 1575.42Meg 1575.44Meg
setplot noise1
print inoise_spectrum[0] onoise_spectrum[0]
.endc
.end
"""
tag = f"l1_{c}_{ver}_{src}"; o = ng(deck, tag, 3000); f = lambda k: float(re.findall(rf"^{re.escape(k)}\s*=\s*([-+0-9.eE]+)", o, flags=re.M)[-1])
vin = f("inoise_spectrum[0]"); nf = 10*math.log10(vin**2/(4*1.380649e-23*T*50))
print(f"{c:4s} {ver:6s} {src}: RFIN DC {f('v(rfin)'):.3f} V, out DC {f('v(lnap)'):.3f}/{f('v(lnan)'):.3f} V, I(VDD, LNA+Gm) {-f('i(vdd)')*1e3:.2f} mA, gain (diff out / available source) {f('vg[0]'):+.2f} dB, S11 {f('s11[0]'):+.2f} dB, NF {nf:.2f} dB (input-referred {vin*1e9:.3f} nV/rtHz)")
for e in (".spice", ".log"): os.remove(os.path.join(HERE, tag + e))
