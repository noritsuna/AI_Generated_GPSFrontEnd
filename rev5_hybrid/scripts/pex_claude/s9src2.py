"""In-band leftover at the TIA output of the RF-only bench (s8 files), with proper decimation (block mean) instead of point sampling.
usage: s9src2.py file t0_us [nblk]"""
import numpy as np, sys
f, t0 = sys.argv[1], float(sys.argv[2])*1e-6; nb = int(sys.argv[3]) if len(sys.argv) > 3 else 80
d = np.loadtxt(f, usecols=[0,1,3]); t = d[:,0]; dt0 = np.median(np.diff(t)); m = t >= t0; z = d[m,1] + 1j*d[m,2]
print(f, f"dt {dt0*1e12:.1f} ps, uniform {np.allclose(np.diff(t), dt0, rtol=1e-3)}, window {t0*1e6:.1f}-{t[-1]*1e6:.2f} us")
def rep(z, dt, lab):
    n = len(z); tu = np.arange(n)*dt; z = z - np.polyval(np.polyfit(tu-tu.mean(), z, 2), tu-tu.mean()); w = np.hanning(n); fr = np.fft.fftfreq(n, dt)
    S = np.abs(np.fft.fft(z*w))**2/np.sum(w**2)/n; b = lambda lo, hi: np.sqrt(S[(fr > lo) & (fr < hi)].sum())*1e6
    print(f"  {lab}: +1.5..7 {b(1.5e6,7e6):.1f}  -7..-1.5 {b(-7e6,-1.5e6):.1f}  |f|<1.5 {b(-1.5e6,1.5e6):.1f}  7..40 {np.hypot(b(7e6,40e6),b(-40e6,-7e6)):.1f}  40..250 {np.hypot(b(40e6,250e6),b(-250e6,-40e6)):.1f} uV rms")
    return S, fr
k = len(z)//nb*nb
rep(z[:k:nb], dt0*nb, "point sampled ")
S, fr = rep(z[:k].reshape(-1, nb).mean(1), dt0*nb, "block mean    ")
n = len(z); w = np.hanning(n); fr = np.fft.fftfreq(n, dt0); S = np.abs(np.fft.fft((z-z.mean())*w))**2/np.sum(w**2)/n
for lo, hi in [(1.5e6,7e6),(7e6,40e6),(40e6,250e6),(250e6,700e6),(700e6,900e6),(900e6,1.5e9),(1.5e9,1.65e9),(1.65e9,5e9),(5e9,20e9)]:
    print(f"  full rate {lo/1e6:8.1f}..{hi/1e6:8.1f} MHz (both sides): {np.sqrt(S[(abs(fr) > lo) & (abs(fr) < hi)].sum())*1e6:10.1f} uV rms")
