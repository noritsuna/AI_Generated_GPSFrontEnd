"""Time course of the in-band component at the TIA output and ADC input of a whole-macro run (2026-12-04): is it growing,
steady or decaying?  Complex signal I + jQ, split into the wanted side (+1..+8 MHz) and the image side (-8..-1 MHz) with an
FFT brick-wall filter over the whole record from t0; envelope rms and mean frequency in 0.5 us windows.
usage: s9grow.py file [t0_us]"""
import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split()
f = sys.argv[1]; t0 = float(sys.argv[2])*1e-6 if len(sys.argv) > 2 else 1.5e-6
use = "tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split()
d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0].astype(float); T = t[-1]
m0 = t >= t0; dt0 = np.median(np.diff(t)); nb = int(round(2e-9/dt0)); kk = m0.sum()//nb*nb; dt = dt0*nb   # block mean to 2 ns (no aliasing of the LO / 24.6 MHz content)
B = lambda x: x[m0][:kk].reshape(-1, nb).mean(1); tu = B(t); n = len(tu); fr = np.fft.fftfreq(n, dt)
print(f, f"record {t0*1e6:.1f}-{T*1e6:.2f} us")
for nm, k0, sc, un in (("TIA", 1, 1e6, "uV"), ("ADC", 5, 1e3, "mV")):
    I = B(d[:,k0].astype(float)-d[:,k0+1]); Q = B(d[:,k0+2].astype(float)-d[:,k0+3])
    z = (I-I.mean()) + 1j*(Q-Q.mean()); Z = np.fft.fft(z)
    zp = np.fft.ifft(Z*((fr >= 1e6) & (fr <= 8e6))); zm = np.fft.ifft(Z*((fr <= -1e6) & (fr >= -8e6)))
    print(f" {nm}: window, wanted side: amplitude ({un}) and mean frequency (MHz); image side: the same")
    rows = []
    for w0 in np.arange(np.ceil(t0*2e6)/2e6 + 0.5e-6, T-0.75e-6, 0.5e-6):
        m = (tu >= w0) & (tu < w0+0.5e-6); o = f"   {w0*1e6:4.1f}-{w0*1e6+0.5:4.1f}u"
        for zz in (zp, zm):
            a = np.sqrt(np.mean(abs(zz[m])**2)); ph = np.unwrap(np.angle(zz[m])); fi = np.sum(np.diff(ph)*abs(zz[m][1:])**2)/np.sum(abs(zz[m][1:])**2)/(2*np.pi*dt)
            o += f"  {a*sc:9.2f} {fi/1e6:+6.2f}"; rows.append(a)
        print(o)
    for j, s in ((0, "wanted"), (1, "image")):
        a = np.array(rows[j::2]); x = np.arange(len(a))*0.5; p = np.polyfit(x, np.log(a), 1)
        print(f"   {s} side: straight-line fit of log amplitude: {p[0]*8.686:+.2f} dB/us (first {a[0]*sc:.2f}, last {a[-1]*sc:.2f} {un}; max/min in the windows {a.max()/a.min():.1f})")
