"""re-fit of the saved TIA-output waveforms of s8.py / s8m.py with the IF frequency found from the data (2026-12-02:
the period read from the `meas` printout had only 10 ps resolution, so the IF used for the fit was off by up to ~0.1 MHz)."""
import numpy as np, sys, glob
from scipy.optimize import minimize_scalar
for fn in sys.argv[1:]:
    d=np.loadtxt(fn); t=d[:,0]; vi=d[:,1]; vq=d[:,3]; T=t[-1]
    for w0,w1 in ((T-0.75e-6,T),(T-1.0e-6,T)):
        m=(t>=w0)&(t<=w1); tt=t[m]; x=(tt-tt.mean())/(tt[-1]-tt[0])
        def fit(f,y):
            A=np.array([np.ones(len(tt)),x,x*x,np.cos(2*np.pi*f*tt),np.sin(2*np.pi*f*tt)]).T; c,*_=np.linalg.lstsq(A,y,rcond=None); return c,(y-A@c)
        cost=lambda f: np.sum(fit(f,vi[m])[1]**2)+np.sum(fit(f,vq[m])[1]**2)
        fg=np.arange(0.6e6,14e6,0.05e6); f0=fg[np.argmin([cost(f) for f in fg])]; f=minimize_scalar(cost,bounds=(f0-0.06e6,f0+0.06e6),method="bounded",options={"xatol":10}).x
        ci,ri=fit(f,vi[m]); cq,rq=fit(f,vq[m]); I=ci[3]-1j*ci[4]; Q=cq[3]-1j*cq[4]; pos=(I+1j*Q)/2; neg=(np.conj(I)+1j*np.conj(Q))/2
        print(f"{fn:22s} last {(w1-w0)*1e6:.2f} us: f_IF {f/1e6:7.3f} MHz ({(w1-w0)*f:.1f} cycles), gain {20*np.log10(abs(pos)/1e-3):+.2f} dB, Q/I {20*np.log10(abs(Q)/abs(I)):+.3f} dB, phase {np.degrees(np.angle(Q/I)):+.2f} deg, IRR {20*np.log10(abs(pos)/abs(neg)):.1f} dB, resid {ri.std()/abs(I)*100:.1f} %")
