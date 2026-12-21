"""IF block alone at a given gain (2026-12-04): does it ring or swing by itself?  if_complex_r5 (PEX) with its bias current
and input common mode from bgr_bias (PEX), VTN fixed to the value the whole-macro run settles to.  No RF, no PLL, no ADC.
Stimulus at the TIA-output side: a burst of a 4.092 MHz I/Q tone (positive sequence) from 5 to 6 us, then nothing.
Output: envelope of the wanted and image side of I + jQ at the block output in 0.5 us windows.
usage: s15.py corner min|max amp_uV [tend_us]     env: TAG (suffix), CODE (six gain bits G1A G1B G2A G2B G3A G3B, e.g. 110000)"""
import sys
from pc import *
c = sys.argv[1]; gn = sys.argv[2]; a = float(sys.argv[3])*1e-6; T = float(sys.argv[4])*1e-6 if len(sys.argv) > 4 else 14e-6
VTN = {"tt": 0.9826, "ttc": 0.9538, "ff": 0.8110, "ss": 1.1545, "ssc": 1.0985}[c]; i, vdd = inc(c); f0 = 4.092e6
code = os.environ.get("CODE", "111111" if gn == "max" else "000000"); tag = f"s15_{c}_{gn}_{sys.argv[3]}" + (f"_c{code}" if "CODE" in os.environ else "") + os.environ.get("TAG", ""); out = f"{HERE}/{tag}.txt"
gb = "G1A G1B G2A G2B G3A G3B".split(); w = 2*np.pi*f0
deck = f"""* if alone {c} {gn} {a}
{i}
{plib(['if_complex_r5', 'bgr_bias'], noisy=False)}
VDD vdd 0 pwl(0 0 1u {vdd})
XBGR i_lna i_gm i_tia i_cbpf i_vga0 i_vco i_cp i_aux vcm_bg vbg_mon vdd 0 bgr_bias
""" + "\n".join(f"VL_{k} {k} 0 0.8" for k in "i_lna i_gm i_tia i_cbpf i_vco i_cp i_aux".split()) + f"""
VIV i_vga0 i_vga 0
VVTN vtn 0 pwl(0 0 1u {VTN})
""" + "\n".join(f"VG_{k} {k} 0 pwl(0 0 1u {vdd if b == '1' else 0})" for k, b in zip(gb, code)) + f"""
BSI si 0 V = {a}*sin({w}*time)*(u(time-5e-6)-u(time-6e-6))
BSQ sq 0 V = {-a}*cos({w}*time)*(u(time-5e-6)-u(time-6e-6))
EIP ip vcm_bg si 0 0.5
EIN in vcm_bg si 0 -0.5
EQP qp vcm_bg sq 0 0.5
EQN qn vcm_bg sq 0 -0.5
XIF ip in qp qn {' '.join(gb)} i_vga vtn oip oin oqp oqn vdd 0 if_complex_r5
.control
set num_threads=2
tran 1n {T}
linearize v(oip) v(oin) v(oqp) v(oqn) v(vcm_bg) i(VIV)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin) v(vcm_bg) i(VIV)
.endc
.end
"""
o = ng(deck, tag, 200000)
d = np.loadtxt(out); t = d[:, 0]; dt = 2e-9; tu = np.arange(2e-6, t[-1], dt); I = np.interp(tu, t, d[:, 1]); Q = np.interp(tu, t, d[:, 3])
m = (t > 4e-6) & (t < 5e-6)
print(f"{c} gain {gn} code {code}, burst {a*1e6:g} uV (differential peak) 5-6 us: VTN {VTN} V, bias current {abs(d[m,9].mean())*1e6:.2f} uA, input CM {d[m,7].mean():.4f} V, "
      f"output CM {d[m,5].mean()/2:.3f} V, output offset I {d[m,1].mean()*1e3:+.1f} / Q {d[m,3].mean()*1e3:+.1f} mV")
z = (I - I[(tu > 4e-6) & (tu < 5e-6)].mean()) + 1j*(Q - Q[(tu > 4e-6) & (tu < 5e-6)].mean()); Z = np.fft.fft(z); fr = np.fft.fftfreq(len(z), dt)
zp = np.fft.ifft(Z*((fr >= 1e6) & (fr <= 8e6))); zm = np.fft.ifft(Z*((fr <= -1e6) & (fr >= -8e6))); zh = np.fft.ifft(Z*(abs(fr) > 12e6))
print("  window: wanted side amplitude (mV) and mean frequency (MHz) | image side amplitude (mV) | above 12 MHz rms (mV)")
for w0 in np.arange(2.5e-6, t[-1] - 0.75e-6, 0.5e-6):
    k = (tu >= w0) & (tu < w0 + 0.5e-6); ap = np.sqrt(np.mean(abs(zp[k])**2)); ph = np.unwrap(np.angle(zp[k]))
    fi = np.sum(np.diff(ph)*abs(zp[k][1:])**2)/np.sum(abs(zp[k][1:])**2)/(2*np.pi*dt)
    print(f"   {w0*1e6:4.1f}-{w0*1e6+0.5:4.1f}u  {ap*1e3:10.4f} {fi/1e6:+6.2f} | {np.sqrt(np.mean(abs(zm[k])**2))*1e3:10.4f} | {np.sqrt(np.mean(abs(zh[k])**2))*1e3:9.4f}")
k = (tu >= 5.5e-6) & (tu < 6e-6); print(f"  gain during the burst (5.5-6 us): {20*np.log10(np.sqrt(np.mean(abs(zp[k])**2))/a):+.2f} dB")
