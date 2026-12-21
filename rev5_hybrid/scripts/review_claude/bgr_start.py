"""bgr_bias start-up (schematic): supply ramp time x corner x temperature; final unit current and VBG"""
import os, re, sys
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__))
for c, vdd, temp in (("tt", 3.3, 27), ("ss", 3.0, -40), ("ss", 3.0, 125), ("ff", 3.6, -40), ("ff", 3.6, 125)):
    for tr in (20e-6, 10e-3):
        i, _ = pc.inc(c); i = re.sub(r"\.temp -?\d+", ".temp %d" % temp, i).replace(".option klu", "")
        T = tr*1.5 + 100e-6
        deck = f"""* bgr start {c} {vdd} {temp} {tr}
{i}
{pc.lib()}
VDD vdd 0 pwl(0 0 {tr} {vdd})
""" + "\n".join(f"XL{k} n{k} n{k} 0 0 nfet_03v3 L=2u W=16u nf=2" for k in range(8)) + f"""
RV vcm 0 1e9
RM vmon 0 1e9
XB n0 n1 n2 n3 n4 n5 n6 n7 vcm vmon vdd 0 bgr_bias
.control
set num_threads=2
tran {tr/400} {T}
meas tran vbg find v(vmon) at={T*0.999}
meas tran vcmf find v(vcm) at={T*0.999}
meas tran vg find v(n0) at={T*0.999}
meas tran t90 when v(vmon)=1.0 rise=1
.endc
.end
"""
        o = pc.ng(deck, "bgs", 3000)
        print(f"{c} {vdd} V {temp:4d} C ramp {tr*1e3:g} ms: VBG {pc.g(o,'vbg'):.3f} V, VCM_BG {pc.g(o,'vcmf'):.3f} V, load gate {pc.g(o,'vg'):.3f} V, VBG>1.0 V at {pc.g(o,'t90')/tr:.2f} x ramp", flush=True)
