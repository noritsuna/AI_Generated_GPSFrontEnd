"""Complex spectrum (I + jQ) and envelope of the TIA output and ADC input of a whole-macro run, to tell an oscillation from
amplified in-band disturbance.  usage: s9res.py file par(0|1) [t0_us]"""
import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split()
f = sys.argv[1]; t0 = float(sys.argv[3])*1e-6 if len(sys.argv) > 3 else 6.5e-6
use = "tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split()
d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0].astype(float); V = {s: d[:,k+1].astype(float) for k,s in enumerate(use)}; T = t[-1]
print(f, "T", T)
dt = 2e-9; tu = np.arange(t0, T, dt); fif = 4.092e6
for nm,(a,b,c,e) in (("TIA",use[:4]),("ADC",use[4:])):
    I = np.interp(tu,t,V[a]-V[b]); Q = np.interp(tu,t,V[c]-V[e]); z = (I-I.mean()) + 1j*(Q-Q.mean())
    w = np.hanning(len(z)); S = np.abs(np.fft.fft(z*w))*2/w.sum(); fr = np.fft.fftfreq(len(z), dt)
    k = np.argsort(S)[::-1]; sel = [i for i in k if abs(fr[i]) < 40e6][:14]
    print(f" {nm} {t0*1e6:.1f}-{T*1e6:.1f}u complex spectrum (peak mV; + is the wanted side): " + ", ".join(f"{fr[i]/1e6:+.2f}MHz {S[i]*1e3:.3f}" for i in sorted(sel, key=lambda i: fr[i])))
    # envelope in 0.5 us windows: wanted tone by least squares, and rms of the rest below 8 MHz
    for w0 in np.arange(5e-6, T-0.25e-6, 0.5e-6):
        m = (tu>=w0)&(tu<w0+0.5e-6)
        if m.sum() < 10: continue
        tt = tu[m]; zz = I[m] + 1j*Q[m]; A = np.c_[np.ones(len(tt)), np.exp(2j*np.pi*fif*tt), np.exp(-2j*np.pi*fif*tt)]; c_,*_ = np.linalg.lstsq(A, zz, rcond=None)
        r = zz - A@c_; # low-pass the rest to 8 MHz with a moving average of 60 ns
        kk = 30; rl = np.convolve(r, np.ones(kk)/kk, "same")
        print(f"    {w0*1e6:4.1f}-{w0*1e6+0.5:4.1f}u: wanted {abs(c_[1])*1e3:8.3f} mV, image {abs(c_[2])*1e3:7.3f} mV, DC {c_[0].real*1e3:+7.1f}/{c_[0].imag*1e3:+7.1f} mV, rest rms {np.sqrt(np.mean(abs(r)**2)/2)*1e3:7.3f} (below ~8 MHz {np.sqrt(np.mean(abs(rl)**2)/2)*1e3:7.3f}) mV per channel")
