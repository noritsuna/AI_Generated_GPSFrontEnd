"""post-processing of s8l.py"""
import numpy as np
from scipy.optimize import minimize_scalar
for tag,amp in (("lmin0_50",50e-6),("lmin1_50",50e-6),("lmax0_1",1e-6),("lmax1_1",1e-6)):
    d=np.loadtxt(f"s8_tt_{tag}.txt"); t=d[:,0]; T=t[-1]; sig={"TIA":(d[:,1],d[:,3]),"ADC":(d[:,5],d[:,7])}; vcm=d[:,9]
    print(tag, f"T {T*1e6:.2f} us")
    for k in range(0,int(T*1e6)):
        m=(t>=k*1e-6)&(t<(k+1)*1e-6); print(f"   {k}-{k+1}u: ADC I pk-pk {np.ptp(d[m,5])*1e3:8.1f} mV rms {d[m,5].std()*1e3:7.1f}, Q rms {d[m,7].std()*1e3:7.1f}, TIA I rms {d[m,1].std()*1e3:6.2f} mV, vcm mean {vcm[m].mean():.4f} ripple rms {vcm[m].std()*1e3:.3f} mV")
    for w0,w1 in ((T-2.4e-6,T-1.2e-6),(T-1.2e-6,T)):
        m=(t>=w0)&(t<=w1); tt=t[m]; x=(tt-tt.mean())/(tt[-1]-tt[0])
        def fit(f,y):
            A=np.array([np.ones(len(tt)),x,x*x,np.cos(2*np.pi*f*tt),np.sin(2*np.pi*f*tt)]).T; c,*_=np.linalg.lstsq(A,y,rcond=None); return c,(y-A@c)
        vi,vq=sig["ADC"]; cost=lambda f: np.sum(fit(f,vi[m])[1]**2)+np.sum(fit(f,vq[m])[1]**2)
        fg=np.arange(2.5e6,5.5e6,0.02e6); f0=fg[np.argmin([cost(f) for f in fg])]; f=minimize_scalar(cost,bounds=(f0-0.03e6,f0+0.03e6),method="bounded",options={"xatol":10}).x
        for nm,(vi,vq) in sig.items():
            ci,ri=fit(f,vi[m]); cq,rq=fit(f,vq[m]); I=ci[3]-1j*ci[4]; Q=cq[3]-1j*cq[4]; pos=(I+1j*Q)/2; neg=(np.conj(I)+1j*np.conj(Q))/2
            print(f"   {w0*1e6:.1f}-{w1*1e6:.1f}u {nm} f {f/1e6:.4f} MHz: gain {20*np.log10(abs(pos)/amp):+.2f} dB, I {abs(I)*1e3:.3f} Q {abs(Q)*1e3:.3f} mV, Q/I {20*np.log10(abs(Q)/abs(I)):+.3f} dB, phase {np.degrees(np.angle(Q/I)):+.2f}, IRR {20*np.log10(abs(pos)/abs(neg)):.1f} dB, offset {ci[0]*1e3:+.1f}/{cq[0]*1e3:+.1f} mV, resid {ri.std()*1e3:.2f}/{rq.std()*1e3:.2f}")
        c,r=fit(f,vcm[m]); print(f"        vcm tone {np.hypot(c[3],c[4])*1e3:.4f} mV")
