"""RF input match of the 0p5x1 chip: bond wire + pad (asig_5p0: 329.3 fF + ESD diodes) + 8 Metal2 straps (309 um) + LNA / RF gm PEX.
New against verify_rfin_pad_pex.py: the chip ground and VDDA are reached through bond wires (lg / lvdd), with the on-chip
decoupling between them, so that the effect of the pads next to the RF pad (VDDA on one side, VSS on the other) shows."""
import sys, math, itertools
from pc import *
F0 = 1575.42e6; W0 = 2*math.pi*F0
def case(c, lbw=1.5, cext=0.0, lext=0.0, lg=0.0, lvdd=1.5, cdec=38e-12, pad=True, tag="rf"):
    i, vdd = inc(c)
    rbw = W0*lbw*1e-9/40 if lbw > 0 else 1e-3; rext = W0*lext*1e-9/35 if lext > 0 else 1e-3
    ext = []; node = "rf_ac"
    if cext > 0: ext.append(f"CEXT {node} 0 {cext}p")
    if lext > 0: ext += [f"LEXT {node} m1 {lext}n", f"REXT m1 rf_pcb {rext:.4f}"]; node = "rf_pcb"
    ext += [f"LBW {node} m2 {lbw}n", f"RBW m2 rf_pad {rbw:.4f}"] if lbw > 0 else [f"RBW {node} rf_pad 1e-3"]
    padn = """CPAD_M rf_pad gc 329.3f
D_ESD_N gc rf_pad diode_nd2ps_06v0 m=4 area=150p pj=106u
D_ESD_P rf_pad vc diode_pd2nw_06v0 m=4 area=150p pj=106u
CSTRAP1 rf_pad gc 75f
RSTRAP rf_pad rfin_pin 1.37
CSTRAP2 rfin_pin gc 75f
RM5 rfin_pin rfin_mac 0.30
CM5 rfin_mac gc 15f
""" if pad else "RSHORT rf_pad rfin_mac 1e-3\n"
    gnd = f"LG gc mg {lg}n\nRG mg 0 {W0*lg*1e-9/40:.4f}\n" if lg > 0 else "RG gc 0 1e-4\n"
    sup = (f"LV vsrc mv {lvdd}n\nRV mv vc {W0*lvdd*1e-9/40:.4f}\nCDEC vc md {cdec}\nRDEC md gc 1.0\n" if lg > 0 else "RV vsrc vc 1e-4\n")
    deck = f"""* rf match {c}
{i}
{plib(['lna_nc_r5', 'rf_gm'], noisy=False)}
VDD vsrc 0 {vdd}
IB1 vc ilna 50u
IB2 vc igm 50u
VRF rfsrc 0 dc 0 ac 1
RS rfsrc rf_ac0 50
CAC rf_ac0 rf_ac 100p
{chr(10).join(ext)}
{padn}{gnd}{sup}XLNA rfin_mac ilna lnap lnan vc gc lna_nc_r5
XGM lnap lnan igm gmp gmn vc gc rf_gm
.control
set num_threads=2
ac lin 241 1.0G 2.2G
let vin = v(rf_ac0)
let s11 = db(2*vin - 1)
let zin = 50 * vin / (1 - vin)
let rez = real(zin)
let imz = imag(zin)
let vg = db((v(lnap) - v(lnan)) / 0.5)
meas ac s11f find s11 at=1575.42Meg
meas ac ref find rez at=1575.42Meg
meas ac imf find imz at=1575.42Meg
meas ac vgf find vg at=1575.42Meg
meas ac s11min min s11 from=1.0G to=2.2G
meas ac fmin when s11=s11min
meas ac s11lo find s11 at=1555Meg
meas ac s11hi find s11 at=1596Meg
.endc
.end
"""
    o = ng(deck, tag); return {k: g(o, k) for k in ("s11f", "ref", "imf", "vgf", "s11min", "fmin", "s11lo", "s11hi")}
def fmt(r): return f"S11 {r['s11f']:+6.2f} dB (min {r['s11min']:+5.1f} at {r['fmin']/1e9:.2f} GHz), Zin {r['ref']:5.1f}{r['imf']:+6.1f}j, LNA out {r['vgf']:+5.2f} dB"
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "base":
        print("macro pin only            :", fmt(case("tt", 0, pad=False, tag="rfb")), flush=True)
        for lbw in (1.0, 1.5, 2.0, 2.5): print(f"pad + strap, Lbw {lbw} nH, ideal ground:", fmt(case("tt", lbw, tag="rfb")), flush=True)
        for lg in (0.25, 0.5, 0.75, 1.0): print(f"pad + strap, Lbw 1.5 nH, ground wire {lg} nH:", fmt(case("tt", 1.5, lg=lg, tag="rfb")), flush=True)
    if mode == "opt":
        lbw = float(sys.argv[2]); lg = float(sys.argv[3]); best = None
        for lext, cext in itertools.product((2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7), (1.2, 1.5, 1.8, 2.0, 2.2, 2.4, 2.7)):
            r = case("tt", lbw, cext, lext, lg, tag=f"rfo_{lbw}_{lg}")
            if best is None or r["s11f"] < best[0]: best = (r["s11f"], lext, cext)
        _, lext, cext = best; print(f"Lbw {lbw} nH, ground wire {lg} nH: best E24 match shunt C {cext} pF + series L {lext} nH", flush=True)
        for c in ("tt", "ss", "ff"):
            r = case(c, lbw, cext, lext, lg, tag=f"rfo_{lbw}_{lg}"); r0 = case(c, lbw, 0, 0, lg, tag=f"rfo_{lbw}_{lg}")
            print(f"   {c}: unmatched {fmt(r0)}", flush=True); print(f"   {c}: matched   {fmt(r)}; S11 at 1555 / 1596 MHz {r['s11lo']:+.1f} / {r['s11hi']:+.1f} dB", flush=True)
