"""post-processing of s8ff.py: gain and I/Q at the TIA output (IF found from the data), RF voltage at the LNA input, supply bounce.
usage: s8ffan.py corner flags..."""
import numpy as np, sys
from scipy.optimize import minimize_scalar
c = sys.argv[1]; amp = 50e-6; frf = 2*785.664e6 + 4.092e6
for fl in sys.argv[2:]:
    d = np.loadtxt(f"s8_{c}_f{fl}.txt"); t = d[:,0]; vi = d[:,1]; vq = d[:,3]; p0 = d[:,5]; vss = d[:,21]; vdd = d[:,23]; rfin = d[:,25]; T = t[-1]
    th = (p0[t>T-0.3e-6].max()+p0[t>T-0.3e-6].min())/2; b = p0 > th; k = np.flatnonzero(~b[:-1] & b[1:]); k = k[t[k] > T-1.0e-6]
    e = t[k]+(th-p0[k])/(p0[k+1]-p0[k])*(t[k+1]-t[k]); fv = (len(e)-1)/(e[-1]-e[0]); fif0 = frf-2*fv
    print(f"{c} {fl:4s} f_VCO {fv/1e6:.4f} MHz, LO swing {p0[t>T-0.3e-6].min():.2f}..{p0[t>T-0.3e-6].max():.2f} V")
    for w0, w1 in ((1.0e-6, 2.0e-6), (2.0e-6, 3.0e-6), (1.5e-6, 3.0e-6)):
        m = (t >= w0) & (t <= w1); tt = t[m]; x = (tt-tt.mean())/(tt[-1]-tt[0])
        def fit(f, y, deg=2):
            A = np.array([x**j for j in range(deg+1)]+[np.cos(2*np.pi*f*tt), np.sin(2*np.pi*f*tt)]).T; cc, *_ = np.linalg.lstsq(A, y, rcond=None); return cc, y-A@cc
        f = minimize_scalar(lambda f: np.sum(fit(f, vi[m])[1]**2)+np.sum(fit(f, vq[m])[1]**2), bounds=(fif0-0.15e6, fif0+0.15e6), method="bounded", options={"xatol": 10}).x
        ci, ri = fit(f, vi[m]); cq, rq = fit(f, vq[m]); I = ci[3]-1j*ci[4]; Q = cq[3]-1j*cq[4]; pos = (I+1j*Q)/2; neg = (np.conj(I)+1j*np.conj(Q))/2
        ph = lambda y, fq: (lambda cc: abs(cc[1]-1j*cc[2]))(fit(fq, y[m], 0)[0])
        print(f"   {w0*1e6:.1f}-{w1*1e6:.1f}u f_IF {f/1e6:.4f} MHz: gain {20*np.log10(abs(pos)/amp):+.2f} dB, I {abs(I)*1e3:.3f} Q {abs(Q)*1e3:.3f} mV, Q/I {20*np.log10(abs(Q)/abs(I)):+.2f} dB, phase {np.degrees(np.angle(Q/I)):+.2f}, IRR {20*np.log10(abs(pos)/abs(neg)):.1f} dB, "
              f"offset I {ci[0]*1e3:+.1f} Q {cq[0]*1e3:+.1f} mV | RFIN at f_RF {ph(rfin-vss, frf)*1e6:.2f} uV (to on-chip VSS), {ph(rfin, frf)*1e6:.2f} uV (to board); VSS at f_RF {ph(vss, frf)*1e6:.2f} uV, at 2 f_VCO {ph(vss, 2*fv)*1e6:.1f} uV")
