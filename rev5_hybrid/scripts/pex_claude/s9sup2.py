"""spectrum of the on-chip supplies of the whole-macro run with parasitics around the VCO and LO frequencies"""
import numpy as np
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV) VSS VDD VDDV".split()
use = ["VSS","VDD","VDDV","i(VVDD)","i(VVDDV)"]
d = np.loadtxt(__import__("sys").argv[1], dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t=d[:,0].astype(float); T=t[-1]
m = t >= T-3e-6; tt=t[m]; fs=16.368e6; fv=48*fs; flo=96*fs
fl=[fv, fv+fs/4, fv-fs/4, fv+fs, fv-fs, flo, flo+fs/4, flo-fs/4, flo+fs, flo-fs, 3*fv, 4*fv, fs, 2*fs]
A=[np.ones(len(tt))]
for f in fl: A += [np.cos(2*np.pi*f*tt), np.sin(2*np.pi*f*tt)]
A=np.array(A).T
for k,s in enumerate(use+["VDD-VSS"]):
    y = (d[m,k+1].astype(float) if k < len(use) else d[m,2].astype(float)-d[m,1].astype(float))
    c,*_=np.linalg.lstsq(A,y,rcond=None); r=y-A@c; u = 1e3
    print(f"{s:9s} rms {y.std()*u:.3f}: " + ", ".join(f"{f/1e6:.2f}M {np.hypot(c[1+2*i],c[2+2*i])*u:.3f}" for i,f in enumerate(fl)) + f" | rest {r.std()*u:.3f}  (mV or mA)")
