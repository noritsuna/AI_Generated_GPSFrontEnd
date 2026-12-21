"""In-band (about 1.5..7 MHz, wanted side and image side) content left after removing the wanted tone, at the TIA output and the
ADC input, plus in-band content of bias / supply nodes.  usage: s9src.py file kind(s9|s9par|s8) t0_us [amp_uV]"""
import numpy as np, sys
f, kind, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3])*1e-6; amp = float(sys.argv[4])*1e-6 if len(sys.argv) > 4 else 50e-6
if kind == "s8":
    d = np.loadtxt(f, dtype=np.float64, usecols=[0,1,3,21,23]); t = d[:,0]; sig = {"TIA": (d[:,1], d[:,2])}; oth = {"vss": d[:,3], "vdd-vss": d[:,4]-d[:,3]}
else:
    sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV)".split() + (["VSS","VDD","VDDV"] if kind == "s9par" else [])
    use = "vbp vtn vcm_bg vcm_gm tia_ip tia_in tia_qp tia_qn aip ain aqp aqn VCTRL IBIAS".split() + (["VSS","VDD","VDDV"] if kind == "s9par" else [])
    d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0].astype(float); V = {s: d[:,k+1].astype(float) for k,s in enumerate(use)}
    sig = {"TIA": (V["tia_ip"]-V["tia_in"], V["tia_qp"]-V["tia_qn"]), "ADC": (V["aip"]-V["ain"], V["aqp"]-V["aqn"])}
    oth = {s: V[s] for s in "vbp vtn vcm_bg vcm_gm VCTRL IBIAS".split()}; oth["tia_cm_I"] = (V["tia_ip"]+V["tia_in"])/2; oth["adc_cm_I"] = (V["aip"]+V["ain"])/2
    if kind == "s9par": oth["VSS"] = V["VSS"]; oth["VDD-VSS"] = V["VDD"]-V["VSS"]; oth["VDDV-VSS"] = V["VDDV"]-V["VSS"]
T = t[-1]; dt = 2e-9; tu = np.arange(t0, T, dt); n = len(tu); fif = 4.092e6; w = np.hanning(n); fr = np.fft.fftfreq(n, dt)
print(f, f"window {t0*1e6:.1f}-{T*1e6:.2f} us, RF {amp*1e6:g} uV")
def band(z, lo, hi):   # rms of the complex signal within lo..hi (Hann-weighted estimate)
    S = np.fft.fft(z*w); m = (fr > lo) & (fr < hi); return np.sqrt(np.sum(abs(S[m])**2)/np.sum(w**2)/n)
for nm,(I,Q) in sig.items():
    z = np.interp(tu,t,I) + 1j*np.interp(tu,t,Q); A = np.c_[np.ones(n), np.exp(2j*np.pi*fif*tu), np.exp(-2j*np.pi*fif*tu)]; c,*_ = np.linalg.lstsq(A, z, rcond=None); r = z - A@c
    bp, bn = band(r, 1.5e6, 7e6), band(r, -7e6, -1.5e6)
    print(f"  {nm}: wanted {abs(c[1])*1e3:.4f} mV (gain {20*np.log10(abs(c[1])/amp):+.2f} dB), image {abs(c[2])*1e3:.4f} mV; rest in +1.5..+7 MHz {bp*1e6:.1f} uV rms (complex) = {bp/abs(c[1])*amp*1e6:.3f} uV at the RF input; in -7..-1.5 MHz {bn*1e6:.1f} uV; in |f|<1.5 MHz {band(r,-1.5e6,1.5e6)*1e6:.1f} uV; 7..40 MHz both sides {np.hypot(band(r,7e6,40e6),band(r,-40e6,-7e6))*1e6:.1f} uV")
    S = np.abs(np.fft.fft(r*w))/np.sqrt(np.sum(w**2)*n); k = [i for i in np.argsort(S)[::-1] if 1e6 < abs(fr[i]) < 8e6][:8]
    print("     largest bins: " + ", ".join(f"{fr[i]/1e6:+.2f}MHz" for i in sorted(k, key=lambda i: fr[i])))
for nm,y in oth.items():
    x = np.interp(tu,t,y); x = x - np.polyval(np.polyfit(tu-tu.mean(), x, 2), tu-tu.mean())
    print(f"  {nm}: 1.5..7 MHz {band(x,1.5e6,7e6)*np.sqrt(2)*1e6:.1f} uV rms, total {x.std()*1e3:.3f} mV rms")
