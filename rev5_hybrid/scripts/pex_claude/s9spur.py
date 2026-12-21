"""LO spurs (p0 spectrum around the carrier) and clock-related lines at the TIA output / ADC input / bias nets.  usage: s9spur.py file par|n [t0_us]"""
import numpy as np, sys
f, par = sys.argv[1], sys.argv[2] == "par"; t0 = float(sys.argv[3])*1e-6 if len(sys.argv) > 3 else 6.5e-6
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV)".split()
use = "p0 tia_ip tia_in tia_qp tia_qn aip ain aqp aqn vbp VCTRL vtn vcm_bg vcm_gm IBIAS".split()
d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0].astype(float); m = t >= t0; V = {s: d[m,i+1].astype(float) for i,s in enumerate(use)}
n = m.sum(); dt = 25e-12; w = np.hanning(n); fr = np.fft.rfftfreq(n, dt); cg = w.sum()/2
A = lambda x: np.abs(np.fft.rfft((x-x.mean())*w))/cg          # amplitude spectrum (peak)
def line(S, f0, bw=0.35e6):                                    # amplitude of a line: root-sum-square over the Hann main lobe
    k = (fr > f0-bw) & (fr < f0+bw); return np.sqrt(np.sum(S[k]**2)/1.5)
S = A(V["p0"]); kc = np.argmax(S*(fr > 7e8)*(fr < 9e8)); fc = fr[kc]; c = line(S, fc)
print(f, f"window {t0*1e6:.1f}-{t[-1]*1e6:.2f} us, bin {fr[1]/1e3:.0f} kHz; LO {fc/1e6:.3f} MHz, amplitude {c:.3f} V")
print("  LO sidebands (dBc, lower / upper): " + "; ".join(f"+-{o/1e6:.3f} MHz {20*np.log10(line(S,fc-o)/c):.1f} / {20*np.log10(line(S,fc+o)/c):.1f}" for o in (2.0e6, 4.092e6, 8.184e6, 12.276e6, 16.368e6, 24.552e6, 32.736e6)))
X = {"TIA_I": V["tia_ip"]-V["tia_in"], "TIA_Q": V["tia_qp"]-V["tia_qn"], "ADC_I": V["aip"]-V["ain"], "ADC_Q": V["aqp"]-V["aqn"], "vbp": V["vbp"], "VCTRL": V["VCTRL"], "vtn": V["vtn"], "vcm_bg": V["vcm_bg"], "vcm_gm": V["vcm_gm"], "IBIAS": V["IBIAS"]}
fl = (4.092e6, 8.184e6, 12.276e6, 16.368e6, 24.552e6, 32.736e6)
print("  lines, uV rms:      " + "".join(f"{x/1e6:10.3f}" for x in fl) + " MHz")
for nm, x in X.items():
    S = A(x); print(f"   {nm:8s}          " + "".join(f"{line(S,x0)/np.sqrt(2)*1e6:10.1f}" for x0 in fl))
