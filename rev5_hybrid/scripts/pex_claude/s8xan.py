"""post-processing of s8x.py: I/Q match at the TIA output and LO phase spacing, IF frequency found from the data"""
import numpy as np
from scipy.optimize import minimize_scalar
for cs in ("none","lo","mix","both"):
    d=np.loadtxt(f"s8_tt_x{cs}.txt"); t=d[:,0]; vi=d[:,1]; vq=d[:,3]; P=[d[:,5+2*k] for k in range(8)]; T=t[-1]
    # LO phases: rising-edge times at mid level, last 0.3 us
    def edges(x, rise=True):
        th=(x[t>T-0.3e-6].max()+x[t>T-0.3e-6].min())/2; b=x>th; k=np.flatnonzero((~b[:-1]&b[1:]) if rise else (b[:-1]&~b[1:])); k=k[t[k]>T-0.3e-6]
        return t[k]+(th-x[k])/(x[k+1]-x[k])*(t[k+1]-t[k])
    e0=edges(P[0]); per=np.mean(np.diff(e0)); fv=1/per; n=len(e0)-2
    ph=[]; du=[]
    for k in range(8):
        ek=edges(P[k]); fk=edges(P[k],False); dphi=np.mean([(ek[np.searchsorted(ek,x)]-x) for x in e0[:n]])/per*360
        ph.append(dphi if k else 0.0); du.append(np.mean([(fk[np.searchsorted(fk,x)]-x) for x in ek[:n]])/per*100)
    # the VCO is a 4-stage ring: find nominal order by sorting
    print(f"{cs:5s} f_VCO {fv/1e6:.4f} MHz; phase of P0..P7 (deg): " + " ".join(f"{x:6.2f}" for x in ph) + " | duty (%): " + " ".join(f"{x:.1f}" for x in du))
    fif0=2*785.664e6+4.092e6-2*fv
    for w0,w1 in ((1.2e-6,2.4e-6),(2.4e-6,3.6e-6),(1.6e-6,3.6e-6)):
        m=(t>=w0)&(t<=w1); tt=t[m]; x=(tt-tt.mean())/(tt[-1]-tt[0])
        def fit(f,y):
            A=np.array([np.ones(len(tt)),x,x*x,np.cos(2*np.pi*f*tt),np.sin(2*np.pi*f*tt)]).T; c,*_=np.linalg.lstsq(A,y,rcond=None); return c,(y-A@c)
        cost=lambda f: np.sum(fit(f,vi[m])[1]**2)+np.sum(fit(f,vq[m])[1]**2)
        f=minimize_scalar(cost,bounds=(fif0-0.1e6,fif0+0.1e6),method="bounded",options={"xatol":10}).x
        ci,ri=fit(f,vi[m]); cq,rq=fit(f,vq[m]); I=ci[3]-1j*ci[4]; Q=cq[3]-1j*cq[4]; pos=(I+1j*Q)/2; neg=(np.conj(I)+1j*np.conj(Q))/2
        print(f"      {w0*1e6:.1f}-{w1*1e6:.1f}u f_IF {f/1e6:.4f} (from VCO {fif0/1e6:.4f}) MHz: gain {20*np.log10(abs(pos)/1e-3):+.2f} dB, I {abs(I)*1e3:.2f} Q {abs(Q)*1e3:.2f} mV, Q/I {20*np.log10(abs(Q)/abs(I)):+.3f} dB, phase {np.degrees(np.angle(Q/I)):+.2f} deg, IRR {20*np.log10(abs(pos)/abs(neg)):.1f} dB, offset I {ci[0]*1e3:+.2f} Q {cq[0]*1e3:+.2f} mV, resid {ri.std()*1e3:.2f}/{rq.std()*1e3:.2f} mV")
