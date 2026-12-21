"""I/Q match at the TIA output and ADC input of the whole-macro runs, by least squares with drift and clock-related tones.
usage: s9iq.py file par(0|1)"""
import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV)".split()
f, par = sys.argv[1], int(sys.argv[2])
if par: sav += ["VSS", "VDD", "VDDV"]
use = "tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split() + (["VSS", "VDD"] if par else [])
d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0].astype(float); V = {s: d[:,k+1].astype(float) for k,s in enumerate(use)}; T = t[-1]
fs = 16.368e6; fif = fs/4; tones = [fif, 2*fif, 3*fif, fs, 5*fif, 6*fif, 2*fs]
def fit(y, m, deg):
    tt = t[m]; x = (tt-tt.mean())/(tt[-1]-tt[0]); A = [x**k for k in range(deg+1)]
    for fq in tones: A += [np.cos(2*np.pi*fq*tt), np.sin(2*np.pi*fq*tt)]
    A = np.array(A).T; c, *_ = np.linalg.lstsq(A, y[m], rcond=None); r = y[m]-A@c
    return c, [c[deg+1+2*k] - 1j*c[deg+2+2*k] for k in range(len(tones))], r.std()   # complex amplitude: y = Re(a exp(j w t))
print(f)
for nm,(a,b,cc,dd) in (("TIA",("tia_ip","tia_in","tia_qp","tia_qn")),("ADC",("aip","ain","aqp","aqn"))):
    vi = V[a]-V[b]; vq = V[cc]-V[dd]
    for w0,w1,deg in [(T-1.5e-6,T,0),(T-1.5e-6,T,2),(T-3e-6,T-1.5e-6,2),(T-4.5e-6,T-3e-6,2),(T-6e-6,T-4.5e-6,2),(T-3e-6,T,3),(T-6e-6,T,4)]:
        m = (t>=w0)&(t<=w1); ci,ai,ri = fit(vi,m,deg); cq,aq,rq = fit(vq,m,deg)
        I, Q = ai[0], aq[0]; pos = (I+1j*Q)/2; neg = (np.conj(I)+1j*np.conj(Q))/2   # z = vi + j vq
        print(f"  {nm} {w0*1e6:5.2f}-{w1*1e6:5.2f}u deg{deg}: I {abs(I)*1e3:7.3f} Q {abs(Q)*1e3:7.3f} mV Q/I {20*np.log10(abs(Q)/abs(I)):+.2f} dB ph {np.degrees(np.angle(Q/I)):+7.2f} image {20*np.log10(max(abs(pos),abs(neg))/min(abs(pos),abs(neg))):5.1f} dB | DC start/end I {np.polyval(ci[:deg+1][::-1],-0.5)*1e3:+.1f}/{np.polyval(ci[:deg+1][::-1],0.5)*1e3:+.1f} Q {np.polyval(cq[:deg+1][::-1],-0.5)*1e3:+.1f}/{np.polyval(cq[:deg+1][::-1],0.5)*1e3:+.1f} mV | I tones mV " + " ".join(f"{abs(x)*1e3:.2f}" for x in ai[1:]) + f" | resid {ri*1e3:.2f}/{rq*1e3:.2f}")
    for s in (a,b,cc,dd):
        m=(t>=T-3e-6); c,am,r = fit(V[s],m,3); print(f"     single-ended {s}: IF {abs(am[0])*1e3:.3f} mV ph {np.degrees(np.angle(am[0])):+.1f}, fs {abs(am[3])*1e3:.2f} mV")
if par:
    m=(t>=T-3e-6)
    for s in ("VSS","VDD"):
        c,am,r = fit(V[s],m,3); print(f"  {s}: " + " ".join(f"{fq/1e6:.2f}MHz {abs(x)*1e3:.3f}mV" for fq,x in zip(tones,am)) + f" resid {r*1e3:.2f} mV")
    y = V["VDD"]-V["VSS"]; c,am,r = fit(y,m,3); print("  VDD-VSS: " + " ".join(f"{fq/1e6:.2f}MHz {abs(x)*1e3:.3f}mV" for fq,x in zip(tones,am)) + f" resid {r*1e3:.2f} mV")
