"""VCO frequency (from p0-p2 zero crossings) and VBP in 0.5 us windows of a whole-macro run.  usage: s9lock.py file"""
import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2".split()
use = ["vbp","p0","p2"]
d = np.loadtxt(sys.argv[1], dtype=np.float64, usecols=[0]+[2*sav.index(s)+1 for s in use]); t=d[:,0]; x=d[:,2]-d[:,3]
b = x>0; k=np.flatnonzero(~b[:-1]&b[1:]); e=t[k]+(0-x[k])/(x[k+1]-x[k])*(t[k+1]-t[k])
print(sys.argv[1])
for w in np.arange(1.5e-6, t[-1]-0.25e-6, 0.5e-6):
    ee=e[(e>=w)&(e<w+0.5e-6)]; m=(t>=w)&(t<w+0.5e-6)
    if len(ee)>2: print(f"  {w*1e6:4.1f}-{w*1e6+0.5:4.1f}u: f_VCO {(len(ee)-1)/(ee[-1]-ee[0])/1e6:9.4f} MHz ({((len(ee)-1)/(ee[-1]-ee[0])-785.664e6)/1e3:+8.1f} kHz)  VBP {d[m,1].mean():.4f}")
