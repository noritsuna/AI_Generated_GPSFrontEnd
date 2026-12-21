"""Whole-macro run with parasitics: is the I/Q error at the TIA output explained by on-chip ground bounce at RF acting as an input signal?
For each offset f from the LO: complex ratio  (TIA output component at f) / (supply component at f_LO + f)."""
import numpy as np
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV) VSS VDD VDDV".split()
use = ["tia_ip","tia_in","tia_qp","tia_qn","VSS","VDD"]
d = np.loadtxt(__import__("sys").argv[1], dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t=d[:,0].astype(float); T=t[-1]
fs=16.368e6; flo=96*fs; fif=fs/4; offs=[fif,-fif,0.0,fs,-fs,2*fif,-2*fif,3*fif,-3*fif]
for w0,w1 in ((T-3e-6,T),(T-3e-6,T-1.5e-6),(T-1.5e-6,T)):
    m=(t>=w0)&(t<=w1); tt=t[m]; x=(tt-tt.mean())/(tt[-1]-tt[0])
    z=(d[m,1]-d[m,2]).astype(float)+1j*(d[m,3]-d[m,4]).astype(float)
    A=np.array([np.exp(2j*np.pi*f*tt) for f in offs]+[x,x*x]).T; cz,*_=np.linalg.lstsq(A,z,rcond=None)
    B=[np.ones(len(tt))]
    for f in offs: B+=[np.cos(2*np.pi*(flo+f)*tt),np.sin(2*np.pi*(flo+f)*tt)]
    B=np.array(B).T
    ph={}
    for nm,y in (("VSS",d[m,5].astype(float)),("VDD",d[m,6].astype(float))):
        c,*_=np.linalg.lstsq(B,y,rcond=None); ph[nm]=[c[1+2*i]-1j*c[2+2*i] for i in range(len(offs))]
    print(f"window {w0*1e6:.1f}-{w1*1e6:.1f} us")
    src=-1j*50e-6   # RF source at the LNA input: 50 uV sin
    for i,f in enumerate(offs):
        a=ph["VSS"][i]; v=ph["VDD"][i]; zz=cz[i]
        eff = (src - a) if i==0 else -a
        print(f"  {f/1e6:+8.3f} MHz: TIA {abs(zz)*1e3:7.3f} mV | VSS {abs(a)*1e6:8.2f} uV, VDD {abs(v)*1e6:8.2f} uV | TIA/VSS {abs(zz)/max(abs(a),1e-12):7.1f} x, angle {np.degrees(np.angle(zz/(-a))):+7.1f} deg" + (f" | TIA/source {abs(zz)/50e-6:.1f} x, angle {np.degrees(np.angle(zz/src)):+.1f} deg" if i==0 else ""))
