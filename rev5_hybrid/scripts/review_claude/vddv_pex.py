"""VCO + LO buffers (schematic) fed through the supply inductance of the VDDV pad: ripple on the on-chip VDDV,
frequency shift, duty.  usage: vddv_res.py <corner> <L nH> [extra on-chip decap pF]"""
import os, re, sys, numpy as np
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
HERE = os.path.dirname(os.path.abspath(__file__)); pc.HERE = HERE
c = sys.argv[1]; L = float(sys.argv[2]); cx = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0; band = int(sys.argv[3]); vbp = float(sys.argv[4])
i, vdd = pc.inc(c); tag = "vvp_%s_%g_%g" % (c, L, cx); T = 80e-9; out = os.path.join(HERE, tag + ".txt")
sup = f"LV vsrc mv {L}n\nRV mv vddv {0.05 + 0.1*L:.3f}\n" if L > 0 else "RV vsrc vddv 1e-3\n"
deck = f"""* vddv resonance {tag}
{i}
{pc.plib(["vco_maneatis4"], noisy=False)}
VS vsrc 0 {vdd}
{sup}
VVBP vbp 0 {vbp}
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
IBV vddv ivco 50u
XDECV vddv 0 decap_vco
{"CX vddv cxm %gp\nRX cxm 0 1" % cx if cx > 0 else ""}
""" + "\n".join(f"CW{k} p{k} 0 130f" for k in range(8)) + f"""
CLD ck 0 30f
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vddv 0 vco_maneatis4
.options rshunt=1e12
.control
set num_threads=3
tran 10p {T} uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-30e-9} to={T-1e-9}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=11 from={T-30e-9} to={T-1e-9}
meas tran tf1 when v(p0)={vdd/2:.3f} fall=1 from=tv1 to={T-1e-9}
meas tran tp1 when v(p1)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tp2 when v(p2)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tp3 when v(p3)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tp4 when v(p4)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran vpp pp v(vddv) from={T-30e-9} to={T}
meas tran vav avg v(vddv) from={T-30e-9} to={T}
meas tran iv avg i(VS) from={T-30e-9} to={T}
linearize v(vddv) v(p0)
wrdata {out} v(vddv) v(p0)
.endc
.end
"""
o = pc.ng(deck.replace(".option klu", ""), tag, 6000)
per = (pc.g(o, "tv2") - pc.g(o, "tv1"))/10; f = 1/per
d = np.loadtxt(out); t = d[:, 0]; m = t > T - 30e-9; x = d[m, 1] - d[m, 1].mean(); dt = t[1] - t[0]
S = abs(np.fft.rfft(x*np.hanning(len(x))))*4/len(x); fr = np.fft.rfftfreq(len(x), dt); k = np.argsort(S)[::-1][:4]
print(f"{c} L={L} nH extraC={cx} pF: f {f/1e6:.1f} MHz, duty {(pc.g(o,'tf1')-pc.g(o,'tv1'))/per*100:.1f} %, I {abs(pc.g(o,'iv'))*1e3:.1f} mA, "
      f"VDDV avg {pc.g(o,'vav'):.3f} V ripple {pc.g(o,'vpp')*1e3:.0f} mVpp; largest lines: " + ", ".join(f"{fr[j]/1e6:.0f} MHz {S[j]*1e3:.1f} mV" for j in k), flush=True)
ph = [(pc.g(o, "tp%d" % k) - pc.g(o, "tv1"))/per*360 - 45*k for k in (1, 2, 3, 4)]
print("   phase error of P1..P4 against P0 (deg): " + " ".join("%+.2f" % x for x in ph), flush=True)
os.remove(out)
