"""envelope of the wanted tone at the TIA output and ADC input of a whole-macro run: complex demodulation at fs/4 in sliding windows
of 2 IF periods (0.489 us), step 1 period.  usage: s9env.py file"""
import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split()
use = "tia_ip tia_in tia_qp tia_qn aip ain aqp aqn vcm_bg vcm_gm vtn vbg_mon".split()
d = np.loadtxt(sys.argv[1], usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0]; V = {s: d[:,k+1] for k,s in enumerate(use)}; T = t[-1]
fif = 16.368e6/4; P = 1/fif; print(sys.argv[1])
def dem(y, m):
    tt = t[m]; w = np.gradient(tt); w /= w.sum(); y = y[m]; y = y - np.sum(y*w); return 2*np.sum(y*np.exp(-2j*np.pi*fif*tt)*w)
print("   window      TIA I    Q  (mV)  wanted image |  ADC I      Q (mV)  wanted  image | ADC/TIA | vcm_bg vcm_gm vtn vbg")
for k in range(int((T-3e-6)/P)-1):
    w0 = 3e-6 + k*P; m = (t >= w0) & (t < w0+2*P); r = []
    for a,b,c,e in (("tia_ip","tia_in","tia_qp","tia_qn"),("aip","ain","aqp","aqn")):
        I = dem(V[a]-V[b], m); Q = dem(V[c]-V[e], m); r += [abs(I)*1e3, abs(Q)*1e3, abs(I+1j*Q)/2*1e3, abs(np.conj(I)+1j*np.conj(Q))/2*1e3]
    print(f"  {w0*1e6:5.2f}u  {r[0]:6.3f} {r[1]:6.3f} {r[2]:6.3f} {r[3]:6.3f} | {r[4]:7.2f} {r[5]:7.2f} {r[6]:7.2f} {r[7]:6.2f} | {r[6]/r[2]:6.2f} | " + " ".join(f"{V[s][m].mean():.4f}" for s in ("vcm_bg","vcm_gm","vtn","vbg_mon")))
