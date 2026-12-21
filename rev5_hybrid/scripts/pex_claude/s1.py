import sys
from pc import *
c = sys.argv[1]; units = sys.argv[2] if len(sys.argv) > 2 else "nom"
i, vdd = inc(c); T = 1/16.368e6
bwk, bwn = {"nom": (vdd, 0), "wide": (0, 0), "narrow": (vdd, vdd)}[units]
deck = f"""* master pex {c}
{i}
{plib([] if os.environ.get('SCH') else ['gm_master_r5'], noisy=False)}
VDD vdd 0 {vdd}
VCM vcm 0 {float(os.environ.get('VCMK', 50/91))*vdd:.4f}
IB vdd iref 50u
VCK refck 0 pulse(0 {vdd} 5n 200p 200p {T/2-200e-12:.6e} {T:.6e})
VBWK bwk 0 {bwk}
VBWN bwn 0 {bwn}
XGM refck iref vcm bwk bwn vtn vdd 0 gm_master_r5
.control
set num_threads=2
tran 1n 30u uic
meas tran vtn_avg avg v(vtn) from=27u to=30u
meas tran vtn_pp pp v(vtn) from=27u to=30u
.endc
.end
"""
o = ng(deck, f"s1_{c}_{units}" + os.environ.get("TAG", ""))
print(c, units, "VTN %.4f ripple %.2f mVpp" % (g(o, "vtn_avg"), g(o, "vtn_pp")*1e3), flush=True)
